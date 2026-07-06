from datetime import date

from app.models.enums import Plataforma, TipoInteraccion
from app.models.publicacion import PublicacionSnapshot
from app.services.emv_service import build_rate_map, calcular_emv
from app.services.roi_service import calcular_roi
from app.services.share_of_voice_service import calcular_share_of_voice


class _Rate:
    def __init__(self, plataforma, tipo_interaccion, valor_usd):
        self.plataforma = plataforma
        self.tipo_interaccion = tipo_interaccion
        self.valor_usd = valor_usd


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


def test_calcular_emv():
    rates = build_rate_map(
        [
            _Rate(Plataforma.INSTAGRAM, TipoInteraccion.LIKE, 0.02),
            _Rate(Plataforma.INSTAGRAM, TipoInteraccion.COMENTARIO, 0.15),
            _Rate(Plataforma.INSTAGRAM, TipoInteraccion.VIEW, 0.01),
        ]
    )
    post = _post(likes=100, comentarios=10, views=1000, shares=None)
    # 100*0.02 + 10*0.15 + 1000*0.01 = 2 + 1.5 + 10 = 13.5
    assert calcular_emv(post, rates) == 13.5


def test_roi_inversion_no_registrada_evita_division_por_cero():
    roi, status = calcular_roi(emv_total_usd=1000, inversion_usd=None)
    assert roi is None
    assert status == "inversion_no_registrada"

    roi_cero, status_cero = calcular_roi(emv_total_usd=1000, inversion_usd=0)
    assert roi_cero is None
    assert status_cero == "inversion_no_registrada"


def test_roi_calculado():
    roi, status = calcular_roi(emv_total_usd=1500, inversion_usd=1000)
    assert status == "calculado"
    assert roi == 50.0


def test_share_of_voice_suma_100():
    posts = [
        _post(post_id="a", concursante_id=1, likes=100, comentarios=0),
        _post(post_id="b", concursante_id=2, likes=300, comentarios=0),
    ]
    resultado = calcular_share_of_voice(posts)
    assert resultado[1][0] == 100
    assert resultado[2][0] == 300
    assert round(resultado[1][1] + resultado[2][1], 2) == 100.0
    assert resultado[2][1] == 75.0
