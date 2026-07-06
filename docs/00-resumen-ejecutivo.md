# Metrika — Resumen ejecutivo

## Qué es

**Metrika** es la plataforma de *social data intelligence* que Onefluence construye para la producción de **"100 La Fraternidad"**: 100 talentos compitiendo por un premio de $100M, con entrega final en Cartagena. Durante la competencia, cada talento genera contenido en TikTok e Instagram, y la producción necesita **ver en tiempo real** qué está funcionando, quién está generando conversación real y cómo se traduce eso en valor de medios (EMV) y retorno sobre la inversión (ROI).

Metrika no es solo un tracker: mide, clasifica y ayuda a decidir. Nace de esta licitación, pero se diseña desde el día 1 como producto exportable a cualquier marca, agencia o show que necesite trackear influencer marketing — al nivel de Traackr o HypeAuditor, con foco en tiempo real y accionabilidad.

## El problema que resuelve

La producción y las marcas patrocinadoras hoy no tienen forma de responder, en tiempo real, preguntas como:
- ¿Qué talento está aportando más conversación real (no solo views)?
- ¿Un contenido específico está por debajo o por encima del desempeño normal de ese talento?
- ¿Cuánto vale en medios (EMV) lo que ya se publicó, y cómo va el ROI de la inversión?
- ¿Qué tier (VIP/Mega/Macro/Mid/Micro/Nano) tiene cada talento y cómo cambia en el tiempo?

## Cómo lo resuelve

1. **Ingesta**: Apify (actores de scraping de TikTok e Instagram) trae datos públicos de perfiles y publicaciones asociadas a campañas.
2. **Almacenamiento y modelado**: Google Cloud, BigQuery (`raw_social` → `stg_social` → `marts_kpi`), siguiendo arquitectura de capas (medallion).
3. **Cálculo de KPIs**: engagement, ER sobre seguidores, ER sobre views, visibility rate, EMV, ROI, participación en la conversación (share of voice) por talento.
4. **Consumo**: dashboard web con 3 roles, reportes interactivos, galería de video autoplay, alertas de sobre/bajo desempeño.

## Estado actual (verificado en esta sesión)

- Ya existe un proyecto de GCP (`los100-plataforma`) con datasets de BigQuery: `raw_social`, `stg_social`, `marts_kpi`, y tablas creadas dentro de `marts_kpi` (`dim_concursante`, `dim_concursante_snapshot`, `fact_metricas_diarias_concursante`, `fact_metricas_publicacion_snapshot`, `fct_ranking_sem`, `int_kpis_normalizados`, `pesos_sem`, `auditoria_ranking`, `concursantes`).
- **No existe todavía** ningún repositorio de código local, ni una integración activa con la API de Apify (no hay token configurado en esta sesión).
- Este paquete de documentación es el punto de partida formal del proyecto: producto, reglas de negocio, arquitectura, contratos de datos/API, pricing y alcance del MVP.

## Qué falta para pasar de documentación a plataforma funcionando

1. Un **token de API de Apify** (Settings → API & Integrations en Apify Console) y decidir qué actores del Store se usarán para IG y TikTok (ver `04-integracion-apify.md`).
2. Acceso de despliegue al proyecto GCP `los100-plataforma` (o uno nuevo) para desplegar backend y programar los scrapers.
3. Validar/reconciliar el esquema real de las tablas ya creadas en `marts_kpi` contra el propuesto en `06-modelo-datos-bigquery.md`.
4. Decisión de negocio: ¿Metrika se factura solo como servicio interno para esta licitación, o se licencia como producto? (ver `07-pricing-estrategia.md`).

## Documentos de este paquete

| Doc | Contenido |
|---|---|
| `01-historias-usuario.md` | Historias de usuario para los 3 roles |
| `02-reglas-negocio.md` | Fórmulas de KPIs, clasificación por tier, ciclo de vida de campañas |
| `03-arquitectura-tecnica.md` | Cómo se implementa: GCP, servicios, flujo de datos |
| `04-integracion-apify.md` | Contrato de integración con la API de Apify |
| `05-api-backend-metria.md` | Contrato del API REST interno (frontend ↔ backend) |
| `06-modelo-datos-bigquery.md` | Esquema de datos propuesto/reconciliado en BigQuery |
| `07-pricing-estrategia.md` | Pricing para el cliente actual y para licenciar Metrika como SaaS |
| `08-mvp-roadmap.md` | Qué entra en el MVP y qué queda para v2 |
