"use client";

/* "¿Cómo se calcula?" — transparencia total del Score Metrika: la
   metodología completa, auditable, en lenguaje de negocio. */

import { useState } from "react";

export function ScoreInfo() {
  const [abierto, setAbierto] = useState(false);

  return (
    <>
      <button
        onClick={() => setAbierto(true)}
        className="inline-flex items-center gap-1.5 text-xs font-medium transition hover:opacity-75"
        style={{ color: "var(--cobalto)" }}
      >
        <svg viewBox="0 0 24 24" className="h-3.5 w-3.5" fill="none" stroke="currentColor" strokeWidth={2} strokeLinecap="round">
          <circle cx="12" cy="12" r="9" />
          <path d="M12 11 v5 M12 8 v.01" />
        </svg>
        ¿Cómo se calcula?
      </button>

      {abierto && (
        <div
          className="fixed inset-0 z-50 flex items-center justify-center p-4"
          style={{ background: "rgba(15,18,23,0.55)", backdropFilter: "blur(6px)" }}
          onClick={() => setAbierto(false)}
        >
          <div
            className="card max-h-[88vh] w-full max-w-2xl overflow-y-auto p-8"
            style={{ boxShadow: "var(--shadow-float)" }}
            onClick={(e) => e.stopPropagation()}
          >
            <div className="flex items-start justify-between gap-4">
              <div>
                <div className="font-mono-data text-[0.66rem] tracking-[0.12em] uppercase" style={{ color: "var(--cobalto)" }}>
                  Metodología auditable
                </div>
                <h3 className="font-display mt-1 text-xl font-bold" style={{ color: "var(--ink)" }}>
                  Así se calcula el Score Metrika
                </h3>
              </div>
              <button onClick={() => setAbierto(false)} className="text-sm hover:opacity-70" style={{ color: "var(--text-faint)" }}>
                ✕
              </button>
            </div>

            <div className="mt-6 space-y-5 text-[0.88rem] leading-relaxed" style={{ color: "var(--text-dim)" }}>
              <Paso n="1" titulo="Solo datos reales de las plataformas">
                Cada contenido entra con sus métricas verificables: likes, comentarios,
                shares, saves, views y los seguidores del creador al momento de publicar.
                Lo que una plataforma no expone se excluye del cálculo — nunca se rellena con ceros.
              </Paso>
              <Paso n="2" titulo="Normalización por percentiles, dentro de la campaña">
                Cada métrica se convierte a un percentil 0–100 comparando contra los demás
                contenidos de la misma campaña. Así un creador nano y uno mega compiten en
                igualdad: importa qué tan bien rindes frente al grupo, no el tamaño de partida.
              </Paso>
              <Paso n="3" titulo="Score de contenido — pesos fijos y públicos">
                <Formula items={[["Engagement", "40%"], ["Views", "30%"], ["ER sobre followers", "30%"]]} />
                Si una métrica no existe para ese contenido (p. ej. views en una foto), su peso
                se redistribuye proporcionalmente entre las demás — el contenido no se castiga
                por lo que su plataforma no publica.
              </Paso>
              <Paso n="4" titulo="Score de talento — calidad sobre volumen">
                <Formula
                  items={[
                    ["Calidad (score medio de sus contenidos)", "50%"],
                    ["Share of voice (peso en la conversación)", "25%"],
                    ["Eficiencia (ER sobre followers)", "15%"],
                    ["Volumen (constancia publicando)", "10%"],
                  ]}
                />
                Publicar mucho suma poco si el contenido no rinde: la calidad manda. La audiencia
                decide con sus interacciones — exactamente la mecánica de un reality por etapas.
              </Paso>
              <Paso n="5" titulo="Auditable de punta a punta">
                Cada número del ranking puede rastrearse hasta el post original en la plataforma
                (link directo en la tabla de contenidos). El Score se recalcula con cada
                actualización de datos y nunca se edita a mano.
              </Paso>
            </div>
          </div>
        </div>
      )}
    </>
  );
}

function Paso({ n, titulo, children }: { n: string; titulo: string; children: React.ReactNode }) {
  return (
    <div className="flex gap-4">
      <span
        className="font-mono-data flex h-7 w-7 shrink-0 items-center justify-center rounded-full text-xs font-medium"
        style={{ background: "var(--cobalto-soft)", color: "var(--cobalto)" }}
      >
        {n}
      </span>
      <div className="min-w-0">
        <div className="font-semibold" style={{ color: "var(--ink)" }}>{titulo}</div>
        <div className="mt-1">{children}</div>
      </div>
    </div>
  );
}

function Formula({ items }: { items: [string, string][] }) {
  return (
    <div className="my-2 overflow-hidden rounded-xl border" style={{ borderColor: "var(--border)" }}>
      {items.map(([k, v], i) => (
        <div
          key={k}
          className="flex items-center justify-between px-4 py-2 text-[0.82rem]"
          style={{ background: i % 2 ? "var(--surface)" : "var(--surface-2)" }}
        >
          <span>{k}</span>
          <span className="font-mono-data font-semibold" style={{ color: "var(--cobalto)" }}>{v}</span>
        </div>
      ))}
    </div>
  );
}
