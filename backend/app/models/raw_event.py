from datetime import datetime, timezone

from sqlalchemy import DateTime, JSON, String
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


class RawApifyEvent(Base):
    """`raw_apify_runs`-equivalente mínimo para el MVP: guarda tal cual cada
    notificación de webhook de Apify (append-only, auditable — ver
    docs/06-modelo-datos-bigquery.md). La descarga real del dataset
    (GET /v2/datasets/{id}/items) e inserción en la capa analítica queda
    pendiente de que exista un job programado (docs/03-arquitectura-tecnica.md,
    Cloud Scheduler + apify-ingestor) — este endpoint solo cumple el
    contrato de recepción."""

    __tablename__ = "raw_apify_events"

    id: Mapped[int] = mapped_column(primary_key=True)
    event_type: Mapped[str] = mapped_column(String(50))
    run_id: Mapped[str | None] = mapped_column(String(50), nullable=True)
    dataset_id: Mapped[str | None] = mapped_column(String(50), nullable=True)
    payload_json: Mapped[dict] = mapped_column(JSON)
    received_at: Mapped[datetime] = mapped_column(
        DateTime, default=lambda: datetime.now(timezone.utc)
    )
