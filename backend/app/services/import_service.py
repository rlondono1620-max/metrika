"""Importa items normalizados de Apify a la campaña.

Reglas:
  - Upsert por (campaña, plataforma, post_id): si el post ya existe se
    actualizan sus métricas (nuevo snapshot lógico); si no, se inserta.
  - Solo se importan posts dentro de la ventana de la campaña
    (fecha_inicio → fecha_fin) — docs/02-reglas-negocio.md #6.
  - Si la campaña tiene tracking_scope="filtrado", solo entran posts que
    contengan alguno de los # o @ oficiales de la campaña.
  - Talentos: si el autor no está en la campaña (p. ej. entró por hashtag),
    se crea automáticamente. Con TikTok llegan seguidores reales →
    se actualiza tier y snapshot histórico.
"""

from typing import Any

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.campania import Campania, CampanaHashtag, CampanaMencion, CampanaTalento
from app.models.concursante import Concursante, ConcursanteSnapshot
from app.models.enums import Plataforma
from app.models.publicacion import PublicacionSnapshot
from app.repositories import campania_repository
from app.services.tier_service import clasificar_tier


def _pasa_scope(item: dict[str, Any], hashtags_oficiales: set[str], menciones_oficiales: set[str]) -> bool:
    if not hashtags_oficiales and not menciones_oficiales:
        return True
    item_tags = {h.lower() for h in item["hashtags"]}
    item_menciones = {m.lower() for m in item["menciones"]} | {item["username"]}
    caption = (item["caption"] or "").lower()
    if item_tags & hashtags_oficiales:
        return True
    if item_menciones & menciones_oficiales:
        return True
    # @mencion en el caption sin estar parseada
    return any(f"@{m}" in caption for m in menciones_oficiales)


def _talento_de_campania(
    db: Session, campania: Campania, item: dict[str, Any]
) -> CampanaTalento:
    plataforma = Plataforma(item["plataforma"])
    concursante = campania_repository.get_or_create_concursante(
        db, item["autor_nombre"], item["username"], plataforma
    )
    # Refrescar el perfil público en cada import (los CDN de avatar expiran)
    if item.get("autor_avatar"):
        concursante.avatar_url = item["autor_avatar"]
    if item.get("autor_bio"):
        concursante.bio = item["autor_bio"]
    if item.get("autor_verificado"):
        concursante.verificado = True
    talento = db.scalars(
        select(CampanaTalento).where(
            CampanaTalento.campania_id == campania.id,
            CampanaTalento.concursante_id == concursante.id,
            CampanaTalento.plataforma == plataforma,
        )
    ).first()

    seguidores = item.get("seguidores")
    tier = clasificar_tier(seguidores)

    if talento is None:
        talento = CampanaTalento(
            campania_id=campania.id,
            concursante_id=concursante.id,
            plataforma=plataforma,
            seguidores=seguidores,
            tier=tier.value if tier is not None else None,
        )
        db.add(talento)
        db.flush()
    elif seguidores is not None and seguidores != talento.seguidores:
        talento.seguidores = seguidores
        talento.tier = tier.value if tier is not None else None

    # Perfil extendido (TikTok lo trae en cada item; IG no → se conserva lo previo)
    if item.get("siguiendo") is not None:
        talento.siguiendo = item["siguiendo"]
    if item.get("likes_perfil") is not None:
        talento.likes_perfil = item["likes_perfil"]
    if item.get("videos_perfil") is not None:
        talento.videos_perfil = item["videos_perfil"]

    if seguidores is not None and tier is not None:
        db.add(
            ConcursanteSnapshot(
                concursante_id=concursante.id,
                plataforma=plataforma,
                seguidores=seguidores,
                tier=tier.value,
                es_privado=item.get("autor_privado", False),
            )
        )
    return talento


def import_instagram_profiles(
    db: Session, campania: Campania, perfiles: list[dict[str, Any]]
) -> int:
    """Importa el run de perfiles de IG: followers reales → tier, bio, foto,
    verificado. También completa seguidores_al_momento en los posts del
    talento para habilitar el ER por contenido."""
    actualizados = 0
    for perfil in perfiles:
        if perfil is None:
            continue
        concursante = db.scalars(
            select(Concursante).where(Concursante.handle_instagram == perfil["username"])
        ).first()
        if concursante is None:
            continue  # perfil que no pertenece a la campaña

        if perfil.get("avatar"):
            concursante.avatar_url = perfil["avatar"]
        if perfil.get("bio"):
            concursante.bio = perfil["bio"]
        if perfil.get("verificado"):
            concursante.verificado = True

        talento = db.scalars(
            select(CampanaTalento).where(
                CampanaTalento.campania_id == campania.id,
                CampanaTalento.concursante_id == concursante.id,
                CampanaTalento.plataforma == Plataforma.INSTAGRAM,
            )
        ).first()
        if talento is None:
            continue

        seguidores = perfil.get("seguidores")
        if seguidores is not None:
            tier = clasificar_tier(seguidores)
            talento.seguidores = seguidores
            talento.tier = tier.value if tier is not None else None
            db.add(
                ConcursanteSnapshot(
                    concursante_id=concursante.id,
                    plataforma=Plataforma.INSTAGRAM,
                    seguidores=seguidores,
                    tier=tier.value if tier is not None else "sin_tier",
                    es_privado=perfil.get("privado", False),
                )
            )
            # ER por contenido: los posts IG existentes quedan medibles
            for post in db.scalars(
                select(PublicacionSnapshot).where(
                    PublicacionSnapshot.campania_id == campania.id,
                    PublicacionSnapshot.concursante_id == concursante.id,
                    PublicacionSnapshot.plataforma == Plataforma.INSTAGRAM,
                )
            ):
                post.seguidores_al_momento = seguidores
        if perfil.get("siguiendo") is not None:
            talento.siguiendo = perfil["siguiendo"]
        if perfil.get("publicaciones_perfil") is not None:
            talento.videos_perfil = perfil["publicaciones_perfil"]

        actualizados += 1

    db.commit()
    return actualizados


def import_items(db: Session, campania: Campania, items: list[dict[str, Any]]) -> int:
    hashtags_oficiales = {
        h.hashtag.lower()
        for h in db.scalars(
            select(CampanaHashtag).where(CampanaHashtag.campania_id == campania.id)
        )
    }
    menciones_oficiales = {
        m.mencion.lower()
        for m in db.scalars(
            select(CampanaMencion).where(CampanaMencion.campania_id == campania.id)
        )
    }
    aplicar_scope = campania.tracking_scope == "filtrado"

    importados = 0
    for item in items:
        if item is None:
            continue
        fecha = item["fecha_publicacion"]
        if fecha < campania.fecha_inicio:
            continue
        if campania.fecha_fin is not None and fecha > campania.fecha_fin:
            continue
        if aplicar_scope and not _pasa_scope(item, hashtags_oficiales, menciones_oficiales):
            continue

        talento = _talento_de_campania(db, campania, item)
        plataforma = Plataforma(item["plataforma"])

        existente = db.scalars(
            select(PublicacionSnapshot).where(
                PublicacionSnapshot.campania_id == campania.id,
                PublicacionSnapshot.plataforma == plataforma,
                PublicacionSnapshot.post_id == item["post_id"],
            )
        ).first()

        if existente is not None:
            existente.likes = item["likes"]
            existente.comentarios = item["comentarios"]
            existente.shares = item["shares"]
            existente.saves = item["saves"]
            existente.views = item["views"]
            existente.reposts = item.get("reposts")
            existente.duracion_seg = item.get("duracion_seg") or existente.duracion_seg
            existente.musica = item.get("musica") or existente.musica
            existente.caption = item["caption"]
            existente.hashtags = item["hashtags"]
            existente.menciones = item["menciones"]
            existente.cover_url = item["cover_url"]
            # Fallback a los seguidores del talento (run de perfiles IG) cuando
            # el item de post no los trae — cubre cualquier orden de llegada.
            existente.seguidores_al_momento = (
                item.get("seguidores") or existente.seguidores_al_momento or talento.seguidores
            )
        else:
            db.add(
                PublicacionSnapshot(
                    post_id=item["post_id"],
                    campania_id=campania.id,
                    concursante_id=talento.concursante_id,
                    plataforma=plataforma,
                    url=item["url"],
                    caption=item["caption"],
                    tipo_contenido=item["tipo_contenido"],
                    fecha_publicacion=fecha,
                    pinned=item["pinned"],
                    likes=item["likes"],
                    comentarios=item["comentarios"],
                    shares=item["shares"],
                    saves=item["saves"],
                    views=item["views"],
                    reposts=item.get("reposts"),
                    duracion_seg=item.get("duracion_seg"),
                    musica=item.get("musica"),
                    hashtags=item["hashtags"],
                    menciones=item["menciones"],
                    cover_url=item["cover_url"],
                    seguidores_al_momento=item.get("seguidores") or talento.seguidores,
                )
            )
        importados += 1

    db.commit()
    return importados
