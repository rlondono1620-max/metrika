# Metrika

**Plataforma de analítica de influencer marketing especializada en realities y competencias UGC.**
Construida para "Los 100 La Fraternidad": monitorea el contenido real de los talentos en
TikTok e Instagram, clasifica por tiers (pirámide Traackr), calcula ER/EMV/ROI/Score
auditable, mide el crecimiento de seguidores por etapa, conecta metas de ventas con
la tienda del sponsor y redacta el resumen ejecutivo con IA — **sin inventar jamás un dato**.

## Demo en vivo

- **Dashboard**: https://frontend-omega-lovat-38.vercel.app — usuario `admin@metrika.demo` (sin contraseña)
- **API** (Swagger): https://backend-five-gamma-90.vercel.app/docs

## Qué hace (funcionando hoy, con datos reales)

| Capacidad | Detalle |
|---|---|
| **Campañas** | Wizard con carga masiva de perfiles (URLs o @), ventana de fechas, scope todo/filtrado por # y @ oficiales |
| **Datos en vivo** | Fuente central del equipo (Cloud Run/GCP) primero; recolección directa como fallback automático; perfiles IG (followers→tier, foto, bio) |
| **Mega-reporte** | 15 KPIs con iconografía y sparklines, "—" honesto cuando la red no expone el dato |
| **Score Metrika** | Ranking percentilado del concurso (contenidos y talentos) con metodología explicable en un click |
| **Crecimiento** | Screenshot inicial de seguidores vs actual, por talento y por campaña — la métrica del reality |
| **Insights** | 21 detectores deterministas con categorías (alerta/positivo/oportunidad/dato) |
| **Resumen ejecutivo IA** | El modelo redacta con las cifras reales; prohibido calcular o inventar |
| **Comercio** | Meta de ventas, link corto medible (clicks contados por Metrika), webhook para la tienda, ticket promedio, conversión y ROI comercial |
| **Entregables** | Compromiso de contenidos por talento (asignación masiva) con cumplimiento real |
| **Sponsors** | Link público filtrado por reglas AND/OR de # y @ — sin inversión ni ROI |
| **Galería** | Contenido reproducible embebido (solo el video, sin chrome de la red) |

## Arranque rápido

```bash
# Backend — http://localhost:8000/docs
cd backend
python -m venv .venv && .venv/Scripts/activate
pip install -r requirements.txt
cp .env.example .env            # llena APIFY_TOKEN como mínimo
uvicorn app.main:app --reload

# Frontend — http://localhost:3000
cd frontend
npm install
echo "API_URL=http://localhost:8000/v1" > .env.local
npm run dev
```

Login demo (solo email): `admin@metrika.demo` · `analista@metrika.demo` · `cliente@metrika.demo`.
El esquema se crea y migra solo al arrancar. Tests: `cd backend && pytest -q`.

## Documentación

**Para implementar** (empieza aquí): [`docs/implementacion/`](docs/implementacion/)

| Doc | Contenido |
|---|---|
| [10 · Arquitectura y módulos](docs/implementacion/10-arquitectura-y-modulos.md) | Diagramas del sistema, módulos del backend, flujo de sincronización, modelo de datos |
| [11 · Casos de uso](docs/implementacion/11-casos-de-uso.md) | Actores, diagrama general y detalle de cada caso |
| [12 · Fórmulas y métricas](docs/implementacion/12-formulas-y-metricas.md) | Cada fórmula con su ejemplo real: ER, EMV, ROI, Score, crecimiento, comercio… |
| [13 · Guía de implementación](docs/implementacion/13-guia-implementacion.md) | Setup, variables de entorno, deploy, webhook de ventas, costos, roadmap |

**Contexto de negocio y producto**: `docs/00`–`09` (resumen ejecutivo, reglas de negocio,
arquitectura objetivo GCP/BigQuery, integraciones, API, pricing, marca).

## Stack

Next.js 16 · React 19 · Tailwind v4 — FastAPI · SQLAlchemy 2 · Pydantic v2 —
PostgreSQL (Neon) / SQLite local — Vercel (2 proyectos) — fuente central en GCP Cloud Run.

## Principio rector

> Lo que la plataforma no expone se muestra "—". Nunca cero, nunca inventado,
> nunca un estimado sin etiquetar. La confianza en el dato ES el producto.
