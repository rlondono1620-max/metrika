"use client";

/* Pantalla de error global con marca: reemplaza la página gris de Vercel
   ("This page couldn't load") por algo recuperable. */

import Link from "next/link";

export default function GlobalError({ reset }: { error: Error; reset: () => void }) {
  return (
    <div className="flex min-h-screen flex-col items-center justify-center px-6 text-center" style={{ background: "var(--bg-soft)" }}>
      <div
        className="mb-5 flex h-14 w-14 items-center justify-center rounded-2xl"
        style={{ background: "rgba(229,72,77,0.08)" }}
      >
        <svg viewBox="0 0 24 24" className="h-7 w-7" fill="none" stroke="var(--alerta)" strokeWidth={1.8} strokeLinecap="round" strokeLinejoin="round">
          <path d="M12 8 v5 M12 16.5 v.01 M10.3 3.9 L2.6 17.5 a2 2 0 0 0 1.7 3 h15.4 a2 2 0 0 0 1.7-3 L13.7 3.9 a2 2 0 0 0-3.4 0 Z" />
        </svg>
      </div>
      <h1 className="font-display text-xl font-bold" style={{ color: "var(--ink)" }}>
        No pudimos cargar esta vista
      </h1>
      <p className="mt-2 max-w-sm text-sm leading-relaxed" style={{ color: "var(--text-dim)" }}>
        Fue un error temporal del servidor. Reintenta o vuelve a tus campañas.
      </p>
      <div className="mt-6 flex gap-3">
        <button onClick={reset} className="btn-primary !px-6 !py-2.5 text-sm">
          Reintentar
        </button>
        <Link href="/app" className="btn-ghost !px-6 !py-2.5 text-sm">
          Mis campañas
        </Link>
      </div>
    </div>
  );
}
