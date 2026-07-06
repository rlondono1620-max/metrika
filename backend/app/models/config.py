from datetime import date, datetime, timezone

from sqlalchemy import Boolean, Date, DateTime, Enum as SAEnum, Numeric, String
from sqlalchemy.orm import Mapped, mapped_column

from app.core.security import Role
from app.db.base import Base
from app.models.enums import Plataforma, TipoInteraccion


class EmvParametro(Base):
    """`emv_parametros` — tarifas de EMV, versionadas por fecha de vigencia
    (docs/02-reglas-negocio.md #4: nunca hardcodeadas en el código)."""

    __tablename__ = "emv_parametros"

    id: Mapped[int] = mapped_column(primary_key=True)
    plataforma: Mapped[Plataforma] = mapped_column(SAEnum(Plataforma))
    tipo_interaccion: Mapped[TipoInteraccion] = mapped_column(SAEnum(TipoInteraccion))
    valor_usd: Mapped[float] = mapped_column(Numeric(10, 4))
    vigente_desde: Mapped[date] = mapped_column(
        Date, default=lambda: datetime.now(timezone.utc).date()
    )
    vigente_hasta: Mapped[date | None] = mapped_column(Date, nullable=True)


class Usuario(Base):
    """`usuarios` — espejo de Firebase Auth + rol de negocio. El MVP no
    verifica contraseña real (ver app/core/security.py)."""

    __tablename__ = "usuarios"

    id: Mapped[int] = mapped_column(primary_key=True)
    email: Mapped[str] = mapped_column(String(200), unique=True, index=True)
    nombre: Mapped[str] = mapped_column(String(150))
    rol: Mapped[Role] = mapped_column(SAEnum(Role))
    activo: Mapped[bool] = mapped_column(Boolean, default=True)
    creado_en: Mapped[datetime] = mapped_column(
        DateTime, default=lambda: datetime.now(timezone.utc)
    )
