import secrets
from datetime import datetime, timezone

from sqlalchemy import DateTime, ForeignKey, JSON, String
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


def _nuevo_token() -> str:
    return secrets.token_urlsafe(16)


class CompartidoSponsor(Base):
    """Vista compartida con un sponsor: un corte de la campaña filtrado por
    hashtag o talento, accesible por token público de solo lectura (historia
    de usuario del mega-reporte: "compartir X dato con solo un # o @").

    MVP: se genera el link/invitación; el envío de email real queda para
    cuando haya un proveedor de correo configurado (no se simula)."""

    __tablename__ = "compartidos_sponsor"

    id: Mapped[int] = mapped_column(primary_key=True)
    token: Mapped[str] = mapped_column(String(40), unique=True, index=True, default=_nuevo_token)
    campania_id: Mapped[int] = mapped_column(ForeignKey("campanas.id"))
    tipo_filtro: Mapped[str] = mapped_column(String(20))  # "todo" | "reglas" | legacy hashtag/talento
    valor_filtro: Mapped[str | None] = mapped_column(String(150), nullable=True)
    # Reglas AND/OR sobre # y @ reales de la campaña:
    # {"operador": "AND"|"OR", "hashtags": [...], "menciones": [...]}
    reglas_json: Mapped[dict | None] = mapped_column(JSON, nullable=True)
    sponsor_email: Mapped[str | None] = mapped_column(String(200), nullable=True)
    creado_por: Mapped[str] = mapped_column(String(200))
    creado_en: Mapped[datetime] = mapped_column(
        DateTime, default=lambda: datetime.now(timezone.utc)
    )
