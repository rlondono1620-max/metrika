"""Ranking de talentos — versión simplificada para el MVP.

docs/02-reglas-negocio.md define un ranking semanal ponderado con pesos
configurables (`pesos_sem`) y auditoría de cada recálculo (`auditoria_ranking`).
Esa capa completa es v2 (docs/08-mvp-roadmap.md la deja fuera del MVP salvo
ajuste directo en BigQuery). Para el MVP el ranking se calcula al vuelo por
engagement total del talento en el periodo — sin pesos configurables ni
tabla de auditoría todavía."""

from app.models.enums import Plataforma
from app.models.publicacion import PublicacionSnapshot
from app.services.metrics_service import engagement


def calcular_ranking(
    posts: list[PublicacionSnapshot], nombres_por_talento: dict[int, str]
) -> list[dict]:
    engagement_por_talento: dict[int, int] = {}
    plataforma_por_talento: dict[int, Plataforma] = {}
    for post in posts:
        engagement_por_talento[post.concursante_id] = (
            engagement_por_talento.get(post.concursante_id, 0) + engagement(post)
        )
        plataforma_por_talento[post.concursante_id] = post.plataforma

    ordenado = sorted(engagement_por_talento.items(), key=lambda kv: kv[1], reverse=True)
    return [
        {
            "posicion": i + 1,
            "concursante_id": cid,
            "talento_nombre": nombres_por_talento.get(cid, "—"),
            "score": float(eng),
            "engagement_total": eng,
            "plataforma": plataforma_por_talento[cid],
        }
        for i, (cid, eng) in enumerate(ordenado)
    ]
