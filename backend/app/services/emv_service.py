"""EMV (Earned Media Value) — docs/02-reglas-negocio.md #4.

Las tarifas nunca se hardcodean: siempre vienen de `emv_parametros`
(ver app/repositories/config_repository.py)."""

from app.models.enums import Plataforma, TipoInteraccion
from app.models.publicacion import PublicacionSnapshot

RateMap = dict[tuple[Plataforma, TipoInteraccion], float]


def build_rate_map(rates: list) -> RateMap:
    return {(r.plataforma, r.tipo_interaccion): float(r.valor_usd) for r in rates}


def calcular_emv(post: PublicacionSnapshot, rate_map: RateMap) -> float:
    total = 0.0
    total += post.likes * rate_map.get((post.plataforma, TipoInteraccion.LIKE), 0.0)
    total += post.comentarios * rate_map.get(
        (post.plataforma, TipoInteraccion.COMENTARIO), 0.0
    )
    if post.shares:
        total += post.shares * rate_map.get((post.plataforma, TipoInteraccion.SHARE), 0.0)
    if post.views:
        total += post.views * rate_map.get((post.plataforma, TipoInteraccion.VIEW), 0.0)
    return round(total, 2)
