"""Mini-migraciones aditivas ejecutadas al arranque.

`Base.metadata.create_all` solo crea tablas nuevas — no altera las
existentes. Para columnas nuevas en tablas ya desplegadas, este módulo
las agrega de forma idempotente (inspecciona el esquema y solo aplica lo
que falta). Funciona igual en Postgres (Neon) y en SQLite local.

Cuando el proyecto migre a GCP/BigQuery, esto se reemplaza por Alembic
como flujo formal; para el MVP serverless es el camino sin fricción.
"""

from sqlalchemy import inspect, text
from sqlalchemy.engine import Engine

# (tabla, columna, DDL del tipo) — solo cambios aditivos, nunca destructivos
MIGRACIONES: list[tuple[str, str, str]] = [
    ("dim_concursante", "avatar_url", "VARCHAR(600)"),
    ("dim_concursante", "bio", "VARCHAR(600)"),
    ("dim_concursante", "verificado", "BOOLEAN DEFAULT FALSE"),
    ("fact_metricas_publicacion_snapshot", "reposts", "INTEGER"),
    ("fact_metricas_publicacion_snapshot", "duracion_seg", "INTEGER"),
    ("fact_metricas_publicacion_snapshot", "musica", "VARCHAR(300)"),
    ("campana_talentos", "siguiendo", "INTEGER"),
    ("campana_talentos", "likes_perfil", "BIGINT"),
    ("campana_talentos", "videos_perfil", "INTEGER"),
    ("campanas", "resumen_ia", "TEXT"),
    ("campanas", "resumen_ia_en", "TIMESTAMP"),
    ("campanas", "meta_ventas_usd", "NUMERIC(14,2)"),
    ("campanas", "ecommerce_url", "VARCHAR(500)"),
    ("campanas", "link_token", "VARCHAR(40)"),
    ("campanas", "link_clicks", "INTEGER DEFAULT 0"),
    ("campana_talentos", "entregables_meta", "INTEGER"),
]


def run_light_migrations(engine: Engine) -> None:
    insp = inspect(engine)
    tablas = set(insp.get_table_names())
    for tabla, columna, tipo in MIGRACIONES:
        if tabla not in tablas:
            continue  # tabla nueva: create_all la crea ya completa
        existentes = {c["name"] for c in insp.get_columns(tabla)}
        if columna in existentes:
            continue
        with engine.begin() as cx:
            cx.execute(text(f"ALTER TABLE {tabla} ADD COLUMN {columna} {tipo}"))
