"""Capa de inteligencia generativa: resumen ejecutivo de campaña.

Regla de oro: el modelo redacta, NUNCA calcula ni inventa. Recibe las cifras
ya computadas por los servicios deterministas (metrics + insights) y las
convierte en una narrativa ejecutiva corta. Si un dato no está, no se
menciona. Errores blancos: nunca se expone el proveedor en mensajes de UI.
"""

from typing import Any

import httpx
from fastapi import HTTPException, status

from app.core.config import get_settings
from app.schemas.metrics import CampaignMetricsOut, InsightOut

GEMINI_BASE = "https://generativelanguage.googleapis.com/v1beta"


def esta_configurada() -> bool:
    return bool(get_settings().gemini_api_key)


def _fmt(n: float | int | None) -> str:
    if n is None:
        return "no disponible"
    if isinstance(n, float) and not n.is_integer():
        return f"{n:,.2f}"
    return f"{int(n):,}"


def _construir_prompt(
    nombre_campania: str,
    metrics: CampaignMetricsOut,
    insights: list[InsightOut],
) -> str:
    datos = [
        f"Campaña: {nombre_campania}",
        f"Contenidos analizados: {_fmt(metrics.posts_analizados)}",
        f"Creadores activos: {_fmt(metrics.talentos_con_contenido)} de {_fmt(metrics.talentos_totales)}",
        f"Audiencia total (seguidores conocidos): {_fmt(metrics.audiencia_total)}",
        f"Engagement total: {_fmt(metrics.engagement_total)}",
        f"Views totales: {_fmt(metrics.views_totales)}",
        f"EMV (earned media value) USD: {_fmt(metrics.emv_total_usd)}",
        f"ER sobre followers (%): {_fmt(metrics.er_followers_promedio_pct)}",
        f"ER sobre views (%): {_fmt(metrics.er_views_promedio_pct)}",
        f"Visibility rate (%): {_fmt(metrics.visibility_rate_agregado_pct)}",
        f"ROI (%): {_fmt(metrics.roi_pct) if metrics.roi_status == 'calculado' else 'no disponible'}",
    ]
    if metrics.top_talentos:
        top = ", ".join(
            f"@{t.username} (score {t.score:.0f}, {_fmt(t.engagement)} eng.)"
            for t in metrics.top_talentos[:3]
        )
        datos.append(f"Top talentos por Score: {top}")
    hallazgos = [f"- [{i.categoria}] {i.titulo}: {i.detalle}" for i in insights[:10]]

    return (
        "Eres el analista senior de Metrika, una plataforma de analítica de "
        "influencer marketing. Redacta el RESUMEN EJECUTIVO de la campaña para "
        "un directivo, en español, en un solo párrafo de 4 a 6 oraciones, tono "
        "profesional, directo y sin adornos. Prohibido: markdown, listas, "
        "emojis, saludos.\n"
        "REGLAS ESTRICTAS: usa exclusivamente las cifras y hallazgos de abajo; "
        "no inventes números, nombres ni porcentajes; no menciones datos "
        "marcados como 'no disponible'; cierra con UNA recomendación accionable "
        "basada solo en los hallazgos listados.\n\n"
        "CIFRAS REALES:\n" + "\n".join(datos) + "\n\nHALLAZGOS DETECTADOS:\n"
        + ("\n".join(hallazgos) if hallazgos else "- (sin hallazgos todavía)")
    )


def generar_resumen_ejecutivo(
    nombre_campania: str,
    metrics: CampaignMetricsOut,
    insights: list[InsightOut],
) -> str:
    settings = get_settings()
    if not settings.gemini_api_key:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail={
                "type": "inteligencia-no-configurada",
                "message": "La capa de inteligencia no está configurada en el servidor",
            },
        )
    if metrics.posts_analizados == 0:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail={
                "type": "sin-datos",
                "message": "Actualiza los datos de la campaña antes de generar el resumen",
            },
        )

    cuerpo: dict[str, Any] = {
        "contents": [
            {"parts": [{"text": _construir_prompt(nombre_campania, metrics, insights)}]}
        ],
        "generationConfig": {
            "temperature": 0.4,
            "maxOutputTokens": 1200,
            # Sin fase de razonamiento: el presupuesto de tokens va completo a
            # la redacción (con thinking activado la respuesta llegaba cortada).
            "thinkingConfig": {"thinkingBudget": 0},
        },
    }
    try:
        resp = httpx.post(
            f"{GEMINI_BASE}/models/{settings.gemini_model}:generateContent",
            json=cuerpo,
            headers={"X-goog-api-key": settings.gemini_api_key},
            timeout=45,
        )
    except httpx.HTTPError:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail={
                "type": "inteligencia-sin-respuesta",
                "message": "El servicio de inteligencia no respondió — intenta de nuevo",
            },
        )
    if resp.status_code >= 400:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail={
                "type": "inteligencia-error",
                "message": "El servicio de inteligencia devolvió un error — intenta de nuevo",
            },
        )
    try:
        partes = resp.json()["candidates"][0]["content"]["parts"]
        # Los modelos con razonamiento devuelven varias partes; las de
        # pensamiento vienen marcadas con thought=True y se descartan.
        texto = "\n".join(
            p["text"] for p in partes if p.get("text") and not p.get("thought")
        ).strip()
        if not texto:
            raise KeyError("sin texto")
    except (KeyError, IndexError, TypeError):
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail={
                "type": "inteligencia-respuesta-invalida",
                "message": "El servicio de inteligencia devolvió una respuesta vacía",
            },
        )
    return texto
