import Link from "next/link";
import { redirect } from "next/navigation";

import { getCampaigns } from "@/lib/api";
import { getSessionToken } from "@/lib/auth";

export const metadata = { title: "Mis campañas — Metrika" };

const ESTADO_UI: Record<string, { label: string; color: string; bg: string }> = {
  activa: { label: "Activa", color: "var(--alza)", bg: "rgba(13,150,104,0.1)" },
  borrador: { label: "Borrador", color: "var(--text-dim)", bg: "var(--surface-2)" },
  cerrada: { label: "Cerrada", color: "var(--text-faint)", bg: "var(--surface-2)" },
};

function fmtFecha(iso: string | null): string {
  if (!iso) return "sin fecha de fin";
  return new Date(iso + "T00:00:00").toLocaleDateString("es-CO", {
    day: "numeric",
    month: "short",
    year: "numeric",
  });
}

export default async function CampaniasPage() {
  const token = await getSessionToken();
  if (!token) redirect("/login");

  const campanias = await getCampaigns(token);

  return (
    <div className="px-6 py-8 md:px-10">
      <div className="mb-8 flex flex-wrap items-center justify-between gap-4">
        <div>
          <div className="font-mono-data text-[0.66rem] tracking-[0.12em] uppercase" style={{ color: "var(--text-faint)" }}>
            Espacio de trabajo
          </div>
          <h1 className="font-display mt-1 text-2xl font-bold tracking-tight" style={{ color: "var(--ink)" }}>
            Mis campañas
          </h1>
        </div>
        <Link href="/app/nueva" className="btn-primary !px-5 !py-2.5 text-sm">
          <svg viewBox="0 0 24 24" className="h-4 w-4" fill="none" stroke="currentColor" strokeWidth={2} strokeLinecap="round">
            <path d="M12 5 v14 M5 12 h14" />
          </svg>
          Crear campaña
        </Link>
      </div>

      {campanias.length === 0 ? (
        <div className="card mx-auto max-w-lg p-12 text-center" style={{ boxShadow: "var(--shadow-float)" }}>
          <div
            className="mx-auto mb-5 flex h-14 w-14 items-center justify-center rounded-2xl"
            style={{ background: "var(--cobalto-soft)" }}
          >
            <svg viewBox="0 0 24 24" className="h-7 w-7" fill="none" stroke="var(--cobalto)" strokeWidth={1.8} strokeLinecap="round">
              <path d="M4 19 L4 12 M10 19 L10 7 M16 19 L16 10 M21 19 L21 4" />
            </svg>
          </div>
          <h2 className="font-display text-lg font-bold" style={{ color: "var(--ink)" }}>
            Crea tu primera campaña
          </h2>
          <p className="mx-auto mt-2 max-w-sm text-sm leading-relaxed" style={{ color: "var(--text-dim)" }}>
            Define el nombre, agrega los @ de tus talentos y los # oficiales.
            Metrika recolectará el contenido automáticamente y armará tu reporte.
          </p>
          <Link href="/app/nueva" className="btn-primary mt-6 inline-flex !px-6 !py-3 text-sm">
            Crear campaña
          </Link>
        </div>
      ) : (
        <div className="grid gap-5 md:grid-cols-2 xl:grid-cols-3">
          {campanias.map((c) => {
            const estado = ESTADO_UI[c.estado] ?? ESTADO_UI.borrador;
            return (
              <Link
                key={c.id}
                href={`/app/resumen?c=${c.id}`}
                className="card block p-6 transition hover:-translate-y-0.5"
                style={{ boxShadow: "var(--shadow-card)" }}
              >
                <div className="flex items-start justify-between gap-3">
                  <h2 className="font-display min-w-0 truncate text-lg font-bold" style={{ color: "var(--ink)" }}>
                    {c.nombre}
                  </h2>
                  <span
                    className="font-mono-data shrink-0 rounded-full px-2.5 py-1 text-[0.66rem] tracking-wide uppercase"
                    style={{ color: estado.color, background: estado.bg }}
                  >
                    {estado.label}
                  </span>
                </div>
                <p className="font-mono-data mt-2 text-xs" style={{ color: "var(--text-faint)" }}>
                  {fmtFecha(c.fecha_inicio)} → {fmtFecha(c.fecha_fin)}
                </p>
                <div className="mt-5 flex items-center justify-between border-t pt-4" style={{ borderColor: "var(--border)" }}>
                  <span className="text-xs" style={{ color: "var(--text-dim)" }}>
                    {c.presupuesto_usd !== null
                      ? `Inversión: USD ${c.presupuesto_usd.toLocaleString("es-CO")}`
                      : "Inversión sin registrar"}
                  </span>
                  <span className="text-sm font-medium" style={{ color: "var(--cobalto)" }}>
                    Abrir →
                  </span>
                </div>
              </Link>
            );
          })}
        </div>
      )}
    </div>
  );
}
