from typing import Any

from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.models.raw_event import RawApifyEvent
from app.schemas.envelope import ok

router = APIRouter(prefix="/webhooks", tags=["webhooks"])


@router.post("/apify", status_code=status.HTTP_202_ACCEPTED)
def receive_apify_webhook(payload: dict[str, Any], db: Session = Depends(get_db)):
    """Recibe ACTOR.RUN.SUCCEEDED/FAILED de Apify (docs/04-integracion-apify.md).

    Guarda el payload crudo para auditoría. La descarga del dataset y la
    carga a la capa analítica (raw_social → stg_social → marts_kpi) requieren
    el job programado que todavía no existe en este MVP local — ver
    docs/03-arquitectura-tecnica.md."""
    event = RawApifyEvent(
        event_type=payload.get("eventType", "desconocido"),
        run_id=(payload.get("resource") or {}).get("id"),
        dataset_id=(payload.get("resource") or {}).get("defaultDatasetId"),
        payload_json=payload,
    )
    db.add(event)
    db.commit()
    return ok({"received": True})
