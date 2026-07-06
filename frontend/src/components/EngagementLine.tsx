"use client";

/* Serie de tiempo de engagement — línea 2px Cobalto con área al 8%, puntos
   solo en hover, crosshair + tooltip (specs dataviz: hover layer por defecto,
   grid recesivo, texto en tinta). */

import { useMemo, useRef, useState } from "react";

import { fmt, fmtFecha } from "@/lib/format";

type Punto = { fecha: string; engagement_total: number; posts: number };

const W = 720;
const H = 220;
const PAD = { top: 16, right: 16, bottom: 28, left: 44 };

export function EngagementLine({ data }: { data: Punto[] }) {
  const ref = useRef<SVGSVGElement>(null);
  const [hover, setHover] = useState<number | null>(null);

  const { puntos, maxY, ticksY } = useMemo(() => {
    const maxY = Math.max(...data.map((d) => d.engagement_total), 1);
    const innerW = W - PAD.left - PAD.right;
    const innerH = H - PAD.top - PAD.bottom;
    const puntos = data.map((d, i) => ({
      ...d,
      x: PAD.left + (data.length === 1 ? innerW / 2 : (i / (data.length - 1)) * innerW),
      y: PAD.top + innerH - (d.engagement_total / maxY) * innerH,
    }));
    const ticksY = [0, 0.5, 1].map((f) => ({
      y: PAD.top + innerH - f * innerH,
      valor: maxY * f,
    }));
    return { puntos, maxY, ticksY };
  }, [data]);

  if (data.length === 0) {
    return (
      <p className="py-10 text-center text-sm" style={{ color: "var(--text-faint)" }}>
        Sin datos en el periodo.
      </p>
    );
  }

  const linePath = puntos.map((p, i) => `${i === 0 ? "M" : "L"}${p.x},${p.y}`).join(" ");
  const areaPath = `${linePath} L${puntos[puntos.length - 1].x},${H - PAD.bottom} L${puntos[0].x},${H - PAD.bottom} Z`;
  const activo = hover !== null ? puntos[hover] : null;

  function onMove(e: React.MouseEvent<SVGSVGElement>) {
    const rect = ref.current?.getBoundingClientRect();
    if (!rect) return;
    const x = ((e.clientX - rect.left) / rect.width) * W;
    let mejor = 0;
    let dist = Infinity;
    puntos.forEach((p, i) => {
      const d = Math.abs(p.x - x);
      if (d < dist) {
        dist = d;
        mejor = i;
      }
    });
    setHover(mejor);
  }

  return (
    <div className="relative">
      <svg
        ref={ref}
        viewBox={`0 0 ${W} ${H}`}
        className="w-full"
        onMouseMove={onMove}
        onMouseLeave={() => setHover(null)}
      >
        {/* Grid recesivo */}
        {ticksY.map((t) => (
          <g key={t.y}>
            <line x1={PAD.left} x2={W - PAD.right} y1={t.y} y2={t.y} stroke="var(--border)" strokeWidth={1} />
            <text x={PAD.left - 8} y={t.y + 3.5} textAnchor="end" fontSize={10} fill="var(--text-faint)" className="font-mono-data">
              {fmt(t.valor)}
            </text>
          </g>
        ))}

        {/* Área + línea */}
        <path d={areaPath} fill="var(--cobalto)" opacity={0.08} />
        <path d={linePath} fill="none" stroke="var(--cobalto)" strokeWidth={2} strokeLinejoin="round" strokeLinecap="round" />

        {/* Crosshair + punto activo (anillo blanco de 2px sobre la marca) */}
        {activo && (
          <g>
            <line x1={activo.x} x2={activo.x} y1={PAD.top} y2={H - PAD.bottom} stroke="var(--border-strong)" strokeWidth={1} strokeDasharray="3 3" />
            <circle cx={activo.x} cy={activo.y} r={5.5} fill="var(--cobalto)" stroke="var(--surface)" strokeWidth={2} />
          </g>
        )}

        {/* Eje X: primera, media y última fecha */}
        {[0, Math.floor((puntos.length - 1) / 2), puntos.length - 1]
          .filter((v, i, a) => a.indexOf(v) === i)
          .map((i) => (
            <text key={i} x={puntos[i].x} y={H - 8} textAnchor="middle" fontSize={10} fill="var(--text-faint)" className="font-mono-data">
              {fmtFecha(puntos[i].fecha)}
            </text>
          ))}
      </svg>

      {activo && (
        <div
          className="pointer-events-none absolute z-10 -translate-x-1/2 rounded-lg border px-3 py-2 text-xs shadow-lg"
          style={{
            left: `${(activo.x / W) * 100}%`,
            top: 0,
            background: "var(--surface)",
            borderColor: "var(--border-strong)",
          }}
        >
          <div className="font-mono-data" style={{ color: "var(--text-faint)" }}>
            {fmtFecha(activo.fecha)}
          </div>
          <div className="font-mono-data mt-0.5 font-medium" style={{ color: "var(--ink)" }}>
            {fmt(activo.engagement_total)} interacciones
          </div>
          <div style={{ color: "var(--text-dim)" }}>{activo.posts} contenidos</div>
        </div>
      )}
    </div>
  );
}
