"use client";

/* Compartir con sponsor v2: los # y @ se eligen de los facets REALES de la
   campaña (chips clicables — mitigar el error de digitar un tag que no
   existe), con operador AND/OR para componer la regla. */

import { useEffect, useState } from "react";

import type { Facets } from "@/lib/api";

export function ShareButton({ campaignId }: { campaignId: number }) {
  const [open, setOpen] = useState(false);
  return (
    <>
      <button onClick={() => setOpen(true)} className="btn-primary !px-4 !py-2 text-sm">
        <svg viewBox="0 0 24 24" className="h-4 w-4" fill="none" stroke="currentColor" strokeWidth={2} strokeLinecap="round" strokeLinejoin="round">
          <circle cx="6" cy="12" r="2.5" />
          <circle cx="17" cy="6" r="2.5" />
          <circle cx="17" cy="18" r="2.5" />
          <path d="M8.3 10.8 L14.8 7.2 M8.3 13.2 L14.8 16.8" />
        </svg>
        Compartir con sponsor
      </button>
      {open && <ShareModal campaignId={campaignId} onClose={() => setOpen(false)} />}
    </>
  );
}

function ShareModal({ campaignId, onClose }: { campaignId: number; onClose: () => void }) {
  const [facets, setFacets] = useState<Facets | null>(null);
  const [modo, setModo] = useState<"todo" | "reglas">("todo");
  const [operador, setOperador] = useState<"OR" | "AND">("OR");
  const [hashtagsSel, setHashtagsSel] = useState<string[]>([]);
  const [mencionesSel, setMencionesSel] = useState<string[]>([]);
  const [email, setEmail] = useState("");
  const [link, setLink] = useState<string | null>(null);
  const [copiado, setCopiado] = useState(false);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    fetch(`/api/proxy/campaigns/${campaignId}/facets`)
      .then((r) => r.json())
      .then((j) => setFacets(j.data))
      .catch(() => setFacets({ hashtags: [], menciones: [] }));
  }, [campaignId]);

  function toggle(lista: string[], setLista: (v: string[]) => void, valor: string) {
    setLista(lista.includes(valor) ? lista.filter((v) => v !== valor) : [...lista, valor]);
  }

  const seleccionados = hashtagsSel.length + mencionesSel.length;

  async function crear() {
    setLoading(true);
    setError(null);
    const body =
      modo === "todo"
        ? { tipo_filtro: "todo", sponsor_email: email || null }
        : {
            tipo_filtro: "reglas",
            reglas: { operador, hashtags: hashtagsSel, menciones: mencionesSel },
            sponsor_email: email || null,
          };
    const res = await fetch(`/api/proxy/campaigns/${campaignId}/shares`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(body),
    });
    const json = await res.json();
    setLoading(false);
    if (!res.ok) {
      setError(json?.error?.message ?? "No se pudo generar el link");
      return;
    }
    setLink(`${window.location.origin}/share/${json.data.token}`);
  }

  async function copiar() {
    if (!link) return;
    await navigator.clipboard.writeText(link);
    setCopiado(true);
    setTimeout(() => setCopiado(false), 1800);
  }

  return (
    <div
      className="fixed inset-0 z-50 flex items-center justify-center p-6"
      style={{ background: "rgba(15,18,23,0.4)", backdropFilter: "blur(4px)" }}
      onClick={onClose}
    >
      <div className="card flex max-h-[88vh] w-full max-w-lg flex-col overflow-hidden" style={{ boxShadow: "var(--shadow-float)" }} onClick={(e) => e.stopPropagation()}>
        <div className="border-b p-6 pb-5" style={{ borderColor: "var(--border)" }}>
          <h3 className="font-display text-lg font-bold" style={{ color: "var(--ink)" }}>
            Compartir con un sponsor
          </h3>
          <p className="mt-1 text-sm" style={{ color: "var(--text-dim)" }}>
            Link de solo lectura con el corte exacto que quieres mostrar. Nunca expone inversión ni ROI.
          </p>
        </div>

        {!link ? (
          <>
            <div className="flex-1 space-y-5 overflow-y-auto p-6">
              <div className="flex gap-2">
                {(
                  [
                    ["todo", "Toda la campaña"],
                    ["reglas", "Con reglas de # y @"],
                  ] as const
                ).map(([m, label]) => (
                  <button
                    key={m}
                    onClick={() => setModo(m)}
                    className="flex-1 rounded-xl border px-3 py-2.5 text-xs font-medium transition"
                    style={
                      modo === m
                        ? { borderColor: "var(--cobalto)", background: "var(--cobalto-soft)", color: "var(--cobalto)" }
                        : { borderColor: "var(--border-strong)", color: "var(--text-dim)" }
                    }
                  >
                    {label}
                  </button>
                ))}
              </div>

              {modo === "reglas" && (
                <>
                  <div>
                    <div className="mb-2 flex items-center justify-between">
                      <span className="text-xs font-medium" style={{ color: "var(--text-dim)" }}>
                        Mostrar contenidos que cumplan
                      </span>
                      <div className="flex overflow-hidden rounded-lg border" style={{ borderColor: "var(--border-strong)" }}>
                        {(["OR", "AND"] as const).map((op) => (
                          <button
                            key={op}
                            onClick={() => setOperador(op)}
                            className="font-mono-data px-3 py-1.5 text-[0.68rem] font-medium transition"
                            style={
                              operador === op
                                ? { background: "var(--cobalto)", color: "#fff" }
                                : { background: "var(--surface)", color: "var(--text-dim)" }
                            }
                          >
                            {op === "OR" ? "CUALQUIERA (OR)" : "TODOS (AND)"}
                          </button>
                        ))}
                      </div>
                    </div>
                    <p className="text-[0.7rem] leading-relaxed" style={{ color: "var(--text-faint)" }}>
                      {operador === "OR"
                        ? "El sponsor verá contenidos que tengan al menos uno de los términos elegidos."
                        : "El sponsor verá solo contenidos que tengan todos los términos elegidos."}
                    </p>
                  </div>

                  {facets === null ? (
                    <p className="py-4 text-center text-xs" style={{ color: "var(--text-faint)" }}>
                      Cargando los # y @ de tu campaña…
                    </p>
                  ) : (
                    <>
                      <div>
                        <div className="mb-2 text-xs font-medium" style={{ color: "var(--text-dim)" }}>
                          Hashtags de la campaña
                        </div>
                        <div className="flex max-h-32 flex-wrap gap-1.5 overflow-y-auto">
                          {facets.hashtags.map((h) => {
                            const activo = hashtagsSel.includes(h.valor);
                            return (
                              <button
                                key={h.valor}
                                onClick={() => toggle(hashtagsSel, setHashtagsSel, h.valor)}
                                className="font-mono-data rounded-full border px-2.5 py-1 text-[0.7rem] transition"
                                style={
                                  activo
                                    ? { borderColor: "var(--cobalto)", background: "var(--cobalto)", color: "#fff" }
                                    : { borderColor: "var(--border-strong)", color: "var(--text-dim)" }
                                }
                              >
                                #{h.valor} <span style={{ opacity: 0.65 }}>{h.posts}</span>
                              </button>
                            );
                          })}
                        </div>
                      </div>
                      <div>
                        <div className="mb-2 text-xs font-medium" style={{ color: "var(--text-dim)" }}>
                          Menciones y talentos
                        </div>
                        <div className="flex max-h-32 flex-wrap gap-1.5 overflow-y-auto">
                          {facets.menciones.map((m) => {
                            const activo = mencionesSel.includes(m.valor);
                            return (
                              <button
                                key={m.valor}
                                onClick={() => toggle(mencionesSel, setMencionesSel, m.valor)}
                                className="font-mono-data rounded-full border px-2.5 py-1 text-[0.7rem] transition"
                                style={
                                  activo
                                    ? { borderColor: "var(--cobalto)", background: "var(--cobalto)", color: "#fff" }
                                    : { borderColor: "var(--border-strong)", color: "var(--text-dim)" }
                                }
                              >
                                @{m.valor} <span style={{ opacity: 0.65 }}>{m.posts}</span>
                              </button>
                            );
                          })}
                        </div>
                      </div>
                    </>
                  )}
                </>
              )}

              <input
                className="input-field"
                type="email"
                placeholder="Email del sponsor (opcional)"
                value={email}
                onChange={(e) => setEmail(e.target.value)}
              />

              {error && (
                <p className="text-sm" style={{ color: "var(--alerta)" }}>
                  {error}
                </p>
              )}
            </div>

            <div className="flex justify-end gap-3 border-t p-5" style={{ borderColor: "var(--border)" }}>
              <button onClick={onClose} className="btn-ghost !px-4 !py-2 text-sm">
                Cancelar
              </button>
              <button
                onClick={crear}
                disabled={loading || (modo === "reglas" && seleccionados === 0)}
                className="btn-primary !px-4 !py-2 text-sm disabled:opacity-60"
              >
                {loading ? "Generando…" : "Generar invitación"}
              </button>
            </div>
          </>
        ) : (
          <div className="space-y-4 p-6">
            <div
              className="font-mono-data rounded-xl border px-3.5 py-3 text-xs break-all"
              style={{ borderColor: "var(--border-strong)", background: "var(--bg-soft)", color: "var(--text)" }}
            >
              {link}
            </div>
            {modo === "reglas" && (
              <p className="text-xs leading-relaxed" style={{ color: "var(--text-dim)" }}>
                Regla aplicada: {operador === "OR" ? "cualquiera de" : "todos"}{" "}
                {[...hashtagsSel.map((h) => `#${h}`), ...mencionesSel.map((m) => `@${m}`)].join(" · ")}
              </p>
            )}
            <div className="flex justify-end gap-3">
              <button onClick={onClose} className="btn-ghost !px-4 !py-2 text-sm">
                Cerrar
              </button>
              <button onClick={copiar} className="btn-primary !px-4 !py-2 text-sm">
                {copiado ? "✓ Copiado" : "Copiar link"}
              </button>
            </div>
            <p className="text-xs leading-relaxed" style={{ color: "var(--text-faint)" }}>
              El envío automático por email llega con la integración de correo — por ahora comparte el link directamente.
            </p>
          </div>
        )}
      </div>
    </div>
  );
}
