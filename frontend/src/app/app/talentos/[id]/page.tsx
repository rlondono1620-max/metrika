import Link from "next/link";
import { notFound, redirect } from "next/navigation";

import { AvatarFoto } from "@/components/AvatarFoto";
import { ContentGallery } from "@/components/ContentGallery";
import { PlatChip, ScoreBadge, SectionHeader, StatTile, TierBadge } from "@/components/ui";
import { getCampaigns, getContent, getTalentsByTier } from "@/lib/api";
import { getSessionToken } from "@/lib/auth";
import { fmt, fmtPct, fmtUSD } from "@/lib/format";

export const metadata = { title: "Reporte de talento — Metrika" };

export default async function TalentoDetallePage({ params }: { params: Promise<{ id: string }> }) {
  const token = await getSessionToken();
  if (!token) redirect("/login");

  const { id } = await params;
  const concursanteId = Number(id);
  if (Number.isNaN(concursanteId)) notFound();

  const campanias = await getCampaigns(token);
  if (campanias.length === 0) redirect("/app/nueva");
  const campania = campanias[0];

  const [grupos, posts] = await Promise.all([
    getTalentsByTier(token, campania.id),
    getContent(token, campania.id, { talent: String(concursanteId) }),
  ]);

  const talento = grupos.flatMap((g) => g.talentos).find((t) => t.concursante_id === concursanteId);
  if (!talento) notFound();

  const ordenados = [...posts].sort((a, b) => (b.score ?? -1) - (a.score ?? -1));
  const engagementCampania = grupos
    .flatMap((g) => g.talentos)
    .reduce((s, t) => s + t.engagement, 0);
  const sov = engagementCampania > 0 ? (talento.engagement / engagementCampania) * 100 : 0;

  return (
    <div className="px-6 py-8 md:px-10">
      <Link href="/app/talentos" className="text-sm font-medium" style={{ color: "var(--cobalto)" }}>
        ← Pirámide de talentos
      </Link>

      <div className="mt-4 mb-8 flex flex-wrap items-center gap-5">
        <AvatarFoto nombre={talento.username} src={talento.avatar_url} concursanteId={talento.concursante_id} plataforma={talento.plataforma} size={64} />
        <div className="min-w-0 flex-1">
          <div className="flex items-center gap-2">
            <h1 className="font-display text-2xl font-bold tracking-tight" style={{ color: "var(--ink)" }}>
              @{talento.username}
            </h1>
            {talento.verificado && (
              <svg viewBox="0 0 24 24" className="h-5 w-5 shrink-0" fill="var(--cobalto)" aria-label="verificado">
                <path d="M12 2 L14.6 4.6 L18.2 4.2 L19 7.8 L22 10 L20 13 L21 16.6 L17.6 17.8 L16 21 L12 19.6 L8 21 L6.4 17.8 L3 16.6 L4 13 L2 10 L5 7.8 L5.8 4.2 L9.4 4.6 Z M10.8 14.6 L8.4 12.2 L9.5 11.1 L10.8 12.4 L14.5 8.7 L15.6 9.8 Z" />
              </svg>
            )}
          </div>
          <div className="mt-1.5 flex flex-wrap items-center gap-2.5">
            <PlatChip plataforma={talento.plataforma} />
            <TierBadge tier={talento.tier} />
            <span className="font-mono-data text-xs" style={{ color: "var(--text-faint)" }}>
              {talento.seguidores !== null ? `${fmt(talento.seguidores)} seguidores` : "seguidores —"}
            </span>
            {talento.seguidores_delta !== null && (
              <span
                className="font-mono-data rounded-full px-2 py-0.5 text-[0.68rem] font-medium"
                style={
                  talento.seguidores_delta >= 0
                    ? { background: "rgba(13,150,104,0.1)", color: "var(--alza)" }
                    : { background: "rgba(229,72,77,0.08)", color: "var(--alerta)" }
                }
              >
                {talento.seguidores_delta >= 0 ? "▲ +" : "▼ "}
                {fmt(talento.seguidores_delta)} desde el inicio
                {talento.crecimiento_pct !== null ? ` (${talento.crecimiento_pct >= 0 ? "+" : ""}${talento.crecimiento_pct}%)` : ""}
              </span>
            )}
          </div>
          {talento.bio && (
            <p className="mt-2 max-w-xl text-[0.82rem] leading-snug" style={{ color: "var(--text-dim)" }}>
              {talento.bio}
            </p>
          )}
          {(talento.siguiendo !== null || talento.videos_perfil !== null || talento.likes_perfil !== null) && (
            <p className="font-mono-data mt-2 text-[0.72rem]" style={{ color: "var(--text-faint)" }}>
              {[
                talento.siguiendo !== null ? `sigue a ${fmt(talento.siguiendo)}` : null,
                talento.videos_perfil !== null ? `${fmt(talento.videos_perfil)} publicaciones en el perfil` : null,
                talento.likes_perfil !== null ? `${fmt(talento.likes_perfil)} likes históricos del perfil` : null,
              ]
                .filter(Boolean)
                .join(" · ")}
            </p>
          )}
        </div>
        <div className="flex items-center gap-6 text-right">
          <div>
            <div className="font-mono-data text-[0.62rem] tracking-[0.1em] uppercase" style={{ color: "var(--text-faint)" }}>
              EMV generado
            </div>
            <div className="font-mono-data mt-1 text-lg font-medium" style={{ color: "var(--ink)" }}>
              {fmtUSD(talento.emv_usd)}
            </div>
          </div>
          <div>
            <div className="font-mono-data text-[0.62rem] tracking-[0.1em] uppercase" style={{ color: "var(--text-faint)" }}>
              Score Metrika
            </div>
            <div className="mt-1">
              <ScoreBadge score={talento.score} />
            </div>
          </div>
        </div>
      </div>

      <div
        className="grid grid-cols-2 gap-px overflow-hidden rounded-2xl border md:grid-cols-3 xl:grid-cols-6"
        style={{ background: "var(--border)", borderColor: "var(--border)" }}
      >
        <StatTile
          label="Contenidos"
          value={String(talento.posts)}
          sub={talento.engagement_promedio !== null ? `~${fmt(talento.engagement_promedio)} eng. por contenido` : "en esta campaña"}
        />
        <StatTile label="Engagement" value={fmt(talento.engagement)} sub="interacciones totales" />
        <StatTile
          label="Views"
          value={talento.views > 0 ? fmt(talento.views) : "—"}
          sub={talento.views_promedio !== null ? `~${fmt(talento.views_promedio)} por contenido` : "la plataforma no las expone"}
          pending={talento.views === 0}
        />
        <StatTile
          label="ER sobre followers"
          value={fmtPct(talento.er_followers_pct)}
          sub={talento.er_followers_pct !== null ? "promedio por contenido" : "requiere seguidores conocidos"}
          pending={talento.er_followers_pct === null}
        />
        <StatTile
          label="ER sobre views"
          value={fmtPct(talento.er_views_pct)}
          sub={talento.er_views_pct !== null ? "interacción por reproducción" : "requiere views conocidas"}
          pending={talento.er_views_pct === null}
        />
        <StatTile label="Share of voice" value={`${sov.toFixed(1)}%`} sub="de la conversación de campaña" />
      </div>

      <section className="mt-10">
        <SectionHeader
          eyebrow="Contenidos"
          title={`${ordenados.length} publicaciones — reproducibles`}
        />
        {ordenados.length > 0 ? (
          <ContentGallery posts={ordenados} />
        ) : (
          <p className="card p-8 text-center text-sm" style={{ color: "var(--text-faint)" }}>
            Este talento aún no tiene contenido en la ventana de campaña.
          </p>
        )}
      </section>
    </div>
  );
}
