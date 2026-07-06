"""Exportable básico de campaña (XLSX) — docs/08-mvp-roadmap.md checklist MVP."""

import io

from openpyxl import Workbook

from app.models.campania import Campania
from app.schemas.metrics import CampaignMetricsOut, PostMetricsOut


def build_campaign_xlsx(
    campania: Campania, metrics: CampaignMetricsOut, posts: list[PostMetricsOut]
) -> bytes:
    wb = Workbook()

    resumen = wb.active
    resumen.title = "Resumen"
    resumen.append(["Campaña", campania.nombre])
    resumen.append(["EMV total (USD)", metrics.emv_total_usd])
    resumen.append(
        [
            "ROI (%)",
            metrics.roi_pct if metrics.roi_status == "calculado" else "Inversión no registrada",
        ]
    )
    resumen.append(["Engagement total", metrics.engagement_total])
    resumen.append(["Posts analizados", metrics.posts_analizados])
    resumen.append([])
    resumen.append(["Talento", "Engagement total", "Share of voice (%)"])
    for entry in metrics.share_of_voice:
        resumen.append([entry.talento_nombre, entry.engagement_total, entry.share_of_voice_pct])

    detalle = wb.create_sheet("Publicaciones")
    detalle.append(
        [
            "Talento",
            "Fecha",
            "Likes",
            "Comentarios",
            "Views",
            "Engagement",
            "ER seguidores (%)",
            "EMV (USD)",
            "Desempeño",
        ]
    )
    for p in posts:
        detalle.append(
            [
                p.talento_nombre,
                p.fecha_publicacion.isoformat(),
                p.likes,
                p.comentarios,
                p.views,
                p.engagement,
                p.er_followers_pct,
                p.emv_usd,
                p.desempeno_categoria,
            ]
        )

    buffer = io.BytesIO()
    wb.save(buffer)
    return buffer.getvalue()
