# Metrika — Estrategia de pricing

Hay dos negocios distintos aquí y no deben mezclarse en la propuesta comercial:

1. **Proyecto actual**: construir y operar Metrika para la licitación de "100 La Fraternidad".
2. **Producto futuro**: licenciar Metrika como SaaS de social data intelligence a otras marcas/agencias/shows.

## 1. Pricing para el proyecto actual (licitación)

Estructura recomendada: **fee de implementación + fee mensual de operación + pass-through de costos variables de Apify**. Nunca prometer un precio "todo incluido" sin cotizar primero el actor de Apify real (ver `04-integracion-apify.md`), porque el costo de scraping escala con número de talentos × frecuencia × duración del show.

| Componente | Qué cubre | Referencia de mercado |
|---|---|---|
| Fee de implementación (único) | Arquitectura, desarrollo del MVP, integración inicial con Apify, carga de talentos iniciales | Proyectos de dashboards a medida con integración de datos: **USD 8,000–20,000**, según alcance final del MVP (ver `08-mvp-roadmap.md`) |
| Fee mensual de operación | Hosting GCP, mantenimiento, soporte, nuevas features menores | **USD 1,500–4,000/mes**, según número de campañas activas simultáneas |
| Costo variable de Apify (pass-through, a costo o con margen de gestión del 15-20%) | Compute units de scraping | Depende 100% del actor elegido y frecuencia — **cotizar antes de firmar**, no de memoria |

**Recomendación de negociación**: cobrar el fee de implementación en 2 hitos (50% al iniciar, 50% al entregar el MVP funcionando con datos reales), y el fee mensual desde el mes en que arranca la competencia hasta la entrega final en Cartagena + 1 mes de reportes post-show.

## 2. Pricing como producto SaaS (Metrika, a futuro)

Referencia directa de competidores del segmento (Traackr, HypeAuditor, similares): suelen vender **enterprise, con cotización cerrada**, típicamente desde ~USD 15,000–30,000/año para cuentas medianas, sin self-serve público. Eso deja espacio para que Metrika entre con un modelo más accesible y transparente, diferenciándose también en pricing, no solo en producto:

| Plan | Para quién | Incluye | Precio sugerido |
|---|---|---|---|
| **Starter** | Agencias pequeñas, 1 marca | Hasta 25 talentos trackeados, 1 campaña activa, 2 usuarios, actualización cada 12h | USD 299/mes |
| **Growth** | Agencias medianas / marcas con varias campañas | Hasta 150 talentos, 5 campañas activas, 10 usuarios, actualización cada 6h, exportables, alertas | USD 899/mes |
| **Enterprise** | Shows, cadenas, holdings de marca (como esta licitación) | Talentos y campañas ilimitadas, usuarios ilimitados, actualización cada 4h, EMV/ROI personalizado, soporte dedicado, white-label opcional | Desde USD 2,500/mes o cotización anual |

Todos los planes: **el costo de compute de Apify no está incluido** y se factura como add-on por volumen de scraping (o se sube el precio base para absorberlo con margen, según qué tan predecible sea el uso del cliente).

## 3. Qué falta para que este pricing sea real y no una estimación

1. Cotizar el actor de Apify real elegido con 100 talentos de prueba, para saber el costo variable exacto.
2. Definir el alcance final del MVP contigo (ver `08-mvp-roadmap.md`) — el fee de implementación depende directamente de qué entra en v1.
3. Validar con el cliente de la licitación su presupuesto real, para calibrar si el rango propuesto aplica o hay que ajustar.
