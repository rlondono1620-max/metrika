import Link from "next/link";
import { notFound } from "next/navigation";

import { BrandMark, Wordmark } from "@/components/BrandMark";
import { AvatarFoto } from "@/components/AvatarFoto";
import { InsightCard, PlatChip, SectionHeader, StatTile } from "@/components/ui";
import { getSharedView } from "@/lib/api";
import { fmt, fmtFecha, fmtPct, fmtUSD } from "@/lib/format";

export const metadata = { title: "Reporte de campaña — Metrika" };

/* Vista pública para sponsors: token = credencial, solo lectura, nunca
   expone inversión ni ROI interno (regla docs/05). */

export default async function SharePage({ params }: { params: Promise<{ token: string }> }) {
  const { token } = await params;
  let data;
  try {
    data = await getSharedView(token);
  } catch {
    notFound();
  }

  const { campania_nombre, filtro, metrics, posts, insights } = data;
  const filtroLabel =
    filtro.tipo === "reglas" && filtro.reglas
      ? `${filtro.reglas.operador === "AND" ? "todos" : "cualquiera"} de: ${[
          ...filtro.reglas.hashtags.map((h) => `#${h}`),
          ...filtro.reglas.menciones.map((m) => `@${m}`),
        ].join(" · ")}`
      : filtro.tipo === "hashtag"
        ? `#${filtro.valor}`
        : filtro.tipo === "talento"
          ? `@${filtro.valor}`
          : "toda la campaña";

  return (
    <div className="min-h-screen" style={{ background: "var(--bg-soft)" }}>
      <header className="border-b" style={{ borderColor: "var(--border)", background: "var(--surface)" }}>
        <div className="mx-auto flex h-16 max-w-5xl items-center justify-between px-6">
          <span className="flex items-center gap-2.5">
            <BrandMark size={24} />
            <Wordmark size="text-lg" />
          </span>
          <span className="font-mono-data rounded-full border px-3 py-1.5 text-[0.68rem] tracking-wide uppercase" style={{ borderColor: "var(--border-strong)", color: "var(--text-dim)" }}>
            Reporte compartido · solo lectura
          </span>
        </div>
      </header>

      <main className="mx-auto max-w-5xl px-6 py-10">
        <div className="mb-8">
          <div className="font-mono-data text-[0.66rem] tracking-[0.12em] uppercase" style={{ color: "var(--text-faint)" }}>
            Campaña
          </div>
          <h1 className="font-display mt-1 text-2xl font-bold tracking-tight" style={{ color: "var(--ink)" }}>
            {campania_nombre}
          </h1>
          <p className="mt-1.5 text-sm" style={{ color: "var(--text-dim)" }}>
            Corte compartido: <strong style={{ color: "var(--cobalto)" }}>{filtroLabel}</strong>
          </p>
        </div>

        <div className="grid grid-cols-2 gap-px overflow-hidden rounded-2xl border md:grid-cols-4" style={{ background: "var(--border)", borderColor: "var(--border)" }}>
          <StatTile label="Contenidos" value={String(metrics.posts_analizados)} />
          <StatTile label="EMV generado" value={fmtUSD(metrics.emv_total_usd)} />
          <StatTile label="Engagement" value={fmt(metrics.engagement_total)} />
          <StatTile label="Views" value={fmt(metrics.views_totales)} />
        </div>

        {insights.length > 0 && (
          <section className="mt-10">
            <SectionHeader eyebrow="Inteligencia" title="Lo más relevante de este corte" />
            <div className="grid gap-4 md:grid-cols-2">
              {insights.slice(0, 4).map((i) => (
                <InsightCard key={i.titulo} titulo={i.titulo} detalle={i.detalle} categoria={i.categoria} />
              ))}
            </div>
          </section>
        )}

        <section className="mt-10">
          <SectionHeader eyebrow="Contenidos" title={`${posts.length} publicaciones en este corte`} />
          <div className="overflow-x-auto rounded-2xl border" style={{ borderColor: "var(--border)" }}>
            <table className="w-full min-w-[760px] border-collapse text-sm">
              <thead>
                <tr>
                  {["Contenido", "Talento", "Likes", "Views", "Engagement", "ER", "EMV"].map((h, i) => (
                    <th
                      key={h}
                      className={`font-mono-data border-b px-4 py-3.5 text-[0.64rem] font-medium tracking-[0.08em] uppercase ${i >= 2 ? "text-right" : "text-left"}`}
                      style={{ color: "var(--text-faint)", background: "var(--surface-2)", borderColor: "var(--border)" }}
                    >
                      {h}
                    </th>
                  ))}
                </tr>
              </thead>
              <tbody>
                {[...posts]
                  .sort((a, b) => b.engagement - a.engagement)
                  .map((p) => (
                    <tr key={`${p.plataforma}-${p.post_id}`} style={{ background: "var(--surface)" }}>
                      <td className="max-w-[280px] border-b px-4 py-3.5" style={{ borderColor: "var(--border)" }}>
                        <span className="block truncate font-medium">{p.caption || "Sin caption"}</span>
                        <span className="font-mono-data mt-0.5 block text-[0.72rem]" style={{ color: "var(--text-faint)" }}>
                          {fmtFecha(p.fecha_publicacion)}
                        </span>
                      </td>
                      <td className="border-b px-4 py-3.5" style={{ borderColor: "var(--border)" }}>
                        <span className="flex items-center gap-2.5">
                          <AvatarFoto nombre={p.username} src={p.avatar_autor} concursanteId={p.concursante_id} plataforma={p.plataforma} size={28} />
                          <span>
                            <span className="block max-w-[120px] truncate text-[0.84rem]">@{p.username}</span>
                            <PlatChip plataforma={p.plataforma} />
                          </span>
                        </span>
                      </td>
                      {[fmt(p.likes), p.views !== null ? fmt(p.views) : "—", fmt(p.engagement), fmtPct(p.er_followers_pct, 1), fmtUSD(p.emv_usd)].map(
                        (v, i) => (
                          <td key={i} className="font-mono-data border-b px-4 py-3.5 text-right text-[0.84rem]" style={{ borderColor: "var(--border)", color: "var(--text-dim)" }}>
                            {v}
                          </td>
                        ),
                      )}
                    </tr>
                  ))}
              </tbody>
            </table>
          </div>
        </section>

        <div className="mt-12 rounded-2xl border p-8 text-center" style={{ borderColor: "var(--border)", background: "var(--surface)" }}>
          <p className="font-display text-lg font-semibold" style={{ color: "var(--ink)" }}>
            ¿Quieres este nivel de visibilidad para tus campañas?
          </p>
          <Link href="/register" className="btn-primary mt-4 inline-flex !px-6 !py-2.5 text-sm">
            Conoce Metrika
          </Link>
        </div>
      </main>
    </div>
  );
}
