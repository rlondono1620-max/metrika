// Cliente server-side del backend de Metrika (FastAPI). Los datos vienen de
// la recolección real de las plataformas — nunca se inventan cifras.

const API_URL = process.env.API_URL ?? "http://localhost:8000/v1";

export type Plataforma = "instagram" | "tiktok";

export type PostMetrics = {
  post_id: string;
  concursante_id: number;
  talento_nombre: string;
  plataforma: Plataforma;
  url: string | null;
  caption: string | null;
  tipo_contenido: string | null;
  fecha_publicacion: string;
  pinned: boolean;
  likes: number;
  comentarios: number;
  shares: number | null;
  saves: number | null;
  views: number | null;
  reposts: number | null;
  duracion_seg: number | null;
  musica: string | null;
  hashtags: string[];
  menciones: string[];
  cover_url: string | null;
  username: string;
  avatar_autor: string | null;
  seguidores_autor: number | null;
  tier_autor: string | null;
  engagement: number;
  er_followers_pct: number | null;
  er_views_pct: number | null;
  visibility_rate_pct: number | null;
  emv_usd: number;
  desempeno_relativo: number | null;
  desempeno_categoria: string;
  score: number | null;
};

export type ShareOfVoiceEntry = {
  concursante_id: number;
  talento_nombre: string;
  engagement_total: number;
  share_of_voice_pct: number;
};

export type FacetEntry = { valor: string; posts: number; engagement: number };

export type TopContenido = {
  post_id: string;
  plataforma: Plataforma;
  username: string;
  caption: string | null;
  score: number;
  engagement: number;
};

export type TopTalento = {
  concursante_id: number;
  username: string;
  nombre: string;
  plataforma: Plataforma;
  avatar_url: string | null;
  score: number;
  engagement: number;
  posts: number;
};

export type PlataformaSplitT = {
  plataforma: Plataforma;
  posts: number;
  engagement: number;
  views: number;
  emv_usd: number;
  audiencia: number;
};

export type TierResumenT = {
  tier: string;
  talentos: number;
  con_contenido: number;
  posts: number;
  engagement: number;
  views: number;
  emv_usd: number;
  seguidores_totales: number;
};

export type CampaignMetrics = {
  campania_id: number;
  emv_total_usd: number;
  inversion_usd: number | null;
  roi_pct: number | null;
  roi_status: "calculado" | "inversion_no_registrada" | "sin_datos";
  engagement_total: number;
  posts_analizados: number;
  talentos_totales: number;
  talentos_con_contenido: number;
  avg_contenidos_por_creador: number | null;
  audiencia_total: number;
  views_totales: number;
  visibility_rate_agregado_pct: number | null;
  er_followers_promedio_pct: number | null;
  er_views_promedio_pct: number | null;
  mediana_views: number | null;
  mediana_engagement: number | null;
  frecuencia_dias: number | null;
  seguidores_ganados: number | null;
  crecimiento_audiencia_pct: number | null;
  horas_reproduccion_estimadas: number | null;
  duracion_promedio_seg: number | null;
  entregables_meta_total: number | null;
  entregables_completados: number | null;
  cumplimiento_entregables_pct: number | null;
  breakdown: { likes: number; comentarios: number; shares: number; saves: number };
  por_plataforma: PlataformaSplitT[];
  por_tier: TierResumenT[];
  top_hashtags: FacetEntry[];
  top_menciones: FacetEntry[];
  top_contenidos: TopContenido[];
  top_talentos: TopTalento[];
  share_of_voice: ShareOfVoiceEntry[];
};

export type Facets = { hashtags: FacetEntry[]; menciones: FacetEntry[] };

export type TalentoTierEntry = {
  concursante_id: number;
  nombre: string;
  username: string;
  plataforma: Plataforma;
  avatar_url: string | null;
  bio: string | null;
  verificado: boolean;
  seguidores: number | null;
  seguidores_inicio: number | null;
  seguidores_delta: number | null;
  crecimiento_pct: number | null;
  siguiendo: number | null;
  likes_perfil: number | null;
  videos_perfil: number | null;
  entregables_meta: number | null;
  cumplimiento_pct: number | null;
  tier: string;
  posts: number;
  engagement: number;
  engagement_promedio: number | null;
  views: number;
  views_promedio: number | null;
  er_followers_pct: number | null;
  er_views_pct: number | null;
  emv_usd: number;
  score: number | null;
};

export type TierGroup = {
  tier: string;
  etiqueta: string;
  rango: string;
  talentos: TalentoTierEntry[];
};

export type Insight = {
  tipo: string;
  categoria: "positivo" | "alerta" | "oportunidad" | "dato";
  titulo: string;
  detalle: string;
};

export type TimeseriesPoint = {
  fecha: string;
  posts: number;
  engagement_total: number;
  emv_total_usd: number;
};

export type Campania = {
  id: number;
  nombre: string;
  fecha_inicio: string;
  fecha_fin: string | null;
  estado: "borrador" | "activa" | "cerrada";
  presupuesto_usd: number | null;
  hide_investment_from_client: boolean;
  resumen_ia: string | null;
  resumen_ia_en: string | null;
  meta_ventas_usd: number | null;
  ecommerce_url: string | null;
};

export type Comercio = {
  meta_ventas_usd: number | null;
  ecommerce_url: string | null;
  link_token: string | null;
  link_clicks: number;
  ingresos_usd: number;
  pedidos: number;
  ticket_promedio_usd: number | null;
  visitas_reportadas: number;
  avance_meta_pct: number | null;
  conversion_clicks_pct: number | null;
  roi_comercial_pct: number | null;
  registros: number;
};

export type SharedView = {
  campania_nombre: string;
  filtro: {
    tipo: string;
    valor: string | null;
    reglas: { operador: string; hashtags: string[]; menciones: string[] } | null;
  };
  metrics: CampaignMetrics;
  posts: PostMetrics[];
  insights: Insight[];
};

export class ApiError extends Error {
  constructor(
    public status: number,
    public type: string,
    message: string,
  ) {
    super(message);
  }
}

async function api<T>(path: string, token?: string, init?: RequestInit): Promise<T> {
  const doFetch = () =>
    fetch(`${API_URL}${path}`, {
      ...init,
      headers: {
        "Content-Type": "application/json",
        ...(token ? { Authorization: `Bearer ${token}` } : {}),
        ...init?.headers,
      },
      cache: "no-store",
    });
  // 1 reintento en errores transitorios (cold start del backend) — solo GET
  let res = await doFetch().catch(async () => {
    if (!init?.method || init.method === "GET") return doFetch();
    throw new ApiError(0, "network", "No se pudo conectar con el servidor");
  });
  if (res.status >= 500 && (!init?.method || init.method === "GET")) {
    res = await doFetch();
  }
  const json = await res.json().catch(() => null);
  if (!res.ok) {
    const err = json?.error ?? {};
    throw new ApiError(res.status, err.type ?? "error", err.message ?? `Error ${res.status} del API`);
  }
  return json.data as T;
}

// --- Auth ---
export async function apiLogin(email: string) {
  return api<{ access_token: string; rol: string }>("/auth/login", undefined, {
    method: "POST",
    body: JSON.stringify({ email }),
  });
}

export async function apiRegister(nombre: string, email: string) {
  return api<{ access_token: string; rol: string }>("/auth/register", undefined, {
    method: "POST",
    body: JSON.stringify({ nombre, email }),
  });
}

// --- Campañas ---
export const getCampaigns = (token: string) => api<Campania[]>("/campaigns", token);

export const getMetrics = (token: string, id: number) =>
  api<CampaignMetrics>(`/campaigns/${id}/metrics`, token);

export const getContent = (token: string, id: number, params?: Record<string, string>) => {
  const qs = params ? `?${new URLSearchParams(params)}` : "";
  return api<PostMetrics[]>(`/campaigns/${id}/content${qs}`, token);
};

export const getTalentsByTier = (token: string, id: number) =>
  api<TierGroup[]>(`/campaigns/${id}/talents/by-tier`, token);

export const getInsights = (token: string, id: number) =>
  api<Insight[]>(`/campaigns/${id}/insights`, token);

export const getTimeseries = (token: string, id: number) =>
  api<TimeseriesPoint[]>(`/campaigns/${id}/metrics/timeseries`, token);

export const getFacets = (token: string, id: number) =>
  api<Facets>(`/campaigns/${id}/facets`, token);

export const getComercio = (token: string, id: number) =>
  api<Comercio>(`/campaigns/${id}/comercio`, token);

// --- Vista pública de sponsor (sin auth: el token del share es la credencial) ---
export const getSharedView = (shareToken: string) => api<SharedView>(`/shared/${shareToken}`);

export { API_URL };
