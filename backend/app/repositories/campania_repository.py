from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.campania import Campania, CampanaHashtag, CampanaTalento
from app.models.concursante import Concursante, ConcursanteSnapshot
from app.models.enums import Plataforma


def list_campanias(db: Session) -> list[Campania]:
    return list(db.scalars(select(Campania).order_by(Campania.creado_en.desc())))


def get_campania(db: Session, campania_id: int) -> Campania | None:
    return db.get(Campania, campania_id)


def create_campania(db: Session, campania: Campania) -> Campania:
    db.add(campania)
    db.commit()
    db.refresh(campania)
    return campania


def update_campania(db: Session, campania: Campania) -> Campania:
    db.commit()
    db.refresh(campania)
    return campania


def get_or_create_concursante(
    db: Session, nombre: str, username: str, plataforma: Plataforma
) -> Concursante:
    handle_field = (
        Concursante.handle_instagram
        if plataforma == Plataforma.INSTAGRAM
        else Concursante.handle_tiktok
    )
    existing = db.scalars(
        select(Concursante).where(handle_field == username)
    ).first()
    if existing:
        return existing

    concursante = Concursante(nombre=nombre)
    if plataforma == Plataforma.INSTAGRAM:
        concursante.handle_instagram = username
    else:
        concursante.handle_tiktok = username
    db.add(concursante)
    db.commit()
    db.refresh(concursante)
    return concursante


def add_talento_a_campania(
    db: Session,
    campania_id: int,
    concursante_id: int,
    plataforma: Plataforma,
    seguidores: int | None,
    tier: str | None,
) -> CampanaTalento:
    talento = CampanaTalento(
        campania_id=campania_id,
        concursante_id=concursante_id,
        plataforma=plataforma,
        seguidores=seguidores,
        tier=tier,
    )
    db.add(talento)
    if seguidores is not None and tier is not None:
        db.add(
            ConcursanteSnapshot(
                concursante_id=concursante_id,
                plataforma=plataforma,
                seguidores=seguidores,
                tier=tier,
            )
        )
    db.commit()
    db.refresh(talento)
    return talento


def remove_talento(db: Session, campania_id: int, talento_id: int) -> bool:
    talento = db.get(CampanaTalento, talento_id)
    if talento is None or talento.campania_id != campania_id:
        return False
    db.delete(talento)
    db.commit()
    return True


def list_talentos(db: Session, campania_id: int) -> list[CampanaTalento]:
    return list(
        db.scalars(
            select(CampanaTalento).where(CampanaTalento.campania_id == campania_id)
        )
    )


def add_hashtag(db: Session, campania_id: int, hashtag: str) -> CampanaHashtag:
    ht = CampanaHashtag(campania_id=campania_id, hashtag=hashtag)
    db.add(ht)
    db.commit()
    db.refresh(ht)
    return ht
