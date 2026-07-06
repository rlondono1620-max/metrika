"""Autenticación mock para el MVP.

Emula el contrato de docs/05-api-backend-metria.md (Authorization: Bearer
<token>, rol en claims) sin depender de Firebase Auth, que todavía no está
configurado (ver docs/03-arquitectura-tecnica.md). Reemplazar
`create_access_token`/`decode_access_token` por verificación de un ID token
de Firebase cuando el proyecto GCP esté disponible; el resto de la app
(dependencias `get_current_user`/`require_role`) no debería cambiar.
"""

from datetime import datetime, timedelta, timezone
from enum import Enum

import jwt
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from app.core.config import get_settings

_bearer_scheme = HTTPBearer(auto_error=False)


class Role(str, Enum):
    ADMIN = "admin"
    ANALISTA = "analista"
    CLIENTE = "cliente"


# Orden de mayor a menor privilegio, usado por require_role para permitir
# que roles superiores accedan a endpoints de roles inferiores.
_ROLE_RANK = {Role.ADMIN: 3, Role.ANALISTA: 2, Role.CLIENTE: 1}


class CurrentUser:
    def __init__(self, user_id: int, email: str, rol: Role):
        self.user_id = user_id
        self.email = email
        self.rol = rol


def create_access_token(user_id: int, email: str, rol: Role) -> str:
    settings = get_settings()
    expires_at = datetime.now(timezone.utc) + timedelta(
        minutes=settings.jwt_expire_minutes
    )
    payload = {"sub": str(user_id), "email": email, "rol": rol.value, "exp": expires_at}
    return jwt.encode(payload, settings.jwt_secret, algorithm="HS256")


def _decode_token(token: str) -> CurrentUser:
    settings = get_settings()
    try:
        payload = jwt.decode(token, settings.jwt_secret, algorithms=["HS256"])
    except jwt.PyJWTError as exc:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail={"type": "invalid_token", "message": "Token inválido o expirado"},
        ) from exc
    return CurrentUser(
        user_id=int(payload["sub"]), email=payload["email"], rol=Role(payload["rol"])
    )


def get_current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(_bearer_scheme),
) -> CurrentUser:
    if credentials is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail={"type": "missing_token", "message": "Falta el header Authorization"},
        )
    return _decode_token(credentials.credentials)


def require_role(minimum: Role):
    """Dependencia que exige un rol mínimo (jerarquía admin > analista > cliente)."""

    def dependency(user: CurrentUser = Depends(get_current_user)) -> CurrentUser:
        if _ROLE_RANK[user.rol] < _ROLE_RANK[minimum]:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail={
                    "type": "forbidden",
                    "message": f"Se requiere rol {minimum.value} o superior",
                },
            )
        return user

    return dependency
