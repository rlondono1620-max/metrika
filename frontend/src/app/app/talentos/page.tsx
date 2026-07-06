import Link from "next/link";
import { redirect } from "next/navigation";

import { AvatarFoto } from "@/components/AvatarFoto";
import { PlatChip, ScoreBadge, SectionHeader } from "@/components/ui";
import { ApiError, getCampaigns, getTalentsByTier } from "@/lib/api";
import { getSessionToken } from "@/lib/auth";
import { fmt, fmtPct, fmtUSD } from "@/lib/format";

export const metadata = { title: "Talentos por tier — Metrika" };

export default async function TalentosPage({ searchParams }: { searchParams: Promise<{ c?: string }> }) {
  const token = await getSessionToken();
  if (!token) redirect("/login");

  const params = await searchParams;
  const campanias = await getCampaigns(token);
  if (campanias.length === 0) redirect("/app");
  const campania = params.c
    ? (campanias.find((x) => x.id === Number(params.c)) ?? campanias[0])
    : campanias[0];

  let grupos;
  try {
    grupos = await getTalentsByTier(token, campania.id);
  } catch (e) {
    if (e instanceof ApiError && e.status === 404) redirect("/app");
    throw e;
  }
  const totalTalentos = grupos.reduce((s, g) => s + g.talentos.length, 0);
  const conContenido = grupos.reduce((s, g) => s + g.talentos.filter((t) => t.posts > 0).length, 0);

  return (
    <div className="px-6 py-8 md:px-10">
      <div className="mb-8">
        <div className="font-mono-data text-[0.66rem] tracking-[0.12em] uppercase" style={{ color: "var(--text-faint)" }}>
          {campania.nombre}
        </div>
        <h1 className="font-display mt-1 text-2xl font-bold tracking-tight" style={{ color: "var(--ink)" }}>
          Pirámide de talentos
        </h1>
        <p className="mt-1.5 text-sm" style={{ color: "var(--text-dim)" }}>
          {totalTalentos} talentos clasificados por seguidores (metodología Traackr) ·{" "}
          {conContenido} ya publicaron contenido de campaña.
        </p>
      </div>

      <div className="space-y-10">
        {grupos.map((grupo) => {
          const activos = grupo.talentos.filter((t) => t.posts > 0).length;
          return (
            <section key={grupo.tier}>
              <SectionHeader
                eyebrow={grupo.rango}
                title={`${grupo.etiqueta} · ${grupo.talentos.length}`}
                right={
                  <span className="font-mono-data text-xs" style={{ color: "var(--text-faint)" }}>
                    {activos} con contenido
                  </span>
                }
              />
              <div className="grid gap-4 md:grid-cols-2 xl:grid-cols-3">
                {grupo.talentos.map((t) => (
                  <Link
                    key={`${t.plataforma}-${t.concursante_id}`}
                    href={`/app/talentos/${t.concursante_id}`}
                    className="card block p-5 transition hover:-translate-y-0.5"
                    style={{ boxShadow: "var(--shadow-card)" }}
                  >
                    <div className="flex items-center gap-3">
                      <AvatarFoto nombre={t.username} src={t.avatar_url} concursanteId={t.concursante_id} plataforma={t.plataforma} size={44} />
                      <div className="min-w-0 flex-1">
                        <div className="flex items-center gap-1.5">
                          <span className="truncate text-[0.92rem] font-semibold" style={{ color: "var(--ink)" }}>
                            @{t.username}
                          </span>
                          {t.verificado && (
                            <svg viewBox="0 0 24 24" className="h-3.5 w-3.5 shrink-0" fill="var(--cobalto)" aria-label="verificado">
                              <path d="M12 2 L14.6 4.6 L18.2 4.2 L19 7.8 L22 10 L20 13 L21 16.6 L17.6 17.8 L16 21 L12 19.6 L8 21 L6.4 17.8 L3 16.6 L4 13 L2 10 L5 7.8 L5.8 4.2 L9.4 4.6 Z M10.8 14.6 L8.4 12.2 L9.5 11.1 L10.8 12.4 L14.5 8.7 L15.6 9.8 Z" />
                            </svg>
                          )}
                        </div>
                        <div className="mt-0.5 flex items-center gap-2">
                          <PlatChip plataforma={t.plataforma} />
                          <span className="font-mono-data text-[0.7rem]" style={{ color: "var(--text-faint)" }}>
                            {t.seguidores !== null ? `${fmt(t.seguidores)} seguidores` : "seguidores —"}
                          </span>
                          {t.seguidores_delta !== null && (
                            <span
                              className="font-mono-data rounded-full px-1.5 py-0.5 text-[0.62rem] font-medium"
                              style={
                                t.seguidores_delta >= 0
                                  ? { background: "rgba(13,150,104,0.1)", color: "var(--alza)" }
                                  : { background: "rgba(229,72,77,0.08)", color: "var(--alerta)" }
                              }
                              title="Crecimiento desde el inicio del monitoreo"
                            >
                              {t.seguidores_delta >= 0 ? "+" : ""}
                              {fmt(t.seguidores_delta)}
                              {t.crecimiento_pct !== null ? ` · ${t.crecimiento_pct >= 0 ? "+" : ""}${t.crecimiento_pct}%` : ""}
                            </span>
                          )}
                        </div>
                      </div>
                      <span className="flex flex-col items-end gap-1">
                        {t.posts > 0 && <ScoreBadge score={t.score} />}
                        {t.entregables_meta !== null && (
                          <span
                            className="font-mono-data rounded-full px-2 py-0.5 text-[0.62rem] font-medium"
                            style={
                              (t.cumplimiento_pct ?? 0) >= 100
                                ? { background: "rgba(13,150,104,0.1)", color: "var(--alza)" }
                                : (t.cumplimiento_pct ?? 0) >= 50
                                  ? { background: "var(--cobalto-soft)", color: "var(--cobalto)" }
                                  : { background: "rgba(229,72,77,0.08)", color: "var(--alerta)" }
                            }
                            title="Entregables: contenidos publicados vs comprometidos"
                          >
                            {Math.min(t.posts, t.entregables_meta) === t.entregables_meta ? "✓ " : ""}
                            {t.posts}/{t.entregables_meta} entregados
                          </span>
                        )}
                      </span>
                    </div>

                    {t.bio && (
                      <p className="mt-3 line-clamp-2 text-[0.78rem] leading-snug" style={{ color: "var(--text-dim)" }}>
                        {t.bio}
                      </p>
                    )}

                    {t.posts > 0 ? (
                      <div className="mt-4 grid grid-cols-3 gap-x-2 gap-y-3 border-t pt-4" style={{ borderColor: "var(--border)" }}>
                        <Mini label="Posts" value={String(t.posts)} />
                        <Mini label="Eng. total" value={fmt(t.engagement)} />
                        <Mini label="Eng. prom." value={t.engagement_promedio !== null ? fmt(t.engagement_promedio) : "—"} />
                        <Mini label="Views prom." value={t.views_promedio !== null ? fmt(t.views_promedio) : "—"} />
                        <Mini label="ER followers" value={fmtPct(t.er_followers_pct, 1)} />
                        <Mini label="ER views" value={fmtPct(t.er_views_pct, 1)} />
                      </div>
                    ) : (
                      <p className="mt-4 border-t pt-4 text-xs" style={{ borderColor: "var(--border)", color: "var(--text-faint)" }}>
                        Sin contenido de campaña todavía.
                      </p>
                    )}
                    {t.posts > 0 && (
                      <div className="mt-3 flex items-center justify-between border-t pt-3" style={{ borderColor: "var(--border)" }}>
                        <span className="font-mono-data text-[0.66rem] uppercase tracking-[0.08em]" style={{ color: "var(--text-faint)" }}>
                          EMV generado
                        </span>
                        <span className="font-mono-data text-[0.84rem] font-medium" style={{ color: "var(--ink)" }}>
                          {fmtUSD(t.emv_usd)}
                        </span>
                      </div>
                    )}
                  </Link>
                ))}
              </div>
            </section>
          );
        })}
      </div>
    </div>
  );
}

function Mini({ label, value }: { label: string; value: string }) {
  return (
    <div>
      <div className="font-mono-data text-[0.6rem] tracking-[0.08em] uppercase" style={{ color: "var(--text-faint)" }}>
        {label}
      </div>
      <div className="font-mono-data mt-0.5 truncate text-[0.86rem] font-medium" style={{ color: "var(--ink)" }}>
        {value}
      </div>
    </div>
  );
}
