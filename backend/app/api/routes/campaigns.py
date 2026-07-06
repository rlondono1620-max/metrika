from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.deps import get_campania_or_404, oculta_inversion
from app.core.security import CurrentUser, Role, require_role
from app.db.session import get_db
from app.models.campania import Campania, CampanaMencion
from app.models.concursante import Concursante
from app.models.enums import EstadoCampania
from app.models.publicacion import PublicacionSnapshot
from app.repositories import campania_repository, metrics_repository
from app.schemas.campania import (
    CampaniaCreate,
    CampaniaOut,
    CampaniaUpdate,
    ContenidoCreate,
    HashtagCreate,
    MencionCreate,
    TalentoCreate,
    TalentoOut,
)
from app.schemas.envelope import ok
from app.services import tier_service
from app.services.alerts_service import evaluar_y_registrar_alerta

router = APIRouter(prefix="/campaigns", tags=["campaigns"])


def _campania_a_schema(campania: Campania, user: CurrentUser) -> CampaniaOut:
    out = CampaniaOut.model_validate(campania)
    if oculta_inversion(campania, user):
        out.presupuesto_usd = None
    return out


@router.get("")
def list_campaigns(
    db: Session = Depends(get_db),
    user: CurrentUser = Depends(require_role(Role.CLIENTE)),
):
    campanias = campania_repository.list_campanias(db)
    return ok([_campania_a_schema(c, user) for c in campanias])


@router.post("", status_code=status.HTTP_201_CREATED)
def create_campaign(
    payload: CampaniaCreate,
    db: Session = Depends(get_db),
    user: CurrentUser = Depends(require_role(Role.ADMIN)),
):
    campania = Campania(**payload.model_dump())
    campania = campania_repository.create_campania(db, campania)
    return ok(_campania_a_schema(campania, user))


@router.get("/{campaign_id}")
def get_campaign(
    campaign_id: int,
    db: Session = Depends(get_db),
    user: CurrentUser = Depends(require_role(Role.CLIENTE)),
):
    campania = get_campania_or_404(db, campaign_id)
    return ok(_campania_a_schema(campania, user))


@router.patch("/{campaign_id}")
def update_campaign(
    campaign_id: int,
    payload: CampaniaUpdate,
    db: Session = Depends(get_db),
    user: CurrentUser = Depends(require_role(Role.ADMIN)),
):
    campania = get_campania_or_404(db, campaign_id)
    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(campania, field, value)
    campania = campania_repository.update_campania(db, campania)
    return ok(_campania_a_schema(campania, user))


@router.post("/{campaign_id}/entregables")
def asignar_entregables(
    campaign_id: int,
    payload: dict,
    db: Session = Depends(get_db),
    _: CurrentUser = Depends(require_role(Role.ANALISTA)),
):
    """Asignación masiva de entregables: cuántos contenidos se compromete a
    publicar cada talento. `plataforma` opcional para asignar solo a una red;
    `concursante_id` opcional para asignar a un talento puntual."""
    campania = get_campania_or_404(db, campaign_id)
    meta = payload.get("meta")
    if not isinstance(meta, int) or meta < 0:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail={"type": "meta-invalida", "message": "Indica una meta de entregables válida (número entero)"},
        )
    plataforma = payload.get("plataforma")
    concursante_id = payload.get("concursante_id")
    talentos = campania_repository.list_talentos(db, campania.id)
    asignados = 0
    for t in talentos:
        if plataforma and t.plataforma.value != plataforma:
            continue
        if concursante_id and t.concursante_id != concursante_id:
            continue
        t.entregables_meta = meta if meta > 0 else None
        asignados += 1
    db.commit()
    return ok({"asignados": asignados, "meta": meta})


@router.post("/{campaign_id}/close")
def close_campaign(
    campaign_id: int,
    db: Session = Depends(get_db),
    user: CurrentUser = Depends(require_role(Role.ADMIN)),
):
    """docs/02-reglas-negocio.md #6: al cerrar se congelan las métricas, no
    se agregan nuevos scrapes automáticos."""
    campania = get_campania_or_404(db, campaign_id)
    campania.estado = EstadoCampania.CERRADA
    campania = campania_repository.update_campania(db, campania)
    return ok(_campania_a_schema(campania, user))


@router.post("/{campaign_id}/talents", status_code=status.HTTP_201_CREATED)
def add_talent(
    campaign_id: int,
    payload: TalentoCreate,
    db: Session = Depends(get_db),
    user: CurrentUser = Depends(require_role(Role.ADMIN)),
):
    """Valida el umbral mínimo de seguidores (docs/02-reglas-negocio.md #2) y
    clasifica el tier automáticamente. La validación de "cuenta pública" y el
    conteo de seguidores hoy se ingresan a mano: el actor de perfil de Apify
    todavía no está confirmado (ver docs/04-integracion-apify.md, #52/#56)."""
    get_campania_or_404(db, campaign_id)

    if payload.seguidores is not None and not tier_service.cuenta_es_elegible(
        payload.seguidores
    ):
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail={
                "type": "seguidores_insuficientes",
                "message": "La cuenta necesita al menos 1,000 seguidores para calificar en tier",
            },
        )

    concursante = campania_repository.get_or_create_concursante(
        db, payload.concursante_nombre, payload.username, payload.plataforma
    )
    tier = tier_service.clasificar_tier(payload.seguidores)
    talento = campania_repository.add_talento_a_campania(
        db,
        campaign_id,
        concursante.id,
        payload.plataforma,
        payload.seguidores,
        tier.value if tier is not None else None,
    )
    return ok(
        TalentoOut(
            id=talento.id,
            concursante_id=concursante.id,
            nombre=concursante.nombre,
            plataforma=talento.plataforma,
            seguidores=talento.seguidores,
            tier=talento.tier,
            activo=talento.activo,
        )
    )


@router.get("/{campaign_id}/talents")
def list_talents(
    campaign_id: int,
    db: Session = Depends(get_db),
    _: CurrentUser = Depends(require_role(Role.CLIENTE)),
):
    get_campania_or_404(db, campaign_id)
    talentos = campania_repository.list_talentos(db, campaign_id)
    return ok(
        [
            TalentoOut(
                id=t.id,
                concursante_id=t.concursante_id,
                nombre=t.concursante.nombre,
                plataforma=t.plataforma,
                seguidores=t.seguidores,
                tier=t.tier,
                activo=t.activo,
            )
            for t in talentos
        ]
    )


@router.delete("/{campaign_id}/talents/{talent_id}")
def remove_talent(
    campaign_id: int,
    talent_id: int,
    db: Session = Depends(get_db),
    _: CurrentUser = Depends(require_role(Role.ADMIN)),
):
    get_campania_or_404(db, campaign_id)
    removed = campania_repository.remove_talento(db, campaign_id, talent_id)
    if not removed:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={"type": "not_found", "message": "Talento no encontrado en la campaña"},
        )
    return ok({"removed": True})


@router.post("/{campaign_id}/hashtags", status_code=status.HTTP_201_CREATED)
def add_hashtag(
    campaign_id: int,
    payload: HashtagCreate,
    db: Session = Depends(get_db),
    _: CurrentUser = Depends(require_role(Role.ADMIN)),
):
    get_campania_or_404(db, campaign_id)
    hashtag = campania_repository.add_hashtag(db, campaign_id, payload.hashtag.lstrip("#"))
    return ok({"id": hashtag.id, "hashtag": hashtag.hashtag})


@router.get("/{campaign_id}/config")
def get_campaign_config(
    campaign_id: int,
    db: Session = Depends(get_db),
    _: CurrentUser = Depends(require_role(Role.ANALISTA)),
):
    """Parámetros editables de la campaña: hashtags y menciones oficiales
    (lo que se le pide a Apify en cada corrida), más el scope de tracking."""
    campania = get_campania_or_404(db, campaign_id)
    menciones = db.scalars(
        select(CampanaMencion).where(CampanaMencion.campania_id == campaign_id)
    ).all()
    return ok(
        {
            "tracking_scope": campania.tracking_scope,
            "hashtags": [{"id": h.id, "hashtag": h.hashtag} for h in campania.hashtags],
            "menciones": [{"id": m.id, "mencion": m.mencion} for m in menciones],
        }
    )


@router.post("/{campaign_id}/mentions", status_code=status.HTTP_201_CREATED)
def add_mention(
    campaign_id: int,
    payload: MencionCreate,
    db: Session = Depends(get_db),
    _: CurrentUser = Depends(require_role(Role.ADMIN)),
):
    get_campania_or_404(db, campaign_id)
    mencion = CampanaMencion(campania_id=campaign_id, mencion=payload.mencion.lstrip("@"))
    db.add(mencion)
    db.commit()
    db.refresh(mencion)
    return ok({"id": mencion.id, "mencion": mencion.mencion})


@router.post("/{campaign_id}/content", status_code=status.HTTP_201_CREATED)
def add_content(
    campaign_id: int,
    payload: ContenidoCreate,
    db: Session = Depends(get_db),
    _: CurrentUser = Depends(require_role(Role.ANALISTA)),
):
    """Asocia una publicación a un talento de la campaña (historia de
    usuario #27). Sin scraping automático todavía: el Analista pega los datos
    del post (o vienen del webhook de Apify — ver routes/webhooks.py)."""
    campania = get_campania_or_404(db, campaign_id)
    concursante = db.get(Concursante, payload.concursante_id)
    if concursante is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={"type": "not_found", "message": "Talento no encontrado"},
        )
    talentos = campania_repository.list_talentos(db, campaign_id)
    talento_campania = next(
        (t for t in talentos if t.concursante_id == payload.concursante_id), None
    )
    if talento_campania is None:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail={
                "type": "talento_no_en_campania",
                "message": "El talento debe agregarse a la campaña antes de asociarle contenido",
            },
        )

    post = PublicacionSnapshot(
        post_id=payload.post_id,
        campania_id=campania.id,
        concursante_id=payload.concursante_id,
        plataforma=payload.plataforma,
        url=payload.url,
        caption=payload.caption,
        tipo_contenido=payload.tipo_contenido,
        fecha_publicacion=payload.fecha_publicacion,
        pinned=payload.pinned,
        likes=payload.likes,
        comentarios=payload.comentarios,
        shares=payload.shares,
        saves=payload.saves,
        views=payload.views,
        hashtags=payload.hashtags,
        seguidores_al_momento=talento_campania.seguidores,
    )
    post = metrics_repository.create_post(db, post)

    otros = metrics_repository.list_posts_por_talento(
        db, post.concursante_id, excluir_post_id=post.post_id
    )
    evaluar_y_registrar_alerta(db, post, otros)

    return ok({"post_id": post.post_id})
