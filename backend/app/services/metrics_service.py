"""Fórmulas de métricas de contenido — docs/02-reglas-negocio.md #3.

Todo lo que necesita "cuál es el desempeño normal de este talento" se
calcula aquí a partir de snapshots crudos (nunca se guarda un ER
precalculado en la base — evita que quede desactualizado si se recalculan
tarifas o se corrigen datos)."""

from datetime import timedelta

from app.models.publicacion import PublicacionSnapshot

BAJO_DESEMPENO_RATIO = 0.7
ALTO_DESEMPENO_RATIO = 1.3
VENTANA_DIAS = 30
VENTANA_POSTS = 10


def engagement(post: PublicacionSnapshot) -> int:
    """likes + comentarios + shares + saves, sumando solo lo que la
    plataforma expone (None = no_disponible, no se cuenta como 0)."""
    total = post.likes + post.comentarios
    if post.shares is not None:
        total += post.shares
    if post.saves is not None:
        total += post.saves
    return total


def er_sobre_followers_pct(post: PublicacionSnapshot) -> float | None:
    """None cuando no se conoce el número de seguidores del talento en ese
    momento (pendiente de actor de perfil de Apify) — no se asume 0."""
    if not post.seguidores_al_momento:
        return None
    return engagement(post) / post.seguidores_al_momento * 100


def er_sobre_views_pct(post: PublicacionSnapshot) -> float | None:
    if not post.views:
        return None
    return engagement(post) / post.views * 100


def visibility_rate_pct(post: PublicacionSnapshot) -> float | None:
    if not post.views or not post.seguidores_al_momento:
        return None
    return post.views / post.seguidores_al_momento * 100


def _ventana_referencia(
    post: PublicacionSnapshot, otros_posts: list[PublicacionSnapshot]
) -> list[PublicacionSnapshot]:
    """Últimos 10 posts o últimos 30 días del talento, lo que tenga más datos
    (docs/02-reglas-negocio.md #3), excluyendo el post evaluado."""
    ordenados = sorted(otros_posts, key=lambda p: p.fecha_publicacion, reverse=True)
    ultimos_10 = ordenados[:VENTANA_POSTS]

    limite = post.fecha_publicacion - timedelta(days=VENTANA_DIAS)
    ultimos_30_dias = [p for p in ordenados if p.fecha_publicacion >= limite]

    return ultimos_30_dias if len(ultimos_30_dias) > len(ultimos_10) else ultimos_10


def desempeno_relativo(
    post: PublicacionSnapshot, otros_posts_del_talento: list[PublicacionSnapshot]
) -> tuple[float | None, str]:
    """Retorna (ratio, categoria) donde categoria es "bajo" | "normal" | "alto"
    | "sin_referencia" (sin historial suficiente para comparar)."""
    er_post = er_sobre_followers_pct(post)
    if er_post is None:
        return None, "sin_referencia"

    referencia = _ventana_referencia(post, otros_posts_del_talento)
    ers_referencia = [er for p in referencia if (er := er_sobre_followers_pct(p)) is not None]
    if not ers_referencia:
        return None, "sin_referencia"

    er_promedio = sum(ers_referencia) / len(ers_referencia)
    if er_promedio <= 0:
        return None, "sin_referencia"

    ratio = er_post / er_promedio
    if ratio < BAJO_DESEMPENO_RATIO:
        categoria = "bajo"
    elif ratio > ALTO_DESEMPENO_RATIO:
        categoria = "alto"
    else:
        categoria = "normal"
    return ratio, categoria
