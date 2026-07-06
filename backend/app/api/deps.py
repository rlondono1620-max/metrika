"""Dependencias/helpers compartidos entre módulos de rutas."""

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.core.security import CurrentUser, Role
from app.models.campania import Campania
from app.repositories import campania_repository


def get_campania_or_404(db: Session, campania_id: int) -> Campania:
    campania = campania_repository.get_campania(db, campania_id)
    if campania is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={"type": "not_found", "message": "Campaña no encontrada"},
        )
    return campania


def oculta_inversion(campania: Campania, user: CurrentUser) -> bool:
    """docs/05-api-backend-metria.md: ningún endpoint de solo-lectura expone
    inversión/ROI a Cliente si el Admin marcó `hide_investment_from_client`."""
    return campania.hide_investment_from_client and user.rol != Role.ADMIN
