# Metrika — Arquitectura técnica

> Restricción explícita del cliente: **todo debe vivir en Google Cloud** (ya existe el proyecto `los100-plataforma` con BigQuery). Esto reemplaza la preferencia por defecto de Vercel/Railway para este proyecto puntual.

## 1. Vista de alto nivel

```
┌─────────────┐      ┌──────────────────┐      ┌─────────────────────────┐
│  Frontend   │◄────►│  Backend API      │◄────►│  BigQuery (los100-      │
│  Next.js    │ HTTPS│  FastAPI          │ SQL  │  plataforma)            │
│  (Cloud Run │      │  (Cloud Run)      │      │  raw_social → stg_social│
│  o Firebase │      │                   │      │  → marts_kpi            │
│  Hosting)   │      └────────┬──────────┘      └────────────▲────────────┘
└─────────────┘               │                              │
                               │ dispara / consulta           │ carga datos
                               ▼                              │
                     ┌──────────────────┐            ┌────────┴─────────┐
                     │ Cloud Scheduler   │───────────►│ Cloud Function /  │
                     │ (cron por campaña)│            │ Cloud Run Job     │
                     └──────────────────┘            │ "apify-ingestor"  │
                                                       └────────┬─────────┘
                                                                │ HTTPS (Bearer token)
                                                                ▼
                                                       ┌──────────────────┐
                                                       │   Apify API      │
                                                       │ (actores IG/TikTok)│
                                                       └──────────────────┘
```

## 2. Componentes

### Frontend
- **Next.js 15 + React 19 + TypeScript + Tailwind + shadcn/ui**, desplegado en **Cloud Run** (contenedor) o **Firebase Hosting** con SSR vía Cloud Functions, para cumplir el requisito de "todo en GCP".
- Autenticación: **Firebase Auth** (o Identity Platform) con custom claims para el rol (`admin` / `analista` / `cliente`).
- Consume el backend vía REST (ver `05-api-backend-metria.md`).

### Backend
- **FastAPI (Python)** en **Cloud Run**, con:
  - Capa de servicios (campañas, talentos, métricas, EMV/ROI, alertas).
  - Cliente de BigQuery (lecturas para dashboards, siempre sobre `marts_kpi`, nunca sobre `raw_social` directamente).
  - Endpoints administrativos para disparar un scrape manual (fallback si el cron falla).
- Verificación de rol/token de Firebase en middleware antes de cada request.

### Ingesta (Apify → BigQuery)
- **Cloud Scheduler** dispara, por campaña activa y según su frecuencia configurada, un **Cloud Run Job** (`apify-ingestor`).
- `apify-ingestor`:
  1. Lee de BigQuery la lista de talentos/URLs activos de la campaña.
  2. Llama a la API de Apify (`POST /v2/actors/{actorId}/runs`) para IG y TikTok con esos inputs.
  3. Espera el resultado (polling a `GET /v2/actor-runs/{runId}` o webhook de Apify a un endpoint de Cloud Run que marca el run como listo).
  4. Descarga el dataset (`GET /v2/datasets/{datasetId}/items`) y lo inserta tal cual en `raw_social` (JSON crudo + metadata de ingesta: `run_id`, `fecha_ingesta`, `campaign_id`).
- Un **job de transformación** (SQL programado, dbt o simplemente scheduled queries de BigQuery) mueve `raw_social → stg_social → marts_kpi`, aplicando las fórmulas de `02-reglas-negocio.md`.

Detalle completo del contrato con Apify en `04-integracion-apify.md`.

### Datos
- BigQuery como única fuente de verdad, en 3 capas (medallion):
  - `raw_social`: JSON crudo de cada corrida de Apify, sin transformar. Auditable, nunca se borra.
  - `stg_social`: una fila por publicación/perfil por snapshot, tipado y limpio (sin lógica de negocio todavía).
  - `marts_kpi`: tablas de negocio ya con KPIs calculados, listas para el dashboard y el API. **Estas son las tablas que ya existen hoy en el proyecto** — ver `06-modelo-datos-bigquery.md` para el detalle y las que faltan crear.

### Secretos y configuración
- **Secret Manager**: token de Apify, credenciales de servicio de BigQuery, claves de Firebase.
- El backend nunca recibe el token de Apify desde el frontend; solo el `apify-ingestor` lo usa.

## 3. Decisiones y por qué

| Decisión | Alternativa considerada | Por qué esta |
|---|---|---|
| BigQuery como warehouse | Postgres/Supabase | Ya existe y está pre-provisionado; BigQuery escala bien para series de tiempo de métricas de 100 talentos × 2 plataformas × múltiples snapshots/día |
| Cloud Run (no GKE) | Kubernetes | Simplicidad operativa, cero servidores que mantener, escala a cero cuando no hay tráfico — clave para no complicarnos |
| Ingesta por Cloud Scheduler + Job, no tiempo real puro | Webhooks en vivo de TikTok/IG (no existen públicamente) | TikTok/Instagram no ofrecen webhooks públicos de contenido; el "tiempo real" realista en este dominio es "actualizado cada pocas horas", no segundo a segundo |
| FastAPI | Node/Express | Estándar del stack para lógica de negocio con tipado (Pydantic) y fácil integración con BigQuery client de Python |

## 4. Qué necesito de ti para desplegar esto (no lo puedo hacer sin esto)

1. Acceso (rol `Editor` o superior) al proyecto GCP `los100-plataforma`, o confirmar que se crea un proyecto nuevo.
2. Token de API de Apify (Apify Console → Settings → API & Integrations).
3. Confirmación de qué actor(es) de Apify Store se usan hoy para IG y TikTok (si ya se probó alguno) — si no, lo definimos juntos en `04-integracion-apify.md`.
4. Decisión de dominio/hosting del frontend (subdominio propio vs. `*.web.app` de Firebase).
