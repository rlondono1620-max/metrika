# Metrika — Modelo de datos en BigQuery

**Importante**: las tablas de `marts_kpi` marcadas como "✅ ya existe" fueron vistas en la consola de BigQuery (proyecto `los100-plataforma`), pero no tengo acceso a su DDL real en esta sesión. Las columnas listadas abajo son la **propuesta de reconciliación** — hay que confirmarlas contra el esquema real (`bq show --schema`) antes de que el backend dependa de ellas.

## Capas

```
raw_social   → JSON crudo, 1 fila por corrida de Apify, nunca se transforma
stg_social   → 1 fila por publicación/perfil por snapshot, tipado, sin lógica de negocio
marts_kpi    → tablas de negocio, listas para servir al API/dashboard
```

## `raw_social` (a crear si no existe)

| Tabla | Grano | Columnas clave |
|---|---|---|
| `raw_apify_runs` | 1 fila por corrida de actor | `run_id`, `actor_id`, `campaign_id`, `platform`, `status`, `started_at`, `finished_at`, `dataset_id` |
| `raw_dataset_items` | 1 fila por item devuelto por Apify (JSON tal cual) | `run_id`, `item_index`, `payload_json`, `ingested_at` |

## `stg_social` (a crear si no existe)

| Tabla | Grano | Columnas |
|---|---|---|
| `stg_perfiles` | 1 fila por perfil por snapshot | `talento_id`, `plataforma`, `username`, `seguidores`, `es_privado`, `bio`, `foto_url`, `snapshot_ts` |
| `stg_publicaciones` | 1 fila por publicación por snapshot | `post_id`, `talento_id`, `plataforma`, `campaign_id`, `url`, `caption`, `hashtags` (array), `fecha_publicacion`, `likes`, `comentarios`, `shares`, `saves`, `views`, `snapshot_ts` |

## `marts_kpi` (✅ ya existe — reconciliar)

### `dim_concursante` ✅
Dimensión de talento. Propuesta: `concursante_id` (PK), `nombre`, `alias`, `genero`, `ciudad_origen`, `foto_url`, `fecha_ingreso_show`, `fecha_salida_show`, `estado` (`activo`/`eliminado`), `handle_instagram`, `handle_tiktok`.

### `dim_concursante_snapshot` ✅
SCD tipo 2 — histórico de tier/seguidores. Propuesta: `concursante_id`, `fecha_snapshot`, `plataforma`, `seguidores`, `tier`, `es_privado`.

### `concursantes` ✅
Ambigüedad a resolver con el equipo: si es una tabla semilla/legacy simplificada o duplica `dim_concursante`. **Recomendación**: `dim_concursante` como única fuente de verdad; si `concursantes` es un remanente de una carga inicial, convertirla en vista sobre `dim_concursante` o deprecarla.

### `fact_metricas_publicacion_snapshot` ✅
Grano: 1 fila por publicación por snapshot de scraping. Propuesta: `post_id`, `concursante_id`, `campaign_id`, `plataforma`, `url`, `caption`, `fecha_publicacion`, `snapshot_ts`, `likes`, `comentarios`, `shares`, `saves`, `views`, `seguidores_al_momento`, `er_followers`, `er_views`, `visibility_rate`, `emv`.

### `fact_metricas_diarias_concursante` ✅
Grano: 1 fila por talento por día por plataforma (agregado). Propuesta: `concursante_id`, `fecha`, `plataforma`, `posts_del_dia`, `likes_total`, `comentarios_total`, `shares_total`, `views_total`, `er_promedio`, `emv_total_dia`, `share_of_voice_pct`.

### `fct_ranking_sem` ✅
Grano: 1 fila por talento por semana. Propuesta: `concursante_id`, `semana` (ISO), `plataforma`, `score_ranking`, `posicion`, `delta_posicion_vs_semana_anterior`.

### `pesos_sem` ✅
Configuración de pesos para el score de ranking. Propuesta: `semana`, `metrica` (`er`, `views`, `engagement`, etc.), `peso` (0–1, deben sumar 1 por semana).

### `int_kpis_normalizados` ✅
Capa intermedia que normaliza métricas crudas de plataformas distintas a una escala comparable. Propuesta: `post_id`, `metrica`, `valor_crudo`, `valor_normalizado` (z-score o percentil dentro de su tier/plataforma).

### `auditoria_ranking` ✅
Log de cada recálculo de ranking. Propuesta: `run_id`, `fecha_calculo`, `semana_calculada`, `parametros_json`, `usuario_o_proceso`, `filas_afectadas`.

## Tablas nuevas requeridas para el MVP (no vistas en el screenshot, hay que crearlas)

| Tabla | Propósito |
|---|---|
| `campanas` | Campañas: `campaign_id`, `nombre`, `fecha_inicio`, `fecha_fin`, `estado`, `presupuesto_usd`, `hide_investment_from_client` |
| `campana_talentos` | Relación N:M campaña↔talento con fecha de ingreso a la campaña |
| `campana_hashtags` | Hashtags oficiales por campaña |
| `emv_parametros` | Tarifas por plataforma/tipo de interacción, versionadas por fecha de vigencia |
| `usuarios` | Usuarios de Metrika y su rol (espejo de Firebase Auth + rol de negocio) |
| `alertas` | Alertas generadas (tipo, post_id/concursante_id, umbral, fecha, resuelta bool) |

## Próximo paso concreto

Ejecutar en BigQuery (una vez tengas acceso confirmado):
```sql
SELECT table_name, column_name, data_type
FROM `los100-plataforma.marts_kpi.INFORMATION_SCHEMA.COLUMNS`
ORDER BY table_name, ordinal_position;
```
y pegar el resultado aquí para reemplazar las columnas "propuesta" por las reales. Los scripts DDL de las tablas nuevas están en `bigquery/sql/`.
