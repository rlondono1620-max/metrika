# Metrika — Reglas de negocio

## 1. Clasificación por tier (pirámide Traackr)

Se calcula sobre el número de seguidores más reciente del talento, **por plataforma** (un talento puede tener tier distinto en IG que en TikTok):

| Tier | Rango de seguidores |
|---|---|
| VIP | ≥ 5,000,000 |
| Mega / Top | 1,000,000 – 4,999,999 |
| Macro | 500,000 – 999,999 |
| Mid-Tier | 50,000 – 499,999 |
| Micro | 10,000 – 49,999 |
| Nano | 1,000 – 9,999 |
| Sin tier / no elegible | < 1,000 |

El tier se recalcula en cada snapshot (ver `dim_concursante_snapshot`), por lo que un talento puede subir o bajar de tier durante la competencia — esto es intencional y debe reflejarse en el histórico, no sobrescribirse.

## 2. Validación de cuentas al agregarlas a una campaña

Antes de aceptar un @usuario o URL:
1. La cuenta debe ser **pública**. Si es privada, se rechaza con mensaje claro ("Esta cuenta es privada, no se puede trackear").
2. Debe tener **≥ 1,000 seguidores** para calificar en tier (umbral configurable por Admin).
3. Se guarda un snapshot inicial (seguidores, bio, foto) en el momento de agregarla.

## 3. Fórmulas de métricas

- **Engagement total** = likes + comentarios + shares/reposts + saves, **cuando la plataforma los expone**. Confirmado con datos reales del actor `instagram-scraper` (ver `04-integracion-apify.md`): **Instagram no expone shares ni saves** vía este actor, por lo que en Instagram el Engagement se calcula hoy como `likes + comentarios` únicamente. Se documenta como `no_disponible` (no como 0) para no subestimar el ER en reportes comparativos. Para TikTok esto está por confirmar con una prueba real.
- **ER sobre Followers** = Engagement total / Seguidores del talento en el momento de la publicación × 100.
- **ER sobre Views** = Engagement total / Views del contenido × 100.
- **Visibility Rate** = Views del contenido / Seguidores del talento × 100. (Aproximación de qué % de la audiencia efectivamente vio el contenido; en Instagram donde "views" puede no existir para todos los formatos, se usa `reach`/`plays` si el actor de scraping lo expone, documentado explícitamente por campo).
- **Desempeño relativo del contenido** = ER del post / ER promedio móvil del talento (últimos 10 posts o últimos 30 días, lo que tenga más datos). Si el ratio es < 0.7 → "bajo desempeño" (dispara alerta); si es > 1.3 → "alto desempeño" (se resalta como top content).
- **Share of Voice (participación en conversación)** = Engagement total del talento en la campaña / Engagement total de todos los talentos de la campaña × 100.

## 4. EMV (Earned Media Value)

EMV se calcula por publicación con tarifas configurables por Admin, por plataforma y por tipo de interacción (`emv_parametros`, ver modelo de datos):

```
EMV_post = (likes × valor_like) + (comentarios × valor_comentario)
         + (shares × valor_share) + (views × valor_view)
```

Las tarifas por defecto deben cargarse desde un benchmark de mercado (ej. CPM de video, valor histórico de engagement por plataforma) y quedar documentadas y editables — **no hardcodeadas** en el código, viven en la tabla `emv_parametros`.

## 5. ROI de campaña

```
ROI (%) = (EMV_total_campaña − Inversión_campaña) / Inversión_campaña × 100
```

Si no se ha registrado inversión para la campaña, el ROI no se muestra (se muestra "Inversión no registrada"), nunca se calcula contra 0 (evita división por cero y ROI infinito engañoso).

## 6. Ciclo de vida de una campaña

`Borrador → Activa → Cerrada/Archivada`

- **Borrador**: se está configurando (talentos, hashtags, presupuesto). No trackea aún.
- **Activa**: el scraping corre en el intervalo definido; se pueden seguir agregando talentos/contenido.
- **Cerrada**: se congelan las métricas al momento del cierre; ya no se agregan nuevos scrapes automáticos (se puede forzar uno manual si se necesita el corte final).

## 7. Frecuencia de actualización de datos

- Perfiles (seguidores, tier): cada 24 horas.
- Publicaciones de campañas activas: cada 4–6 horas (configurable por campaña; balancear frescura vs. costo de Apify).
- Ranking semanal (`fct_ranking_sem`): se recalcula todos los lunes 00:00 COT sobre la semana cerrada anterior, usando los pesos definidos en `pesos_sem`.

## 8. Permisos por rol (resumen, detalle en `05-api-backend-metria.md`)

| Acción | Admin | Analista | Cliente |
|---|---|---|---|
| Crear/cerrar campaña | ✅ | ❌ | ❌ |
| Agregar talento/contenido | ✅ | ✅ | ❌ |
| Ver métricas y dashboards | ✅ | ✅ | ✅ |
| Ver inversión y ROI | ✅ | Configurable | Configurable |
| Configurar tarifas EMV | ✅ | ❌ | ❌ |
| Exportar reportes | ✅ | ✅ | ✅ |
| Gestionar usuarios | ✅ | ❌ | ❌ |

## 9. Retención y auditoría

- Todo recálculo de ranking queda registrado en `auditoria_ranking` (quién/qué proceso lo disparó, cuándo, con qué parámetros) — nunca se sobrescribe un ranking pasado sin dejar rastro.
- Los snapshots de perfil y publicación son de solo inserción (append-only); los KPIs se recalculan sobre esos snapshots, nunca se edita un snapshot histórico.
