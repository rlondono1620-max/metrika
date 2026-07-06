"""Compartir un corte de campaña con un sponsor.

El Admin/Analista elige un filtro (# hashtag, @ talento, o toda la campaña)
y se genera un token de solo lectura. GET /shared/{token} es público: el
sponsor ve únicamente el corte filtrado, sin inversión ni ROI (regla de
docs/05: la inversión nunca se expone en vistas de solo lectura externas).

MVP: la invitación es el link generado — el envío de email real queda
pendiente de un proveedor de correo (no se simula un envío que no ocurre).
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.deps import get_campania_or_404
from app.core.security import CurrentUser, Role, require_role
from app.db.session import get_db
from app.models.compartido import CompartidoSponsor
from app.repositories import config_repository, metrics_repository
from app.schemas.envelope import ok
from app.schemas.metrics import ShareCreateRequest, ShareOut
from app.services import campaign_metrics_service, emv_service, insights_service, score_service

router = APIRouter(tags=["shares"])


def _aplicar_reglas(posts, reglas: dict):
    """Filtra posts según reglas AND/OR sobre # y @ (elegidos de los facets
    reales de la campaña, no digitados a ciegas)."""
    operador = (reglas.get("operador") or "OR").upper()
    hashtags = [h.lower().lstrip("#") for h in reglas.get("hashtags", [])]
    menciones = [m.lower().lstrip("@") for m in reglas.get("menciones", [])]

    def coincide_termino(p, termino: str, es_hashtag: bool) -> bool:
        if es_hashtag:
            return any(termino == h.lower() for h in (p.hashtags or []))
        autor = (
            (p.concursante.handle_tiktok if p.plataforma.value == "tiktok" else p.concursante.handle_instagram)
            or ""
        ).lower()
        return termino == autor or any(
            termino == m.lower().lstrip("@") for m in (p.menciones or [])
        )

    def coincide(p) -> bool:
        resultados = [coincide_termino(p, h, True) for h in hashtags] + [
            coincide_termino(p, m, False) for m in menciones
        ]
        if not resultados:
            return True
        return all(resultados) if operador == "AND" else any(resultados)

    return [p for p in posts if coincide(p)]


@router.post("/campaigns/{campaign_id}/shares", status_code=status.HTTP_201_CREATED)
def create_share(
    campaign_id: int,
    payload: ShareCreateRequest,
    db: Session = Depends(get_db),
    user: CurrentUser = Depends(require_role(Role.ANALISTA)),
):
    get_campania_or_404(db, campaign_id)
    if payload.tipo_filtro not in ("hashtag", "talento", "todo", "reglas"):
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail={"type": "filtro_invalido", "message": "tipo_filtro debe ser todo, reglas, hashtag o talento"},
        )
    if payload.tipo_filtro == "reglas" and (
        payload.reglas is None
        or (not payload.reglas.hashtags and not payload.reglas.menciones)
    ):
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail={"type": "reglas_vacias", "message": "Selecciona al menos un # o @ para las reglas"},
        )
    share = CompartidoSponsor(
        campania_id=campaign_id,
        tipo_filtro=payload.tipo_filtro,
        valor_filtro=payload.valor_filtro,
        reglas_json=payload.reglas.model_dump() if payload.reglas else None,
        sponsor_email=payload.sponsor_email,
        creado_por=user.email,
    )
    db.add(share)
    db.commit()
    db.refresh(share)
    return ok(
        ShareOut(
            token=share.token,
            tipo_filtro=share.tipo_filtro,
            valor_filtro=share.valor_filtro,
            reglas=payload.reglas,
            sponsor_email=share.sponsor_email,
        )
    )


@router.get("/shared/{token}")
def get_shared_view(token: str, db: Session = Depends(get_db)):
    """Vista pública de solo lectura para el sponsor. Sin auth a propósito:
    el token es la credencial. Nunca expone inversión ni ROI."""
    share = db.scalars(
        select(CompartidoSponsor).where(CompartidoSponsor.token == token)
    ).first()
    if share is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={"type": "not_found", "message": "Link de sponsor no válido o revocado"},
        )

    from app.api.routes.metrics import _filtrar_posts, _tiers_por_concursante

    campania = get_campania_or_404(db, share.campania_id)
    posts = metrics_repository.list_posts_por_campania(db, campania.id)
    # Scores calculados sobre toda la campaña para que el número del sponsor
    # coincida con el del dashboard interno
    scores = score_service.compute_content_scores(posts)

    if share.tipo_filtro == "reglas" and share.reglas_json:
        posts = _aplicar_reglas(posts, share.reglas_json)
    elif share.tipo_filtro == "hashtag" and share.valor_filtro:
        posts = _filtrar_posts(posts, q=f"#{share.valor_filtro.lstrip('#')}")
    elif share.tipo_filtro == "talento" and share.valor_filtro:
        posts = _filtrar_posts(posts, q=f"@{share.valor_filtro.lstrip('@')}")

    metrics = campaign_metrics_service.build_campaign_metrics(db, campania, posts)
    # Vista de sponsor: nunca exponer dinero interno de la campaña
    metrics.inversion_usd = None
    metrics.roi_pct = None
    metrics.roi_status = "inversion_no_registrada"

    rate_map = emv_service.build_rate_map(config_repository.list_emv_rates(db))
    tiers = _tiers_por_concursante(db, campania.id)
    nombres = {
        p.concursante_id: (
            (p.concursante.handle_tiktok if p.plataforma.value == "tiktok" else p.concursante.handle_instagram)
            or p.concursante.nombre
        )
        for p in posts
    }

    return ok(
        {
            "campania_nombre": campania.nombre,
            "filtro": {
                "tipo": share.tipo_filtro,
                "valor": share.valor_filtro,
                "reglas": share.reglas_json,
            },
            "metrics": metrics,
            "posts": [
                campaign_metrics_service.build_post_metrics(db, p, rate_map, tiers, scores)
                for p in posts
            ],
            "insights": insights_service.build_insights(posts, nombres, tiers),
        }
    )
