"""Persistencia del archivo SQLite entre instancias serverless.

En Vercel el filesystem es efímero: cada cold start arranca con /tmp vacío y
las campañas "desaparecían" (error real visto en logs: 'Campaña no
encontrada' → 500). Mientras se conecta un Postgres gestionado (Neon), la
base se respalda como registro binario en un Key-Value Store del proveedor
de datos ya configurado (misma cuenta del APIFY_TOKEN):

  - al arrancar la instancia: se restaura metrika.db desde el store
  - tras cada mutación (middleware en main.py): se sube la base actualizada

Es last-write-wins — suficiente para un solo equipo administrando campañas;
el reemplazo definitivo es DATABASE_URL de Postgres (esta capa se desactiva
sola cuando la URL no es SQLite).
"""

import os
from pathlib import Path

import httpx

from app.core.config import get_settings

APIFY_BASE = "https://api.apify.com/v2"
STORE_NAME = "metrika-db"
RECORD_KEY = "metrika.db"

_store_id: str | None = None


def _db_path() -> Path | None:
    url = get_settings().effective_database_url
    if not url.startswith("sqlite:///"):
        return None  # con Postgres (Neon) esta capa queda desactivada
    return Path(url.replace("sqlite:///", "", 1))


def _enabled() -> bool:
    settings = get_settings()
    return bool(os.getenv("VERCEL") and settings.apify_token and _db_path() is not None)


def _headers() -> dict[str, str]:
    return {"Authorization": f"Bearer {get_settings().apify_token}"}


def _get_store_id() -> str | None:
    global _store_id
    if _store_id:
        return _store_id
    try:
        resp = httpx.post(
            f"{APIFY_BASE}/key-value-stores",
            params={"name": STORE_NAME},
            headers=_headers(),
            timeout=15,
        )
        if resp.status_code in (200, 201):
            _store_id = resp.json()["data"]["id"]
            return _store_id
    except httpx.HTTPError:
        pass
    return None


def restore_db() -> None:
    """Descarga la base al arrancar la instancia (si existe respaldo)."""
    if not _enabled():
        return
    path = _db_path()
    if path is None or path.exists():
        return  # instancia ya inicializada
    store_id = _get_store_id()
    if store_id is None:
        return
    try:
        resp = httpx.get(
            f"{APIFY_BASE}/key-value-stores/{store_id}/records/{RECORD_KEY}",
            headers=_headers(),
            timeout=30,
            follow_redirects=True,
        )
        if resp.status_code == 200 and resp.content:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(resp.content)
    except httpx.HTTPError:
        pass  # sin respaldo o sin red: se arranca limpio, nunca se bloquea


def save_db() -> None:
    """Sube la base tras una mutación. Nunca rompe la request si falla."""
    if not _enabled():
        return
    path = _db_path()
    if path is None or not path.exists():
        return
    store_id = _get_store_id()
    if store_id is None:
        return
    try:
        httpx.put(
            f"{APIFY_BASE}/key-value-stores/{store_id}/records/{RECORD_KEY}",
            content=path.read_bytes(),
            headers={**_headers(), "Content-Type": "application/octet-stream"},
            timeout=30,
        )
    except httpx.HTTPError:
        pass
