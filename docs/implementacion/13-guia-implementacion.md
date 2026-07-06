# Guía de implementación

Cómo levantar, configurar y desplegar Metrika desde cero. Punto de partida
para cualquier desarrollador del equipo.

## 1. Requisitos

- Python 3.12+ · Node 20+ · cuenta en Vercel (deploy) · base Postgres (Neon u otra)
- Tokens: recolectores (Apify), fuente central (URL + API key), Gemini (opcional, para el resumen IA)

## 2. Levantar en local (10 minutos)

```bash
# Backend
cd backend
python -m venv .venv && .venv/Scripts/activate      # Windows
pip install -r requirements.txt
cp .env.example .env                                 # y llena los valores
uvicorn app.main:app --reload                        # http://localhost:8000/docs

# Frontend (otra terminal)
cd frontend
npm install
echo "API_URL=http://localhost:8000/v1" > .env.local
npm run dev                                          # http://localhost:3000
```

Usuarios demo sembrados automáticamente (login solo con email, sin contraseña):
`admin@metrika.demo` · `analista@metrika.demo` · `cliente@metrika.demo`

En local la base es SQLite (`metrika.db`) — cero fricción. El esquema se crea y
migra solo al arrancar (`create_all` + `app/db/migrations.py`).

## 3. Variables de entorno (backend)

| Variable | Obligatoria | Para qué |
|---|---|---|
| `DATABASE_URL` | no (default SQLite) | Conexión a Postgres si no usas la de Neon |
| `NEON_DATABASE_URL` | prod | La inyecta la integración Neon de Vercel (prefijo `NEON_`); tiene prioridad |
| `CORS_ORIGINS` | prod | Orígenes permitidos (`*` solo en demo) |
| `JWT_SECRET` | prod | Firma de sesiones (≥ 32 chars) |
| `APIFY_TOKEN` | sí | Recolectores directos (TikTok, IG posts, IG perfiles) |
| `APIFY_RESULTS_LIMIT` | no (20) | Posts por perfil/hashtag por corrida — controla costo |
| `LOS100_API_URL` | recomendada | Fuente central (Cloud Run). Si está, es la 1ª opción de datos |
| `LOS100_API_KEY` | no | Habilita el auto-registro de cuentas en la fuente central |
| `GEMINI_API_KEY` | no | Resumen ejecutivo IA (sin ella, la función queda oculta) |
| `GEMINI_MODEL` | no | Default `gemini-flash-latest` |

Frontend: solo `API_URL` (apunta al backend, con `/v1`).

## 4. Deploy (Vercel, dos proyectos)

```bash
cd backend  && vercel --prod    # Python serverless (api/index.py + vercel.json)
cd frontend && vercel --prod    # Next.js
```

- Backend: configurar las env vars de la tabla en el proyecto Vercel.
- Postgres: `vercel integration add neon` y conectar con `--prefix NEON_`
  (evita choques con un `DATABASE_URL` previo).
- Las migraciones corren solas al arrancar cada instancia (aditivas, idempotentes).

## 5. Fuentes de datos — cómo decide Metrika

```
1) LOS100_API_URL configurada → contenido de talentos desde la fuente central (instantáneo)
2) Talentos que la central no monitorea → recolección directa (fallback automático)
   + auto-registro en la central (si hay LOS100_API_KEY)
3) Perfiles IG (followers/foto/bio → tiers y ER) → siempre recolector directo
   (la central aún no expone followers)
4) Hashtags oficiales (#) → recolector directo de TikTok
```

Para desactivar la fuente central: quitar `LOS100_API_URL` (vuelve todo a directo).

## 6. Webhook de ventas (integración de tienda)

1. En la campaña: Configuración → meta de ventas + URL de la tienda.
2. El resumen genera el **link corto medible**: `https://<frontend>/go/<token>` —
   compártelo en las bios/CTAs; cada click queda contado.
3. La tienda reporta ventas:
```bash
curl -X POST https://<backend>/v1/webhooks/ventas/<token> \
  -H "Content-Type: application/json" \
  -d '{"pedidos": 12, "ingresos_usd": 2400, "visitas": 900}'
```
El `<token>` es la credencial del canal (solo permite escribir registros).
En Shopify: un Flow/webhook de "order created" agregado por día hacia ese endpoint.

## 7. Pruebas

```bash
cd backend && pytest -q        # 23 tests: fórmulas, tiers, ROI, normalizadores
cd frontend && npm run build   # el build valida tipos y rutas
```

## 8. Costos de operación (orden de magnitud)

| Concepto | Costo |
|---|---|
| Recolección directa | ~$2,30 por 1.000 resultados (posts o perfiles) |
| Fuente central | infra propia del equipo (GCP) |
| Resumen IA | fracciones de centavo por generación |
| Vercel + Neon | capa gratuita suficiente para el MVP |

Una sincronización típica de 24 talentos ≈ **menos de US$ 1**.

## 9. Seguridad — checklist de entrega

- [ ] Rotar todos los tokens que hayan circulado por chats (Apify, Meta, Gemini)
- [ ] Secretos en Vercel env / Secret Manager — nunca en el repo (`.env` está gitignoreado)
- [ ] `CORS_ORIGINS` restringido al dominio real en producción
- [ ] `JWT_SECRET` fuerte (el default es solo para local)
- [ ] Reemplazar el login demo por auth real (Clerk / Supabase Auth / Firebase) antes de usuarios reales

## 10. Roadmap técnico sugerido

1. **Auth real** con roles (el contrato de roles ya existe en `core/security.py`).
2. **Sincronización programada** (cron cada 4–6 h por campaña activa).
3. **Fuente central**: pedir `timestamp`/`permalink`/`followers` en su API (hoy fecha y URL se derivan del snowflake de IG — ver `los100_service.py`).
4. **Atribución por talento**: un link medible por creador (la tabla y el patrón ya lo permiten).
5. **Comentarios**: la fuente de IG ya entrega `latestComments` — persistirlos y mostrarlos como muestra.
6. **Migración analítica a BigQuery** según `docs/03-arquitectura-tecnica.md` (la capa de repositorios ya está aislada para el swap).
