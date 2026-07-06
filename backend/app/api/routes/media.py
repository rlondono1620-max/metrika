"""Proxy de imágenes de perfil.

Los CDN de las plataformas firman las URLs y bloquean el hotlink desde el
navegador (referer/expiración) — por eso los avatares no cargaban. El
backend las descarga server-side (sin referer, UA de navegador) y las sirve
con caché; el frontend siempre pide /media/avatar/{id} y nunca toca el CDN.
"""

import httpx
from fastapi import APIRouter, Depends, HTTPException, Response, status
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.models.concursante import Concursante

router = APIRouter(tags=["media"])

_UA = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/126.0 Safari/537.36"
)


@router.get("/media/avatar/{concursante_id}")
def avatar(concursante_id: int, db: Session = Depends(get_db)):
    concursante = db.get(Concursante, concursante_id)
    if concursante is None or not concursante.avatar_url:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="sin avatar")
    try:
        resp = httpx.get(
            concursante.avatar_url,
            headers={"User-Agent": _UA, "Accept": "image/*"},
            timeout=12,
            follow_redirects=True,
        )
    except httpx.HTTPError:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="avatar no disponible")
    ctype = resp.headers.get("content-type", "")
    if resp.status_code != 200 or not ctype.startswith("image/"):
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="avatar no disponible")
    return Response(
        content=resp.content,
        media_type=ctype,
        headers={"Cache-Control": "public, max-age=21600"},  # 6 h
    )
