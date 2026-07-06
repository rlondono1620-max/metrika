from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.security import Role, create_access_token
from app.db.session import get_db
from app.repositories import config_repository
from app.schemas.config import LoginRequest, LoginResponse, RegisterRequest
from app.schemas.envelope import ok

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/login")
def login(payload: LoginRequest, db: Session = Depends(get_db)):
    """Login mock — ver app/core/security.py. Busca el usuario por email en
    `usuarios` y emite un JWT con su rol; no valida contraseña (placeholder
    hasta que se conecte Firebase Auth, ver docs/03-arquitectura-tecnica.md)."""
    usuario = config_repository.get_usuario_por_email(db, payload.email)
    if usuario is None or not usuario.activo:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail={"type": "user_not_found", "message": "Usuario no encontrado o inactivo"},
        )
    token = create_access_token(usuario.id, usuario.email, usuario.rol)
    return ok(LoginResponse(access_token=token, rol=usuario.rol))


@router.post("/register", status_code=status.HTTP_201_CREATED)
def register(payload: RegisterRequest, db: Session = Depends(get_db)):
    """Registro de prueba gratis: crea el usuario con rol admin de su propio
    espacio y lo deja logueado. Sin contraseña todavía (mismo mock que login;
    se reemplaza por Firebase Auth cuando esté el proyecto GCP)."""
    existente = config_repository.get_usuario_por_email(db, payload.email)
    if existente is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail={"type": "email_en_uso", "message": "Ese email ya tiene cuenta — inicia sesión"},
        )
    usuario = config_repository.create_usuario(db, payload.email, payload.nombre, Role.ADMIN)
    token = create_access_token(usuario.id, usuario.email, usuario.rol)
    return ok(LoginResponse(access_token=token, rol=usuario.rol))
