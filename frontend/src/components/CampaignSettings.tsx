"use client";

/* Configuración de campaña: editar parámetros base (PATCH), agregar
   talentos y # / @ sin recrear nada — "hacer todo más productivo". */

import { useRouter } from "next/navigation";
import { useEffect, useState } from "react";

import { PlatChip } from "@/components/ui";
import type { Campania } from "@/lib/api";
import { parsePerfiles, type PerfilParseado } from "@/lib/parse-perfiles";

type Config = {
  tracking_scope: string;
  hashtags: { id: number; hashtag: string }[];
  menciones: { id: number; mencion: string }[];
};

export function CampaignSettings({ campania }: { campania: Campania }) {
  const router = useRouter();
  const [nombre, setNombre] = useState(campania.nombre);
  const [fechaInicio, setFechaInicio] = useState(campania.fecha_inicio);
  const [fechaFin, setFechaFin] = useState(campania.fecha_fin ?? "");
  const [presupuesto, setPresupuesto] = useState(
    campania.presupuesto_usd !== null ? String(campania.presupuesto_usd) : "",
  );
  const [ocultarInversion, setOcultarInversion] = useState(campania.hide_investment_from_client);
  const [metaVentas, setMetaVentas] = useState(
    campania.meta_ventas_usd !== null ? String(campania.meta_ventas_usd) : "",
  );
  const [tiendaUrl, setTiendaUrl] = useState(campania.ecommerce_url ?? "");
  const [config, setConfig] = useState<Config | null>(null);

  const [entregablesMeta, setEntregablesMeta] = useState("");
  const [entregablesPlataforma, setEntregablesPlataforma] = useState<"" | "tiktok" | "instagram">("");
  const [bulkTexto, setBulkTexto] = useState("");
  const [plataformaHandles, setPlataformaHandles] = useState<"tiktok" | "instagram">("tiktok");
  const [tagDraft, setTagDraft] = useState("");

  const [msg, setMsg] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [saving, setSaving] = useState(false);

  useEffect(() => {
    fetch(`/api/proxy/campaigns/${campania.id}/config`)
      .then((r) => r.json())
      .then((j) => setConfig(j.data))
      .catch(() => setConfig({ tracking_scope: "todo", hashtags: [], menciones: [] }));
  }, [campania.id]);

  async function guardarBase() {
    setSaving(true);
    setError(null);
    setMsg(null);
    const res = await fetch(`/api/proxy/campaigns/${campania.id}`, {
      method: "PATCH",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        nombre,
        fecha_inicio: fechaInicio,
        fecha_fin: fechaFin || null,
        presupuesto_usd: presupuesto ? Number(presupuesto) : null,
        hide_investment_from_client: ocultarInversion,
        meta_ventas_usd: metaVentas ? Number(metaVentas) : null,
        ecommerce_url: tiendaUrl.trim() || null,
      }),
    });
    setSaving(false);
    if (!res.ok) {
      const j = await res.json();
      setError(j?.error?.message ?? "No se pudo guardar");
      return;
    }
    setMsg("Cambios guardados.");
    router.refresh();
  }

  async function asignarEntregables() {
    setError(null);
    setMsg(null);
    const meta = Number(entregablesMeta);
    if (!entregablesMeta || Number.isNaN(meta) || meta < 0) {
      setError("Indica una meta de entregables válida.");
      return;
    }
    const res = await fetch(`/api/proxy/campaigns/${campania.id}/entregables`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        meta,
        ...(entregablesPlataforma ? { plataforma: entregablesPlataforma } : {}),
      }),
    });
    const j = await res.json().catch(() => null);
    if (!res.ok) {
      setError(j?.error?.message ?? "No se pudo asignar");
      return;
    }
    setMsg(`Meta de ${meta} contenidos asignada a ${j.data.asignados} talento(s).`);
    router.refresh();
  }

  async function agregarTalentos() {
    setError(null);
    setMsg(null);
    const { perfiles, invalidos } = parsePerfiles(bulkTexto, plataformaHandles);
    if (invalidos.length > 0) {
      setError(`No se reconocieron: ${invalidos.join(", ")}`);
    }
    let agregados = 0;
    for (const p of perfiles as PerfilParseado[]) {
      const res = await fetch(`/api/proxy/campaigns/${campania.id}/talents`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          concursante_nombre: p.username,
          username: p.username,
          plataforma: p.plataforma,
          seguidores: null,
        }),
      });
      if (res.ok) agregados++;
    }
    if (agregados > 0) {
      setMsg(`${agregados} talentos agregados.`);
      setBulkTexto("");
      router.refresh();
    }
  }

  async function agregarTag() {
    const token = tagDraft.trim();
    if (!token) return;
    setError(null);
    const esMencion = token.startsWith("@");
    const ruta = esMencion ? "mentions" : "hashtags";
    const body = esMencion
      ? { mencion: token.slice(1) }
      : { hashtag: token.replace(/^#/, "") };
    const res = await fetch(`/api/proxy/campaigns/${campania.id}/${ruta}`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(body),
    });
    if (res.ok) {
      const j = await res.json();
      setConfig((prev) =>
        prev === null
          ? prev
          : esMencion
            ? { ...prev, menciones: [...prev.menciones, j.data] }
            : { ...prev, hashtags: [...prev.hashtags, j.data] },
      );
      setTagDraft("");
    }
  }

  return (
    <div className="mx-auto max-w-2xl px-6 py-12">
      <div className="mb-8">
        <div className="font-mono-data text-[0.66rem] tracking-[0.12em] uppercase" style={{ color: "var(--text-faint)" }}>
          Configuración
        </div>
        <h1 className="font-display mt-1 text-2xl font-bold tracking-tight" style={{ color: "var(--ink)" }}>
          {campania.nombre}
        </h1>
      </div>

      <div className="space-y-6">
        <section className="card space-y-5 p-7">
          <h2 className="font-display text-base font-bold" style={{ color: "var(--ink)" }}>Parámetros de la campaña</h2>
          <div>
            <label className="mb-1.5 block text-sm font-medium">Nombre</label>
            <input className="input-field" value={nombre} onChange={(e) => setNombre(e.target.value)} />
          </div>
          <div className="grid gap-5 md:grid-cols-2">
            <div>
              <label className="mb-1.5 block text-sm font-medium">Fecha de inicio</label>
              <input className="input-field" type="date" value={fechaInicio} onChange={(e) => setFechaInicio(e.target.value)} />
            </div>
            <div>
              <label className="mb-1.5 block text-sm font-medium">Fecha de fin</label>
              <input className="input-field" type="date" value={fechaFin} onChange={(e) => setFechaFin(e.target.value)} />
            </div>
          </div>
          <div>
            <label className="mb-1.5 block text-sm font-medium">Inversión (USD)</label>
            <input className="input-field" type="number" placeholder="Habilita el cálculo de ROI" value={presupuesto} onChange={(e) => setPresupuesto(e.target.value)} />
          </div>
          <div className="grid gap-4 md:grid-cols-2">
            <label className="block">
              <span className="font-mono-data mb-1.5 block text-[0.66rem] tracking-[0.1em] uppercase" style={{ color: "var(--text-faint)" }}>
                Meta de ventas (USD)
              </span>
              <input className="input-field" type="number" placeholder="Objetivo comercial de la marca" value={metaVentas} onChange={(e) => setMetaVentas(e.target.value)} />
            </label>
            <label className="block">
              <span className="font-mono-data mb-1.5 block text-[0.66rem] tracking-[0.1em] uppercase" style={{ color: "var(--text-faint)" }}>
                Tienda / ecommerce (URL)
              </span>
              <input className="input-field" type="url" placeholder="https://tienda.marca.com" value={tiendaUrl} onChange={(e) => setTiendaUrl(e.target.value)} />
            </label>
          </div>
          <label className="flex cursor-pointer items-center gap-2.5 text-sm" style={{ color: "var(--text-dim)" }}>
            <input type="checkbox" checked={ocultarInversion} onChange={(e) => setOcultarInversion(e.target.checked)} className="h-4 w-4 accent-[#3b6ef6]" />
            Ocultar inversión y ROI a usuarios con rol Cliente
          </label>
          <div className="flex items-center justify-between gap-3">
            <span className="text-xs" style={{ color: msg ? "var(--alza)" : "var(--alerta)" }}>
              {msg ?? error ?? ""}
            </span>
            <button onClick={guardarBase} disabled={saving} className="btn-primary !px-5 !py-2 text-sm disabled:opacity-60">
              {saving ? "Guardando…" : "Guardar cambios"}
            </button>
          </div>
        </section>

        <section className="card space-y-4 p-7">
          <h2 className="font-display text-base font-bold" style={{ color: "var(--ink)" }}>Entregables por talento</h2>
          <p className="text-xs leading-relaxed" style={{ color: "var(--text-faint)" }}>
            Contenidos que cada talento se compromete a publicar. Se asigna masivamente
            (a todos o por red) y el cumplimiento se mide contra los contenidos reales importados.
          </p>
          <div className="flex flex-wrap items-end gap-3">
            <label className="block">
              <span className="font-mono-data mb-1 block text-[0.62rem] tracking-[0.08em] uppercase" style={{ color: "var(--text-faint)" }}>
                Contenidos por talento
              </span>
              <input className="input-field !w-32 !py-2 text-sm" type="number" min="0" placeholder="ej. 10" value={entregablesMeta} onChange={(e) => setEntregablesMeta(e.target.value)} />
            </label>
            <label className="block">
              <span className="font-mono-data mb-1 block text-[0.62rem] tracking-[0.08em] uppercase" style={{ color: "var(--text-faint)" }}>
                Aplicar a
              </span>
              <select className="input-field !w-40 !py-2 text-sm" value={entregablesPlataforma} onChange={(e) => setEntregablesPlataforma(e.target.value as "" | "tiktok" | "instagram")}>
                <option value="">Todos los talentos</option>
                <option value="tiktok">Solo TikTok</option>
                <option value="instagram">Solo Instagram</option>
              </select>
            </label>
            <button onClick={asignarEntregables} className="btn-primary !px-5 !py-2 text-sm">
              Asignar masivamente
            </button>
          </div>
        </section>

        <section className="card space-y-4 p-7">
          <h2 className="font-display text-base font-bold" style={{ color: "var(--ink)" }}>Agregar talentos</h2>
          <p className="text-xs leading-relaxed" style={{ color: "var(--text-faint)" }}>
            Pega URLs de perfil o @usuarios separados por espacio — igual que en el wizard.
          </p>
          <textarea
            className="input-field font-mono-data min-h-20 text-[0.82rem]"
            placeholder={"https://www.tiktok.com/@nuevotalento\n@otrotalento"}
            value={bulkTexto}
            onChange={(e) => setBulkTexto(e.target.value)}
          />
          <div className="flex items-center gap-2">
            <span className="text-xs" style={{ color: "var(--text-faint)" }}>Los @ sueltos van a:</span>
            {(["tiktok", "instagram"] as const).map((p) => (
              <button
                key={p}
                onClick={() => setPlataformaHandles(p)}
                className="rounded-full border px-3 py-1 text-xs font-medium transition"
                style={
                  plataformaHandles === p
                    ? { borderColor: "var(--cobalto)", background: "var(--cobalto-soft)", color: "var(--cobalto)" }
                    : { borderColor: "var(--border-strong)", color: "var(--text-dim)" }
                }
              >
                {p === "tiktok" ? "TikTok" : "Instagram"}
              </button>
            ))}
            <button onClick={agregarTalentos} disabled={!bulkTexto.trim()} className="btn-primary ml-auto !px-4 !py-1.5 text-xs disabled:opacity-50">
              Agregar
            </button>
          </div>
        </section>

        <section className="card space-y-4 p-7">
          <h2 className="font-display text-base font-bold" style={{ color: "var(--ink)" }}># y @ oficiales</h2>
          {config === null ? (
            <p className="text-xs" style={{ color: "var(--text-faint)" }}>Cargando…</p>
          ) : (
            <div className="flex flex-wrap gap-1.5">
              {config.hashtags.map((h) => (
                <span key={`h-${h.id}`} className="font-mono-data rounded-full px-2.5 py-1 text-[0.72rem]" style={{ background: "var(--cobalto-soft)", color: "var(--cobalto)" }}>
                  #{h.hashtag}
                </span>
              ))}
              {config.menciones.map((m) => (
                <span key={`m-${m.id}`} className="font-mono-data rounded-full px-2.5 py-1 text-[0.72rem]" style={{ background: "var(--surface-2)", color: "var(--text-dim)" }}>
                  @{m.mencion}
                </span>
              ))}
              {config.hashtags.length + config.menciones.length === 0 && (
                <span className="text-xs" style={{ color: "var(--text-faint)" }}>Aún no hay # ni @ registrados.</span>
              )}
            </div>
          )}
          <div className="flex gap-2">
            <input
              className="input-field"
              placeholder="#nuevotag o @nuevamencion"
              value={tagDraft}
              onChange={(e) => setTagDraft(e.target.value)}
              onKeyDown={(e) => e.key === "Enter" && (e.preventDefault(), agregarTag())}
            />
            <button onClick={agregarTag} disabled={!tagDraft.trim()} className="btn-ghost !px-4 disabled:opacity-50">
              Agregar
            </button>
          </div>
        </section>
      </div>
    </div>
  );
}
