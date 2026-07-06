from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.security import CurrentUser, Role, require_role
from app.db.session import get_db
from app.repositories import config_repository
from app.schemas.config import (
    EmvRateOut,
    EmvRateUpsert,
    TIER_THRESHOLDS,
    TierThresholdsOut,
    UsuarioCreate,
    UsuarioOut,
)
from app.schemas.envelope import ok

router = APIRouter(prefix="/config", tags=["config"])
users_router = APIRouter(prefix="/users", tags=["users"])


@router.get("/emv-rates")
def get_emv_rates(
    db: Session = Depends(get_db), _: CurrentUser = Depends(require_role(Role.ADMIN))
):
    rates = config_repository.list_emv_rates(db)
    return ok([EmvRateOut.model_validate(r) for r in rates])


@router.put("/emv-rates")
def upsert_emv_rate(
    payload: EmvRateUpsert,
    db: Session = Depends(get_db),
    _: CurrentUser = Depends(require_role(Role.ADMIN)),
):
    rate = config_repository.upsert_emv_rate(
        db, payload.plataforma, payload.tipo_interaccion, payload.valor_usd
    )
    return ok(EmvRateOut.model_validate(rate))


@router.get("/tiers")
def get_tiers(_: CurrentUser = Depends(require_role(Role.ADMIN))):
    """docs/02-reglas-negocio.md #1. En el MVP los umbrales son fijos en
    app/services/tier_service.py; el endpoint PUT queda para v2 (hoy se
    ajustarían directo en el código, igual que pesos_sem en BigQuery)."""
    return ok(TierThresholdsOut(umbrales={t.value: v for t, v in TIER_THRESHOLDS.items()}))


@users_router.get("")
def list_users(
    db: Session = Depends(get_db), _: CurrentUser = Depends(require_role(Role.ADMIN))
):
    usuarios = config_repository.list_usuarios(db)
    return ok([UsuarioOut.model_validate(u) for u in usuarios])


@users_router.post("", status_code=201)
def create_user(
    payload: UsuarioCreate,
    db: Session = Depends(get_db),
    _: CurrentUser = Depends(require_role(Role.ADMIN)),
):
    usuario = config_repository.create_usuario(db, payload.email, payload.nombre, payload.rol)
    return ok(UsuarioOut.model_validate(usuario))
