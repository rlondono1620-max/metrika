from datetime import date, datetime

from pydantic import BaseModel, ConfigDict

from app.models.enums import EstadoCampania, Plataforma


class CampaniaCreate(BaseModel):
    nombre: str
    fecha_inicio: date
    fecha_fin: date | None = None
    presupuesto_usd: float | None = None
    hide_investment_from_client: bool = False
    tracking_scope: str = "todo"  # "todo" | "filtrado" (solo # / @ de campaña)


class CampaniaUpdate(BaseModel):
    nombre: str | None = None
    fecha_inicio: date | None = None
    fecha_fin: date | None = None
    presupuesto_usd: float | None = None
    hide_investment_from_client: bool | None = None
    estado: EstadoCampania | None = None
    tracking_scope: str | None = None
    meta_ventas_usd: float | None = None
    ecommerce_url: str | None = None


class CampaniaOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    nombre: str
    fecha_inicio: date
    fecha_fin: date | None
    estado: EstadoCampania
    presupuesto_usd: float | None
    hide_investment_from_client: bool
    tracking_scope: str
    resumen_ia: str | None = None
    resumen_ia_en: datetime | None = None
    meta_ventas_usd: float | None = None
    ecommerce_url: str | None = None


class VentaCreate(BaseModel):
    fecha: date | None = None
    pedidos: int = 0
    ingresos_usd: float = 0
    visitas: int | None = None
    clicks: int | None = None


class ComercioOut(BaseModel):
    meta_ventas_usd: float | None
    ecommerce_url: str | None
    link_token: str | None
    link_clicks: int
    ingresos_usd: float
    pedidos: int
    ticket_promedio_usd: float | None
    visitas_reportadas: int
    avance_meta_pct: float | None
    conversion_clicks_pct: float | None  # pedidos / clicks del link
    roi_comercial_pct: float | None  # (ingresos - inversión) / inversión
    registros: int


class MencionCreate(BaseModel):
    mencion: str


class TalentoCreate(BaseModel):
    concursante_nombre: str
    username: str
    plataforma: Plataforma
    # Opcional: sin actor de perfil de Apify confirmado no siempre se conoce
    # el conteo de seguidores (docs/04-integracion-apify.md #52/#56). Si se
    # omite, el tier queda "pendiente" en vez de inventar un valor.
    seguidores: int | None = None


class TalentoOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    concursante_id: int
    nombre: str
    plataforma: Plataforma
    seguidores: int | None
    tier: str | None
    activo: bool


class HashtagCreate(BaseModel):
    hashtag: str


class ContenidoCreate(BaseModel):
    post_id: str
    concursante_id: int
    plataforma: Plataforma
    url: str | None = None
    caption: str | None = None
    tipo_contenido: str | None = None
    fecha_publicacion: date
    pinned: bool = False
    likes: int = 0
    comentarios: int = 0
    shares: int | None = None
    saves: int | None = None
    views: int | None = None
    hashtags: list[str] = []
