"""Cliente de la API de Apify + normalizadores de los dos actores del proyecto.

Actores (confirmados por el usuario 2026-07-05 con su documentación):
  - TikTok Data Extractor  (OtzYfK1ndEGdwWFKQ): input {profiles|hashtags,
    resultsPerPage, profileScrapeSections, ...}; output anidado
    (authorMeta.fans, diggCount, playCount, collectCount, hashtags[].name…).
  - Instagram Post Scraper (nH2AHrwxeTRJoN5hX): input {username: [...],
    resultsLimit, skipPinnedPosts, dataDetailLevel}; output plano
    (shortCode, likesCount, videoPlayCount, hashtags: [str], …).

Flujo (docs de Apify: run asíncrono + polling — el run puede tardar minutos
y las funciones serverless no pueden esperar):
  POST /v2/actors/{id}/runs  →  GET /v2/actor-runs/{runId}  →
  GET /v2/datasets/{datasetId}/items
"""

from datetime import date, datetime
from typing import Any

import httpx
from fastapi import HTTPException, status

from app.core.config import get_settings

APIFY_BASE = "https://api.apify.com/v2"


def _headers() -> dict[str, str]:
    settings = get_settings()
    if not settings.apify_token:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail={
                # Mensaje neutro: el proveedor de datos no se expone en la UI
                "type": "recolector-no-configurado",
                "message": "El servicio de recolección de datos no está configurado en el servidor",
            },
        )
    return {"Authorization": f"Bearer {settings.apify_token}"}


def _raise_apify_error(resp: httpx.Response) -> None:
    try:
        err = resp.json().get("error", {})
    except Exception:  # noqa: BLE001
        err = {}
    raise HTTPException(
        status_code=status.HTTP_502_BAD_GATEWAY,
        detail={
            "type": f"recolector-{err.get('type', 'error')}",
            "message": f"El servicio de datos respondió {resp.status_code}: {err.get('message', resp.text[:200])}",
        },
    )


def start_actor_run(actor_id: str, run_input: dict[str, Any]) -> dict[str, Any]:
    """Inicia un run asíncrono. Devuelve el Run object (id, defaultDatasetId)."""
    resp = httpx.post(
        f"{APIFY_BASE}/actors/{actor_id}/runs",
        json=run_input,
        headers={**_headers(), "Content-Type": "application/json"},
        timeout=30,
    )
    if resp.status_code != 201:
        _raise_apify_error(resp)
    return resp.json()["data"]


def get_run(run_id: str) -> dict[str, Any]:
    resp = httpx.get(f"{APIFY_BASE}/actor-runs/{run_id}", headers=_headers(), timeout=30)
    if resp.status_code != 200:
        _raise_apify_error(resp)
    return resp.json()["data"]


def get_dataset_items(dataset_id: str) -> list[dict[str, Any]]:
    resp = httpx.get(
        f"{APIFY_BASE}/datasets/{dataset_id}/items",
        params={"format": "json", "clean": "true"},
        headers=_headers(),
        timeout=60,
    )
    if resp.status_code != 200:
        _raise_apify_error(resp)
    return resp.json()


# ---------------------------------------------------------------------------
# Inputs por plataforma (formatos exactos de la documentación del usuario)
# ---------------------------------------------------------------------------

def build_tiktok_input(profiles: list[str], hashtags: list[str]) -> dict[str, Any]:
    settings = get_settings()
    run_input: dict[str, Any] = {
        "resultsPerPage": settings.apify_results_limit,
        "profileScrapeSections": ["videos"],
        "profileSorting": "latest",
        "excludePinnedPosts": False,
        "shouldDownloadVideos": False,
        "shouldDownloadCovers": False,
        "shouldDownloadSubtitles": False,
        "shouldDownloadSlideshowImages": False,
    }
    if profiles:
        run_input["profiles"] = profiles
    if hashtags:
        run_input["hashtags"] = hashtags
    return run_input


def build_instagram_input(usernames: list[str]) -> dict[str, Any]:
    settings = get_settings()
    return {
        "username": usernames,
        "resultsLimit": settings.apify_results_limit,
        "skipPinnedPosts": False,
        # Sin dataDetailLevel: el nivel completo trae views, duración, música,
        # etiquetados y colaboradores — mismo costo por resultado (PPE).
    }


def build_instagram_profile_input(usernames: list[str]) -> dict[str, Any]:
    """Instagram Profile Scraper — followers/bio/foto por perfil (1 resultado
    por username). El add-on 'about' es pago y no se necesita."""
    return {"usernames": usernames, "includeAboutSection": False}


# ---------------------------------------------------------------------------
# Normalizadores item de Apify → esquema unificado de publicación
# ---------------------------------------------------------------------------

def _fecha(iso: str | None) -> date | None:
    if not iso:
        return None
    try:
        return datetime.fromisoformat(iso.replace("Z", "+00:00")).date()
    except ValueError:
        return None


def normalize_tiktok_item(item: dict[str, Any]) -> dict[str, Any] | None:
    """None si el item es un error del actor (tienen errorCode/error) o le
    faltan campos esenciales."""
    if item.get("errorCode") or item.get("error") or not item.get("id"):
        return None
    author = item.get("authorMeta") or {}
    username = (author.get("name") or "").strip().lower()
    fecha = _fecha(item.get("createTimeISO"))
    if not username or fecha is None:
        return None
    video_meta = item.get("videoMeta") or {}
    music_meta = item.get("musicMeta") or {}
    musica = None
    if music_meta.get("musicName"):
        musica = music_meta["musicName"]
        if music_meta.get("musicAuthor"):
            musica += f" — {music_meta['musicAuthor']}"
        if music_meta.get("musicOriginal"):
            musica += " (audio original)"
    return {
        "post_id": str(item["id"]),
        "plataforma": "tiktok",
        "username": username,
        "autor_nombre": author.get("nickName") or username,
        "autor_avatar": author.get("avatar"),
        "autor_bio": author.get("signature"),
        "autor_verificado": bool(author.get("verified")),
        "autor_privado": bool(author.get("privateAccount")),
        "seguidores": author.get("fans"),
        "siguiendo": author.get("following"),
        "likes_perfil": author.get("heart"),
        "videos_perfil": author.get("video"),
        "fecha_publicacion": fecha,
        "caption": item.get("text"),
        "hashtags": [h.get("name") for h in (item.get("hashtags") or []) if h.get("name")],
        "menciones": [str(m).lstrip("@") for m in (item.get("mentions") or []) if m],
        "url": item.get("webVideoUrl"),
        "cover_url": video_meta.get("coverUrl"),
        "tipo_contenido": "Video",
        "likes": item.get("diggCount") or 0,
        "comentarios": item.get("commentCount") or 0,
        "shares": item.get("shareCount"),
        "saves": item.get("collectCount"),
        "views": item.get("playCount"),
        "reposts": item.get("repostCount"),
        "duracion_seg": video_meta.get("duration"),
        "musica": musica,
        "pinned": bool(item.get("isPinned")),
    }


def normalize_instagram_item(item: dict[str, Any]) -> dict[str, Any] | None:
    if item.get("error") or not item.get("shortCode"):
        return None
    username = (item.get("ownerUsername") or "").strip().lower()
    fecha = _fecha(item.get("timestamp"))
    if not username or fecha is None:
        return None
    tipo_map = {"Video": "Reel", "Sidecar": "Carrusel", "Image": "Imagen"}
    tipo = tipo_map.get(str(item.get("type")), item.get("type"))
    if item.get("productType") == "clips":
        tipo = "Reel"
    # videoPlayCount ≈ reproducciones (decisión docs/04); fallback a viewCount
    views = item.get("videoPlayCount") or item.get("videoViewCount")

    # Menciones = @ del caption + usuarios etiquetados + colaboradores del post
    menciones = {str(m).strip(".").lstrip("@").lower() for m in (item.get("mentions") or []) if m}
    menciones |= {
        u["username"].lower()
        for u in (item.get("taggedUsers") or [])
        if isinstance(u, dict) and u.get("username")
    }
    menciones |= {
        c["username"].lower()
        for c in (item.get("coauthorProducers") or [])
        if isinstance(c, dict) and c.get("username")
    }

    music_info = item.get("musicInfo") or {}
    musica = None
    if music_info.get("song_name"):
        musica = music_info["song_name"]
        if music_info.get("artist_name"):
            musica += f" — {music_info['artist_name']}"
        if music_info.get("uses_original_audio"):
            musica += " (audio original)"

    duracion = item.get("videoDuration")

    return {
        "post_id": str(item["shortCode"]),
        "plataforma": "instagram",
        "username": username,
        "autor_nombre": item.get("ownerFullName") or username,
        "autor_avatar": None,  # el avatar del autor llega por el run de perfiles
        "autor_bio": None,
        "autor_verificado": False,
        "autor_privado": False,
        "seguidores": None,  # followers llegan por el run de perfiles
        "siguiendo": None,
        "likes_perfil": None,
        "videos_perfil": None,
        "fecha_publicacion": fecha,
        "caption": item.get("caption"),
        "hashtags": [str(h) for h in (item.get("hashtags") or []) if h],
        "menciones": sorted(menciones),
        "url": item.get("url"),
        "cover_url": item.get("displayUrl"),
        "tipo_contenido": tipo,
        # likesCount == -1 significa "conteo oculto por el autor" — se toma 0
        # (sub-reporta, no inventa) y el engagement queda solo con comentarios.
        "likes": max(item.get("likesCount") or 0, 0),
        "comentarios": item.get("commentsCount") or 0,
        "shares": None,  # IG no lo expone — no es 0
        "saves": None,
        "views": views,
        "reposts": None,
        "duracion_seg": int(round(duracion)) if duracion else None,
        "musica": musica,
        "pinned": bool(item.get("isPinned")),
    }


def normalize_instagram_profile(item: dict[str, Any]) -> dict[str, Any] | None:
    """Item del Instagram Profile Scraper → perfil unificado (1 por talento)."""
    if item.get("error") or not item.get("username"):
        return None
    return {
        "username": str(item["username"]).strip().lower(),
        "nombre": item.get("fullName") or item["username"],
        "seguidores": item.get("followersCount"),
        "siguiendo": item.get("followsCount"),
        "publicaciones_perfil": item.get("postsCount"),
        "bio": item.get("biography"),
        "avatar": item.get("profilePicUrlHD") or item.get("profilePicUrl"),
        "verificado": bool(item.get("verified")),
        "privado": bool(item.get("private")),
    }
