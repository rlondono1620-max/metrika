"use client";

import Link from "next/link";
import { useRouter } from "next/navigation";
import { useState } from "react";

import { BrandMark, Wordmark } from "@/components/BrandMark";

export function AuthForm({ mode }: { mode: "login" | "register" }) {
  const router = useRouter();
  const [nombre, setNombre] = useState("");
  const [email, setEmail] = useState("");
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);

  const esRegistro = mode === "register";

  async function submit(e: React.FormEvent) {
    e.preventDefault();
    setLoading(true);
    setError(null);
    const res = await fetch("/api/session", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ mode, email, nombre }),
    });
    const json = await res.json();
    if (!res.ok || !json.ok) {
      setError(json.message ?? "No se pudo completar la operación");
      setLoading(false);
      return;
    }
    router.push("/app");
    router.refresh();
  }

  return (
    <div className="flex min-h-screen flex-col items-center justify-center px-6" style={{ background: "var(--bg-soft)" }}>
      <Link href="/" className="mb-8 flex items-center gap-2.5">
        <BrandMark size={28} />
        <Wordmark size="text-2xl" />
      </Link>

      <div className="card w-full max-w-md p-8" style={{ boxShadow: "var(--shadow-float)" }}>
        <h1 className="font-display text-xl font-bold" style={{ color: "var(--ink)" }}>
          {esRegistro ? "Crea tu cuenta" : "Bienvenido de vuelta"}
        </h1>
        <p className="mt-1.5 text-sm" style={{ color: "var(--text-dim)" }}>
          {esRegistro
            ? "Empieza tu prueba gratis — sin tarjeta de crédito."
            : "Ingresa para ver tus campañas en vivo."}
        </p>

        <form onSubmit={submit} className="mt-6 space-y-4">
          {esRegistro && (
            <div>
              <label className="mb-1.5 block text-sm font-medium">Nombre</label>
              <input
                className="input-field"
                placeholder="Tu nombre"
                value={nombre}
                onChange={(e) => setNombre(e.target.value)}
                required
              />
            </div>
          )}
          <div>
            <label className="mb-1.5 block text-sm font-medium">Email</label>
            <input
              className="input-field"
              type="email"
              placeholder="tu@empresa.com"
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              required
            />
          </div>

          {error && (
            <p className="rounded-lg px-3.5 py-2.5 text-sm" style={{ background: "rgba(229,72,77,0.08)", color: "var(--alerta)" }}>
              {error}
            </p>
          )}

          <button type="submit" disabled={loading} className="btn-primary w-full !py-3 disabled:opacity-60">
            {loading ? "Un momento…" : esRegistro ? "Crear cuenta" : "Ingresar"}
          </button>
        </form>

        <p className="mt-5 text-center text-sm" style={{ color: "var(--text-dim)" }}>
          {esRegistro ? (
            <>
              ¿Ya tienes cuenta?{" "}
              <Link href="/login" className="font-medium" style={{ color: "var(--cobalto)" }}>
                Ingresa
              </Link>
            </>
          ) : (
            <>
              ¿Primera vez?{" "}
              <Link href="/register" className="font-medium" style={{ color: "var(--cobalto)" }}>
                Crea tu cuenta gratis
              </Link>
            </>
          )}
        </p>
      </div>

      {!esRegistro && (
        <div className="mt-6 max-w-md text-center text-xs leading-relaxed" style={{ color: "var(--text-faint)" }}>
          Cuentas demo: <code className="font-mono-data">admin@metrika.demo</code> ·{" "}
          <code className="font-mono-data">analista@metrika.demo</code> ·{" "}
          <code className="font-mono-data">cliente@metrika.demo</code>
          <br />
          (autenticación de demostración — Firebase Auth llega con el despliegue en GCP)
        </div>
      )}
    </div>
  );
}
