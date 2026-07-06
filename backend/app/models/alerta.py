from datetime import datetime, timezone

from sqlalchemy import Boolean, DateTime, Enum as SAEnum, ForeignKey, Numeric, String
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base
from app.models.enums import TipoAlerta


class Alerta(Base):
    """`alertas` — generadas por app/services/alerts_service.py cuando el
    desempeño relativo de un post cruza el umbral de docs/02-reglas-negocio.md
    (ratio < 0.7 → bajo desempeño, > 1.3 → alto desempeño)."""

    __tablename__ = "alertas"

    id: Mapped[int] = mapped_column(primary_key=True)
    campania_id: Mapped[int] = mapped_column(ForeignKey("campanas.id"))
    post_id: Mapped[str] = mapped_column(String(50))
    concursante_id: Mapped[int] = mapped_column(ForeignKey("dim_concursante.id"))
    tipo: Mapped[TipoAlerta] = mapped_column(SAEnum(TipoAlerta))
    umbral_usado: Mapped[float] = mapped_column(Numeric(6, 3))
    valor_observado: Mapped[float] = mapped_column(Numeric(6, 3))
    fecha: Mapped[datetime] = mapped_column(
        DateTime, default=lambda: datetime.now(timezone.utc)
    )
    resuelta: Mapped[bool] = mapped_column(Boolean, default=False)
