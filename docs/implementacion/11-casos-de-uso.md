# Casos de uso

## Actores

| Actor | Rol en Metrika | Acceso |
|---|---|---|
| **Admin (Producción)** | Dueño de la campaña: crea, configura, sincroniza, comparte | Todo |
| **Analista (Community)** | Opera el día a día: sincroniza, registra ventas, asigna entregables, genera resúmenes | Todo excepto administración de usuarios |
| **Cliente (Stakeholder)** | Lee los reportes; puede tener inversión/ROI ocultos | Solo lectura |
| **Sponsor** | Ve SU corte de la campaña por link público, sin cuenta | `/share/{token}` |
| **Tienda (sistema)** | Reporta ventas automáticas | Webhook con token |
| **Fuente central (sistema)** | Entrega el contenido de talentos ya recolectado | API Cloud Run |

## Diagrama general

```mermaid
flowchart LR
    Admin([Admin])
    Analista([Analista])
    Cliente([Cliente])
    Sponsor([Sponsor])
    Tienda([Tienda])

    Admin --> UC1(Crear campaña)
    Admin --> UC2(Configurar campaña)
    Admin & Analista --> UC3(Actualizar datos)
    Admin & Analista & Cliente --> UC4(Ver mega-reporte)
    Admin & Analista --> UC5(Compartir con sponsor)
    Sponsor --> UC6(Ver corte filtrado)
    Analista --> UC7(Registrar ventas)
    Tienda --> UC8(Webhook de ventas)
    Analista --> UC9(Asignar entregables)
    Analista --> UC10(Generar resumen IA)
    Admin & Analista & Cliente --> UC11(Ver pirámide de talentos)
    Admin & Analista & Cliente --> UC12(Explorar galería de contenidos)
```

## Detalle de casos de uso

### UC1 — Crear campaña
| | |
|---|---|
| **Actor** | Admin |
| **Flujo** | Wizard de 4 pasos: (1) nombre + fechas, (2) talentos — pega URLs de perfil o @usuarios en bloque, Metrika normaliza y detecta la red, (3) alcance: *todo* el contenido de los talentos o *filtrado* por # / @ oficiales, (4) resumen de lo que se va a monitorear |
| **Resultado** | Campaña en estado borrador/activa lista para sincronizar |
| **Regla** | Solo entra contenido publicado dentro de la ventana `fecha_inicio → fecha_fin` |

### UC3 — Actualizar datos (sincronización)
| | |
|---|---|
| **Actor** | Admin/Analista (botón) — programable a futuro |
| **Flujo** | 1) Se consulta la **fuente central** (síncrono, al instante) por cada talento. 2) Talentos sin datos allí → **recolección directa** (fallback) + auto-registro en la central. 3) Corre el recolector de **perfiles IG** (followers→tier, foto, bio). 4) El navegador hace polling cada 5 s hasta terminar |
| **Resultado** | Posts upsert (nunca duplica), followers actualizados, snapshot de audiencia para la serie de crecimiento |
| **Excepciones** | Sin talentos ni hashtags → error claro. Fuente caída → run FAILED con mensaje blanco (nunca traza técnica) |

### UC4 — Ver mega-reporte
| | |
|---|---|
| **Actor** | Todos los roles internos |
| **Contenido** | 15 KPIs (con "—" honesto cuando la red no expone el dato), resumen ejecutivo IA, ranking Score Metrika (contenidos y talentos) con metodología explicable, insights automáticos categorizados, 4 gráficos, conversación (# y @), tabla ordenable/buscable |
| **Regla** | Cliente con `hide_investment_from_client` no ve inversión ni ROI |

### UC5 / UC6 — Compartir con sponsor / Ver corte
| | |
|---|---|
| **Flujo** | El admin elige # y @ reales de la campaña (facets), combina con AND/OR y genera un link. El sponsor abre `/share/{token}` sin cuenta |
| **Regla** | El corte muestra SOLO contenido que cumple las reglas; jamás inversión ni ROI |

### UC7 / UC8 — Ventas (manual y webhook)
| | |
|---|---|
| **Flujo manual** | Analista registra pedidos + ingresos (+ visitas) desde la sección Comercio |
| **Flujo webhook** | La tienda hace `POST /v1/webhooks/ventas/{token}` con `{pedidos, ingresos_usd, fecha?}` — el token del link corto es la credencial y solo permite escribir |
| **Clicks** | El link corto `/go/{token}` cuenta cada click y redirige a la tienda — dato medido por Metrika, no reportado |
| **Resultado** | Ingresos, ticket promedio, avance de meta, conversión y ROI comercial en vivo |

### UC9 — Asignar entregables
| | |
|---|---|
| **Actor** | Analista |
| **Flujo** | Configuración → "Entregables por talento": meta de contenidos + aplicar a todos / solo TikTok / solo Instagram (el API acepta también un talento puntual) |
| **Resultado** | Chip `✓ 19/10 entregados` por talento y KPI de cumplimiento de campaña (cada talento aporta máximo su meta — un sobre-cumplidor no tapa a un incumplido) |

### UC10 — Generar resumen ejecutivo (IA)
| | |
|---|---|
| **Actor** | Analista |
| **Regla de oro** | El modelo **redacta, nunca calcula**: recibe las cifras e insights ya computados y tiene prohibido inventar números. Sin datos → error claro, no un texto vacío |
| **Resultado** | Párrafo ejecutivo persistido con la campaña, listo para correo/comité |

### UC — Reality por etapas (composición)
El formato "la audiencia decide" se implementa componiendo: **UC3 recurrente** (mediciones = serie de crecimiento por participante) + **Score Metrika** (ranking percentilado auditable para las eliminaciones) + **UC9** (retos como entregables) + **UC5** (un reporte por sponsor por reto) + **UC7/8** (meta comercial por marca).
