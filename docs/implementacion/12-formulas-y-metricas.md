# Fórmulas y métricas

> Todas las fórmulas viven en `backend/app/services/` — un cálculo, un lugar.
> Los ejemplos usan datos reales de la campaña piloto (julio 2026).
> **Regla transversal**: lo que la plataforma no expone se excluye del cálculo
> y se muestra "—". Nunca se rellena con ceros ni se estima sin etiquetarlo.

## 1. Engagement (por contenido)

```
engagement = likes + comentarios + shares + saves
```
- Instagram no expone shares/saves públicamente → solo `likes + comentarios`.
- `reposts` (TikTok) se captura pero **no** suma al engagement (métrica de difusión aparte).
- *Ejemplo real*: Reel con 169.917 likes + 2.425 comentarios → **172.342**.

## 2. ER sobre followers

**Por contenido** — `metrics_service.er_sobre_followers_pct`
```
ER_post = engagement / seguidores_al_momento × 100
```
*Ejemplo real*: 124.500 eng / 1.313.997 seguidores = **9,48 %**.

**Por campaña** — solo lo medible contra lo medible:
```
ER_campaña = Σ engagement de creadores CON seguidores conocidos
           ÷ Σ seguidores de esos mismos creadores × 100
```
> Por qué: comparar el engagement de TODOS contra la audiencia de unos pocos
> produjo un 80.475 % absurdo en pruebas. Se corrigió a "medible vs medible".
> *Ejemplo real*: **8,97 %** con 23 perfiles medibles.

## 3. ER sobre views
```
ER_views = engagement / views × 100        (por contenido)
Campaña: promedio de los contenidos con views conocidas
```

## 4. Visibility rate
```
visibility = views medibles / audiencia medible × 100
```
Puede superar 100 % (el contenido alcanzó más gente que la audiencia propia).
*Ejemplo real*: **192 %** — la campaña casi duplicó su audiencia en views.

## 5. EMV — Earned Media Value (`emv_service`)
```
EMV_post = likes×t_like + comentarios×t_com + shares×t_share + saves×t_save + views×t_view
```
Tarifas configurables en BD (`emv_parametros`), versionadas por vigencia:

| Interacción | Instagram | TikTok |
|---|---|---|
| Like | $0,02 | $0,015 |
| Comentario | $0,15 | $0,12 |
| Share | $0,10 | $0,08 |
| View | $0,01 | $0,008 |

*Ejemplo real*: Reel 169.917 likes, 2.425 comentarios → 169.917×0,02 + 2.425×0,15 = **US$ 3.762,09**.

## 6. ROI de medios (`roi_service`)
```
ROI = (EMV_total − inversión) / inversión × 100
```
Estados: `inversion_no_registrada` (sin inversión → "—"), `sin_datos` (inversión
pero EMV = 0 → "—", **nunca −100 % por falta de datos**), `calculado`.

## 7. Score Metrika (`score_service`) — el ranking del concurso

**Normalización**: cada métrica se convierte a percentil 0–100 **dentro de la campaña**
(rank-percentile). Un nano y un mega compiten en igualdad: importa el desempeño
relativo al grupo, no el tamaño.

**Score de contenido**
```
Score = 0,40×P(engagement) + 0,30×P(views) + 0,30×P(ER followers)
```
Si una métrica no existe (p. ej. views en una foto), su peso se **redistribuye
proporcionalmente** — el contenido no se castiga por lo que su red no publica.

**Score de talento**
```
Score = 0,50×calidad + 0,25×share_of_voice + 0,15×eficiencia + 0,10×volumen
  calidad   = promedio del score de sus contenidos
  SOV       = su % del engagement total de la campaña
  eficiencia= su ER sobre followers (percentilado)
  volumen   = cantidad de contenidos (percentilado)
```
Calidad manda: publicar mucho suma poco si no rinde. Auditable de punta a punta
(cada cifra rastrea al post original). Se recalcula en cada sincronización.

## 8. Share of voice
```
SOV_talento = engagement_talento / engagement_total_campaña × 100
```
*Ejemplo real*: @julianaaa 42,07 % · @laura_tobon 37,39 %.

## 9. Crecimiento de seguidores (reality)
```
baseline = PRIMER snapshot de seguidores dentro de la ventana de campaña
delta    = último snapshot − baseline          (requiere ≥ 2 mediciones)
%        = delta / baseline × 100
Campaña  = Σ deltas / Σ baselines (solo talentos con ≥ 2 mediciones)
```
Cada sincronización agrega un punto a la serie (`dim_concursante_snapshot`).
*Ejemplo real*: +2.775 seguidores agregados en 24 talentos en ~1 día.

## 10. Reproducción estimada
```
horas_estimadas = Σ (views × duración_seg) / 3600     [solo posts con ambos datos]
```
Etiquetada **estimada** (asume reproducción completa). *Ejemplo real*: 656.464 h.

## 11. Comercio
```
ticket_promedio = ingresos / pedidos
avance_meta     = ingresos / meta_ventas × 100
conversión      = pedidos / clicks_del_link × 100
ROI_comercial   = (ingresos − inversión) / inversión × 100
```
Clicks: **medidos por Metrika** en `/go/{token}`. Ventas: **reportadas** por la
tienda (webhook) o registro manual — jamás estimadas.

## 12. Entregables
```
cumplimiento_talento = posts_en_su_red / entregables_meta × 100   (sin tope)
cumplimiento_campaña = Σ min(posts, meta) / Σ metas × 100
```
El `min()` evita que un sobre-cumplidor (200 %) tape el incumplimiento de otro.

## 13. Tiers (pirámide Traackr) — `tier_service`

| Tier | Seguidores |
|---|---|
| VIP | ≥ 5M |
| Mega | 1M – 5M |
| Macro | 500K – 1M |
| Mid | 50K – 500K |
| Micro | 10K – 50K |
| Nano | 1K – 10K |
| Sin tier | < 1K |
| Pendiente | seguidores desconocidos |

## 14. Insights automáticos (`insights_service`) — 21 detectores

Deterministas (sin LLM), cada uno con **guardas de datos mínimos**: si la señal no
existe, el insight no se emite. Categorías: `alerta` · `positivo` · `oportunidad` · `dato`.
Momentum semanal, inactividad, concentración top-3, activación de talentos, mejor
día, día pico, hashtag/mención con lift, formato ganador, duración óptima, audio
ganador, eficiencia, retención, mejor-vs-peor del mismo talento, consistencia (CV),
conversación (comentarios ≥ 8 %), plataforma dominante, viral fuera de alcance,
engagement profundo, distribución sesgada, EMV por contenido, tier que mejor rinde.

## 15. Resumen ejecutivo (IA)

El modelo **redacta, nunca calcula**: recibe las cifras e insights ya computados,
con prohibición explícita de inventar números y de mencionar datos "no disponibles".
Un párrafo, 4–6 oraciones, cierra con una recomendación accionable.
