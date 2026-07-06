export function fmt(n: number): string {
  if (Math.abs(n) >= 1_000_000) return `${(n / 1_000_000).toLocaleString("es-CO", { maximumFractionDigits: 1 })}M`;
  if (Math.abs(n) >= 1_000) return `${(n / 1_000).toLocaleString("es-CO", { maximumFractionDigits: 1 })}K`;
  return n.toLocaleString("es-CO");
}

export function fmtFull(n: number): string {
  return n.toLocaleString("es-CO");
}

export function fmtUSD(n: number): string {
  return n.toLocaleString("es-CO", { style: "currency", currency: "USD", maximumFractionDigits: 0 });
}

export function fmtPct(n: number | null, decimales = 2): string {
  if (n === null) return "—";
  return `${n.toLocaleString("es-CO", { maximumFractionDigits: decimales })}%`;
}

export function fmtFecha(iso: string): string {
  return new Date(iso + (iso.length === 10 ? "T00:00:00" : "")).toLocaleDateString("es-CO", {
    day: "numeric",
    month: "short",
  });
}

export const TIER_LABEL: Record<string, string> = {
  vip: "VIP",
  mega: "Mega",
  macro: "Macro",
  mid: "Mid",
  micro: "Micro",
  nano: "Nano",
  sin_tier: "Sin tier",
  pendiente: "Pendiente",
};
