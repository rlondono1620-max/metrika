from app.models.enums import Tier
from app.services.tier_service import clasificar_tier, cuenta_es_elegible


def test_clasifica_vip():
    assert clasificar_tier(6_000_000) == Tier.VIP


def test_clasifica_mega():
    assert clasificar_tier(1_500_000) == Tier.MEGA


def test_clasifica_macro():
    assert clasificar_tier(700_000) == Tier.MACRO


def test_clasifica_mid():
    assert clasificar_tier(100_000) == Tier.MID


def test_clasifica_micro():
    assert clasificar_tier(20_000) == Tier.MICRO


def test_clasifica_nano():
    assert clasificar_tier(5_000) == Tier.NANO


def test_clasifica_sin_tier_bajo_umbral():
    assert clasificar_tier(500) == Tier.SIN_TIER


def test_clasifica_none_cuando_no_se_conoce():
    assert clasificar_tier(None) is None


def test_elegibilidad_umbral_1000():
    assert cuenta_es_elegible(1000) is True
    assert cuenta_es_elegible(999) is False
