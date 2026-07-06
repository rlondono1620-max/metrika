# Metrika — API backend (contrato frontend ↔ backend)

Base URL: `https://api.metria.<dominio>/v1` (Cloud Run). Todas las respuestas: `{ "data": ... }` en éxito, `{ "error": { "type": ..., "message": ... } }` en error (mismo patrón que Apify, por consistencia).

Auth: header `Authorization: Bearer <firebase_id_token>` en todas las rutas salvo `/health`.

## Campañas

| Método | Ruta | Rol mínimo | Descripción |
|---|---|---|---|
| GET | `/campaigns` | Cliente | Lista campañas visibles para el usuario |
| POST | `/campaigns` | Admin | Crea campaña (nombre, fechas, presupuesto) |
| GET | `/campaigns/{id}` | Cliente | Detalle + resumen de KPIs |
| PATCH | `/campaigns/{id}` | Admin | Edita fechas/presupuesto/estado |
| POST | `/campaigns/{id}/close` | Admin | Cierra/archiva campaña |
| POST | `/campaigns/{id}/talents` | Admin | Agrega talento (username/URL + plataforma) — dispara validación de cuenta pública vía `apify-ingestor` |
| DELETE | `/campaigns/{id}/talents/{talentId}` | Admin | Remueve talento de la campaña |
| POST | `/campaigns/{id}/hashtags` | Admin | Agrega hashtag oficial de campaña |
| POST | `/campaigns/{id}/content` | Analista | Asocia una URL de contenido publicado a un talento de la campaña |

## Talentos / Concursantes

| Método | Ruta | Rol mínimo | Descripción |
|---|---|---|---|
| GET | `/talents` | Cliente | Lista global de talentos con tier actual por plataforma |
| GET | `/talents/{id}` | Cliente | Detalle: histórico de seguidores/tier, KPIs agregados |
| GET | `/talents/{id}/content` | Cliente | Publicaciones del talento, filtrable por campaña/fecha |

## Métricas y reportes

| Método | Ruta | Rol mínimo | Descripción |
|---|---|---|---|
| GET | `/campaigns/{id}/metrics` | Cliente | KPIs agregados: EMV total, ROI, engagement total, share of voice por talento |
| GET | `/campaigns/{id}/metrics/timeseries` | Cliente | Serie de tiempo diaria/semanal para gráficas |
| GET | `/campaigns/{id}/content?groupBy=talent,platform,tier,date` | Cliente | Tabla de contenido con filtros y agrupación |
| GET | `/campaigns/{id}/ranking?week=YYYY-WW` | Cliente | Ranking semanal de talentos |
| GET | `/campaigns/{id}/gallery` | Cliente | Lista de videos para el visor tipo "autoplay" (URL + metadata mínima) |
| GET | `/campaigns/{id}/export?format=pdf\|xlsx` | Cliente | Genera y devuelve un reporte exportable |
| GET | `/campaigns/{id}/alerts` | Analista | Alertas activas (contenido bajo/sobre desempeño) |

## Configuración (solo Admin)

| Método | Ruta | Descripción |
|---|---|---|
| GET/PUT | `/config/emv-rates` | Tarifas de EMV por plataforma/interacción |
| GET/PUT | `/config/tiers` | Umbrales de seguidores por tier (por si cambian) |
| GET/POST | `/users` | Gestión de usuarios y roles |

## Webhook entrante (Apify → Metrika)

| Método | Ruta | Descripción |
|---|---|---|
| POST | `/webhooks/apify` | Recibe notificación de `ACTOR.RUN.SUCCEEDED`/`FAILED`; valida firma/origen y dispara la descarga del dataset + carga a `raw_social` |

## Convenciones

- Paginación: `?limit=&offset=` en todo listado, respuesta incluye `total`, `count` (igual que el patrón de Apify, para consistencia entre equipos que ya conocen ese estilo).
- Fechas: ISO 8601 UTC en el API; el frontend convierte a hora de Colombia (COT) para mostrar.
- Todos los montos monetarios en USD con 2 decimales, salvo que el cliente pida COP explícitamente (a definir).
- Ningún endpoint de solo-lectura para Cliente expone `inversion`/`presupuesto` si el Admin marcó la campaña como "inversión oculta a Cliente" (flag `hide_investment_from_client`).
