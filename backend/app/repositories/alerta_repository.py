from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.alerta import Alerta
from app.models.enums import TipoAlerta


def list_alertas_por_campania(db: Session, campania_id: int) -> list[Alerta]:
    return list(
        db.scalars(
            select(Alerta)
            .where(Alerta.campania_id == campania_id)
            .order_by(Alerta.fecha.desc())
        )
    )


def alerta_ya_existe(db: Session, campania_id: int, post_id: str, tipo: TipoAlerta) -> bool:
    return (
        db.scalars(
            select(Alerta).where(
                Alerta.campania_id == campania_id,
                Alerta.post_id == post_id,
                Alerta.tipo == tipo,
            )
        ).first()
        is not None
    )


def create_alerta(db: Session, alerta: Alerta) -> Alerta:
    db.add(alerta)
    db.commit()
    db.refresh(alerta)
    return alerta
