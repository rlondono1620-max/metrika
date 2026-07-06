from datetime import date

from fastapi import APIRouter, Depends, HTTPException, Response, status
from sqlalchemy.orm import Session

from app.core.security import CurrentUser, Role, require_role
from app.db.session import get_db
from app.models.concursante import Concursante
from app.models.enums import Plataforma
from app.repositories import (
    alerta_repository,
    campania_repository,
    config_repository,
    metrics_repository,
)
from app.schemas.envelope import ok
from app.schemas.metrics import AlertaOut, FacetEntry, FacetsOut, GalleryItem
from app.services import (
    campaign_metrics_service,
    emv_service,
    export_service,
    insights_service,
    metrics_service,
    ranking_service,
    score_service,
)
from app.api.deps import get_campania_or_404, oculta_inversion

router = APIRouter(prefix="/campaigns", tags=["metrics"])


@router.get("/{campaign_id}/metrics")
def get_metrics(
    campaign_id: int,
    db: Session = Depends(get_db),
    user: CurrentUser = Depends(require_role(Role.CLIENTE)),
):
    campania = get_campania_or_404(db, campaign_id)
    posts = metrics_repository.list_posts_por_campania(db, campaign_id)
    metrics = campaign_metrics_service.build_campaign_metrics(db, campania, posts)
    if oculta_inversion(campania, user):
        metrics.inversion_usd = None
        metrics.roi_pct = None
        metrics.roi_status = "inversion_no_registrada"
    return ok(metrics)


@router.get("/{campaign_id}/metrics/timeseries")
def get_timeseries(
    campaign_id: int,
    db: Session = Depends(get_db),
    _: CurrentUser = Depends(require_role(Role.CLIENTE)),
):
    get_campania_or_404(db, campaign_id)
    posts = metrics_repository.list_posts_por_campania(db, campaign_id)
    rate_map = emv_service.build_rate_map(config_repository.list_emv_rates(db))
    return ok(campaign_metrics_service.build_timeseries(posts, rate_map))


def _filtrar_posts(
    posts,
    talent: int | None = None,
    platform: Plataforma | None = None,
    date_from: date | None = None,
    date_to: date | None = None,
    q: str | None = None,
):
    if talent is not None:
        posts = [p for p in posts if p.concursante_id == talent]
    if platform is not None:
        posts = [p for p in posts if p.plataforma == platform]
    if date_from is not None:
        posts = [p for p in posts if p.fecha_publicacion >= date_from]
    if date_to is not None:
        posts = [p for p in posts if p.fecha_publicacion <= date_to]
    if q:
        # Búsqueda por # o @ en toda la campaña (historia del mega-reporte):
        # "#tag" busca en hashtags, "@user" en autor/menciones, texto libre en todo.
        termino = q.strip().lstrip("#@").lower()
        modo = q.strip()[0] if q.strip()[0] in "#@" else None

        def coincide(p) -> bool:
            en_hashtags = any(termino in h.lower() for h in (p.hashtags or []))
            autor = (
                (p.concursante.handle_tiktok or "")
                if p.plataforma == Plataforma.TIKTOK
                else (p.concursante.handle_instagram or "")
            )
            en_autor = termino in autor.lower() or termino in p.concursante.nombre.lower()
            en_menciones = any(termino in m.lower() for m in (p.menciones or []))
            en_caption = termino in (p.caption or "").lower()
            if modo == "#":
                return en_hashtags
            if modo == "@":
                return en_autor or en_menciones
            return en_hashtags or en_autor or en_menciones or en_caption

        posts = [p for p in posts if coincide(p)]
    return posts


def _tiers_por_concursante(db: Session, campaign_id: int) -> dict[int, str]:
    from app.repositories import campania_repository

    return {
        t.concursante_id: (t.tier or "pendiente")
        for t in campania_repository.list_talentos(db, campaign_id)
    }


@router.get("/{campaign_id}/content")
def get_content(
    campaign_id: int,
    talent: int | None = None,
    platform: Plataforma | None = None,
    date_from: date | None = None,
    date_to: date | None = None,
    q: str | None = None,
    db: Session = Depends(get_db),
    _: CurrentUser = Depends(require_role(Role.CLIENTE)),
):
    """Tabla de contenido del mega-reporte: filtros por talento, plataforma,
    fechas y búsqueda libre por # o @ (historias #33 y mega-reporte)."""
    get_campania_or_404(db, campaign_id)
    todos = metrics_repository.list_posts_por_campania(db, campaign_id)
    posts = _filtrar_posts(todos, talent, platform, date_from, date_to, q)
    rate_map = emv_service.build_rate_map(config_repository.list_emv_rates(db))
    tiers = _tiers_por_concursante(db, campaign_id)
    # El score se calcula sobre TODA la campaña (no sobre el subset filtrado)
    # para que el número no cambie según el filtro aplicado.
    scores = score_service.compute_content_scores(todos)
    return ok(
        [
            campaign_metrics_service.build_post_metrics(db, p, rate_map, tiers, scores)
            for p in posts
        ]
    )


@router.get("/{campaign_id}/facets")
def get_facets(
    campaign_id: int,
    db: Session = Depends(get_db),
    _: CurrentUser = Depends(require_role(Role.CLIENTE)),
):
    """Todos los # y @ reales presentes en el contenido de la campaña, con
    conteos — alimenta el selector del share modal (mitigar errores de
    digitación: se elige de lo que existe, no se escribe a ciegas)."""
    get_campania_or_404(db, campaign_id)
    posts = metrics_repository.list_posts_por_campania(db, campaign_id)

    hashtags: dict[str, dict] = {}
    menciones: dict[str, dict] = {}
    for p in posts:
        eng = metrics_service.engagement(p)
        for h in {h.lower() for h in (p.hashtags or [])}:
            d = hashtags.setdefault(h, {"posts": 0, "eng": 0})
            d["posts"] += 1
            d["eng"] += eng
        autor = (
            (p.concursante.handle_tiktok if p.plataforma == Plataforma.TIKTOK else p.concursante.handle_instagram)
            or ""
        ).lower()
        for m in {m.lower().lstrip("@") for m in (p.menciones or [])} | ({autor} if autor else set()):
            d = menciones.setdefault(m, {"posts": 0, "eng": 0})
            d["posts"] += 1
            d["eng"] += eng

    def _entries(acc: dict[str, dict]) -> list[FacetEntry]:
        return [
            FacetEntry(valor=v, posts=d["posts"], engagement=d["eng"])
            for v, d in sorted(acc.items(), key=lambda kv: kv[1]["posts"], reverse=True)
        ]

    return ok(FacetsOut(hashtags=_entries(hashtags), menciones=_entries(menciones)))


@router.get("/{campaign_id}/talents/by-tier")
def get_talents_by_tier(
    campaign_id: int,
    db: Session = Depends(get_db),
    _: CurrentUser = Depends(require_role(Role.CLIENTE)),
):
    """Pirámide Traackr: talentos agrupados por tier con resultados agregados."""
    campania = get_campania_or_404(db, campaign_id)
    posts = metrics_repository.list_posts_por_campania(db, campaign_id)
    return ok(campaign_metrics_service.build_talents_by_tier(db, campania, posts))


@router.get("/{campaign_id}/insights")
def get_insights(
    campaign_id: int,
    db: Session = Depends(get_db),
    _: CurrentUser = Depends(require_role(Role.CLIENTE)),
):
    """Insights/highlights automáticos calculados sobre los datos reales."""
    campania = get_campania_or_404(db, campaign_id)
    posts = metrics_repository.list_posts_por_campania(db, campaign_id)
    usernames = {
        p.concursante_id: (
            (p.concursante.handle_tiktok if p.plataforma == Plataforma.TIKTOK else p.concursante.handle_instagram)
            or p.concursante.nombre
        )
        for p in posts
    }
    tiers = _tiers_por_concursante(db, campaign_id)
    rate_map = emv_service.build_rate_map(config_repository.list_emv_rates(db))
    talentos = campania_repository.list_talentos(db, campaign_id)
    return ok(
        insights_service.build_insights(
            posts,
            usernames,
            tiers,
            rate_map=rate_map,
            talentos_totales=len(talentos),
            campania_activa=campania.estado.value == "activa"
            if hasattr(campania.estado, "value")
            else campania.estado == "activa",
        )
    )


@router.post("/{campaign_id}/executive-summary")
def generar_resumen_ejecutivo(
    campaign_id: int,
    db: Session = Depends(get_db),
    _: CurrentUser = Depends(require_role(Role.ANALISTA)),
):
    """Genera (o regenera) el resumen ejecutivo con la capa de inteligencia,
    a partir de las métricas e insights reales de la campaña, y lo persiste."""
    from datetime import datetime, timezone

    from app.services import ia_service

    campania = get_campania_or_404(db, campaign_id)
    posts = metrics_repository.list_posts_por_campania(db, campaign_id)
    metrics = campaign_metrics_service.build_campaign_metrics(db, campania, posts)
    usernames = {
        p.concursante_id: (
            (p.concursante.handle_tiktok if p.plataforma == Plataforma.TIKTOK else p.concursante.handle_instagram)
            or p.concursante.nombre
        )
        for p in posts
    }
    tiers = _tiers_por_concursante(db, campaign_id)
    rate_map = emv_service.build_rate_map(config_repository.list_emv_rates(db))
    talentos = campania_repository.list_talentos(db, campaign_id)
    insights = insights_service.build_insights(
        posts, usernames, tiers, rate_map=rate_map, talentos_totales=len(talentos)
    )

    texto = ia_service.generar_resumen_ejecutivo(campania.nombre, metrics, insights)
    campania.resumen_ia = texto
    campania.resumen_ia_en = datetime.now(timezone.utc)
    db.commit()
    return ok({"resumen": texto, "generado_en": campania.resumen_ia_en.isoformat()})


@router.get("/{campaign_id}/ranking")
def get_ranking(
    campaign_id: int,
    db: Session = Depends(get_db),
    _: CurrentUser = Depends(require_role(Role.CLIENTE)),
):
    get_campania_or_404(db, campaign_id)
    posts = metrics_repository.list_posts_por_campania(db, campaign_id)
    nombres = {p.concursante_id: p.concursante.nombre for p in posts}
    return ok(ranking_service.calcular_ranking(posts, nombres))


@router.get("/{campaign_id}/gallery")
def get_gallery(
    campaign_id: int,
    db: Session = Depends(get_db),
    _: CurrentUser = Depends(require_role(Role.CLIENTE)),
):
    get_campania_or_404(db, campaign_id)
    posts = metrics_repository.list_posts_por_campania(db, campaign_id)
    return ok(
        [
            GalleryItem(
                post_id=p.post_id,
                url=p.url,
                talento_nombre=p.concursante.nombre,
                caption=p.caption,
                fecha_publicacion=p.fecha_publicacion,
            )
            for p in posts
        ]
    )


@router.get("/{campaign_id}/export")
def export_campaign(
    campaign_id: int,
    format: str = "xlsx",
    db: Session = Depends(get_db),
    user: CurrentUser = Depends(require_role(Role.CLIENTE)),
):
    if format != "xlsx":
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail={
                "type": "formato_no_soportado",
                "message": "Solo xlsx está soportado en el MVP (PDF queda para v2)",
            },
        )
    campania = get_campania_or_404(db, campaign_id)
    posts = metrics_repository.list_posts_por_campania(db, campaign_id)
    metrics = campaign_metrics_service.build_campaign_metrics(db, campania, posts)
    if oculta_inversion(campania, user):
        metrics.inversion_usd = None
        metrics.roi_pct = None
        metrics.roi_status = "inversion_no_registrada"
    rate_map = emv_service.build_rate_map(config_repository.list_emv_rates(db))
    post_metrics = [campaign_metrics_service.build_post_metrics(db, p, rate_map) for p in posts]

    xlsx_bytes = export_service.build_campaign_xlsx(campania, metrics, post_metrics)
    return Response(
        content=xlsx_bytes,
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={
            "Content-Disposition": f'attachment; filename="metrika-campania-{campaign_id}.xlsx"'
        },
    )


@router.get("/{campaign_id}/alerts")
def get_alerts(
    campaign_id: int,
    db: Session = Depends(get_db),
    _: CurrentUser = Depends(require_role(Role.ANALISTA)),
):
    get_campania_or_404(db, campaign_id)
    alertas = alerta_repository.list_alertas_por_campania(db, campaign_id)
    nombres_cache: dict[int, str] = {}
    return ok(
        [
            AlertaOut(
                id=a.id,
                post_id=a.post_id,
                concursante_id=a.concursante_id,
                talento_nombre=_nombre_o_guion(db, a.concursante_id, nombres_cache),
                tipo=a.tipo,
                umbral_usado=float(a.umbral_usado),
                valor_observado=float(a.valor_observado),
                resuelta=a.resuelta,
            )
            for a in alertas
        ]
    )


def _nombre_o_guion(db: Session, concursante_id: int, cache: dict[int, str]) -> str:
    if concursante_id in cache:
        return cache[concursante_id]
    concursante = db.get(Concursante, concursante_id)
    nombre = concursante.nombre if concursante else "—"
    cache[concursante_id] = nombre
    return nombre
