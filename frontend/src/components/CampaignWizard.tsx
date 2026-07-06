"use client";

import { useRouter } from "next/navigation";
import { useMemo, useState } from "react";

import { PlatChip } from "@/components/ui";
import { parsePerfiles, urlBase, type PerfilParseado } from "@/lib/parse-perfiles";

/* Wizard de campaña v2:
   1. Nombre + fechas (inicio/fin) + inversión opcional
   2. Talentos en bloque: pega URLs (se normalizan a URL base, sin ?sharing=…)
      o @handles separados por espacio, eligiendo la red para los @
   3. Alcance: todo el contenido de los talentos, o solo el que tenga los # / @
      oficiales (el pedido típico de marca: #Garnier o @garniercolombia)
   4. Resumen de lo que Metrika va a monitorear */

export function CampaignWizard() {
  const router = useRouter();
  const [paso, setPaso] = useState(1);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  // Paso 1
  const [nombre, setNombre] = useState("");
  const [fechaInicio, setFechaInicio] = useState(() => new Date().toISOString().slice(0, 10));
  const [fechaFin, setFechaFin] = useState("");
  const [presupuesto, setPresupuesto] = useState("");

  // Paso 2
  const [bulkTexto, setBulkTexto] = useState("");
  const [plataformaHandles, setPlataformaHandles] = useState<"tiktok" | "instagram">("tiktok");
  const [perfiles, setPerfiles] = useState<PerfilParseado[]>([]);
  const [invalidos, setInvalidos] = useState<string[]>([]);

  // Paso 3
  const [scope, setScope] = useState<"todo" | "filtrado">("todo");
  const [tagsTexto, setTagsTexto] = useState("");

  const tagsParseados = useMemo(() => {
    const tokens = tagsTexto.split(/[\s,;]+/).map((t) => t.trim()).filter(Boolean);
    const hashtags = [...new Set(tokens.filter((t) => t.startsWith("#")).map((t) => t.slice(1).toLowerCase()))];
    const menciones = [...new Set(tokens.filter((t) => t.startsWith("@")).map((t) => t.slice(1).toLowerCase()))];
    const sueltos = tokens.filter((t) => !t.startsWith("#") && !t.startsWith("@"));
    return { hashtags, menciones, sueltos };
  }, [tagsTexto]);

  function procesarBulk() {
    const { perfiles: nuevos, invalidos: malos } = parsePerfiles(bulkTexto, plataformaHandles);
    const existentes = new Set(perfiles.map((p) => `${p.plataforma}:${p.username}`));
    setPerfiles((prev) => [...prev, ...nuevos.filter((p) => !existentes.has(`${p.plataforma}:${p.username}`))]);
    setInvalidos(malos);
    if (nuevos.length > 0) setBulkTexto("");
  }

  async function crear() {
    setLoading(true);
    setError(null);
    try {
      const resCamp = await fetch("/api/proxy/campaigns", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          nombre,
          fecha_inicio: fechaInicio,
          fecha_fin: fechaFin || null,
          presupuesto_usd: presupuesto ? Number(presupuesto) : null,
          tracking_scope: scope,
        }),
      });
      const campJson = await resCamp.json();
      if (!resCamp.ok) throw new Error(campJson?.error?.message ?? "No se pudo crear la campaña");
      const campaignId = campJson.data.id as number;

      for (const p of perfiles) {
        const res = await fetch(`/api/proxy/campaigns/${campaignId}/talents`, {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({
            concursante_nombre: p.username,
            username: p.username,
            plataforma: p.plataforma,
            seguidores: null,
          }),
        });
        if (!res.ok) {
          const j = await res.json();
          throw new Error(`@${p.username}: ${j?.error?.message ?? "error al agregar"}`);
        }
      }

      for (const h of tagsParseados.hashtags) {
        await fetch(`/api/proxy/campaigns/${campaignId}/hashtags`, {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ hashtag: h }),
        });
      }
      for (const m of tagsParseados.menciones) {
        await fetch(`/api/proxy/campaigns/${campaignId}/mentions`, {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ mencion: m }),
        });
      }

      router.push(`/app/resumen?c=${campaignId}`);
      router.refresh();
    } catch (e) {
      setError((e as Error).message);
      setLoading(false);
    }
  }

  const tiktokCount = perfiles.filter((p) => p.plataforma === "tiktok").length;
  const igCount = perfiles.filter((p) => p.plataforma === "instagram").length;

  return (
    <div className="mx-auto max-w-2xl px-6 py-12">
      <div className="mb-8">
        <div className="font-mono-data text-[0.66rem] tracking-[0.12em] uppercase" style={{ color: "var(--cobalto)" }}>
          Paso {paso} de 4
        </div>
        <h1 className="font-display mt-1 text-2xl font-bold tracking-tight" style={{ color: "var(--ink)" }}>
          Nueva campaña
        </h1>
        <div className="mt-4 flex gap-1.5">
          {[1, 2, 3, 4].map((n) => (
            <div key={n} className="h-1 flex-1 rounded-full transition-colors" style={{ background: n <= paso ? "var(--cobalto)" : "var(--surface-2)" }} />
          ))}
        </div>
      </div>

      <div className="card p-8">
        {paso === 1 && (
          <div className="space-y-5">
            <div>
              <label className="mb-1.5 block text-sm font-medium">Nombre de la campaña</label>
              <input className="input-field" placeholder="Ej: Lanzamiento verano 2026" value={nombre} onChange={(e) => setNombre(e.target.value)} />
            </div>
            <div className="grid gap-5 md:grid-cols-2">
              <div>
                <label className="mb-1.5 block text-sm font-medium">Fecha de inicio</label>
                <input className="input-field" type="date" value={fechaInicio} onChange={(e) => setFechaInicio(e.target.value)} />
              </div>
              <div>
                <label className="mb-1.5 block text-sm font-medium">
                  Fecha de fin <span style={{ color: "var(--text-faint)" }}>· opcional</span>
                </label>
                <input className="input-field" type="date" value={fechaFin} onChange={(e) => setFechaFin(e.target.value)} />
              </div>
            </div>
            <div>
              <label className="mb-1.5 block text-sm font-medium">
                Inversión (USD) <span style={{ color: "var(--text-faint)" }}>· opcional, habilita el ROI</span>
              </label>
              <input className="input-field" type="number" placeholder="10000" value={presupuesto} onChange={(e) => setPresupuesto(e.target.value)} />
            </div>
            <div className="flex justify-end pt-2">
              <button onClick={() => setPaso(2)} disabled={!nombre.trim()} className="btn-primary disabled:opacity-50">
                Continuar
              </button>
            </div>
          </div>
        )}

        {paso === 2 && (
          <div className="space-y-5">
            <div>
              <label className="mb-1.5 block text-sm font-medium">Carga tus talentos en bloque</label>
              <p className="mb-3 text-xs leading-relaxed" style={{ color: "var(--text-faint)" }}>
                Pega URLs de perfil (Metrika las normaliza — quita <code>?sharing=…</code> y
                cualquier parámetro extra) o @usuarios separados por espacio. Para los @,
                primero elige la red social.
              </p>
              <textarea
                className="input-field min-h-28 font-mono-data text-[0.82rem]"
                placeholder={"https://www.instagram.com/los100reality/?igsh=abc123\nhttps://www.tiktok.com/@tada_alyne\n@meli_torres_o @jazbin_ @caliesp1"}
                value={bulkTexto}
                onChange={(e) => setBulkTexto(e.target.value)}
              />
              <div className="mt-2.5 flex items-center gap-2">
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
                <button onClick={procesarBulk} disabled={!bulkTexto.trim()} className="btn-primary ml-auto !px-4 !py-1.5 text-xs disabled:opacity-50">
                  Procesar
                </button>
              </div>
              {invalidos.length > 0 && (
                <p className="mt-2 text-xs" style={{ color: "var(--alerta)" }}>
                  No se reconocieron: {invalidos.join(", ")}
                </p>
              )}
            </div>

            {perfiles.length > 0 && (
              <div>
                <div className="mb-2 text-xs font-medium" style={{ color: "var(--text-dim)" }}>
                  {perfiles.length} perfiles listos ({tiktokCount} TikTok · {igCount} Instagram)
                </div>
                <ul className="max-h-56 space-y-1.5 overflow-y-auto pr-1">
                  {perfiles.map((p, i) => (
                    <li key={`${p.plataforma}-${p.username}`} className="flex items-center justify-between rounded-lg border px-3 py-2" style={{ borderColor: "var(--border)" }}>
                      <span className="flex min-w-0 items-center gap-2.5 text-sm">
                        <PlatChip plataforma={p.plataforma} />
                        <span className="truncate font-medium">@{p.username}</span>
                        <span className="font-mono-data hidden truncate text-[0.68rem] sm:block" style={{ color: "var(--text-faint)" }}>
                          {urlBase(p)}
                        </span>
                      </span>
                      <button onClick={() => setPerfiles((prev) => prev.filter((_, j) => j !== i))} className="ml-2 shrink-0 text-xs hover:opacity-70" style={{ color: "var(--text-faint)" }}>
                        Quitar
                      </button>
                    </li>
                  ))}
                </ul>
              </div>
            )}

            <div className="flex justify-between pt-2">
              <button onClick={() => setPaso(1)} className="btn-ghost">Atrás</button>
              <button onClick={() => setPaso(3)} className="btn-primary">Continuar</button>
            </div>
          </div>
        )}

        {paso === 3 && (
          <div className="space-y-5">
            <div>
              <label className="mb-1.5 block text-sm font-medium">¿Qué contenido quieres trackear?</label>
              <div className="space-y-2.5">
                <ScopeOption
                  activo={scope === "todo"}
                  onClick={() => setScope("todo")}
                  titulo="Todas las publicaciones de los talentos"
                  desc="Cada contenido que publiquen entra a la campaña."
                />
                <ScopeOption
                  activo={scope === "filtrado"}
                  onClick={() => setScope("filtrado")}
                  titulo="Solo contenidos con mis # o @"
                  desc="El pedido típico de marca: solo lo que mencione #TuMarca o @tumarca cuenta."
                />
              </div>
            </div>

            <div>
              <label className="mb-1.5 block text-sm font-medium">
                # y @ oficiales {scope === "todo" && <span style={{ color: "var(--text-faint)" }}>· opcional, para medir conversación</span>}
              </label>
              <input
                className="input-field"
                placeholder="#los100reality @los100reality #GoGreen"
                value={tagsTexto}
                onChange={(e) => setTagsTexto(e.target.value)}
              />
              {(tagsParseados.hashtags.length > 0 || tagsParseados.menciones.length > 0) && (
                <div className="mt-2.5 flex flex-wrap gap-1.5">
                  {tagsParseados.hashtags.map((h) => (
                    <span key={h} className="font-mono-data rounded-full px-2.5 py-1 text-[0.7rem]" style={{ background: "var(--cobalto-soft)", color: "var(--cobalto)" }}>#{h}</span>
                  ))}
                  {tagsParseados.menciones.map((m) => (
                    <span key={m} className="font-mono-data rounded-full px-2.5 py-1 text-[0.7rem]" style={{ background: "var(--surface-2)", color: "var(--text-dim)" }}>@{m}</span>
                  ))}
                </div>
              )}
              {tagsParseados.sueltos.length > 0 && (
                <p className="mt-2 text-xs" style={{ color: "var(--alerta)" }}>
                  Escribe cada término con # o @ al inicio — no reconocí: {tagsParseados.sueltos.join(", ")}
                </p>
              )}
            </div>

            <div className="flex justify-between pt-2">
              <button onClick={() => setPaso(2)} className="btn-ghost">Atrás</button>
              <button onClick={() => setPaso(4)} className="btn-primary" disabled={scope === "filtrado" && tagsParseados.hashtags.length + tagsParseados.menciones.length === 0}>
                Continuar
              </button>
            </div>
          </div>
        )}

        {paso === 4 && (
          <div className="space-y-5">
            <div>
              <h2 className="font-display text-lg font-bold" style={{ color: "var(--ink)" }}>Resumen — esto es lo que Metrika va a monitorear</h2>
              <p className="mt-1 text-xs leading-relaxed" style={{ color: "var(--text-faint)" }}>
                Con estos parámetros Metrika recolecta y analiza el contenido que alimenta tu reporte.
              </p>
            </div>
            <dl className="space-y-3 text-sm">
              <ResumenItem k="Campaña" v={`${nombre} · ${fechaInicio}${fechaFin ? ` → ${fechaFin}` : " (sin fecha de fin)"}`} />
              <ResumenItem k="Perfiles a trackear" v={`${tiktokCount} en TikTok · ${igCount} en Instagram`} />
              <ResumenItem
                k="Alcance"
                v={scope === "todo" ? "Todas las publicaciones de los talentos" : `Solo contenidos con: ${[...tagsParseados.hashtags.map((h) => `#${h}`), ...tagsParseados.menciones.map((m) => `@${m}`)].join(" ")}`}
              />
              {tagsParseados.hashtags.length + tagsParseados.menciones.length > 0 && scope === "todo" && (
                <ResumenItem k="Conversación a medir" v={[...tagsParseados.hashtags.map((h) => `#${h}`), ...tagsParseados.menciones.map((m) => `@${m}`)].join(" ")} />
              )}
              <ResumenItem k="Inversión" v={presupuesto ? `USD ${Number(presupuesto).toLocaleString("es-CO")}` : "No registrada — el ROI quedará pendiente"} />
            </dl>

            {error && (
              <p className="rounded-lg px-3.5 py-2.5 text-sm" style={{ background: "rgba(229,72,77,0.08)", color: "var(--alerta)" }}>
                {error}
              </p>
            )}

            <div className="flex justify-between pt-2">
              <button onClick={() => setPaso(3)} className="btn-ghost">Atrás</button>
              <button onClick={crear} disabled={loading} className="btn-primary disabled:opacity-60">
                {loading ? "Creando…" : "Crear campaña"}
              </button>
            </div>
          </div>
        )}
      </div>
    </div>
  );
}

function ScopeOption({ activo, onClick, titulo, desc }: { activo: boolean; onClick: () => void; titulo: string; desc: string }) {
  return (
    <button
      onClick={onClick}
      className="w-full rounded-xl border p-4 text-left transition"
      style={
        activo
          ? { borderColor: "var(--cobalto)", background: "var(--cobalto-soft)" }
          : { borderColor: "var(--border-strong)" }
      }
    >
      <div className="flex items-center gap-2.5">
        <span
          className="flex h-4 w-4 items-center justify-center rounded-full border-2"
          style={{ borderColor: activo ? "var(--cobalto)" : "var(--border-strong)" }}
        >
          {activo && <span className="h-2 w-2 rounded-full" style={{ background: "var(--cobalto)" }} />}
        </span>
        <span className="text-sm font-semibold" style={{ color: "var(--ink)" }}>{titulo}</span>
      </div>
      <p className="mt-1 pl-6.5 text-xs leading-relaxed" style={{ color: "var(--text-dim)" }}>{desc}</p>
    </button>
  );
}

function ResumenItem({ k, v }: { k: string; v: string }) {
  return (
    <div className="flex gap-4 rounded-xl border px-4 py-3" style={{ borderColor: "var(--border)" }}>
      <dt className="w-40 shrink-0 font-medium" style={{ color: "var(--text-dim)" }}>{k}</dt>
      <dd style={{ color: "var(--ink)" }}>{v}</dd>
    </div>
  );
}
