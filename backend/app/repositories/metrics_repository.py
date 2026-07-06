"""Repositorio de la capa analítica (equivalente a `marts_kpi` en BigQuery).

Este es el único módulo que debería cambiar cuando haya acceso al proyecto
GCP `los100-plataforma`: reemplazar las consultas SQLAlchemy/SQLite por
llamadas al cliente de BigQuery sobre las mismas tablas conceptuales
(fact_metricas_publicacion_snapshot, dim_concursante, etc. — ver
docs/06-modelo-datos-bigquery.md). Los servicios en app/services/ no conocen
ni les importa de dónde vienen estos datos.
"""

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.publicacion import PublicacionSnapshot


def list_posts_por_campania(db: Session, campania_id: int) -> list[PublicacionSnapshot]:
    return list(
        db.scalars(
            select(PublicacionSnapshot)
            .where(PublicacionSnapshot.campania_id == campania_id)
            .order_by(PublicacionSnapshot.fecha_publicacion.asc())
        )
    )


def list_posts_por_talento(
    db: Session, concursante_id: int, excluir_post_id: str | None = None
) -> list[PublicacionSnapshot]:
    stmt = select(PublicacionSnapshot).where(
        PublicacionSnapshot.concursante_id == concursante_id
    )
    if excluir_post_id is not None:
        stmt = stmt.where(PublicacionSnapshot.post_id != excluir_post_id)
    return list(db.scalars(stmt))


def get_post(db: Session, post_id: str) -> PublicacionSnapshot | None:
    return db.scalars(
        select(PublicacionSnapshot).where(PublicacionSnapshot.post_id == post_id)
    ).first()


def create_post(db: Session, post: PublicacionSnapshot) -> PublicacionSnapshot:
    db.add(post)
    db.commit()
    db.refresh(post)
    return post
