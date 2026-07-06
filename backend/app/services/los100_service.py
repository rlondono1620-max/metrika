"""Cliente de la fuente de datos central (API del equipo en Cloud Run/GCP).

Esa API ya integra las plataformas (pipeline propio del equipo) y expone:
  GET /concursantes                     → cuentas monitoreadas (nombre trae "(@handle)")
  GET /instagram/{ig_user_id}/posts     → posts IG (media_id, likes, comments, plays…)
  GET /tiktok/{username}/videos         → videos TikTok (fecha real, url, duración…)
  POST /admin/cuentas (X-API-Key)       → registrar cuenta nueva en el pipeline

Los posts de IG NO traen fecha ni URL — ambas se derivan del media_id, que es
un snowflake de Instagram: los bits altos codifican el timestamp de creación
y el número en base64 (alfabeto propio) es el shortcode del post. Verificado
contra un post real: DZh2XkLgSRo → 2026-06-13 (fecha exacta confirmada por la
otra fuente). Nada se inventa: es matemática del identificador.
"""

import json
import re
from datetime import date, datetime, timezone
from typing import Any

import httpx

from app.core.config import get_settings

_ALFABETO_IG = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789-_"
_EPOCH_IG_MS = 1314220021721  # epoch del snowflake de Instagram

_RE_HANDLE = re.compile(r"@([A-Za-z0-9._]+)")


# ---------------------------------------------------------------------------
# HTTP
# ---------------------------------------------------------------------------

def _headers() -> dict[str, str]:
    settings = get_settings()
    h = {"Accept": "application/json"}
    if settings.los100_api_key:
        h["X-API-Key"] = settings.los100_api_key
    return h


def _get(path: str, params: dict | None = None) -> Any:
    settings = get_settings()
    base = (settings.los100_api_url or "").rstrip("/")
    resp = httpx.get(f"{base}{path}", params=params, headers=_headers(), timeout=60)
    resp.raise_for_status()
    return resp.json()


def esta_configurada() -> bool:
    return bool(get_settings().los100_api_url)


def get_concursantes() -> list[dict[str, Any]]:
    return _get("/concursantes")


def get_posts_instagram(ig_user_id: str, limite: int) -> list[dict[str, Any]]:
    return _get(f"/instagram/{ig_user_id}/posts", params={"limite": limite})


def get_videos_tiktok(username: str, limite: int) -> list[dict[str, Any]]:
    return _get(f"/tiktok/{username}/videos", params={"limite": limite})


def registrar_cuenta(username: str, plataforma: str) -> bool:
    """Registra una cuenta nueva en el pipeline central (requiere API key).
    Best-effort: los datos aparecen en el siguiente refresco de esa fuente."""
    settings = get_settings()
    if not settings.los100_api_key:
        return False
    base = (settings.los100_api_url or "").rstrip("/")
    try:
        resp = httpx.post(
            f"{base}/admin/cuentas",
            json={"username": username, "plataforma": plataforma},
            headers=_headers(),
            timeout=30,
        )
        return resp.status_code < 400
    except httpx.HTTPError:
        return False


def mapa_ig_por_handle() -> dict[str, str]:
    """{handle: ig_user_id} desde /concursantes — el handle viene dentro del
    nombre con formato 'Nombre (@handle)'."""
    mapa: dict[str, str] = {}
    for c in get_concursantes():
        m = _RE_HANDLE.search(c.get("nombre") or "")
        if m and c.get("ig_user_id"):
            mapa[m.group(1).lower()] = str(c["ig_user_id"])
    return mapa


# ---------------------------------------------------------------------------
# Derivaciones del media_id (snowflake de Instagram)
# ---------------------------------------------------------------------------

def shortcode_de_media_id(media_id: int) -> str:
    s = ""
    while media_id > 0:
        media_id, r = divmod(media_id, 64)
        s = _ALFABETO_IG[r] + s
    return s


def fecha_de_media_id(media_id: int) -> date:
    ts_ms = (media_id >> 23) + _EPOCH_IG_MS
    return datetime.fromtimestamp(ts_ms / 1000, tz=timezone.utc).date()


# ---------------------------------------------------------------------------
# Normalizadores → esquema unificado de import_service
# ---------------------------------------------------------------------------

def _parse_hashtags(crudo: Any) -> list[str]:
    """El campo llega como string JSON ('["a","b"]') — se tolera lista real."""
    if isinstance(crudo, list):
        return [str(h) for h in crudo if h]
    if isinstance(crudo, str) and crudo.strip():
        try:
            parsed = json.loads(crudo)
            return [str(h) for h in parsed if h] if isinstance(parsed, list) else []
        except ValueError:
            return []
    return []


def _menciones_de_texto(texto: str | None) -> list[str]:
    return sorted({m.lower().strip(".") for m in _RE_HANDLE.findall(texto or "")})


def normalize_instagram_los100(item: dict[str, Any], username: str) -> dict[str, Any] | None:
    media_id_crudo = item.get("media_id")
    if not media_id_crudo:
        return None
    try:
        media_id = int(str(media_id_crudo).split("_")[0])
    except ValueError:
        return None
    shortcode = shortcode_de_media_id(media_id)
    tipo_map = {"VIDEO": "Reel", "IMAGE": "Imagen", "CAROUSEL_ALBUM": "Carrusel"}
    return {
        "post_id": shortcode,
        "plataforma": "instagram",
        "username": username.lower(),
        "autor_nombre": username,
        "autor_avatar": None,
        "autor_bio": None,
        "autor_verificado": False,
        "autor_privado": False,
        "seguidores": None,  # los followers llegan por el run de perfiles
        "siguiendo": None,
        "likes_perfil": None,
        "videos_perfil": None,
        "fecha_publicacion": fecha_de_media_id(media_id),
        "caption": item.get("caption"),
        "hashtags": _parse_hashtags(item.get("hashtags")),
        "menciones": _menciones_de_texto(item.get("caption")),
        "url": f"https://www.instagram.com/p/{shortcode}/",
        "cover_url": None,  # esta fuente no expone la portada; el embed la trae
        "tipo_contenido": tipo_map.get(str(item.get("media_type")), item.get("media_type")),
        "likes": max(item.get("likes") or 0, 0),
        "comentarios": item.get("comments") or 0,
        "shares": None,
        "saves": None,
        "views": item.get("plays"),
        "reposts": None,
        "duracion_seg": None,
        "musica": None,
        "pinned": False,
    }


def normalize_tiktok_los100(item: dict[str, Any], username: str) -> dict[str, Any] | None:
    video_id = item.get("tiktok_video_id")
    if not video_id:
        return None
    fecha = None
    if item.get("created_at"):
        try:
            fecha = datetime.fromisoformat(str(item["created_at"]).replace("Z", "+00:00")).date()
        except ValueError:
            fecha = None
    if fecha is None:
        return None  # sin fecha real no se importa — nunca se aproxima
    duracion = item.get("duration_sec")
    return {
        "post_id": str(video_id),
        "plataforma": "tiktok",
        "username": username.lower(),
        "autor_nombre": username,
        "autor_avatar": None,
        "autor_bio": None,
        "autor_verificado": False,
        "autor_privado": False,
        "seguidores": None,  # esta fuente no expone followers de TikTok
        "siguiendo": None,
        "likes_perfil": None,
        "videos_perfil": None,
        "fecha_publicacion": fecha,
        "caption": item.get("description"),
        "hashtags": _parse_hashtags(item.get("hashtags")),
        "menciones": _menciones_de_texto(item.get("description")),
        "url": item.get("web_video_url"),
        "cover_url": None,
        "tipo_contenido": "Video",
        "likes": item.get("likes_count") or 0,
        "comentarios": item.get("comments_count") or 0,
        "shares": item.get("shares_count"),
        "saves": None,  # esta fuente no lo expone — no es 0
        "views": item.get("plays_count"),
        "reposts": None,
        "duracion_seg": int(round(duracion)) if duracion else None,
        "musica": None,
        "pinned": False,
    }
