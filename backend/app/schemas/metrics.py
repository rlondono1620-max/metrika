from datetime import date

from pydantic import BaseModel

from app.models.enums import Plataforma, TipoAlerta


class PostMetricsOut(BaseModel):
    post_id: str
    concursante_id: int
    talento_nombre: str
    plataforma: Plataforma
    url: str | None
    caption: str | None
    tipo_contenido: str | None
    fecha_publicacion: date
    pinned: bool
    likes: int
    comentarios: int
    shares: int | None
    saves: int | None
    views: int | None
    reposts: int | None
    duracion_seg: int | None
    musica: str | None
    hashtags: list[str]
    menciones: list[str]
    cover_url: str | None
    username: str
    avatar_autor: str | None
    seguidores_autor: int | None
    tier_autor: str | None
    engagement: int
    er_followers_pct: float | None
    er_views_pct: float | None
    visibility_rate_pct: float | None
    emv_usd: float
    desempeno_relativo: float | None
    desempeno_categoria: str  # "bajo" | "normal" | "alto" | "sin_referencia"
    score: float | None  # Score Metrika 0-100 (ver services/score_service.py)


class ShareOfVoiceEntry(BaseModel):
    concursante_id: int
    talento_nombre: str
    engagement_total: int
    share_of_voice_pct: float


class EngagementBreakdown(BaseModel):
    likes: int
    comentarios: int
    shares: int
    saves: int


class PlataformaSplit(BaseModel):
    plataforma: Plataforma
    posts: int
    engagement: int
    views: int
    emv_usd: float
    audiencia: int  # suma de seguidores conocidos de talentos en esa plataforma


class TierResumen(BaseModel):
    tier: str  # valor de Tier o "pendiente" (seguidores desconocidos)
    talentos: int
    con_contenido: int
    posts: int
    engagement: int
    views: int
    emv_usd: float
    seguidores_totales: int


class FacetEntry(BaseModel):
    valor: str
    posts: int
    engagement: int


class TopContenido(BaseModel):
    post_id: str
    plataforma: Plataforma
    username: str
    caption: str | None
    score: float
    engagement: int


class TopTalento(BaseModel):
    concursante_id: int
    username: str
    nombre: str
    plataforma: Plataforma
    avatar_url: str | None
    score: float
    engagement: int
    posts: int


class CampaignMetricsOut(BaseModel):
    campania_id: int
    emv_total_usd: float
    inversion_usd: float | None
    roi_pct: float | None
    roi_status: str  # "calculado" | "inversion_no_registrada" | "sin_datos"
    engagement_total: int
    posts_analizados: int
    talentos_totales: int
    talentos_con_contenido: int
    avg_contenidos_por_creador: float | None
    audiencia_total: int  # suma de seguidores conocidos (IG pendiente de actor de perfil)
    views_totales: int
    visibility_rate_agregado_pct: float | None  # views totales / audiencia total
    er_followers_promedio_pct: float | None
    er_views_promedio_pct: float | None
    mediana_views: float | None
    mediana_engagement: float | None
    frecuencia_dias: float | None  # un contenido nuevo cada X días (campaña completa)
    # Crecimiento de audiencia (reality): primer snapshot vs último por talento
    seguidores_ganados: int | None
    crecimiento_audiencia_pct: float | None
    # Reproducción: estimado = views × duración (solo contenidos con ambos)
    horas_reproduccion_estimadas: float | None
    duracion_promedio_seg: float | None
    # Entregables: comprometidos vs entregados (cada talento aporta máx. su meta)
    entregables_meta_total: int | None
    entregables_completados: int | None
    cumplimiento_entregables_pct: float | None
    breakdown: EngagementBreakdown
    por_plataforma: list[PlataformaSplit]
    por_tier: list[TierResumen]
    top_hashtags: list[FacetEntry]
    top_menciones: list[FacetEntry]
    top_contenidos: list[TopContenido]
    top_talentos: list[TopTalento]
    share_of_voice: list[ShareOfVoiceEntry]


class FacetsOut(BaseModel):
    hashtags: list[FacetEntry]
    menciones: list[FacetEntry]


class ShareRules(BaseModel):
    operador: str = "OR"  # "AND" | "OR"
    hashtags: list[str] = []
    menciones: list[str] = []


class TalentoTierEntry(BaseModel):
    concursante_id: int
    nombre: str
    username: str
    plataforma: Plataforma
    avatar_url: str | None
    bio: str | None
    verificado: bool
    seguidores: int | None
    seguidores_inicio: int | None  # primer snapshot dentro de la campaña
    seguidores_delta: int | None  # ganados desde el inicio del monitoreo
    crecimiento_pct: float | None
    siguiendo: int | None
    likes_perfil: int | None
    videos_perfil: int | None
    entregables_meta: int | None
    cumplimiento_pct: float | None  # posts entregados vs comprometidos
    tier: str
    posts: int
    engagement: int
    engagement_promedio: float | None  # por contenido
    views: int
    views_promedio: float | None  # por contenido con views conocidas
    er_followers_pct: float | None
    er_views_pct: float | None  # engagement / views del talento
    emv_usd: float
    score: float | None  # Score Metrika 0-100


class TierGroup(BaseModel):
    tier: str
    etiqueta: str
    rango: str
    talentos: list[TalentoTierEntry]


class InsightOut(BaseModel):
    tipo: str  # slug del análisis (momentum, concentracion, viral, …)
    categoria: str = "dato"  # "positivo" | "alerta" | "oportunidad" | "dato"
    titulo: str
    detalle: str


class ShareCreateRequest(BaseModel):
    tipo_filtro: str = "todo"  # "todo" | "reglas" (legacy: "hashtag" | "talento")
    valor_filtro: str | None = None
    reglas: ShareRules | None = None
    sponsor_email: str | None = None


class ShareOut(BaseModel):
    token: str
    tipo_filtro: str
    valor_filtro: str | None
    reglas: ShareRules | None
    sponsor_email: str | None


class TimeseriesPoint(BaseModel):
    fecha: date
    posts: int
    engagement_total: int
    emv_total_usd: float


class RankingEntry(BaseModel):
    posicion: int
    concursante_id: int
    talento_nombre: str
    score: float
    engagement_total: int
    plataforma: Plataforma


class AlertaOut(BaseModel):
    id: int
    post_id: str
    concursante_id: int
    talento_nombre: str
    tipo: TipoAlerta
    umbral_usado: float
    valor_observado: float
    resuelta: bool


class GalleryItem(BaseModel):
    post_id: str
    url: str | None
    talento_nombre: str
    caption: str | None
    fecha_publicacion: date
