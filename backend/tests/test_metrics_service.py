from datetime import date

from app.models.enums import Plataforma
from app.models.publicacion import PublicacionSnapshot
from app.services.metrics_service import (
    desempeno_relativo,
    engagement,
    er_sobre_followers_pct,
    er_sobre_views_pct,
    visibility_rate_pct,
)


def _post(**overrides) -> PublicacionSnapshot:
    defaults = dict(
        post_id="p1",
        campania_id=1,
        concursante_id=1,
        plataforma=Plataforma.INSTAGRAM,
        fecha_publicacion=date(2026, 7, 1),
        likes=100,
        comentarios=10,
        shares=None,
        saves=None,
        views=1000,
        seguidores_al_momento=10_000,
        hashtags=[],
    )
    defaults.update(overrides)
    return PublicacionSnapshot(**defaults)


def test_engagement_instagram_sin_shares_ni_saves():
    # docs/02-reglas-negocio.md: IG no expone shares/saves vía instagram-scraper.
    post = _post(likes=100, comentarios=10, shares=None, saves=None)
    assert engagement(post) == 110


def test_engagement_suma_shares_y_saves_cuando_existen():
    post = _post(likes=100, comentarios=10, shares=5, saves=3)
    assert engagement(post) == 118


def test_er_sobre_followers():
    post = _post(likes=100, comentarios=10, seguidores_al_momento=1000)
    assert er_sobre_followers_pct(post) == 11.0


def test_er_sobre_followers_none_cuando_no_se_conocen_seguidores():
    post = _post(seguidores_al_momento=None)
    assert er_sobre_followers_pct(post) is None


def test_er_sobre_views():
    post = _post(likes=90, comentarios=10, views=1000)
    assert er_sobre_views_pct(post) == 10.0


def test_er_sobre_views_none_sin_views():
    post = _post(views=None)
    assert er_sobre_views_pct(post) is None


def test_visibility_rate():
    post = _post(views=500, seguidores_al_momento=1000)
    assert visibility_rate_pct(post) == 50.0


def test_desempeno_relativo_bajo_desempeno():
    referencia = [_post(post_id=f"ref{i}", likes=200, comentarios=0, seguidores_al_momento=1000, fecha_publicacion=date(2026, 6, 1)) for i in range(3)]
    post_bajo = _post(post_id="actual", likes=10, comentarios=0, seguidores_al_momento=1000)
    ratio, categoria = desempeno_relativo(post_bajo, referencia)
    assert categoria == "bajo"
    assert ratio < 0.7


def test_desempeno_relativo_alto_desempeno():
    referencia = [_post(post_id=f"ref{i}", likes=10, comentarios=0, seguidores_al_momento=1000, fecha_publicacion=date(2026, 6, 1)) for i in range(3)]
    post_alto = _post(post_id="actual", likes=500, comentarios=0, seguidores_al_momento=1000)
    ratio, categoria = desempeno_relativo(post_alto, referencia)
    assert categoria == "alto"
    assert ratio > 1.3


def test_desempeno_relativo_sin_referencia():
    post = _post()
    ratio, categoria = desempeno_relativo(post, [])
    assert ratio is None
    assert categoria == "sin_referencia"
