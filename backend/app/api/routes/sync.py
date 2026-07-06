"""Sincronización real con Apify.

POST /campaigns/{id}/sync         → inicia los runs (TikTok/Instagram) según
                                     los talentos y # de la campaña.
GET  /campaigns/{id}/sync/status  → consulta los runs en curso; cuando un run
                                     termina, descarga el dataset e importa.

El polling lo hace el navegador (cada invocación es corta — apto para
serverless, ver docs de Apify: run asíncrono + Get run + Get dataset items).
"""

from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.deps import get_campania_or_404
from app.core.config import get_settings
from app.core.security import CurrentUser, Role, require_role
from app.db.session import get_db
from app.models.campania import CampanaHashtag
from app.models.enums import Plataforma
from app.models.sync_run import SyncRun
from app.repositories import campania_repository
from app.schemas.envelope import ok
from app.services import apify_service, import_service, los100_service


def _importar_desde_los100(
    db: Session,
    campania,
    campaign_id: int,
    perfiles_tiktok: list[str],
    perfiles_ig: list[str],
) -> tuple[list[SyncRun], list[str], list[str]]:
    """Lee el contenido de talentos desde la fuente central (síncrono: esa API
    ya tiene los datos listos). Devuelve además los handles SIN datos en la
    fuente central — para que el llamador los recolecte directo (fallback):
    central primero, recolección propia para lo que falte."""
    runs: list[SyncRun] = []
    ig_faltantes: list[str] = []
    tt_faltantes: list[str] = []
    limite = get_settings().apify_results_limit

    if perfiles_ig:
        run = SyncRun(
            campania_id=campaign_id,
            plataforma="instagram",
            actor_id="fuente-central",
            apify_run_id=f"central-ig-{datetime.now(timezone.utc):%Y%m%d%H%M%S}",
        )
        try:
            mapa = los100_service.mapa_ig_por_handle()
            items: list[dict] = []
            for handle in perfiles_ig:
                ig_id = mapa.get(handle.lower())
                if ig_id is None:
                    ig_faltantes.append(handle)
                    continue
                for crudo in los100_service.get_posts_instagram(ig_id, limite):
                    n = los100_service.normalize_instagram_los100(crudo, handle)
                    if n is not None:
                        items.append(n)
            # Autoregistro de cuentas nuevas en el pipeline central (si hay key)
            for handle in ig_faltantes:
                los100_service.registrar_cuenta(handle, "instagram")
            run.items_importados = import_service.import_items(db, campania, items)
            run.status = "IMPORTED"
        except Exception:
            run.status = "FAILED"
            run.error = "La fuente de datos central no respondió para Instagram"
            ig_faltantes = list(perfiles_ig)
        run.finished_at = datetime.now(timezone.utc)
        runs.append(run)

    if perfiles_tiktok:
        run = SyncRun(
            campania_id=campaign_id,
            plataforma="tiktok",
            actor_id="fuente-central",
            apify_run_id=f"central-tt-{datetime.now(timezone.utc):%Y%m%d%H%M%S}",
        )
        try:
            items = []
            for handle in perfiles_tiktok:
                videos = los100_service.get_videos_tiktok(handle, limite)
                if not videos:
                    tt_faltantes.append(handle)
                    continue
                for crudo in videos:
                    n = los100_service.normalize_tiktok_los100(crudo, handle)
                    if n is not None:
                        items.append(n)
            for handle in tt_faltantes:
                los100_service.registrar_cuenta(handle, "tiktok")
            run.items_importados = import_service.import_items(db, campania, items)
            run.status = "IMPORTED"
        except Exception:
            run.status = "FAILED"
            run.error = "La fuente de datos central no respondió para TikTok"
            tt_faltantes = list(perfiles_tiktok)
        run.finished_at = datetime.now(timezone.utc)
        runs.append(run)

    return runs, ig_faltantes, tt_faltantes

router = APIRouter(tags=["sync"])


def _sync_out(s: SyncRun) -> dict:
    return {
        "id": s.id,
        "plataforma": s.plataforma,
        "apify_run_id": s.apify_run_id,
        "status": s.status,
        "items_importados": s.items_importados,
        "error": s.error,
    }


@router.post("/campaigns/{campaign_id}/sync", status_code=status.HTTP_202_ACCEPTED)
def start_sync(
    campaign_id: int,
    db: Session = Depends(get_db),
    _: CurrentUser = Depends(require_role(Role.ADMIN)),
):
    campania = get_campania_or_404(db, campaign_id)
    settings = get_settings()

    activos = db.scalars(
        select(SyncRun).where(
            SyncRun.campania_id == campaign_id, SyncRun.status == "RUNNING"
        )
    ).all()
    if activos:
        return ok({"runs": [_sync_out(s) for s in activos], "ya_en_curso": True})

    talentos = campania_repository.list_talentos(db, campaign_id)
    perfiles_tiktok = sorted(
        {
            t.concursante.handle_tiktok
            for t in talentos
            if t.plataforma == Plataforma.TIKTOK and t.concursante.handle_tiktok
        }
    )
    perfiles_ig = sorted(
        {
            t.concursante.handle_instagram
            for t in talentos
            if t.plataforma == Plataforma.INSTAGRAM and t.concursante.handle_instagram
        }
    )
    hashtags = [
        h.hashtag
        for h in db.scalars(
            select(CampanaHashtag).where(CampanaHashtag.campania_id == campaign_id)
        )
    ]

    if not perfiles_tiktok and not perfiles_ig and not hashtags:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail={
                "type": "campania-sin-fuentes",
                "message": "Agrega talentos (@) o hashtags (#) a la campaña antes de sincronizar",
            },
        )

    nuevos: list[SyncRun] = []
    usar_fuente_central = los100_service.esta_configurada()
    tiktok_directo = list(perfiles_tiktok)
    ig_directo = list(perfiles_ig)

    if usar_fuente_central:
        # Contenido de talentos desde la fuente central del equipo (GCP) —
        # síncrono. Lo que la fuente central aún no monitorea se recolecta
        # directo (fallback), para que ninguna campaña quede sin datos.
        runs_central, ig_directo, tiktok_directo = _importar_desde_los100(
            db, campania, campaign_id, perfiles_tiktok, perfiles_ig
        )
        nuevos.extend(runs_central)

    if tiktok_directo or hashtags:
        run = apify_service.start_actor_run(
            settings.apify_actor_tiktok,
            apify_service.build_tiktok_input(tiktok_directo, hashtags),
        )
        nuevos.append(
            SyncRun(
                campania_id=campaign_id,
                plataforma="tiktok",
                actor_id=settings.apify_actor_tiktok,
                apify_run_id=run["id"],
                dataset_id=run.get("defaultDatasetId"),
            )
        )

    if ig_directo:
        run = apify_service.start_actor_run(
            settings.apify_actor_instagram,
            apify_service.build_instagram_input(ig_directo),
        )
        nuevos.append(
            SyncRun(
                campania_id=campaign_id,
                plataforma="instagram",
                actor_id=settings.apify_actor_instagram,
                apify_run_id=run["id"],
                dataset_id=run.get("defaultDatasetId"),
            )
        )

    if perfiles_ig:
        # Perfiles IG (followers/bio/foto → tiers y ER): la fuente central aún
        # no expone followers, así que este run continúa en ambas rutas.
        run_perfil = apify_service.start_actor_run(
            settings.apify_actor_instagram_perfil,
            apify_service.build_instagram_profile_input(perfiles_ig),
        )
        nuevos.append(
            SyncRun(
                campania_id=campaign_id,
                plataforma="instagram_perfil",
                actor_id=settings.apify_actor_instagram_perfil,
                apify_run_id=run_perfil["id"],
                dataset_id=run_perfil.get("defaultDatasetId"),
            )
        )

    for s in nuevos:
        db.add(s)
    db.commit()
    for s in nuevos:
        db.refresh(s)

    return ok({"runs": [_sync_out(s) for s in nuevos], "ya_en_curso": False})


@router.get("/campaigns/{campaign_id}/sync/status")
def sync_status(
    campaign_id: int,
    db: Session = Depends(get_db),
    _: CurrentUser = Depends(require_role(Role.ANALISTA)),
):
    campania = get_campania_or_404(db, campaign_id)

    runs = db.scalars(
        select(SyncRun)
        .where(SyncRun.campania_id == campaign_id)
        .order_by(SyncRun.started_at.desc())
        .limit(10)
    ).all()

    for s in runs:
        if s.status != "RUNNING":
            continue
        apify_run = apify_service.get_run(s.apify_run_id)
        apify_status = apify_run.get("status")
        if apify_status in ("READY", "RUNNING"):
            continue
        if apify_status == "SUCCEEDED":
            items_crudos = apify_service.get_dataset_items(
                s.dataset_id or apify_run["defaultDatasetId"]
            )
            if s.plataforma == "instagram_perfil":
                perfiles = [
                    apify_service.normalize_instagram_profile(i) for i in items_crudos
                ]
                s.items_importados = import_service.import_instagram_profiles(
                    db, campania, [p for p in perfiles if p is not None]
                )
            else:
                normalizar = (
                    apify_service.normalize_tiktok_item
                    if s.plataforma == "tiktok"
                    else apify_service.normalize_instagram_item
                )
                normalizados = [normalizar(i) for i in items_crudos]
                s.items_importados = import_service.import_items(
                    db, campania, [n for n in normalizados if n is not None]
                )
            s.status = "IMPORTED"
        else:
            s.status = apify_status or "FAILED"
            s.error = apify_run.get("statusMessage")
        s.finished_at = datetime.now(timezone.utc)
        db.commit()

    en_curso = any(s.status == "RUNNING" for s in runs)
    return ok({"en_curso": en_curso, "runs": [_sync_out(s) for s in runs]})
