from datetime import date, datetime, timezone

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.security import Role
from app.models.config import EmvParametro, Usuario
from app.models.enums import Plataforma, TipoInteraccion


def list_emv_rates(db: Session) -> list[EmvParametro]:
    """Solo tarifas vigentes (vigente_hasta nulo o en el futuro)."""
    hoy = datetime.now(timezone.utc).date()
    rates = db.scalars(select(EmvParametro)).all()
    return [r for r in rates if r.vigente_hasta is None or r.vigente_hasta >= hoy]


def upsert_emv_rate(
    db: Session, plataforma: Plataforma, tipo_interaccion: TipoInteraccion, valor_usd: float
) -> EmvParametro:
    """Cierra la tarifa vigente anterior (si existe) e inserta una nueva —
    versionado por fecha, nunca se sobrescribe una tarifa histórica."""
    hoy = datetime.now(timezone.utc).date()
    anterior = db.scalars(
        select(EmvParametro).where(
            EmvParametro.plataforma == plataforma,
            EmvParametro.tipo_interaccion == tipo_interaccion,
            EmvParametro.vigente_hasta.is_(None),
        )
    ).first()
    if anterior is not None:
        anterior.vigente_hasta = hoy

    nueva = EmvParametro(
        plataforma=plataforma,
        tipo_interaccion=tipo_interaccion,
        valor_usd=valor_usd,
        vigente_desde=hoy,
    )
    db.add(nueva)
    db.commit()
    db.refresh(nueva)
    return nueva


def list_usuarios(db: Session) -> list[Usuario]:
    return list(db.scalars(select(Usuario)))


def get_usuario_por_email(db: Session, email: str) -> Usuario | None:
    return db.scalars(select(Usuario).where(Usuario.email == email)).first()


def create_usuario(db: Session, email: str, nombre: str, rol: Role) -> Usuario:
    usuario = Usuario(email=email, nombre=nombre, rol=rol)
    db.add(usuario)
    db.commit()
    db.refresh(usuario)
    return usuario
