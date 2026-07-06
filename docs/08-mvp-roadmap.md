# Metrika — Alcance del MVP y roadmap

## Principio rector

No complicarnos: el MVP debe probar el ciclo completo (Apify → BigQuery → dashboard) con datos reales de unos pocos talentos, antes de escalar a los 100. Un MVP que funciona con 5 talentos reales vale más que una arquitectura perfecta sin datos corriendo.

## MVP (v1) — Incluye

- [ ] 1 campaña activa, talentos agregados manualmente por Admin (username/URL), validación de cuenta pública + seguidores vía Apify.
- [ ] Clasificación automática por tier (IG y TikTok por separado).
- [ ] Scraping programado cada 6h para publicaciones de campaña activa.
- [ ] Dashboard con: engagement por post, ER sobre followers, ER sobre views, visibility rate, caption, URL del contenido.
- [ ] EMV por post y ROI de campaña (con tarifas configurables por Admin).
- [ ] Agrupación/filtro por talento, plataforma, tier, fecha.
- [ ] Insight de share of voice por talento.
- [ ] Galería de video con reproducción automática en loop.
- [ ] 3 roles con permisos diferenciados (Admin/Analista/Cliente).
- [ ] Exportable básico (PDF o Excel) del resumen de campaña.
- [ ] Alertas simples de bajo/alto desempeño por umbral fijo.

## v2 — Backlog explícito (no entra en MVP)

- Capa predictiva/forecast real (proyección de picos, tendencias) — la "M" de Metrika a futuro, pero requiere datos históricos que aún no existen.
- Análisis de sentimiento de comentarios.
- Ranking semanal narrativo automatizado con `pesos_sem` ajustable desde UI (en MVP se ajusta directo en BigQuery).
- White-label / multi-tenant real para vender a otros clientes.
- App móvil nativa.
- Comparación cross-campaña (benchmarking entre shows/marcas distintas).

## Riesgos conocidos a validar temprano

1. **Actor de Apify real**: hasta no correr una prueba real con un actor de IG/TikTok, no sabemos con certeza qué campos vienen en el output (ej. si TikTok expone "saves" públicamente). Esto puede obligar a ajustar `02-reglas-negocio.md`.
2. **Esquema real de `marts_kpi`**: las columnas en `06-modelo-datos-bigquery.md` son una propuesta de reconciliación, no el DDL confirmado.
3. **Costo de Apify a escala de 100 talentos**: solo se sabe con una prueba real, no se puede prometer precio final sin eso.
4. **Definición de "views" en Instagram**: no todos los formatos (post estático vs. reel) exponen views/plays de la misma forma — hay que documentar por tipo de contenido una vez se vea el output real.

## Definición de "hecho" para el MVP

El MVP está listo cuando: una campaña con al menos 5 talentos reales corre scraping automático cada 6h sin intervención manual, el dashboard muestra métricas actualizadas y correctas verificables a mano contra la app real, y los 3 roles pueden iniciar sesión y ver exactamente lo que les corresponde.
