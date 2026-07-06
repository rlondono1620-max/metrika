"use client";

/* Módulo de comercio: meta de ventas vs resultados reales.
   - Clicks: los cuenta Metrika en el link corto medible.
   - Ventas/pedidos: reportados por la tienda (webhook) o registrados a mano.
   Nada se estima: sin registro, "—". */

import { useRouter } from "next/navigation";
import { useState } from "react";

import type { Comercio } from "@/lib/api";
import { fmt, fmtPct, fmtUSD } from "@/lib/format";

export function ComercioSection({ campaignId, comercio }: { campaignId: number; comercio: Comercio }) {
  const router = useRouter();
  const [abierto, setAbierto] = useState(false);
  const [pedidos, setPedidos] = useState("");
  const [ingresos, setIngresos] = useState("");
  const [visitas, setVisitas] = useState("");
  const [estado, setEstado] = useState<"idle" | "guardando" | "error">("idle");
  const [copiado, setCopiado] = useState(false);

  const linkCorto =
    typeof window !== "undefined" && comercio.link_token
      ? `${window.location.origin}/go/${comercio.link_token}`
      : null;

  async function guardar() {
    setEstado("guardando");
    const res = await fetch(`/api/proxy/campaigns/${campaignId}/ventas`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        pedidos: pedidos ? Number(pedidos) : 0,
        ingresos_usd: ingresos ? Number(ingresos) : 0,
        visitas: visitas ? Number(visitas) : null,
      }),
    }).catch(() => null);
    if (!res || !res.ok) {
      setEstado("error");
      return;
    }
    setEstado("idle");
    setAbierto(false);
    setPedidos("");
    setIngresos("");
    setVisitas("");
    router.refresh();
  }

  async function copiarLink() {
    if (!linkCorto) return;
    await navigator.clipboard.writeText(linkCorto).catch(() => null);
    setCopiado(true);
    setTimeout(() => setCopiado(false), 1800);
  }

  return (
    <div>
      <div
        className="grid grid-cols-2 gap-px overflow-hidden rounded-2xl border md:grid-cols-3 xl:grid-cols-6"
        style={{ background: "var(--border)", borderColor: "var(--border)" }}
      >
        <Tile
          label="Meta de ventas"
          value={comercio.meta_ventas_usd !== null ? fmtUSD(comercio.meta_ventas_usd) : "—"}
          sub={comercio.meta_ventas_usd !== null ? "objetivo de la marca" : "defínela en Editar campaña"}
          pending={comercio.meta_ventas_usd === null}
        />
        <Tile
          label="Ingresos"
          value={comercio.registros > 0 ? fmtUSD(comercio.ingresos_usd) : "—"}
          sub={
            comercio.avance_meta_pct !== null && comercio.registros > 0
              ? `${comercio.avance_meta_pct}% de la meta`
              : "aún sin ventas reportadas"
          }
          pending={comercio.registros === 0}
          barra={comercio.avance_meta_pct}
        />
        <Tile
          label="Pedidos"
          value={comercio.registros > 0 ? fmt(comercio.pedidos) : "—"}
          sub={
            comercio.ticket_promedio_usd !== null
              ? `ticket promedio ${fmtUSD(comercio.ticket_promedio_usd)}`
              : "reportados por la tienda"
          }
          pending={comercio.registros === 0}
        />
        <Tile
          label="Clicks del link"
          value={comercio.link_clicks > 0 ? fmt(comercio.link_clicks) : "—"}
          sub="medidos por Metrika en el link corto"
          pending={comercio.link_clicks === 0}
        />
        <Tile
          label="Conversión"
          value={fmtPct(comercio.conversion_clicks_pct)}
          sub="pedidos / clicks del link"
          pending={comercio.conversion_clicks_pct === null}
        />
        <Tile
          label="ROI comercial"
          value={comercio.roi_comercial_pct !== null ? fmtPct(comercio.roi_comercial_pct) : "—"}
          sub={
            comercio.roi_comercial_pct !== null
              ? "ingresos vs inversión"
              : "requiere inversión y ventas"
          }
          pending={comercio.roi_comercial_pct === null}
          tone={
            comercio.roi_comercial_pct !== null
              ? comercio.roi_comercial_pct >= 0
                ? "alza"
                : "alerta"
              : undefined
          }
        />
      </div>

      <div className="mt-4 flex flex-wrap items-center gap-3">
        {linkCorto && comercio.ecommerce_url && (
          <button
            onClick={copiarLink}
            className="btn-ghost !px-4 !py-2 font-mono-data text-xs"
            title="Cada click en este link queda medido en la campaña"
          >
            🔗 {linkCorto.replace(/^https?:\/\//, "")} {copiado ? "· ¡copiado!" : "· copiar"}
          </button>
        )}
        <button onClick={() => setAbierto(!abierto)} className="btn-ghost !px-4 !py-2 text-xs">
          {abierto ? "Cancelar" : "Registrar resultado de ventas"}
        </button>
        <span className="text-[0.7rem]" style={{ color: "var(--text-faint)" }}>
          {comercio.registros > 0
            ? `${comercio.registros} registro(s) · ${fmt(comercio.visitas_reportadas)} visitas reportadas`
            : "La tienda también puede reportar automático vía webhook."}
        </span>
      </div>

      {abierto && (
        <div className="card mt-3 flex flex-wrap items-end gap-3 p-4">
          <Campo label="Pedidos">
            <input className="input-field !w-28 !py-2 text-sm" type="number" min="0" value={pedidos} onChange={(e) => setPedidos(e.target.value)} />
          </Campo>
          <Campo label="Ingresos (USD)">
            <input className="input-field !w-36 !py-2 text-sm" type="number" min="0" step="0.01" value={ingresos} onChange={(e) => setIngresos(e.target.value)} />
          </Campo>
          <Campo label="Visitas (opcional)">
            <input className="input-field !w-32 !py-2 text-sm" type="number" min="0" value={visitas} onChange={(e) => setVisitas(e.target.value)} />
          </Campo>
          <button onClick={guardar} disabled={estado === "guardando"} className="btn-primary !px-5 !py-2 text-sm disabled:opacity-60">
            {estado === "guardando" ? "Guardando…" : "Guardar"}
          </button>
          {estado === "error" && (
            <span className="text-xs" style={{ color: "var(--alerta)" }}>
              No se pudo guardar — intenta de nuevo
            </span>
          )}
        </div>
      )}
    </div>
  );
}

function Tile({
  label,
  value,
  sub,
  pending,
  tone,
  barra,
}: {
  label: string;
  value: string;
  sub?: string;
  pending?: boolean;
  tone?: "alza" | "alerta";
  barra?: number | null;
}) {
  const color = pending
    ? "var(--text-faint)"
    : tone === "alza"
      ? "var(--alza)"
      : tone === "alerta"
        ? "var(--alerta)"
        : "var(--ink)";
  return (
    <div className="px-6 py-5" style={{ background: "var(--surface)" }}>
      <div className="text-[0.74rem] font-semibold" style={{ color: "var(--text-dim)" }}>
        {label}
      </div>
      <div className="font-mono-data mt-1.5 text-[1.7rem] leading-tight font-medium" style={{ color }}>
        {value}
      </div>
      {typeof barra === "number" && (
        <div className="mt-2 h-1 overflow-hidden rounded-full" style={{ background: "var(--surface-2)" }}>
          <div
            className="h-full rounded-full transition-all"
            style={{ width: `${Math.min(barra, 100)}%`, background: barra >= 100 ? "var(--alza)" : "var(--cobalto)" }}
          />
        </div>
      )}
      {sub && (
        <div className="mt-1 text-[0.72rem] leading-snug" style={{ color: "var(--text-faint)" }}>
          {pending ? <em>{sub}</em> : sub}
        </div>
      )}
    </div>
  );
}

function Campo({ label, children }: { label: string; children: React.ReactNode }) {
  return (
    <label className="block">
      <span className="font-mono-data mb-1 block text-[0.62rem] tracking-[0.08em] uppercase" style={{ color: "var(--text-faint)" }}>
        {label}
      </span>
      {children}
    </label>
  );
}
