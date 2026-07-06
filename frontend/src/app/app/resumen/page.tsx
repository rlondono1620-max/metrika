import Link from "next/link";
import { redirect } from "next/navigation";

import { AvatarFoto } from "@/components/AvatarFoto";
import { ComercioSection } from "@/components/ComercioSection";
import { DynamicBreakdown, type FilaDinamica } from "@/components/DynamicBreakdown";
import { EngagementLine } from "@/components/EngagementLine";
import { HBars } from "@/components/charts";
import { ResumenEjecutivo } from "@/components/ResumenEjecutivo";
import { ScoreInfo } from "@/components/ScoreInfo";
import { ShareButton } from "@/components/ShareModal";
import { SyncButton } from "@/components/SyncButton";
import {
  DesempenoBadge,
  InsightCard,
  PlatChip,
  ScoreBadge,
  SectionHeader,
  StatTile,
  TierBadge,
} from "@/components/ui";
import {
  ApiError,
  getCampaigns,
  getComercio,
  getContent,
  getInsights,
  getMetrics,
  getTimeseries,
  type PostMetrics,
} from "@/lib/api";
import { getSessionToken } from "@/lib/auth";
import { fmt, fmtFecha, fmtPct, fmtUSD, TIER_LABEL } from "@/lib/format";

export const metadata = { title: "Resumen de campaña — Metrika" };

type Search = Promise<{ q?: string; sort?: string; dir?: string; plat?: string; c?: string }>;

const SORTERS: Record<string, (a: PostMetrics, b: PostMetrics) => number> = {
  score: (a, b) => (b.score ?? -1) - (a.score ?? -1),
  views: (a, b) => (b.views ?? 0) - (a.views ?? 0),
  engagement: (a, b) => b.engagement - a.engagement,
  likes: (a, b) => b.likes - a.likes,
  emv: (a, b) => b.emv_usd - a.emv_usd,
  er: (a, b) => (b.er_followers_pct ?? -1) - (a.er_followers_pct ?? -1),
  fecha: (a, b) => b.fecha_publicacion.localeCompare(a.fecha_publicacion),
};

const SERIE_COLOR: Record<string, string> = {
  tiktok: "var(--serie-tiktok)",
  instagram: "var(--serie-instagram)",
};

export default async function ResumenPage({ searchParams }: { searchParams: Search }) {
  const token = await getSessionToken();
  if (!token) redirect("/login");

  const params = await searchParams;
  const campanias = await getCampaigns(token);
  if (campanias.length === 0) redirect("/app");
  const campania = params.c
    ? (campanias.find((x) => x.id === Number(params.c)) ?? campanias[0])
    : campanias[0];

  const contentParams: Record<string, string> = {};
  if (params.q) contentParams.q = params.q;
  if (params.plat) contentParams.platform = params.plat;

  let metrics, timeseries, insights, posts, comercio;
  try {
    [metrics, timeseries, insights, posts, comercio] = await Promise.all([
      getMetrics(token, campania.id),
      getTimeseries(token, campania.id),
      getInsights(token, campania.id),
      getContent(token, campania.id, contentParams),
      getComercio(token, campania.id),
    ]);
  } catch (e) {
    // La campaña puede no existir en esta instancia (reinicio/borrado):
    // volver al listado en vez de reventar la página.
    if (e instanceof ApiError && e.status === 404) redirect("/app");
    throw e;
  }

  // Deltas y sparklines: engagement por día de la serie real (últimos 14 días
  // con actividad); delta = últimos 7 días vs los 7 anteriores.
  const serieEng = timeseries.map((t) => t.engagement_total);
  const spark = serieEng.slice(-14);
  const ult7 = serieEng.slice(-7).reduce((s, v) => s + v, 0);
  const prev7 = serieEng.slice(-14, -7).reduce((s, v) => s + v, 0);
  const deltaEng = prev7 > 0 ? ((ult7 - prev7) / prev7) * 100 : null;
  const serieEmv = timeseries.map((t) => t.emv_total_usd);
  const ult7Emv = serieEmv.slice(-7).reduce((s, v) => s + v, 0);
  const prev7Emv = serieEmv.slice(-14, -7).reduce((s, v) => s + v, 0);
  const deltaEmv = prev7Emv > 0 ? ((ult7Emv - prev7Emv) / prev7Emv) * 100 : null;

  const sortKey = params.sort && SORTERS[params.sort] ? params.sort : "score";
  const ordenados = [...posts].sort(SORTERS[sortKey]);
  if (params.dir === "asc") ordenados.reverse();

  const qs = (extra: Record<string, string>) => {
    const merged = { ...params, ...extra } as Record<string, string>;
    const clean = Object.fromEntries(Object.entries(merged).filter(([, v]) => v));
    const s = new URLSearchParams(clean).toString();
    return s ? `?${s}` : "";
  };

  const filasPlataforma: FilaDinamica[] = metrics.por_plataforma.map((p) => ({
    label: p.plataforma === "tiktok" ? "TikTok" : "Instagram",
    sub: `${p.posts} contenidos`,
    color: SERIE_COLOR[p.plataforma],
    valores: {
      engagement: p.engagement,
      views: p.views,
      audiencia: p.audiencia,
      emv_usd: p.emv_usd,
      posts: p.posts,
    },
  }));

  const filasTier: FilaDinamica[] = metrics.por_tier.map((t) => ({
    label: TIER_LABEL[t.tier] ?? t.tier,
    sub: `${t.con_contenido}/${t.talentos} activos`,
    valores: {
      engagement: t.engagement,
      views: t.views,
      audiencia: t.seguidores_totales,
      emv_usd: t.emv_usd,
      posts: t.posts,
    },
  }));

  return (
    <div className="px-6 py-8 md:px-10">
      {/* Header */}
      <div className="mb-8 flex flex-wrap items-center justify-between gap-4">
        <div>
          <div className="font-mono-data flex items-center gap-2 text-[0.66rem] tracking-[0.12em] uppercase" style={{ color: "var(--text-faint)" }}>
            Campaña {campania.estado === "activa" && (
              <span className="inline-flex items-center gap-1.5" style={{ color: "var(--alza)" }}>
                <span className="badge-dot h-1.5 w-1.5 rounded-full" style={{ background: "var(--alza)" }} />
                en vivo
              </span>
            )}
          </div>
          <h1 className="font-display mt-1 text-2xl font-bold tracking-tight" style={{ color: "var(--ink)" }}>
            {campania.nombre}
          </h1>
        </div>
        <div className="flex items-center gap-3">
          <SyncButton campaignId={campania.id} />
          <Link href={`/app/campana?c=${campania.id}`} className="btn-ghost !px-4 !py-2 text-sm">
            Editar campaña
          </Link>
          <a href={`/api/proxy/campaigns/${campania.id}/export?format=xlsx`} className="btn-ghost !px-4 !py-2 text-sm">
            Exportar XLSX
          </a>
          <ShareButton campaignId={campania.id} />
        </div>
      </div>

      {metrics.posts_analizados === 0 && (
        <div className="card mx-auto mb-10 max-w-xl p-12 text-center" style={{ boxShadow: "var(--shadow-float)" }}>
          <h2 className="font-display text-lg font-bold" style={{ color: "var(--ink)" }}>
            Aún no hay datos en esta campaña
          </h2>
          <p className="mx-auto mt-2 max-w-md text-sm leading-relaxed" style={{ color: "var(--text-dim)" }}>
            Presiona “Actualizar datos” y Metrika recolectará el contenido de tus
            talentos y hashtags en TikTok e Instagram para armar tu reporte.
          </p>
          <div className="mt-6 flex justify-center">
            <SyncButton campaignId={campania.id} grande />
          </div>
        </div>
      )}

      {/* KPI band — mega reporte */}
      <div
        className="grid grid-cols-2 gap-px overflow-hidden rounded-2xl border md:grid-cols-3 xl:grid-cols-6"
        style={{ background: "var(--border)", borderColor: "var(--border)" }}
      >
        <StatTile label="Creadores activos" icono="creadores" value={`${metrics.talentos_con_contenido}`} sub={`de ${metrics.talentos_totales} en campaña`} />
        <StatTile label="Contenidos" icono="contenidos" value={String(metrics.posts_analizados)} sub={metrics.avg_contenidos_por_creador ? `${metrics.avg_contenidos_por_creador} por creador` : undefined} />
        <StatTile
          label="Audiencia total" icono="audiencia"
          value={metrics.audiencia_total > 0 ? fmt(metrics.audiencia_total) : "—"}
          sub={metrics.audiencia_total > 0 ? "seguidores conocidos" : "aún sin seguidores confirmados"}
          pending={metrics.audiencia_total === 0}
        />
        <StatTile
          label="Seguidores ganados" icono="crecimiento"
          value={
            metrics.seguidores_ganados !== null
              ? `${metrics.seguidores_ganados >= 0 ? "+" : ""}${fmt(metrics.seguidores_ganados)}`
              : "—"
          }
          sub={
            metrics.crecimiento_audiencia_pct !== null
              ? `${metrics.crecimiento_audiencia_pct >= 0 ? "+" : ""}${metrics.crecimiento_audiencia_pct}% desde el inicio del monitoreo`
              : "requiere ≥ 2 mediciones de seguidores"
          }
          pending={metrics.seguidores_ganados === null}
          tone={
            metrics.seguidores_ganados !== null
              ? metrics.seguidores_ganados >= 0
                ? "alza"
                : "alerta"
              : undefined
          }
        />
        <StatTile
          label="Engagement neto" icono="engagement"
          value={fmt(metrics.engagement_total)}
          sub={metrics.mediana_engagement !== null ? `mediana ${fmt(metrics.mediana_engagement)}` : undefined}
          spark={spark}
          deltaPct={deltaEng}
        />
        <StatTile
          label="Views totales" icono="views"
          value={metrics.views_totales > 0 ? fmt(metrics.views_totales) : "—"}
          sub={
            metrics.views_totales > 0
              ? metrics.mediana_views !== null
                ? `mediana ${fmt(metrics.mediana_views)}`
                : undefined
              : "la plataforma aún no las expone"
          }
          pending={metrics.views_totales === 0}
        />
        <StatTile label="EMV generado" icono="emv" value={fmtUSD(metrics.emv_total_usd)} sub="earned media value" deltaPct={deltaEmv} spark={serieEmv.slice(-14)} />
        <StatTile
          label="ER sobre followers" icono="er"
          value={fmtPct(metrics.er_followers_promedio_pct)}
          sub={metrics.er_followers_promedio_pct !== null ? "engagement vs audiencia medible" : "requiere seguidores conocidos"}
          pending={metrics.er_followers_promedio_pct === null}
        />
        <StatTile
          label="ER sobre views" icono="er"
          value={fmtPct(metrics.er_views_promedio_pct)}
          sub={metrics.er_views_promedio_pct !== null ? "promedio por contenido" : "requiere views conocidas"}
          pending={metrics.er_views_promedio_pct === null}
        />
        <StatTile
          label="Visibility rate" icono="visibility"
          value={fmtPct(metrics.visibility_rate_agregado_pct, 1)}
          sub={
            metrics.visibility_rate_agregado_pct !== null
              ? metrics.visibility_rate_agregado_pct >= 100
                ? "superamos la audiencia propia"
                : "de la audiencia alcanzada en views"
              : "requiere audiencia conocida"
          }
          pending={metrics.visibility_rate_agregado_pct === null}
        />
        <StatTile label="Frecuencia" icono="frecuencia" value={metrics.frecuencia_dias !== null ? `${metrics.frecuencia_dias} días` : "—"} sub="entre contenidos nuevos" pending={metrics.frecuencia_dias === null} />
        <StatTile
          label="Reproducción estimada" icono="reproduccion"
          value={
            metrics.horas_reproduccion_estimadas !== null
              ? `${fmt(metrics.horas_reproduccion_estimadas)} h`
              : "—"
          }
          sub={
            metrics.duracion_promedio_seg !== null
              ? `views × duración · videos de ~${Math.round(metrics.duracion_promedio_seg)}s`
              : "requiere views y duración"
          }
          pending={metrics.horas_reproduccion_estimadas === null}
        />
        <StatTile
          label="ROI" icono="roi"
          value={metrics.roi_status === "calculado" ? fmtPct(metrics.roi_pct) : "—"}
          sub={
            metrics.roi_status === "calculado"
              ? `EMV ${fmtUSD(metrics.emv_total_usd)} vs inversión ${fmtUSD(metrics.inversion_usd ?? 0)}`
              : metrics.roi_status === "sin_datos"
                ? "se calcula al recolectar contenido"
                : "registra la inversión para calcularlo"
          }
          pending={metrics.roi_status !== "calculado"}
          tone={
            metrics.roi_status === "calculado" && metrics.roi_pct !== null
              ? metrics.roi_pct >= 0
                ? "alza"
                : "alerta"
              : undefined
          }
        />
        <StatTile
          label="Entregables"
          icono="entregables"
          value={
            metrics.entregables_meta_total !== null
              ? `${metrics.entregables_completados}/${metrics.entregables_meta_total}`
              : "—"
          }
          sub={
            metrics.cumplimiento_entregables_pct !== null
              ? `${metrics.cumplimiento_entregables_pct}% de cumplimiento`
              : "asigna metas en Configuración"
          }
          pending={metrics.entregables_meta_total === null}
          tone={
            metrics.cumplimiento_entregables_pct !== null
              ? metrics.cumplimiento_entregables_pct >= 80
                ? "alza"
                : metrics.cumplimiento_entregables_pct < 50
                  ? "alerta"
                  : undefined
              : undefined
          }
        />
        <StatTile
          label="Plataformas" icono="plataformas"
          value={String(metrics.por_plataforma.filter((p) => p.posts > 0).length || "—")}
          sub={
            metrics.por_plataforma.filter((p) => p.posts > 0).length > 0
              ? metrics.por_plataforma
                  .filter((p) => p.posts > 0)
                  .map((p) => (p.plataforma === "tiktok" ? "TikTok" : "Instagram"))
                  .join(" · ")
              : "sin contenido aún"
          }
          pending={metrics.por_plataforma.filter((p) => p.posts > 0).length === 0}
        />
      </div>

      {/* Resumen ejecutivo — capa de inteligencia */}
      {metrics.posts_analizados > 0 && (
        <div className="mt-6">
          <ResumenEjecutivo
            campaignId={campania.id}
            resumen={campania.resumen_ia}
            generadoEn={campania.resumen_ia_en}
          />
        </div>
      )}

      {/* Comercio — meta de ventas y resultados de tienda */}
      {(comercio.meta_ventas_usd !== null || comercio.ecommerce_url || comercio.registros > 0) && (
        <section className="mt-10">
          <SectionHeader
            eyebrow="Comercio"
            title="Ventas de la campaña"
            right={
              <span className="max-w-xs text-right text-[0.68rem] leading-snug" style={{ color: "var(--text-faint)" }}>
                Clicks medidos por Metrika · ventas reportadas por la tienda (webhook o registro)
              </span>
            }
          />
          <ComercioSection campaignId={campania.id} comercio={comercio} />
        </section>
      )}

      {/* Ranking del concurso — Score Metrika */}
      <section className="mt-10">
        <SectionHeader
          eyebrow="Score Metrika"
          title="El ranking del concurso"
          right={<ScoreInfo />}
        />
        <div className="grid gap-5 xl:grid-cols-2">
          <div className="card p-6">
            <h3 className="font-display mb-4 text-sm font-bold" style={{ color: "var(--ink)" }}>Top talentos</h3>
            <ol className="space-y-3">
              {metrics.top_talentos.map((t, i) => (
                <li key={t.concursante_id}>
                  <Link href={`/app/talentos/${t.concursante_id}`} className="flex items-center gap-3 rounded-xl p-2 transition hover:brightness-95" style={{ background: i === 0 ? "var(--cobalto-soft)" : "transparent" }}>
                    <span className="font-mono-data w-6 text-center text-sm font-medium" style={{ color: i < 3 ? "var(--cobalto)" : "var(--text-faint)" }}>
                      {i + 1}
                    </span>
                    <AvatarFoto nombre={t.username} src={t.avatar_url} concursanteId={t.concursante_id} plataforma={t.plataforma} size={34} />
                    <span className="min-w-0 flex-1">
                      <span className="block truncate text-sm font-semibold" style={{ color: "var(--ink)" }}>@{t.username}</span>
                      <span className="text-xs" style={{ color: "var(--text-faint)" }}>
                        {t.posts} contenidos · {fmt(t.engagement)} eng.
                      </span>
                    </span>
                    <ScoreBadge score={t.score} />
                  </Link>
                </li>
              ))}
            </ol>
          </div>
          <div className="card p-6">
            <h3 className="font-display mb-4 text-sm font-bold" style={{ color: "var(--ink)" }}>Top contenidos</h3>
            <ol className="space-y-3">
              {metrics.top_contenidos.map((c, i) => (
                <li key={`${c.plataforma}-${c.post_id}`} className="flex items-center gap-3 rounded-xl p-2" style={{ background: i === 0 ? "var(--cobalto-soft)" : "transparent" }}>
                  <span className="font-mono-data w-6 text-center text-sm font-medium" style={{ color: i < 3 ? "var(--cobalto)" : "var(--text-faint)" }}>
                    {i + 1}
                  </span>
                  <span className="min-w-0 flex-1">
                    <span className="block truncate text-sm font-medium" style={{ color: "var(--ink)" }}>
                      {c.caption || "Sin caption"}
                    </span>
                    <span className="text-xs" style={{ color: "var(--text-faint)" }}>
                      @{c.username} · {fmt(c.engagement)} eng.
                    </span>
                  </span>
                  <ScoreBadge score={c.score} />
                </li>
              ))}
            </ol>
          </div>
        </div>
      </section>

      {/* Insights */}
      {insights.length > 0 && (
        <section className="mt-10">
          <SectionHeader
            eyebrow="Inteligencia"
            title="Insights de la campaña"
            right={
              <span className="font-mono-data text-xs" style={{ color: "var(--text-faint)" }}>
                {insights.length} hallazgos sobre datos reales
              </span>
            }
          />
          <div className="grid gap-4 md:grid-cols-2 xl:grid-cols-3">
            {insights.map((i) => (
              <InsightCard key={i.titulo} titulo={i.titulo} detalle={i.detalle} categoria={i.categoria} />
            ))}
          </div>
        </section>
      )}

      {/* Charts */}
      <section className="mt-10 grid gap-5 xl:grid-cols-2">
        <div className="card p-6">
          <SectionHeader title="Evolución del engagement" />
          <EngagementLine data={timeseries} />
        </div>
        <div className="card p-6">
          <SectionHeader title="Desglose del engagement" />
          <HBars
            data={[
              { label: "Likes", value: metrics.breakdown.likes },
              { label: "Comentarios", value: metrics.breakdown.comentarios },
              { label: "Shares", value: metrics.breakdown.shares, sub: "solo TikTok — IG no lo expone" },
              { label: "Saves", value: metrics.breakdown.saves, sub: "solo TikTok — IG no lo expone" },
            ]}
          />
        </div>
        <div className="card p-6">
          <SectionHeader title="Plataformas" right={<span className="text-[0.68rem]" style={{ color: "var(--text-faint)" }}>cambia la medida ↓</span>} />
          <DynamicBreakdown data={filasPlataforma} />
        </div>
        <div className="card p-6">
          <SectionHeader
            title="Pirámide de tiers"
            right={
              <Link href="/app/talentos" className="text-sm font-medium" style={{ color: "var(--cobalto)" }}>
                Ver talentos →
              </Link>
            }
          />
          <DynamicBreakdown data={filasTier} medidaInicial="audiencia" />
        </div>
      </section>

      {/* Conversación: top # y @ */}
      <section className="mt-10">
        <SectionHeader eyebrow="Conversación" title="Los # y @ que mueven la campaña" />
        <div className="grid gap-5 xl:grid-cols-2">
          <div className="card p-6">
            <h3 className="font-mono-data mb-3 text-[0.66rem] tracking-[0.1em] uppercase" style={{ color: "var(--text-faint)" }}>Hashtags más usados</h3>
            <div className="flex flex-wrap gap-2">
              {metrics.top_hashtags.map((h) => (
                <Link
                  key={h.valor}
                  href={`/app/resumen${qs({ q: `#${h.valor}` })}#contenidos`}
                  className="font-mono-data rounded-full border px-3 py-1.5 text-xs transition hover:brightness-95"
                  style={{ borderColor: "var(--border-strong)", color: "var(--cobalto)", background: "var(--surface)" }}
                >
                  #{h.valor}
                  <span className="ml-1.5" style={{ color: "var(--text-faint)" }}>{h.posts}</span>
                </Link>
              ))}
            </div>
          </div>
          <div className="card p-6">
            <h3 className="font-mono-data mb-3 text-[0.66rem] tracking-[0.1em] uppercase" style={{ color: "var(--text-faint)" }}>Menciones más frecuentes</h3>
            <div className="flex flex-wrap gap-2">
              {metrics.top_menciones.map((m) => (
                <Link
                  key={m.valor}
                  href={`/app/resumen${qs({ q: `@${m.valor}` })}#contenidos`}
                  className="font-mono-data rounded-full border px-3 py-1.5 text-xs transition hover:brightness-95"
                  style={{ borderColor: "var(--border-strong)", color: "var(--text-dim)", background: "var(--surface)" }}
                >
                  @{m.valor}
                  <span className="ml-1.5" style={{ color: "var(--text-faint)" }}>{m.posts}</span>
                </Link>
              ))}
            </div>
          </div>
        </div>
      </section>

      {/* Content table */}
      <section id="contenidos" className="mt-10">
        <SectionHeader
          eyebrow="Contenidos"
          title={params.q ? `Resultados para "${params.q}"` : "Todos los contenidos"}
          right={
            <form method="GET" action="/app/resumen#contenidos" className="flex items-center gap-2">
              {params.plat && <input type="hidden" name="plat" value={params.plat} />}
              <input
                name="q"
                defaultValue={params.q ?? ""}
                placeholder="Buscar #hashtag o @talento…"
                className="input-field !w-64 !py-2 text-sm"
              />
              <button type="submit" className="btn-ghost !px-4 !py-2 text-sm">
                Buscar
              </button>
              {params.q && (
                <Link href={`/app/resumen${qs({ q: "" })}`} className="text-sm" style={{ color: "var(--text-faint)" }}>
                  Limpiar
                </Link>
              )}
            </form>
          }
        />

        <div className="mb-4 flex gap-2">
          {[
            ["", "Todas"],
            ["tiktok", "TikTok"],
            ["instagram", "Instagram"],
          ].map(([v, label]) => (
            <Link
              key={v}
              href={`/app/resumen${qs({ plat: v })}#contenidos`}
              className="rounded-full border px-3.5 py-1.5 text-xs font-medium transition"
              style={
                (params.plat ?? "") === v
                  ? { borderColor: "var(--cobalto)", background: "var(--cobalto-soft)", color: "var(--cobalto)" }
                  : { borderColor: "var(--border-strong)", color: "var(--text-dim)" }
              }
            >
              {label}
            </Link>
          ))}
          <Link href="/app/contenidos" className="ml-auto text-sm font-medium" style={{ color: "var(--cobalto)" }}>
            Ver galería reproducible →
          </Link>
        </div>

        <div className="overflow-x-auto rounded-2xl border" style={{ borderColor: "var(--border)" }}>
          <table className="w-full min-w-[1080px] border-collapse text-sm">
            <thead>
              <tr>
                <Th>Contenido</Th>
                <Th>Talento</Th>
                <Th>Tier</Th>
                <Th right>
                  <SortLink label="Score" k="score" actual={sortKey} qs={qs} />
                </Th>
                <Th right>
                  <SortLink label="Likes" k="likes" actual={sortKey} qs={qs} />
                </Th>
                <Th right>Comentarios</Th>
                <Th right>
                  <SortLink label="Views" k="views" actual={sortKey} qs={qs} />
                </Th>
                <Th right>
                  <SortLink label="Engagement" k="engagement" actual={sortKey} qs={qs} />
                </Th>
                <Th right>
                  <SortLink label="ER" k="er" actual={sortKey} qs={qs} />
                </Th>
                <Th right>
                  <SortLink label="EMV" k="emv" actual={sortKey} qs={qs} />
                </Th>
                <Th>Señal</Th>
              </tr>
            </thead>
            <tbody>
              {ordenados.map((p) => (
                <tr key={`${p.plataforma}-${p.post_id}`} className="group" style={{ background: "var(--surface)" }}>
                  <Td className="max-w-[280px]">
                    <a href={p.url ?? "#"} target="_blank" rel="noreferrer" className="block truncate font-medium hover:underline" style={{ color: "var(--text)" }}>
                      {p.caption || "Sin caption"}
                    </a>
                    <span className="font-mono-data mt-0.5 block text-[0.72rem]" style={{ color: "var(--text-faint)" }}>
                      {fmtFecha(p.fecha_publicacion)} · {p.tipo_contenido ?? "—"}
                      {p.pinned && " · fijado"}
                    </span>
                  </Td>
                  <Td>
                    <Link href={`/app/talentos/${p.concursante_id}`} className="flex items-center gap-2.5 hover:opacity-80">
                      <AvatarFoto nombre={p.username} src={p.avatar_autor} concursanteId={p.concursante_id} plataforma={p.plataforma} size={30} />
                      <span className="min-w-0">
                        <span className="block max-w-[130px] truncate text-[0.85rem]">@{p.username}</span>
                        <PlatChip plataforma={p.plataforma} />
                      </span>
                    </Link>
                  </Td>
                  <Td>
                    <TierBadge tier={p.tier_autor} />
                  </Td>
                  <Td right>
                    <ScoreBadge score={p.score} />
                  </Td>
                  <Td right>
                    <Mono>{fmt(p.likes)}</Mono>
                  </Td>
                  <Td right>
                    <Mono>{fmt(p.comentarios)}</Mono>
                  </Td>
                  <Td right>
                    <Mono>{p.views !== null ? fmt(p.views) : "—"}</Mono>
                  </Td>
                  <Td right>
                    <Mono strong>{fmt(p.engagement)}</Mono>
                  </Td>
                  <Td right>
                    <Mono>{fmtPct(p.er_followers_pct, 1)}</Mono>
                  </Td>
                  <Td right>
                    <Mono>{fmtUSD(p.emv_usd)}</Mono>
                  </Td>
                  <Td>
                    <DesempenoBadge categoria={p.desempeno_categoria} />
                  </Td>
                </tr>
              ))}
              {ordenados.length === 0 && (
                <tr>
                  <td colSpan={11} className="px-6 py-12 text-center text-sm" style={{ color: "var(--text-faint)" }}>
                    Sin resultados{params.q ? ` para "${params.q}"` : ""}.
                  </td>
                </tr>
              )}
            </tbody>
          </table>
        </div>
        <p className="mt-3 text-xs leading-relaxed" style={{ color: "var(--text-faint)" }}>
          Engagement = likes + comentarios + shares + saves cuando la plataforma los expone.
          Instagram no expone shares/saves públicamente — se muestran como no disponibles, nunca como cero.
          El Score se calcula sobre toda la campaña y no cambia al filtrar.
        </p>
      </section>
    </div>
  );
}

function Th({ children, right }: { children: React.ReactNode; right?: boolean }) {
  return (
    <th
      className={`font-mono-data border-b px-4 py-3.5 text-[0.64rem] font-medium tracking-[0.08em] whitespace-nowrap uppercase ${right ? "text-right" : "text-left"}`}
      style={{ color: "var(--text-faint)", background: "var(--surface-2)", borderColor: "var(--border)" }}
    >
      {children}
    </th>
  );
}

function Td({ children, right, className = "" }: { children: React.ReactNode; right?: boolean; className?: string }) {
  return (
    <td
      className={`border-b px-4 py-3.5 ${right ? "text-right" : ""} ${className}`}
      style={{ borderColor: "var(--border)" }}
    >
      {children}
    </td>
  );
}

function Mono({ children, strong }: { children: React.ReactNode; strong?: boolean }) {
  return (
    <span className="font-mono-data text-[0.84rem]" style={{ color: strong ? "var(--ink)" : "var(--text-dim)", fontWeight: strong ? 500 : 400 }}>
      {children}
    </span>
  );
}

function SortLink({
  label,
  k,
  actual,
  qs,
}: {
  label: string;
  k: string;
  actual: string;
  qs: (e: Record<string, string>) => string;
}) {
  const activo = actual === k;
  return (
    <Link href={`/app/resumen${qs({ sort: k })}#contenidos`} className="inline-flex items-center gap-1 hover:underline" style={{ color: activo ? "var(--cobalto)" : undefined }}>
      {label}
      {activo && "↓"}
    </Link>
  );
}
