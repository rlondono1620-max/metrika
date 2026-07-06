# Arquitectura y módulos

> Diagramas en Mermaid — GitHub los renderiza automáticamente.

## 1. Vista de contexto (sistema completo)

```mermaid
flowchart LR
    subgraph Usuarios
        A[Admin / Producción]
        AN[Analista / Community]
        CL[Cliente / Stakeholder]
        SP[Sponsor<br/>link público]
    end

    subgraph Metrika
        FE[Frontend<br/>Next.js 16 · Vercel]
        BE[Backend API<br/>FastAPI · Vercel Python]
        DB[(PostgreSQL<br/>Neon)]
    end

    subgraph Fuentes de datos
        LC[Fuente central del equipo<br/>Cloud Run · GCP<br/>Apify + Meta Graph API]
        AP[Recolectores directos<br/>TikTok · IG posts · IG perfiles]
        GM[Capa de inteligencia<br/>Gemini]
    end

    TIENDA[Tienda / Ecommerce<br/>webhook de ventas]

    A & AN & CL --> FE
    SP -->|/share/token| FE
    FE -->|/api/proxy · JWT server-side| BE
    BE <--> DB
    BE -->|1ª opción| LC
    BE -->|fallback: lo que la central no tiene| AP
    BE -->|resumen ejecutivo| GM
    TIENDA -->|POST /webhooks/ventas/token| BE
    BE -->|/go/token cuenta clicks| TIENDA
```

**Decisiones clave**

| Decisión | Por qué |
|---|---|
| El JWT nunca llega al navegador | Cookie httpOnly `mk_token`; el proxy de Next agrega el Bearer server-side |
| Fuente central primero, recolección directa como fallback | Un solo pipeline de datos del equipo; ninguna campaña queda sin datos si la central no monitorea a un talento (además se auto-registra allí) |
| Postgres gestionado (Neon) | El filesystem serverless es efímero; la base vive fuera de las instancias |
| Los KPIs nunca se persisten | Se calculan siempre desde snapshots crudos (`docs/02` regla #9) — un cambio de fórmula recalcula toda la historia |
| Lo que la plataforma no expone se muestra "—" | Nunca cero, nunca estimado sin etiquetar. Confianza = producto |

## 2. Módulos del backend

```mermaid
flowchart TB
    subgraph api/routes
        R1[auth] ; R2[campaigns<br/>+ entregables] ; R3[metrics<br/>+ insights + resumen IA]
        R4[sync] ; R5[shares] ; R6[comercio<br/>ventas · go · webhook] ; R7[media<br/>proxy avatares] ; R8[config]
    end
    subgraph services
        S1[campaign_metrics_service<br/>orquesta KPIs]
        S2[metrics_service · emv_service · roi_service<br/>score_service · share_of_voice_service]
        S3[insights_service<br/>21 detectores deterministas]
        S4[import_service<br/>upsert + ventana + scope]
        S5[apify_service<br/>recolectores directos]
        S6[los100_service<br/>fuente central GCP]
        S7[ia_service<br/>redacción Gemini]
    end
    subgraph db
        M[(models<br/>SQLAlchemy 2)]
        MIG[migrations.py<br/>mini-migraciones aditivas]
    end

    R3 --> S1 --> S2
    R3 --> S3
    R3 --> S7
    R4 --> S6
    R4 --> S5
    R4 --> S4
    S4 --> M
    S1 --> M
    MIG --> M
```

**Mapa de archivos**

| Módulo | Archivo | Responsabilidad |
|---|---|---|
| Rutas | `backend/app/api/routes/*.py` | HTTP delgado: validación, roles, envelope `{data}/{error}` |
| KPIs | `backend/app/services/campaign_metrics_service.py` | Arma las respuestas de métricas; crecimiento de seguidores; entregables |
| Fórmulas | `backend/app/services/{metrics,emv,roi,score,share_of_voice}_service.py` | Una fórmula = un lugar (ver `12-formulas-y-metricas.md`) |
| Insights | `backend/app/services/insights_service.py` | 21 generadores con guardas de datos mínimos |
| Importación | `backend/app/services/import_service.py` | Upsert por (campaña, plataforma, post_id); ventana de fechas; scope filtrado; perfiles IG |
| Fuente central | `backend/app/services/los100_service.py` | Cliente Cloud Run; deriva fecha y shortcode del snowflake de IG |
| Recolectores | `backend/app/services/apify_service.py` | Actores TikTok/IG posts/IG perfiles + normalizadores |
| IA | `backend/app/services/ia_service.py` | Resumen ejecutivo: el modelo redacta, NUNCA calcula |
| Esquema | `backend/app/db/migrations.py` | Columnas nuevas idempotentes al arranque (PG y SQLite) |

## 3. Flujo de sincronización (el corazón del producto)

```mermaid
sequenceDiagram
    actor U as Usuario
    participant FE as Frontend
    participant BE as Backend
    participant LC as Fuente central (GCP)
    participant AP as Recolectores directos

    U->>FE: click "Actualizar datos"
    FE->>BE: POST /campaigns/{id}/sync
    BE->>LC: GET posts/videos por talento (síncrono)
    LC-->>BE: contenido de talentos registrados
    Note over BE: importa al instante (upsert)<br/>detecta talentos SIN datos en la central
    BE->>LC: POST /admin/cuentas (auto-registro, si hay key)
    BE->>AP: inicia runs: faltantes + hashtags + perfiles IG
    BE-->>FE: runs {IMPORTED inmediatos + RUNNING}
    loop cada 5 s
        FE->>BE: GET /sync/status
        BE->>AP: ¿terminó el run?
        AP-->>BE: SUCCEEDED → dataset → normalizar → importar
    end
    BE-->>FE: en_curso=false
    FE->>FE: router.refresh() → reporte actualizado
```

## 4. Modelo de datos (esencial)

```mermaid
erDiagram
    CAMPANA ||--o{ CAMPANA_TALENTO : tiene
    CAMPANA ||--o{ CAMPANA_HASHTAG : rastrea
    CAMPANA ||--o{ CAMPANA_MENCION : rastrea
    CAMPANA ||--o{ PUBLICACION_SNAPSHOT : contiene
    CAMPANA ||--o{ VENTA_REGISTRO : reporta
    CAMPANA ||--o{ SYNC_RUN : ejecuta
    CAMPANA ||--o{ COMPARTIDO_SPONSOR : comparte
    CONCURSANTE ||--o{ CAMPANA_TALENTO : participa
    CONCURSANTE ||--o{ CONCURSANTE_SNAPSHOT : "historial seguidores"
    CONCURSANTE ||--o{ PUBLICACION_SNAPSHOT : publica

    CAMPANA {
        int id PK
        string nombre
        date fecha_inicio
        date fecha_fin
        numeric presupuesto_usd "inversión → ROI"
        numeric meta_ventas_usd "módulo comercio"
        string ecommerce_url
        string link_token "link corto medible"
        int link_clicks
        string tracking_scope "todo | filtrado"
        text resumen_ia
    }
    CONCURSANTE {
        int id PK
        string handle_instagram
        string handle_tiktok
        string avatar_url "servido vía proxy /media/avatar"
        string bio
        bool verificado
    }
    CAMPANA_TALENTO {
        int seguidores "→ tier"
        string tier "vip..nano"
        int siguiendo
        bigint likes_perfil
        int videos_perfil
        int entregables_meta "compromiso de contenidos"
    }
    CONCURSANTE_SNAPSHOT {
        date fecha_snapshot "serie para crecimiento"
        int seguidores
        string tier
    }
    PUBLICACION_SNAPSHOT {
        string post_id "único por campaña+plataforma"
        date fecha_publicacion
        int likes
        int comentarios
        int shares "null si la red no lo expone"
        int saves "null si la red no lo expone"
        int views
        int reposts
        int duracion_seg
        string musica
        json hashtags
        json menciones
        int seguidores_al_momento "→ ER por post"
    }
    VENTA_REGISTRO {
        date fecha
        int pedidos
        numeric ingresos_usd
        string fuente "webhook | manual"
    }
```

## 5. Frontend (vistas y componentes clave)

| Ruta | Vista | Componentes destacados |
|---|---|---|
| `/` | Landing comercial | `CasoReality` (pitch realities/UGC) |
| `/app` | Mis campañas | cards con estado e inversión |
| `/app/resumen?c=` | Mega-reporte | `StatTile` (iconos+sparklines), `ResumenEjecutivo` (IA), `ComercioSection`, `ScoreInfo`, `DynamicBreakdown`, tabla ordenable |
| `/app/contenidos` | Galería reproducible | embeds recortados (solo el contenido), modal de métricas |
| `/app/talentos` | Pirámide por tiers | `AvatarFoto` (proxy→fallback), chips de crecimiento y entregables |
| `/app/talentos/[id]` | Reporte del talento | perfil completo + SOV + galería propia |
| `/app/campana` | Configuración | inversión, meta de ventas, tienda, entregables masivos, talentos, # y @ |
| `/share/[token]` | Vista de sponsor | filtro por reglas AND/OR, sin inversión/ROI |
| `/go/[token]` | Link medible | redirección con conteo de clicks |
