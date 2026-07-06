"""Score Metrika de contenidos y talentos (0–100).

Diseñado para el formato concurso ("100 La Fraternidad"): un número único,
comparable y auditable que ordena contenidos y talentos. La fórmula es
determinista y transparente — cada componente se normaliza por percentil
dentro de la campaña (mismo espíritu que int_kpis_normalizados en
docs/06-modelo-datos-bigquery.md) para que un Nano pueda competir contra un
Macro en eficiencia, no solo en volumen.

Score de contenido = 40% engagement + 30% views + 30% ER sobre seguidores
  (si al contenido le falta una métrica — p. ej. views en Instagram — los
   pesos disponibles se renormalizan; nunca se castiga con un 0 inventado).

Score de talento = 50% calidad media de su contenido + 25% share of voice
                 + 15% eficiencia (ER promedio) + 10% volumen (posts).

Los pesos viven aquí como constantes del MVP; la versión configurable por
semana (pesos_sem) queda para la capa BigQuery (docs/08-mvp-roadmap.md).
"""

from collections import defaultdict

from app.models.publicacion import PublicacionSnapshot
from app.services import metrics_service

PESOS_CONTENIDO = {"engagement": 0.40, "views": 0.30, "er_followers": 0.30}
PESOS_TALENTO = {"calidad": 0.50, "share_of_voice": 0.25, "eficiencia": 0.15, "volumen": 0.10}


def _percentiles(valores: dict[str, float]) -> dict[str, float]:
    """Percentil por ranking (0–1). Con n=1 retorna 1.0 (único = mejor)."""
    if not valores:
        return {}
    ordenados = sorted(valores.items(), key=lambda kv: kv[1])
    n = len(ordenados)
    if n == 1:
        return {ordenados[0][0]: 1.0}
    return {clave: i / (n - 1) for i, (clave, _) in enumerate(ordenados)}


def _clave(post: PublicacionSnapshot) -> str:
    return f"{post.plataforma.value}:{post.post_id}"


def compute_content_scores(posts: list[PublicacionSnapshot]) -> dict[str, float]:
    """Retorna {"plataforma:post_id": score 0-100} para todos los posts."""
    if not posts:
        return {}

    pct_engagement = _percentiles({_clave(p): float(metrics_service.engagement(p)) for p in posts})
    pct_views = _percentiles(
        {_clave(p): float(p.views) for p in posts if p.views is not None}
    )
    pct_er = _percentiles(
        {
            _clave(p): er
            for p in posts
            if (er := metrics_service.er_sobre_followers_pct(p)) is not None
        }
    )

    scores: dict[str, float] = {}
    for p in posts:
        clave = _clave(p)
        componentes: list[tuple[float, float]] = [(PESOS_CONTENIDO["engagement"], pct_engagement[clave])]
        if clave in pct_views:
            componentes.append((PESOS_CONTENIDO["views"], pct_views[clave]))
        if clave in pct_er:
            componentes.append((PESOS_CONTENIDO["er_followers"], pct_er[clave]))

        peso_total = sum(w for w, _ in componentes)
        scores[clave] = round(sum(w * v for w, v in componentes) / peso_total * 100, 1)
    return scores


def compute_talent_scores(posts: list[PublicacionSnapshot]) -> dict[int, float]:
    """Retorna {concursante_id: score 0-100} para talentos con contenido."""
    if not posts:
        return {}

    content_scores = compute_content_scores(posts)
    por_talento: dict[int, list[PublicacionSnapshot]] = defaultdict(list)
    for p in posts:
        por_talento[p.concursante_id].append(p)

    engagement_total = sum(metrics_service.engagement(p) for p in posts) or 1

    calidad_raw: dict[str, float] = {}
    sov_raw: dict[str, float] = {}
    eficiencia_raw: dict[str, float] = {}
    volumen_raw: dict[str, float] = {}
    for cid, propios in por_talento.items():
        clave = str(cid)
        calidad_raw[clave] = sum(content_scores[_clave(p)] for p in propios) / len(propios)
        sov_raw[clave] = sum(metrics_service.engagement(p) for p in propios) / engagement_total
        ers = [er for p in propios if (er := metrics_service.er_sobre_followers_pct(p)) is not None]
        if ers:
            eficiencia_raw[clave] = sum(ers) / len(ers)
        volumen_raw[clave] = float(len(propios))

    pct_calidad = _percentiles(calidad_raw)
    pct_sov = _percentiles(sov_raw)
    pct_eficiencia = _percentiles(eficiencia_raw)
    pct_volumen = _percentiles(volumen_raw)

    scores: dict[int, float] = {}
    for cid in por_talento:
        clave = str(cid)
        componentes = [
            (PESOS_TALENTO["calidad"], pct_calidad[clave]),
            (PESOS_TALENTO["share_of_voice"], pct_sov[clave]),
            (PESOS_TALENTO["volumen"], pct_volumen[clave]),
        ]
        if clave in pct_eficiencia:
            componentes.append((PESOS_TALENTO["eficiencia"], pct_eficiencia[clave]))
        peso_total = sum(w for w, _ in componentes)
        scores[cid] = round(sum(w * v for w, v in componentes) / peso_total * 100, 1)
    return scores
