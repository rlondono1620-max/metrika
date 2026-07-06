-- Metrika — DDL de tablas nuevas requeridas para el MVP
-- Proyecto: los100-plataforma (ajustar si se usa otro)
-- Ejecutar después de confirmar el esquema real de marts_kpi existente (ver docs/06-modelo-datos-bigquery.md)

CREATE TABLE IF NOT EXISTS `los100-plataforma.marts_kpi.campanas` (
  campaign_id STRING NOT NULL,
  nombre STRING NOT NULL,
  fecha_inicio DATE NOT NULL,
  fecha_fin DATE,
  estado STRING NOT NULL, -- 'borrador' | 'activa' | 'cerrada'
  presupuesto_usd NUMERIC,
  hide_investment_from_client BOOL DEFAULT FALSE,
  creado_por STRING,
  creado_en TIMESTAMP DEFAULT CURRENT_TIMESTAMP()
);

CREATE TABLE IF NOT EXISTS `los100-plataforma.marts_kpi.campana_talentos` (
  campaign_id STRING NOT NULL,
  concursante_id STRING NOT NULL,
  plataforma STRING NOT NULL, -- 'instagram' | 'tiktok'
  fecha_ingreso_campana TIMESTAMP DEFAULT CURRENT_TIMESTAMP(),
  activo BOOL DEFAULT TRUE
);

CREATE TABLE IF NOT EXISTS `los100-plataforma.marts_kpi.campana_hashtags` (
  campaign_id STRING NOT NULL,
  hashtag STRING NOT NULL,
  creado_en TIMESTAMP DEFAULT CURRENT_TIMESTAMP()
);

CREATE TABLE IF NOT EXISTS `los100-plataforma.marts_kpi.emv_parametros` (
  plataforma STRING NOT NULL,       -- 'instagram' | 'tiktok'
  tipo_interaccion STRING NOT NULL, -- 'like' | 'comentario' | 'share' | 'view'
  valor_usd NUMERIC NOT NULL,
  vigente_desde DATE NOT NULL,
  vigente_hasta DATE
);

CREATE TABLE IF NOT EXISTS `los100-plataforma.marts_kpi.usuarios` (
  usuario_id STRING NOT NULL,       -- uid de Firebase Auth
  email STRING NOT NULL,
  nombre STRING,
  rol STRING NOT NULL,              -- 'admin' | 'analista' | 'cliente'
  activo BOOL DEFAULT TRUE,
  creado_en TIMESTAMP DEFAULT CURRENT_TIMESTAMP()
);

CREATE TABLE IF NOT EXISTS `los100-plataforma.marts_kpi.alertas` (
  alerta_id STRING NOT NULL,
  campaign_id STRING NOT NULL,
  post_id STRING,
  concursante_id STRING,
  tipo STRING NOT NULL,             -- 'bajo_desempeno' | 'alto_desempeno' | 'cuenta_privada' | 'ingesta_fallida'
  umbral_usado NUMERIC,
  valor_observado NUMERIC,
  fecha TIMESTAMP DEFAULT CURRENT_TIMESTAMP(),
  resuelta BOOL DEFAULT FALSE
);
