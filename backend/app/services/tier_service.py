"""Clasificación por tier — pirámide Traackr (docs/02-reglas-negocio.md #1)."""

from app.models.enums import Tier

_THRESHOLDS: list[tuple[int, Tier]] = [
    (5_000_000, Tier.VIP),
    (1_000_000, Tier.MEGA),
    (500_000, Tier.MACRO),
    (50_000, Tier.MID),
    (10_000, Tier.MICRO),
    (1_000, Tier.NANO),
]


def clasificar_tier(seguidores: int | None) -> Tier | None:
    """None cuando el conteo de seguidores todavía no se conoce (pendiente
    de actor de perfil de Apify) — distinto de Tier.SIN_TIER, que significa
    "se conoce el dato y está bajo el umbral mínimo"."""
    if seguidores is None:
        return None
    for umbral, tier in _THRESHOLDS:
        if seguidores >= umbral:
            return tier
    return Tier.SIN_TIER


def cuenta_es_elegible(seguidores: int, umbral_minimo: int = 1_000) -> bool:
    """docs/02-reglas-negocio.md #2: >= 1,000 seguidores para calificar en tier."""
    return seguidores >= umbral_minimo
