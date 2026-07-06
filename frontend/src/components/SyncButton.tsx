"use client";

/* Actualizar datos: Metrika inicia la recolección en las plataformas y
   hace polling hasta que los datos quedan guardados; luego refresca. */

import { useRouter } from "next/navigation";
import { useCallback, useEffect, useRef, useState } from "react";

type SyncRunOut = {
  id: number;
  plataforma: string;
  status: string;
  items_importados: number;
  error: string | null;
};

export function SyncButton({ campaignId, grande = false }: { campaignId: number; grande?: boolean }) {
  const router = useRouter();
  const [estado, setEstado] = useState<"idle" | "corriendo" | "ok" | "error">("idle");
  const [detalle, setDetalle] = useState<string | null>(null);
  const timer = useRef<ReturnType<typeof setTimeout> | null>(null);

  const poll = useCallback(async () => {
    const res = await fetch(`/api/proxy/campaigns/${campaignId}/sync/status`);
    const json = await res.json();
    if (!res.ok) {
      setEstado("error");
      setDetalle(json?.error?.message ?? "Error consultando el estado");
      return;
    }
    const { en_curso, runs } = json.data as { en_curso: boolean; runs: SyncRunOut[] };
    if (en_curso) {
      setDetalle("Recolectando contenido de TikTok e Instagram…");
      timer.current = setTimeout(poll, 5000);
      return;
    }
    const fallidos = runs.filter((r) => r.status !== "IMPORTED" && r.status !== "RUNNING");
    const importados = runs
      .filter((r) => r.status === "IMPORTED")
      .reduce((s, r) => s + r.items_importados, 0);
    if (fallidos.length > 0 && importados === 0) {
      setEstado("error");
      setDetalle(fallidos[0].error ?? `Run ${fallidos[0].status}`);
      return;
    }
    setEstado("ok");
    setDetalle(`${importados} contenidos importados`);
    router.refresh();
  }, [campaignId, router]);

  useEffect(() => () => {
    if (timer.current) clearTimeout(timer.current);
  }, []);

  async function iniciar() {
    setEstado("corriendo");
    setDetalle("Iniciando la recolección de datos…");
    const res = await fetch(`/api/proxy/campaigns/${campaignId}/sync`, { method: "POST" });
    const json = await res.json();
    if (!res.ok) {
      setEstado("error");
      setDetalle(json?.error?.message ?? "No se pudo iniciar la sincronización");
      return;
    }
    timer.current = setTimeout(poll, 4000);
  }

  return (
    <div className={grande ? "text-center" : "flex items-center gap-3"}>
      <button
        onClick={iniciar}
        disabled={estado === "corriendo"}
        className={`btn-primary text-sm disabled:opacity-60 ${grande ? "!px-8 !py-3.5 text-base" : "!px-4 !py-2"}`}
      >
        {estado === "corriendo" ? (
          <>
            <span className="badge-dot h-2 w-2 rounded-full bg-white" />
            Actualizando…
          </>
        ) : (
          <>
            <svg viewBox="0 0 24 24" className="h-4 w-4" fill="none" stroke="currentColor" strokeWidth={2} strokeLinecap="round" strokeLinejoin="round">
              <path d="M21 12a9 9 0 1 1-2.64-6.36M21 3v6h-6" />
            </svg>
            Actualizar datos
          </>
        )}
      </button>
      {detalle && (
        <p
          className={`text-xs ${grande ? "mt-3" : ""}`}
          style={{ color: estado === "error" ? "var(--alerta)" : estado === "ok" ? "var(--alza)" : "var(--text-dim)" }}
        >
          {detalle}
        </p>
      )}
    </div>
  );
}
