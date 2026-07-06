from datetime import date

from pydantic import BaseModel, ConfigDict, EmailStr

from app.core.security import Role
from app.models.enums import Plataforma, Tier, TipoInteraccion

TIER_THRESHOLDS: dict[Tier, int] = {
    Tier.VIP: 5_000_000,
    Tier.MEGA: 1_000_000,
    Tier.MACRO: 500_000,
    Tier.MID: 50_000,
    Tier.MICRO: 10_000,
    Tier.NANO: 1_000,
}


class EmvRateOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    plataforma: Plataforma
    tipo_interaccion: TipoInteraccion
    valor_usd: float
    vigente_desde: date
    vigente_hasta: date | None


class EmvRateUpsert(BaseModel):
    plataforma: Plataforma
    tipo_interaccion: TipoInteraccion
    valor_usd: float


class TierThresholdsOut(BaseModel):
    umbrales: dict[str, int]


class UsuarioCreate(BaseModel):
    email: EmailStr
    nombre: str
    rol: Role


class UsuarioOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    email: str
    nombre: str
    rol: Role
    activo: bool


class LoginRequest(BaseModel):
    email: EmailStr


class RegisterRequest(BaseModel):
    nombre: str
    email: EmailStr


class LoginResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    rol: Role
