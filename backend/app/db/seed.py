"""Siembra mínima de operación: usuarios demo y tarifas EMV editables.

Desde 2026-07-05 ya NO se siembra ninguna campaña ni publicaciones: los
datos entran únicamente por la integración real con Apify
(app/services/apify_service.py) al sincronizar una campaña creada por el
usuario. Ver data/normalize.py solo como referencia histórica del esquema.

Ejecutar con: `python -m app.db.seed` desde `backend/`.
"""

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.security import Role
from app.db.base import Base
from app.db.session import SessionLocal, engine
from app.models.config import EmvParametro, Usuario
from app.models.enums import Plataforma, TipoInteraccion

# Tarifas de referencia (benchmark editable vía /config/emv-rates, nunca
# hardcodeadas en la lógica — docs/02-reglas-negocio.md #4 y docs/07).
EMV_RATES_DEFAULT = [
    (Plataforma.INSTAGRAM, TipoInteraccion.LIKE, 0.02),
    (Plataforma.INSTAGRAM, TipoInteraccion.COMENTARIO, 0.15),
    (Plataforma.INSTAGRAM, TipoInteraccion.SHARE, 0.10),
    (Plataforma.INSTAGRAM, TipoInteraccion.VIEW, 0.01),
    (Plataforma.TIKTOK, TipoInteraccion.LIKE, 0.015),
    (Plataforma.TIKTOK, TipoInteraccion.COMENTARIO, 0.12),
    (Plataforma.TIKTOK, TipoInteraccion.SHARE, 0.08),
    (Plataforma.TIKTOK, TipoInteraccion.VIEW, 0.008),
]

USUARIOS_DEMO = [
    ("admin@metrika.demo", "Admin Demo", Role.ADMIN),
    ("analista@metrika.demo", "Analista Demo", Role.ANALISTA),
    ("cliente@metrika.demo", "Cliente Demo", Role.CLIENTE),
]


def seed(db: Session) -> None:
    if db.scalars(select(Usuario)).first() is not None:
        print("Ya hay datos base — se omite la siembra.")
        return

    for plataforma, tipo, valor in EMV_RATES_DEFAULT:
        db.add(EmvParametro(plataforma=plataforma, tipo_interaccion=tipo, valor_usd=valor))

    for email, nombre, rol in USUARIOS_DEMO:
        db.add(Usuario(email=email, nombre=nombre, rol=rol))

    db.commit()
    print("Sembrado: usuarios demo y tarifas EMV. Las campañas se crean desde la app.")


if __name__ == "__main__":
    Base.metadata.create_all(bind=engine)
    with SessionLocal() as session:
        seed(session)
