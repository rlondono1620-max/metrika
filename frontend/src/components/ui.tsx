import { TIER_LABEL } from "@/lib/format";

function Sparkline({ datos }: { datos: number[] }) {
  if (datos.length < 2) return null;
  const max = Math.max(...datos);
  const min = Math.min(...datos);
  const rango = max - min || 1;
  const W = 72;
  const H = 22;
  const puntos = datos
    .map((v, i) => `${((i / (datos.length - 1)) * W).toFixed(1)},${(H - 2 - ((v - min) / rango) * (H - 4)).toFixed(1)}`)
    .join(" ");
  return (
    <svg viewBox={`0 0 ${W} ${H}`} width={W} height={H} className="shrink-0" aria-hidden>
      <polyline
        points={puntos}
        fill="none"
        stroke="var(--cobalto)"
        strokeWidth={1.6}
        strokeLinecap="round"
        strokeLinejoin="round"
        opacity={0.85}
      />
      <circle
        cx={W}
        cy={H - 2 - ((datos[datos.length - 1] - min) / rango) * (H - 4)}
        r={2.2}
        fill="var(--cobalto)"
      />
    </svg>
  );
}

const KPI_ICONOS: Record<string, React.ReactNode> = {
  creadores: <path d="M9 11 a3.2 3.2 0 1 0 0-6.4 a3.2 3.2 0 0 0 0 6.4 Z M3 20 c0-3.3 2.7-5.5 6-5.5 s6 2.2 6 5.5 M16 4.8 a3.2 3.2 0 0 1 0 6.2 M17.5 14.7 c2.1.6 3.5 2.3 3.5 4.5" />,
  contenidos: <path d="M4 7 h16 M4 12 h16 M4 17 h9 M4 4.5 h.01" />,
  audiencia: <path d="M12 3 a9 9 0 1 0 0 18 a9 9 0 0 0 0-18 Z M3.5 12 h17 M12 3 c-2.6 2.4-3.8 5.6-3.8 9 s1.2 6.6 3.8 9 c2.6-2.4 3.8-5.6 3.8-9 S14.6 5.4 12 3 Z" />,
  crecimiento: <path d="M4 18 L10 12 L14 15.5 L20 8 M20 8 h-5.2 M20 8 v5.2" />,
  engagement: <path d="M12 20.5 C7 16.5 3.5 13.2 3.5 9.4 C3.5 6.6 5.7 4.5 8.4 4.5 C10 4.5 11.3 5.3 12 6.4 C12.7 5.3 14 4.5 15.6 4.5 C18.3 4.5 20.5 6.6 20.5 9.4 C20.5 13.2 17 16.5 12 20.5 Z" />,
  views: <path d="M2.5 12 C4.5 7.5 8 5 12 5 s7.5 2.5 9.5 7 C19.5 16.5 16 19 12 19 s-7.5-2.5-9.5-7 Z M12 15 a3 3 0 1 0 0-6 a3 3 0 0 0 0 6 Z" />,
  emv: <path d="M12 2.5 v19 M17 6.5 c0-1.7-2.2-2.8-5-2.8 s-5 1.1-5 2.8 c0 4 10 2.2 10 6.6 c0 1.9-2.2 3.2-5 3.2 s-5-1.3-5-3.2" />,
  er: <path d="M18.5 5.5 L5.5 18.5 M8 9.5 a1.8 1.8 0 1 0 0-3.6 a1.8 1.8 0 0 0 0 3.6 Z M16 18 a1.8 1.8 0 1 0 0-3.6 a1.8 1.8 0 0 0 0 3.6 Z" />,
  visibility: <path d="M12 4 a8 8 0 0 1 8 8 h-8 Z M12 12 L6.5 17.5 A8 8 0 0 1 4 12 a8 8 0 0 1 8-8 Z M12 12 h8 a8 8 0 0 1-13.5 5.5 Z" />,
  frecuencia: <path d="M12 21 a9 9 0 1 1 0-18 a9 9 0 0 1 0 18 Z M12 7 v5 l3.5 2" />,
  reproduccion: <path d="M5 4.5 L19 12 L5 19.5 Z" />,
  roi: <path d="M12 21 a9 9 0 1 1 0-18 a9 9 0 0 1 0 18 Z M12 12 m-4.5 0 a4.5 4.5 0 1 0 9 0 a4.5 4.5 0 0 0-9 0 M12 12 h.01" />,
  plataformas: <path d="M12 3 L21 8 L12 13 L3 8 Z M5 11.5 L12 15.5 L19 11.5 M5 15.5 L12 19.5 L19 15.5" />,
  entregables: <path d="M9 5 h6 a1.5 1.5 0 0 1 1.5 1.5 V19 a1.5 1.5 0 0 1-1.5 1.5 H9 A1.5 1.5 0 0 1 7.5 19 V6.5 A1.5 1.5 0 0 1 9 5 Z M9.5 3.5 h5 M9.8 12.5 l1.7 1.7 L15 10.7" />,
};

export function StatTile({
  label,
  value,
  sub,
  pending,
  tone,
  deltaPct,
  spark,
  icono,
}: {
  label: string;
  value: string;
  sub?: string;
  pending?: boolean;
  tone?: "alza" | "alerta";
  deltaPct?: number | null;
  spark?: number[];
  icono?: keyof typeof KPI_ICONOS;
}) {
  const valueColor = pending
    ? "var(--text-faint)"
    : tone === "alza"
      ? "var(--alza)"
      : tone === "alerta"
        ? "var(--alerta)"
        : "var(--ink)";
  const delta = deltaPct !== undefined && deltaPct !== null ? deltaPct : null;
  return (
    <div className="group relative px-5 py-5 transition-colors duration-200 hover:bg-[color:var(--bg-soft)]" style={{ background: "var(--surface)" }}>
      <div className="flex items-center gap-2.5">
        {icono && KPI_ICONOS[icono] && (
          <span
            className="flex h-7 w-7 shrink-0 items-center justify-center rounded-lg transition-colors"
            style={{
              background: pending ? "var(--surface-2)" : "var(--cobalto-soft)",
              color: pending ? "var(--text-faint)" : "var(--cobalto)",
            }}
          >
            <svg viewBox="0 0 24 24" className="h-4 w-4" fill="none" stroke="currentColor" strokeWidth={1.7} strokeLinecap="round" strokeLinejoin="round">
              {KPI_ICONOS[icono]}
            </svg>
          </span>
        )}
        <div className="min-w-0 flex-1 truncate text-[0.74rem] font-semibold tracking-[0.01em]" style={{ color: "var(--text-dim)" }}>
          {label}
        </div>
        {delta !== null && (
          <span
            className="font-mono-data shrink-0 rounded-full px-1.5 py-0.5 text-[0.62rem] font-medium"
            style={
              delta >= 0
                ? { background: "rgba(13,150,104,0.1)", color: "var(--alza)" }
                : { background: "rgba(229,72,77,0.08)", color: "var(--alerta)" }
            }
            title="vs los 7 días anteriores"
          >
            {delta >= 0 ? "▲" : "▼"} {Math.abs(delta).toFixed(0)}%
          </span>
        )}
      </div>
      <div className="mt-2.5 flex items-end justify-between gap-2">
        <div className="font-mono-data text-[1.65rem] leading-tight font-medium tracking-tight" style={{ color: valueColor, fontVariantNumeric: "tabular-nums" }}>
          {value}
        </div>
        {spark && spark.length >= 2 && <Sparkline datos={spark} />}
      </div>
      {sub && (
        <div className="mt-1 text-[0.72rem] leading-snug" style={{ color: "var(--text-faint)" }}>
          {pending ? <em>{sub}</em> : sub}
        </div>
      )}
    </div>
  );
}

export function PlatChip({ plataforma }: { plataforma: "tiktok" | "instagram" }) {
  const color = plataforma === "tiktok" ? "var(--serie-tiktok)" : "var(--serie-instagram)";
  return (
    <span
      className="font-mono-data inline-flex items-center gap-1.5 rounded-full px-2.5 py-1 text-[0.68rem] tracking-wide"
      style={{ background: "var(--surface-2)", color: "var(--text-dim)" }}
    >
      <span className="h-1.5 w-1.5 rounded-full" style={{ background: color }} />
      {plataforma === "tiktok" ? "TikTok" : "Instagram"}
    </span>
  );
}

export function TierBadge({ tier }: { tier: string | null }) {
  if (!tier) return <span style={{ color: "var(--text-faint)" }}>—</span>;
  return (
    <span
      className="font-mono-data rounded-full border px-2.5 py-1 text-[0.66rem] tracking-wide uppercase"
      style={{ borderColor: "var(--border-strong)", color: "var(--text-dim)" }}
    >
      {TIER_LABEL[tier] ?? tier}
    </span>
  );
}

export function DesempenoBadge({ categoria }: { categoria: string }) {
  if (categoria === "alto")
    return (
      <span className="font-mono-data rounded-full px-2.5 py-1 text-[0.66rem]" style={{ background: "rgba(13,150,104,0.1)", color: "var(--alza)" }}>
        ▲ alto
      </span>
    );
  if (categoria === "bajo")
    return (
      <span className="font-mono-data rounded-full px-2.5 py-1 text-[0.66rem]" style={{ background: "rgba(229,72,77,0.08)", color: "var(--alerta)" }}>
        ▼ bajo
      </span>
    );
  if (categoria === "normal")
    return (
      <span className="font-mono-data rounded-full px-2.5 py-1 text-[0.66rem]" style={{ background: "var(--surface-2)", color: "var(--text-dim)" }}>
        estable
      </span>
    );
  return (
    <span className="font-mono-data text-[0.66rem]" style={{ color: "var(--text-faint)" }}>
      s/ref
    </span>
  );
}

export function ScoreBadge({ score }: { score: number | null }) {
  if (score === null) return <span style={{ color: "var(--text-faint)" }}>—</span>;
  // El color comunica banda de desempeño, el número siempre en tinta legible
  const banda =
    score >= 75
      ? { bg: "var(--cobalto)", fg: "#fff" }
      : score >= 45
        ? { bg: "var(--cobalto-soft)", fg: "var(--cobalto)" }
        : { bg: "var(--surface-2)", fg: "var(--text-dim)" };
  return (
    <span
      className="font-mono-data inline-flex min-w-11 items-center justify-center rounded-full px-2 py-1 text-[0.72rem] font-medium"
      style={{ background: banda.bg, color: banda.fg }}
      title="Score Metrika 0–100 — percentil ponderado dentro de la campaña"
    >
      {score.toFixed(0)}
    </span>
  );
}

const AVATAR_COLORS = ["#3B6EF6", "#0F9D8F", "#7048C9", "#B45309", "#0E7490"];

export function Avatar({ nombre, size = 34 }: { nombre: string; size?: number }) {
  const iniciales = nombre
    .replace(/^@/, "")
    .split(/[\s._-]+/)
    .filter(Boolean)
    .slice(0, 2)
    .map((p) => p[0]?.toUpperCase())
    .join("");
  const color = AVATAR_COLORS[nombre.length % AVATAR_COLORS.length];
  return (
    <span
      className="font-mono-data inline-flex shrink-0 items-center justify-center rounded-full text-[0.68rem] font-medium text-white"
      style={{ width: size, height: size, background: color }}
    >
      {iniciales || "•"}
    </span>
  );
}

export function SectionHeader({ eyebrow, title, right }: { eyebrow?: string; title: string; right?: React.ReactNode }) {
  return (
    <div className="mb-5 flex flex-wrap items-end justify-between gap-3">
      <div>
        {eyebrow && (
          <div className="font-mono-data text-[0.66rem] tracking-[0.12em] uppercase" style={{ color: "var(--cobalto)" }}>
            {eyebrow}
          </div>
        )}
        <h2 className="font-display mt-1 text-lg font-bold" style={{ color: "var(--ink)" }}>
          {title}
        </h2>
      </div>
      {right}
    </div>
  );
}

const INSIGHT_ESTILOS: Record<
  string,
  { color: string; etiqueta: string; icono: React.ReactNode }
> = {
  positivo: {
    color: "var(--alza)",
    etiqueta: "Crecimiento",
    icono: <path d="M5 17 L10 12 L14 15 L20 7 M20 7 h-5 M20 7 v5" />,
  },
  alerta: {
    color: "var(--alerta)",
    etiqueta: "Atención",
    icono: <path d="M12 8 v5 M12 16.5 v.01 M10.3 3.9 L2.6 17.5 a2 2 0 0 0 1.7 3 h15.4 a2 2 0 0 0 1.7-3 L13.7 3.9 a2 2 0 0 0-3.4 0 Z" />,
  },
  oportunidad: {
    color: "var(--cobalto)",
    etiqueta: "Oportunidad",
    icono: <path d="M12 3 v3 M12 18 v3 M3 12 h3 M18 12 h3 M12 8 a4 4 0 1 0 0 8 a4 4 0 0 0 0-8 Z M12 11 a1 1 0 1 0 0 2 a1 1 0 0 0 0-2 Z" />,
  },
  dato: {
    color: "var(--text-dim)",
    etiqueta: "Lectura",
    icono: <path d="M4 19 L4 12 M10 19 L10 7 M16 19 L16 10 M21 19 L21 4" />,
  },
};

export function InsightCard({
  titulo,
  detalle,
  categoria = "dato",
}: {
  titulo: string;
  detalle: string;
  categoria?: string;
}) {
  const estilo = INSIGHT_ESTILOS[categoria] ?? INSIGHT_ESTILOS.dato;
  return (
    <div className="card border-l-2 p-5" style={{ borderLeftColor: estilo.color }}>
      <div className="flex items-start gap-3">
        <svg viewBox="0 0 24 24" className="mt-0.5 h-4.5 w-4.5 shrink-0" fill="none" stroke={estilo.color} strokeWidth={2} strokeLinecap="round" strokeLinejoin="round">
          {estilo.icono}
        </svg>
        <div className="min-w-0">
          <div className="font-mono-data text-[0.6rem] tracking-[0.1em] uppercase" style={{ color: estilo.color }}>
            {estilo.etiqueta}
          </div>
          <div className="mt-1 text-[0.92rem] leading-snug font-semibold" style={{ color: "var(--ink)" }}>
            {titulo}
          </div>
          <p className="mt-1.5 text-[0.84rem] leading-relaxed" style={{ color: "var(--text-dim)" }}>
            {detalle}
          </p>
        </div>
      </div>
    </div>
  );
}
