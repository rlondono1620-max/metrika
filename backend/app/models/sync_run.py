from datetime import datetime, timezone

from sqlalchemy import DateTime, ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


class SyncRun(Base):
    """Corrida de sincronización con Apify por campaña y plataforma.

    status: RUNNING (Apify procesando) → IMPORTED (items cargados) o
    FAILED/TIMED-OUT (según el status del run de Apify)."""

    __tablename__ = "sync_runs"

    id: Mapped[int] = mapped_column(primary_key=True)
    campania_id: Mapped[int] = mapped_column(ForeignKey("campanas.id"))
    plataforma: Mapped[str] = mapped_column(String(20))
    actor_id: Mapped[str] = mapped_column(String(50))
    apify_run_id: Mapped[str] = mapped_column(String(50), index=True)
    dataset_id: Mapped[str | None] = mapped_column(String(50), nullable=True)
    status: Mapped[str] = mapped_column(String(20), default="RUNNING")
    items_importados: Mapped[int] = mapped_column(default=0)
    error: Mapped[str | None] = mapped_column(String(500), nullable=True)
    started_at: Mapped[datetime] = mapped_column(
        DateTime, default=lambda: datetime.now(timezone.utc)
    )
    finished_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
