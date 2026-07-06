from datetime import date, datetime, timezone

from sqlalchemy import Boolean, Date, DateTime, Enum as SAEnum, ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.models.enums import Plataforma


class Concursante(Base):
    """`dim_concursante` — dimensión de talento."""

    __tablename__ = "dim_concursante"

    id: Mapped[int] = mapped_column(primary_key=True)
    nombre: Mapped[str] = mapped_column(String(150))
    alias: Mapped[str | None] = mapped_column(String(100), nullable=True)
    handle_instagram: Mapped[str | None] = mapped_column(String(100), nullable=True)
    handle_tiktok: Mapped[str | None] = mapped_column(String(100), nullable=True)
    # Perfil público recolectado (TikTok lo expone; IG no → quedan en None)
    avatar_url: Mapped[str | None] = mapped_column(String(600), nullable=True)
    bio: Mapped[str | None] = mapped_column(String(600), nullable=True)
    verificado: Mapped[bool] = mapped_column(Boolean, default=False)
    estado: Mapped[str] = mapped_column(String(20), default="activo")
    creado_en: Mapped[datetime] = mapped_column(
        DateTime, default=lambda: datetime.now(timezone.utc)
    )


class ConcursanteSnapshot(Base):
    """`dim_concursante_snapshot` — SCD tipo 2, append-only (docs/02-reglas-negocio.md
    #9: nunca se edita un snapshot histórico, solo se inserta uno nuevo)."""

    __tablename__ = "dim_concursante_snapshot"

    id: Mapped[int] = mapped_column(primary_key=True)
    concursante_id: Mapped[int] = mapped_column(ForeignKey("dim_concursante.id"))
    plataforma: Mapped[Plataforma] = mapped_column(SAEnum(Plataforma))
    fecha_snapshot: Mapped[date] = mapped_column(
        Date, default=lambda: datetime.now(timezone.utc).date()
    )
    seguidores: Mapped[int] = mapped_column()
    tier: Mapped[str] = mapped_column(String(20))
    es_privado: Mapped[bool] = mapped_column(Boolean, default=False)

    concursante: Mapped["Concursante"] = relationship()
