"""Normaliza los datasets reales de Apify (Excel) al esquema unificado de Metrika.

Fuentes (descargadas de Apify Console el 2026-07-04):
  - tiktok_posts.xlsx     -> actor tiktok-scraper, busqueda por #los100reality (100 posts, 85 autores)
  - instagram_posts.xlsx  -> actor instagram-post-scraper (32 posts, 4 cuentas)

Salida: backend/app/db/seed_data/normalized.json  { meta, talentos[], posts[] }

Decisiones de limpieza (documentadas, ver docs/02-reglas-negocio.md):
  - Instagram NO expone views, shares, saves ni seguidores en este actor -> None (no 0).
  - TikTok SI expone seguidores (authorMeta/fans), shares, saves (collectCount) y views (playCount).
  - Se conservan TODOS los posts en el JSON con flag en_ventana_campana;
    el seed solo asocia a la campana los posts >= CAMPANA_INICIO (los viejos
    son ruido del hashtag, anteriores al show).
  - Dedupe por (plataforma, post_id).

Ejecutar:  backend/.venv/Scripts/python data/normalize.py   (desde metria/)
"""

import json
import math
from datetime import date
from pathlib import Path

import pandas as pd

BASE = Path(__file__).resolve().parent
OUT = BASE.parent / "backend" / "app" / "db" / "seed_data" / "normalized.json"

CAMPANA_INICIO = date(2026, 4, 1)


def _clean(v):
    if v is None:
        return None
    if isinstance(v, float) and math.isnan(v):
        return None
    return v


def _int_or_none(v):
    v = _clean(v)
    return int(v) if v is not None else None


def _collect_indexed(row: pd.Series, prefix: str, suffix: str = "") -> list[str]:
    """Junta columnas tipo hashtags/0, hashtags/1... en una lista limpia."""
    values = []
    i = 0
    while True:
        col = f"{prefix}{i}{suffix}"
        if col not in row.index:
            break
        v = _clean(row[col])
        if v is not None and str(v).strip():
            values.append(str(v).strip())
        i += 1
    return values


def normalize_tiktok(df: pd.DataFrame) -> tuple[list[dict], list[dict]]:
    posts, talentos = [], {}
    for _, row in df.iterrows():
        username = str(row["authorMeta/name"]).strip()
        fecha = pd.to_datetime(row["createTimeISO"]).date()
        seguidores = _int_or_none(row["authorMeta/fans"])

        talentos.setdefault(
            username,
            {
                "username": username,
                "plataforma": "tiktok",
                "nombre": _clean(row.get("authorMeta/nickName")) or username,
                "avatar_url": _clean(row.get("authorMeta/avatar")),
                "perfil_url": _clean(row.get("authorMeta/profileUrl")),
                "verificado": bool(_clean(row.get("authorMeta/verified")) or False),
                "es_privado": bool(_clean(row.get("authorMeta/privateAccount")) or False),
                "seguidores": seguidores,
            },
        )
        # Si el mismo autor aparece en varios posts, conservar el mayor conteo visto
        if seguidores is not None:
            prev = talentos[username]["seguidores"]
            talentos[username]["seguidores"] = max(prev or 0, seguidores)

        posts.append(
            {
                "post_id": str(row["id"]),
                "plataforma": "tiktok",
                "username": username,
                "fecha_publicacion": fecha.isoformat(),
                "caption": _clean(row.get("text")),
                "hashtags": _collect_indexed(row, "hashtags/", "/name"),
                "menciones": _collect_indexed(row, "mentions/"),
                "url": _clean(row.get("webVideoUrl")),
                "cover_url": _clean(row.get("videoMeta/coverUrl")),
                "tipo_contenido": "Video",
                "duracion_s": _int_or_none(row.get("videoMeta/duration")),
                "likes": _int_or_none(row.get("diggCount")) or 0,
                "comentarios": _int_or_none(row.get("commentCount")) or 0,
                "shares": _int_or_none(row.get("shareCount")),
                "saves": _int_or_none(row.get("collectCount")),
                "views": _int_or_none(row.get("playCount")),
                "pinned": bool(_clean(row.get("isPinned")) or False),
                "es_ad": bool(_clean(row.get("isAd")) or False),
                "seguidores_al_momento": seguidores,
                "en_ventana_campana": fecha >= CAMPANA_INICIO,
            }
        )
    return posts, list(talentos.values())


def normalize_instagram(df: pd.DataFrame) -> tuple[list[dict], list[dict]]:
    posts, talentos = [], {}
    tipo_map = {"Video": "Reel", "Sidecar": "Carrusel", "Image": "Imagen"}
    for _, row in df.iterrows():
        username = str(row["ownerUsername"]).strip()
        fecha = pd.to_datetime(row["timestamp"]).date()

        talentos.setdefault(
            username,
            {
                "username": username,
                "plataforma": "instagram",
                "nombre": _clean(row.get("ownerFullName")) or username,
                "avatar_url": None,  # el actor de posts no trae avatar del owner
                "perfil_url": f"https://www.instagram.com/{username}/",
                "verificado": False,
                "es_privado": False,
                # instagram-post-scraper NO trae seguidores (docs/04) — pendiente actor de perfil
                "seguidores": None,
            },
        )

        coautores = _collect_indexed(row, "coauthorProducers/", "/username")
        posts.append(
            {
                "post_id": str(row["shortCode"]),
                "plataforma": "instagram",
                "username": username,
                "fecha_publicacion": fecha.isoformat(),
                "caption": _clean(row.get("caption")),
                "hashtags": _collect_indexed(row, "hashtags/"),
                "menciones": coautores,
                "url": _clean(row.get("url")),
                "cover_url": _clean(row.get("displayUrl")),
                "tipo_contenido": tipo_map.get(str(row.get("type")), str(row.get("type"))),
                "duracion_s": None,
                "likes": _int_or_none(row.get("likesCount")) or 0,
                "comentarios": _int_or_none(row.get("commentsCount")) or 0,
                "shares": None,  # no disponible en IG via este actor — no es 0
                "saves": None,
                "views": None,  # este export no trae videoPlayCount/videoViewCount
                "pinned": bool(_clean(row.get("isPinned")) or False),
                "es_ad": False,
                "seguidores_al_momento": None,
                "en_ventana_campana": fecha >= CAMPANA_INICIO,
            }
        )
    return posts, list(talentos.values())


def main() -> None:
    tk = pd.read_excel(BASE / "tiktok_posts.xlsx", engine="openpyxl")
    ig = pd.read_excel(BASE / "instagram_posts.xlsx", engine="openpyxl")

    print(f"Carga: TikTok {tk.shape}, Instagram {ig.shape}")

    tk_posts, tk_talentos = normalize_tiktok(tk)
    ig_posts, ig_talentos = normalize_instagram(ig)

    posts = tk_posts + ig_posts
    # Dedupe por (plataforma, post_id)
    vistos: set[tuple[str, str]] = set()
    unicos = []
    for p in posts:
        key = (p["plataforma"], p["post_id"])
        if key not in vistos:
            vistos.add(key)
            unicos.append(p)
    duplicados = len(posts) - len(unicos)

    hashtag_views = _int_or_none(tk["searchHashtag/views"].max())
    meta = {
        "fuente": "Apify 2026-07-04 (tiktok-scraper #los100reality + instagram-post-scraper)",
        "campana_inicio": CAMPANA_INICIO.isoformat(),
        "hashtag_buscado": "los100reality",
        "hashtag_views_totales": hashtag_views,
        "posts_totales": len(unicos),
        "posts_en_ventana": sum(1 for p in unicos if p["en_ventana_campana"]),
        "talentos_tiktok": len(tk_talentos),
        "talentos_instagram": len(ig_talentos),
    }

    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(
        json.dumps(
            {"meta": meta, "talentos": tk_talentos + ig_talentos, "posts": unicos},
            ensure_ascii=False,
            indent=1,
        ),
        encoding="utf-8",
    )

    en_ventana = [p for p in unicos if p["en_ventana_campana"]]
    print(f"Posts unicos: {len(unicos)} (duplicados eliminados: {duplicados})")
    print(f"En ventana de campana (>= {CAMPANA_INICIO}): {len(en_ventana)}")
    print(f"Talentos: {len(tk_talentos)} TikTok + {len(ig_talentos)} Instagram")
    print(f"Views totales del hashtag #los100reality: {hashtag_views:,}")
    print(f"Escrito: {OUT}")


if __name__ == "__main__":
    main()
