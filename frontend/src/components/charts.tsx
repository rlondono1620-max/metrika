/* Gráficas SVG server-safe (sin estado). Specs dataviz: barras finas con
   extremo redondeado, gap de 2px contra la superficie, labels directos en
   tinta (nunca en el color de la serie), grid recesivo. */

import { fmt } from "@/lib/format";

export function HBars({
  data,
  maxWidth = 100,
}: {
  data: { label: string; value: number; sub?: string }[];
  maxWidth?: number;
}) {
  const max = Math.max(...data.map((d) => d.value), 1);
  return (
    <div className="space-y-3.5">
      {data.map((d) => (
        <div key={d.label}>
          <div className="mb-1 flex items-baseline justify-between gap-3">
            <span className="text-[0.82rem]" style={{ color: "var(--text-dim)" }}>
              {d.label}
              {d.sub && (
                <span className="ml-1.5 text-[0.7rem]" style={{ color: "var(--text-faint)" }}>
                  {d.sub}
                </span>
              )}
            </span>
            <span className="font-mono-data text-[0.82rem] font-medium" style={{ color: "var(--ink)" }}>
              {fmt(d.value)}
            </span>
          </div>
          <div className="h-2 overflow-hidden rounded-full" style={{ background: "var(--surface-2)" }}>
            <div
              className="h-full rounded-full"
              style={{
                width: `${Math.max((d.value / max) * maxWidth, d.value > 0 ? 2 : 0)}%`,
                background: "var(--cobalto)",
              }}
            />
          </div>
        </div>
      ))}
    </div>
  );
}
