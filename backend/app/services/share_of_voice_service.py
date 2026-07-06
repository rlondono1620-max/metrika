"""Share of voice por talento — docs/02-reglas-negocio.md #3."""

from collections import defaultdict

from app.services.metrics_service import engagement


def calcular_share_of_voice(posts) -> dict[int, tuple[int, float]]:
    """Retorna {concursante_id: (engagement_total, share_of_voice_pct)}."""
    engagement_por_talento: dict[int, int] = defaultdict(int)
    for post in posts:
        engagement_por_talento[post.concursante_id] += engagement(post)

    total = sum(engagement_por_talento.values())
    if total == 0:
        return {cid: (0, 0.0) for cid in engagement_por_talento}

    return {
        cid: (eng, round(eng / total * 100, 2))
        for cid, eng in engagement_por_talento.items()
    }
