/* Ícono Metrika sobre fondo claro: trayectoria y puntos en negro (Ink),
   proyección y anillo en Cobalto — docs/09-marca-metrika.md, versión light. */

export function BrandMark({ size = 22 }: { size?: number }) {
  return (
    <svg width={size} height={size} viewBox="0 0 64 64" aria-hidden="true">
      <line x1="10" y1="48" x2="54" y2="48" stroke="var(--text-faint)" strokeWidth={2} opacity={0.5} />
      <polyline
        points="14,42 26,33 38,23"
        fill="none"
        stroke="var(--ink)"
        strokeWidth={4}
        strokeLinecap="round"
        strokeLinejoin="round"
      />
      <line
        x1="38"
        y1="23"
        x2="52"
        y2="12"
        stroke="var(--cobalto)"
        strokeWidth={4}
        strokeLinecap="round"
        strokeDasharray="3 5"
      />
      <circle cx="14" cy="42" r="4" fill="var(--ink)" />
      <circle cx="26" cy="33" r="4" fill="var(--ink)" />
      <circle cx="38" cy="23" r="4" fill="var(--ink)" />
      <circle cx="52" cy="12" r="5" fill="none" stroke="var(--cobalto)" strokeWidth={3} />
    </svg>
  );
}

/** Versión animada (dibujo progresivo) para el hero de la landing. */
export function BrandMarkAnimated({ className = "h-full w-full" }: { className?: string }) {
  return (
    <svg viewBox="0 0 64 64" className={className}>
      <line x1="10" y1="48" x2="54" y2="48" stroke="var(--text-faint)" strokeWidth={1.4} opacity={0.5} />
      <polyline
        className="mark-measured"
        points="14,42 26,33 38,23"
        fill="none"
        stroke="var(--ink)"
        strokeWidth={3.2}
        strokeLinecap="round"
        strokeLinejoin="round"
      />
      <line
        className="mark-projection"
        x1="38"
        y1="23"
        x2="52"
        y2="12"
        stroke="var(--cobalto)"
        strokeWidth={3.2}
        strokeLinecap="round"
        strokeDasharray="2.6 4.2"
      />
      <circle cx="14" cy="42" r="2.6" fill="var(--ink)" />
      <circle cx="26" cy="33" r="2.6" fill="var(--ink)" />
      <circle cx="38" cy="23" r="2.6" fill="var(--ink)" />
      <circle className="mark-dot-projected" cx="52" cy="12" r="3.6" fill="none" stroke="var(--cobalto)" strokeWidth={2.6} />
    </svg>
  );
}

export function Wordmark({ size = "text-xl" }: { size?: string }) {
  return (
    <span className={`font-display font-bold tracking-tight ${size}`} style={{ color: "var(--ink)" }}>
      Metrika
    </span>
  );
}
