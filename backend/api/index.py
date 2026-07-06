"""Entrypoint ASGI para el runtime de Python de Vercel.

Vercel busca un callable ASGI/WSGI dentro de archivos en `api/`. Esto
simplemente reexpone la app de FastAPI que ya vive en app/main.py — la
lógica de negocio no sabe ni le importa que corre en serverless."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.main import app  # noqa: E402

__all__ = ["app"]
