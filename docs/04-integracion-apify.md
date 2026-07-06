# Metrika — Integración con Apify (feasibility + contrato)

## Veredicto: es viable — y ya está probado con datos reales

Revisé el OpenAPI completo de la Apify API (v2) y su guía "Getting started". Confirmo que todo lo que se necesita para Metrika es soportado, y el **2026-07-04 se corrió el actor `instagram-scraper` del Apify Store** sobre `@los100lafraternidad` / `@los100reality` con resultados reales — esto ya no es una evaluación teórica, ver sección "Confirmado con datos reales" más abajo.

- Correr un actor de scraping de forma asíncrona (`POST /v2/actors/{actorId}/runs`) o síncrona con resultados directos (`POST /v2/actors/{actorId}/run-sync-get-dataset-items`).
- Consultar el estado de una corrida (`GET /v2/actor-runs/{runId}`).
- Descargar los resultados en JSON (`GET /v2/datasets/{datasetId}/items`), con paginación por `offset`/`limit`.
- Webhooks nativos para no tener que hacer polling: se puede registrar un webhook que golpee un endpoint nuestro cuando el run termina (`ACTOR.RUN.SUCCEEDED`).
- Autenticación simple por Bearer token (`Authorization: Bearer <token>`), un token por cuenta de Apify.
- Rate limit de 400 requests/segundo para correr actores — muy por encima de lo que Metrika necesitará (100 talentos × 2 plataformas es un volumen bajo para esta API).

**Lo que sigue pendiente:** el actor probado (`instagram-scraper`) trae **publicaciones**, no **perfiles** — no expone seguidores. Falta:

1. Confirmar/probar un actor de **perfil de Instagram** (para `followersCount`, necesario en ER sobre Followers y Visibility Rate).
2. Elegir y probar un actor equivalente para **TikTok** (aún no se ha corrido ninguna prueba en TikTok).

## Flujo de integración

### 1. Validar cuenta pública + traer seguidores (al agregar un talento)

```
POST /v2/actors/{actorId}/run-sync-get-dataset-items?token=API_TOKEN
Content-Type: application/json

{ "usernames": ["talento_ejemplo"], "resultsLimit": 1 }
```
Respuesta esperada: array con 1 item con al menos `username`, `followersCount`, `isPrivate`. **Pendiente de confirmar con un actor de perfil real** (el actor `instagram-scraper` ya probado no trae este campo — ver más abajo). Si `isPrivate === true` → se rechaza según regla de negocio #2.

### 2. Scraping periódico de campaña activa (job programado)

```
POST /v2/actors/instagram-scraper/runs?token=API_TOKEN
Content-Type: application/json

{
  "directUrls": ["https://www.instagram.com/los100reality/"],
  "resultsLimit": 50
}
```
- Respuesta 201 con el `Run` object, incluye `id` (runId) y `defaultDatasetId`.
- Opción A (recomendada): registrar un **webhook** en la misma llamada (parámetro `webhooks`, JSON codificado en Base64) apuntando a `POST /webhooks/apify` de nuestro backend, evento `ACTOR.RUN.SUCCEEDED`.
- Opción B: el Cloud Run Job hace polling a `GET /v2/actor-runs/{runId}?waitForFinish=60` cada minuto hasta status `SUCCEEDED`.

### 3. Descargar resultados

```
GET /v2/datasets/{defaultDatasetId}/items?format=json&clean=true&token=API_TOKEN
```
Insertar el JSON crudo (tal cual) en `raw_social`, con metadata: `campaign_id`, `run_id`, `platform`, `fecha_ingesta`.

### 4. Manejo de errores

| Código | Causa típica | Acción de Metrika |
|---|---|---|
| 401 | Token inválido/expirado | Alertar a Admin, pausar el job, no reintentar en loop |
| 402 | Sin créditos/plan excedido | Alertar a Admin con link a billing de Apify |
| 429 | Rate limit excedido | Backoff exponencial (recomendado por la propia doc de Apify: esperar `DELAY`, duplicar en cada reintento) |
| 408 | Timeout del run (>300s en modo síncrono) | Usar modo asíncrono para scrapes grandes, no síncrono |

## Confirmado con datos reales (2026-07-04)

El usuario corrió el actor **`instagram-scraper`** del Apify Store sobre `@los100lafraternidad` / `@los100reality` y compartió el dataset de salida (20 publicaciones). Esto reemplaza la sección anterior de "campos propuestos" por campos **confirmados** para Instagram — publicaciones:

| Campo del actor | Mapea a | Notas |
|---|---|---|
| `id`, `shortCode` | `post_id` | `shortCode` es el identificador corto usado en la URL pública |
| `type` | `tipo_contenido` | `Video` \| `Image` \| `Sidecar` (carrusel) |
| `productType` | — | valor interno de IG: `clips` (reel), `carousel_container`, `feed` — sirve para distinguir reel vs. post estático |
| `caption` | `caption` | texto completo del post |
| `hashtags` | `hashtags` (array) | ya viene parseado por el actor, no hay que extraerlo del caption |
| `mentions` | — | menciones `@usuario` dentro del caption |
| `url` | `url` | URL pública del post |
| `timestamp` | `fecha_publicacion` | ISO 8601 UTC |
| `likesCount` | `likes` | — |
| `commentsCount` | `comentarios` | — |
| `videoViewCount` | `views` (candidato A) | solo presente en `type: Video` |
| `videoPlayCount` | `views` (candidato B) | también solo en video; **es un número distinto** de `videoViewCount` en el mismo post (ej. un reel con `videoViewCount: 469` y `videoPlayCount: 1885`) |
| `videoDuration` | — | segundos |
| `ownerUsername`, `ownerId`, `ownerFullName` | vincula a `dim_concursante` | — |
| `taggedUsers`, `coauthorProducers` | — | útil para detectar colaboraciones y menciones de marca/patrocinador |
| `isPinned` | — | bool; posts fijados conviene excluirlos del cálculo de ER promedio móvil para no sesgarlo |
| `childPosts` | — | en `Sidecar`, array de sub-posts del carrusel; normalmente sin likes/comments propios relevantes |

**Confirmado — lo que el actor NO expone** (impacta directamente `02-reglas-negocio.md`):

- **No hay `sharesCount` ni `savesCount`** en ningún post del dataset real. Instagram no expone shares/saves públicamente vía este actor. La fórmula de Engagement para Instagram debe calcularse **solo con likes + comentarios** hasta que se confirme un actor o integración alternativa que sí los exponga.
- **No hay conteo de seguidores.** Este actor trae publicaciones de un perfil, no el perfil en sí. Se necesita correr/confirmar un segundo actor (modo "profile") para `followersCount`, indispensable para ER sobre Followers, Visibility Rate y clasificación por tier.

**Ambigüedad pendiente de decidir con el equipo**: `videoViewCount` vs. `videoPlayCount` no son el mismo número — hay que elegir cuál se usa como "views" para ER sobre Views. Recomendación de Metrika: usar `videoPlayCount` (más cercano a "reproducciones" de Instagram Insights) como métrica principal, y conservar `videoViewCount` como `vistas_unicas_aprox` secundaria.

## Costo (a estimar una vez confirmado el actor de perfil y TikTok)

Apify cobra por *compute units* del actor + plan mensual. Con 100 talentos × 2 plataformas, escaneando cada 4–6h durante la duración del show, el volumen es manejable pero **no es gratis** — se debe cotizar con el actor de perfil + el de TikTok antes de comprometer un precio final al cliente (ver `07-pricing-estrategia.md`, sección de costos variables). La prueba ya corrida con `instagram-scraper` da una primera referencia de compute real que se puede consultar en la consola de Apify (`GET /v2/users/me/usage/monthly`).

## Qué necesito de ti para avanzar aquí

1. ~~Crear cuenta de Apify y generar API token~~ — **hecho**.
2. Correr/confirmar un actor de **perfil** de Instagram (para seguidores) — puedo ayudarte a evaluar opciones del Store si me compartes 2-3 candidatos.
3. Elegir y probar un actor de **TikTok** equivalente al de Instagram.
4. Presupuesto aproximado mensual que estás dispuesto a destinar a compute de Apify, para dimensionar frecuencia de scraping vs. costo a escala de 100 talentos.
