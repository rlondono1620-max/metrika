"use client";

/* Gráfica dinámica: barras horizontales cuya medida se cambia con un
   selector (engagement, views, audiencia, EMV, contenidos) — pedido
   explícito del mega-reporte. Specs dataviz: una sola medida a la vez
   (nunca dos ejes), barras finas, labels en tinta. */

import { useState } from "react";

import { fmt, fmtUSD } from "@/lib/format";

export type Medida = "engagement" | "views" | "audiencia" | "emv_usd" | "posts";

const MEDIDAS: { key: Medida; label: string }[] = [
  { key: "engagement", label: "Engagement" },
  { key: "views", label: "Views" },
  { key: "audiencia", label: "Audiencia" },
  { key: "emv_usd", label: "EMV" },
  { key: "posts", label: "Contenidos" },
];

export type FilaDinamica = {
  label: string;
  sub?: string;
  color?: string; // color de serie (solo cuando la fila ES una identidad, ej. plataforma)
  valores: Partial<Record<Medida, number>>;
};

export function DynamicBreakdown({
  data,
  medidasDisponibles = ["engagement", "views", "audiencia", "emv_usd", "posts"],
  medidaInicial = "engagement",
}: {
  data: FilaDinamica[];
  medidasDisponibles?: Medida[];
  medidaInicial?: Medida;
}) {
  const [medida, setMedida] = useState<Medida>(medidaInicial);
  const valores = data.map((d) => d.valores[medida] ?? 0);
  const max = Math.max(...valores, 1);
  const formatear = medida === "emv_usd" ? fmtUSD : fmt;

  return (
    <div>
      <div className="mb-4 flex flex-wrap gap-1.5">
        {MEDIDAS.filter((m) => medidasDisponibles.includes(m.key)).map((m) => (
          <button
            key={m.key}
            onClick={() => setMedida(m.key)}
            className="rounded-full border px-3 py-1.5 text-xs font-medium transition"
            style={
              medida === m.key
                ? { borderColor: "var(--cobalto)", background: "var(--cobalto-soft)", color: "var(--cobalto)" }
                : { borderColor: "var(--border-strong)", color: "var(--text-dim)" }
            }
          >
            {m.label}
          </button>
        ))}
      </div>

      <div className="space-y-3.5">
        {data.map((d, i) => {
          const valor = d.valores[medida] ?? 0;
          return (
            <div key={d.label}>
              <div className="mb-1 flex items-baseline justify-between gap-3">
                <span className="inline-flex items-center gap-2 text-[0.82rem]" style={{ color: "var(--text-dim)" }}>
                  {d.color && <span className="h-2 w-2 rounded-full" style={{ background: d.color }} />}
                  {d.label}
                  {d.sub && (
                    <span className="text-[0.7rem]" style={{ color: "var(--text-faint)" }}>
                      {d.sub}
                    </span>
                  )}
                </span>
                <span className="font-mono-data text-[0.82rem] font-medium" style={{ color: "var(--ink)" }}>
                  {formatear(valor)}
                </span>
              </div>
              <div className="h-2 overflow-hidden rounded-full" style={{ background: "var(--surface-2)" }}>
                <div
                  className="h-full rounded-full transition-all duration-300"
                  style={{
                    width: `${Math.max((valor / max) * 100, valor > 0 ? 2 : 0)}%`,
                    background: d.color ?? "var(--cobalto)",
                  }}
                />
              </div>
            </div>
          );
        })}
      </div>
    </div>
  );
}
