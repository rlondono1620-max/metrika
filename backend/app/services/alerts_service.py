"""Alertas de bajo/alto desempeño — docs/02-reglas-negocio.md #3, historia
de usuario #31. Idempotente: no duplica una alerta ya generada para el mismo
post y tipo."""

from sqlalchemy.orm import Session

from app.models.alerta import Alerta
from app.models.enums import TipoAlerta
from app.models.publicacion import PublicacionSnapshot
from app.repositories import alerta_repository
from app.services.metrics_service import (
    ALTO_DESEMPENO_RATIO,
    BAJO_DESEMPENO_RATIO,
    desempeno_relativo,
)


def evaluar_y_registrar_alerta(
    db: Session,
    post: PublicacionSnapshot,
    otros_posts_del_talento: list[PublicacionSnapshot],
) -> Alerta | None:
    ratio, categoria = desempeno_relativo(post, otros_posts_del_talento)
    if categoria not in ("bajo", "alto") or ratio is None:
        return None

    tipo = TipoAlerta.BAJO_DESEMPENO if categoria == "bajo" else TipoAlerta.ALTO_DESEMPENO
    if alerta_repository.alerta_ya_existe(db, post.campania_id, post.post_id, tipo):
        return None

    umbral = BAJO_DESEMPENO_RATIO if categoria == "bajo" else ALTO_DESEMPENO_RATIO
    alerta = Alerta(
        campania_id=post.campania_id,
        post_id=post.post_id,
        concursante_id=post.concursante_id,
        tipo=tipo,
        umbral_usado=umbral,
        valor_observado=round(ratio, 3),
    )
    return alerta_repository.create_alerta(db, alerta)
