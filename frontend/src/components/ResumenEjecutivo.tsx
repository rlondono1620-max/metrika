"use client";

/* Resumen ejecutivo: la capa de inteligencia de Metrika redacta la lectura
   de la campaña usando SOLO las cifras reales ya calculadas (nunca inventa).
   Se genera a demanda y queda guardado con la campaña. */

import { useRouter } from "next/navigation";
import { useState } from "react";

export function ResumenEjecutivo({
  campaignId,
  resumen,
  generadoEn,
}: {
  campaignId: number;
  resumen: string | null;
  generadoEn: string | null;
}) {
  const router = useRouter();
  const [estado, setEstado] = useState<"idle" | "generando" | "error">("idle");
  const [error, setError] = useState<string | null>(null);

  async function generar() {
    setEstado("generando");
    setError(null);
    const res = await fetch(`/api/proxy/campaigns/${campaignId}/executive-summary`, {
      method: "POST",
    }).catch(() => null);
    const json = await res?.json().catch(() => null);
    if (!res || !res.ok) {
      setEstado("error");
      setError(json?.error?.message ?? "No se pudo generar el resumen — intenta de nuevo");
      return;
    }
    setEstado("idle");
    router.refresh();
  }

  return (
    <div
      className="card relative overflow-hidden p-6"
      style={{ boxShadow: "var(--shadow-card)" }}
    >
      <div
        className="absolute inset-x-0 top-0 h-0.5"
        style={{ background: "linear-gradient(90deg, var(--cobalto), transparent)" }}
      />
      <div className="flex flex-wrap items-start justify-between gap-3">
        <div className="flex items-center gap-2.5">
          <svg viewBox="0 0 24 24" className="h-4.5 w-4.5" fill="none" stroke="var(--cobalto)" strokeWidth={1.8} strokeLinecap="round" strokeLinejoin="round">
            <path d="M12 3 l1.9 5.1 L19 10 l-5.1 1.9 L12 17 l-1.9-5.1 L5 10 l5.1-1.9 Z M19 15 l.9 2.4 L22.3 18.3 l-2.4.9 L19 21.6 l-.9-2.4 L15.7 18.3 l2.4-.9 Z" />
          </svg>
          <h3 className="font-display text-sm font-bold" style={{ color: "var(--ink)" }}>
            Resumen ejecutivo
          </h3>
          {generadoEn && (
            <span className="font-mono-data text-[0.66rem]" style={{ color: "var(--text-faint)" }}>
              {new Date(generadoEn).toLocaleString("es-CO", { day: "numeric", month: "short", hour: "2-digit", minute: "2-digit" })}
            </span>
          )}
        </div>
        <button
          onClick={generar}
          disabled={estado === "generando"}
          className="btn-ghost !px-4 !py-1.5 text-xs disabled:opacity-60"
        >
          {estado === "generando" ? "Redactando…" : resumen ? "Regenerar" : "Generar con IA"}
        </button>
      </div>

      {resumen ? (
        <p className="mt-3 text-[0.92rem] leading-relaxed" style={{ color: "var(--text)" }}>
          {resumen}
        </p>
      ) : (
        <p className="mt-3 text-sm" style={{ color: "var(--text-dim)" }}>
          La inteligencia de Metrika redacta la lectura de tu campaña — solo con
          las cifras reales del reporte, lista para pegar en un correo o comité.
        </p>
      )}
      {error && (
        <p className="mt-2 text-xs" style={{ color: "var(--alerta)" }}>
          {error}
        </p>
      )}
    </div>
  );
}
