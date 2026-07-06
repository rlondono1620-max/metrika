"""ROI de campaña — docs/02-reglas-negocio.md #5.

Estados:
  - "inversion_no_registrada": sin inversión no hay contra qué comparar
    (evita división por cero y un ROI infinito engañoso).
  - "sin_datos": hay inversión pero todavía no hay EMV recolectado — mostrar
    -100% sería leer "pérdida total" cuando en realidad aún no hay medición
    (feedback 2026-07-05: nunca mostrar -100 por falta de datos).
  - "calculado": inversión y EMV reales → ROI real, positivo o negativo.
"""


def calcular_roi(
    emv_total_usd: float, inversion_usd: float | None
) -> tuple[float | None, str]:
    if inversion_usd is None or inversion_usd == 0:
        return None, "inversion_no_registrada"
    if emv_total_usd <= 0:
        return None, "sin_datos"
    roi_pct = (emv_total_usd - inversion_usd) / inversion_usd * 100
    return round(roi_pct, 2), "calculado"
