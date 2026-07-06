"""Módulo de comercio: la campaña tiene meta de ventas y tienda destino.

Datos SIEMPRE reales:
  - clicks: contados por Metrika en el link corto medible (GET /go/{token})
  - ventas/pedidos/visitas: reportados por la tienda vía webhook
    (POST /webhooks/ventas/{token}) o registrados por el analista.
El ROI comercial y el avance de meta son matemática sobre esos registros.
"""

import secrets
from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.responses import RedirectResponse
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.api.deps import get_campania_or_404
from app.core.security import CurrentUser, Role, require_role
from app.db.session import get_db
from app.models.campania import Campania, VentaRegistro
from app.schemas.campania import ComercioOut, VentaCreate
from app.schemas.envelope import ok

router = APIRouter(tags=["comercio"])


def _resumen_comercio(db: Session, campania: Campania) -> ComercioOut:
    filas = db.execute(
        select(
            func.coalesce(func.sum(VentaRegistro.ingresos_usd), 0),
            func.coalesce(func.sum(VentaRegistro.pedidos), 0),
            func.coalesce(func.sum(VentaRegistro.visitas), 0),
            func.count(VentaRegistro.id),
        ).where(VentaRegistro.campania_id == campania.id)
    ).one()
    ingresos, pedidos, visitas, registros = float(filas[0]), int(filas[1]), int(filas[2]), int(filas[3])

    meta = float(campania.meta_ventas_usd) if campania.meta_ventas_usd else None
    inversion = float(campania.presupuesto_usd) if campania.presupuesto_usd else None
    clicks = campania.link_clicks or 0

    return ComercioOut(
        meta_ventas_usd=meta,
        ecommerce_url=campania.ecommerce_url,
        link_token=campania.link_token,
        link_clicks=clicks,
        ingresos_usd=round(ingresos, 2),
        pedidos=pedidos,
        ticket_promedio_usd=round(ingresos / pedidos, 2) if pedidos > 0 else None,
        visitas_reportadas=visitas,
        avance_meta_pct=round(ingresos / meta * 100, 1) if meta else None,
        conversion_clicks_pct=(
            round(pedidos / clicks * 100, 2) if clicks > 0 and pedidos > 0 else None
        ),
        roi_comercial_pct=(
            round((ingresos - inversion) / inversion * 100, 1)
            if inversion and ingresos > 0
            else None
        ),
        registros=registros,
    )


@router.get("/campaigns/{campaign_id}/comercio")
def get_comercio(
    campaign_id: int,
    db: Session = Depends(get_db),
    _: CurrentUser = Depends(require_role(Role.CLIENTE)),
):
    campania = get_campania_or_404(db, campaign_id)
    # El link medible se crea perezosamente la primera vez que se consulta
    if campania.link_token is None:
        campania.link_token = secrets.token_urlsafe(9)
        db.commit()
    return ok(_resumen_comercio(db, campania))


@router.post("/campaigns/{campaign_id}/ventas", status_code=status.HTTP_201_CREATED)
def registrar_venta(
    campaign_id: int,
    payload: VentaCreate,
    db: Session = Depends(get_db),
    _: CurrentUser = Depends(require_role(Role.ANALISTA)),
):
    campania = get_campania_or_404(db, campaign_id)
    db.add(
        VentaRegistro(
            campania_id=campania.id,
            fecha=payload.fecha or datetime.now(timezone.utc).date(),
            pedidos=payload.pedidos,
            ingresos_usd=payload.ingresos_usd,
            visitas=payload.visitas,
            clicks=payload.clicks,
            fuente="manual",
        )
    )
    db.commit()
    return ok(_resumen_comercio(db, campania))


@router.post("/webhooks/ventas/{token}", status_code=status.HTTP_201_CREATED)
def webhook_ventas(
    token: str,
    payload: VentaCreate,
    db: Session = Depends(get_db),
):
    """Webhook para la tienda (Shopify/Woo/custom): el token del link corto es
    la credencial del canal — solo permite ESCRIBIR registros de venta."""
    campania = db.scalars(select(Campania).where(Campania.link_token == token)).first()
    if campania is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={"type": "canal-no-encontrado", "message": "Canal de ventas no reconocido"},
        )
    db.add(
        VentaRegistro(
            campania_id=campania.id,
            fecha=payload.fecha or datetime.now(timezone.utc).date(),
            pedidos=payload.pedidos,
            ingresos_usd=payload.ingresos_usd,
            visitas=payload.visitas,
            clicks=payload.clicks,
            fuente="webhook",
        )
    )
    db.commit()
    return ok({"recibido": True})


@router.get("/go/{token}")
def redirigir_link(token: str, db: Session = Depends(get_db)):
    """Link corto medible de la campaña: cuenta el click y redirige a la
    tienda. Público a propósito — es el link que comparten los creadores."""
    campania = db.scalars(select(Campania).where(Campania.link_token == token)).first()
    if campania is None or not campania.ecommerce_url:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={"type": "link-no-encontrado", "message": "Link no encontrado"},
        )
    campania.link_clicks = (campania.link_clicks or 0) + 1
    db.commit()
    return RedirectResponse(campania.ecommerce_url, status_code=302)
