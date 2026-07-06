"use client";

/* Navegación jerárquica: el espacio de trabajo (Campañas + crear) arriba,
   y debajo el CONTEXTO de la campaña activa — su nombre como grupo y las
   vistas (Resumen, Contenidos, Talentos, Configuración) indentadas bajo
   ella. Las vistas no compiten al mismo nivel con el listado. */

import Link from "next/link";
import { usePathname, useRouter, useSearchParams } from "next/navigation";
import { useEffect, useState } from "react";

import { BrandMark, Wordmark } from "@/components/BrandMark";

type CampaniaMin = { id: number; nombre: string; estado: string };

const VISTAS = [
  {
    href: "/app/resumen",
    label: "Resumen",
    icon: (
      <svg viewBox="0 0 24 24" className="h-4 w-4" fill="none" stroke="currentColor" strokeWidth={1.8} strokeLinecap="round">
        <path d="M4 19 L4 12 M10 19 L10 7 M16 19 L16 10 M21 19 L21 4" />
      </svg>
    ),
  },
  {
    href: "/app/contenidos",
    label: "Contenidos",
    icon: (
      <svg viewBox="0 0 24 24" className="h-4 w-4" fill="none" stroke="currentColor" strokeWidth={1.8} strokeLinecap="round" strokeLinejoin="round">
        <rect x="4" y="5" width="16" height="14" rx="2.5" />
        <path d="M10 9.5 L14.5 12 L10 14.5 Z" fill="currentColor" stroke="none" />
      </svg>
    ),
  },
  {
    href: "/app/talentos",
    label: "Talentos",
    icon: (
      <svg viewBox="0 0 24 24" className="h-4 w-4" fill="none" stroke="currentColor" strokeWidth={1.8} strokeLinecap="round" strokeLinejoin="round">
        <path d="M12 3 L20 20 L4 20 Z M8.5 14 h7 M6.6 17.5 h10.8" />
      </svg>
    ),
  },
  {
    href: "/app/campana",
    label: "Configuración",
    icon: (
      <svg viewBox="0 0 24 24" className="h-4 w-4" fill="none" stroke="currentColor" strokeWidth={1.8} strokeLinecap="round" strokeLinejoin="round">
        <circle cx="12" cy="12" r="3" />
        <path d="M12 2.5 v3 M12 18.5 v3 M2.5 12 h3 M18.5 12 h3 M5.3 5.3 l2.1 2.1 M16.6 16.6 l2.1 2.1 M18.7 5.3 l-2.1 2.1 M7.4 16.6 l-2.1 2.1" />
      </svg>
    ),
  },
];

export function AppNav() {
  const pathname = usePathname();
  const router = useRouter();
  const searchParams = useSearchParams();
  const c = searchParams.get("c");
  const [campanias, setCampanias] = useState<CampaniaMin[]>([]);

  useEffect(() => {
    fetch("/api/proxy/campaigns")
      .then((r) => r.json())
      .then((j) => setCampanias(j.data ?? []))
      .catch(() => setCampanias([]));
  }, [pathname]);

  const actual = c
    ? (campanias.find((x) => x.id === Number(c)) ?? campanias[0])
    : campanias[0];
  const conCampania = (href: string) => (actual ? `${href}?c=${actual.id}` : href);

  async function logout() {
    await fetch("/api/session", { method: "DELETE" });
    router.push("/");
    router.refresh();
  }

  return (
    <aside
      className="sticky top-0 flex h-screen w-60 shrink-0 flex-col border-r max-md:hidden"
      style={{ borderColor: "var(--border)", background: "var(--bg-soft)" }}
    >
      <Link href="/app" className="flex items-center gap-2.5 px-5 pt-6 pb-7">
        <BrandMark size={24} />
        <Wordmark size="text-lg" />
      </Link>

      <nav className="flex-1 overflow-y-auto px-3">
        {/* Espacio de trabajo */}
        <div className="font-mono-data px-3 pb-2 text-[0.6rem] tracking-[0.14em] uppercase" style={{ color: "var(--text-faint)" }}>
          Espacio de trabajo
        </div>
        <Item
          href="/app"
          activo={pathname === "/app"}
          icon={
            <svg viewBox="0 0 24 24" className="h-4.5 w-4.5" fill="none" stroke="currentColor" strokeWidth={1.8} strokeLinecap="round" strokeLinejoin="round">
              <rect x="3.5" y="4" width="7.5" height="7.5" rx="1.5" />
              <rect x="13" y="4" width="7.5" height="7.5" rx="1.5" />
              <rect x="3.5" y="13.5" width="7.5" height="7.5" rx="1.5" />
              <rect x="13" y="13.5" width="7.5" height="7.5" rx="1.5" />
            </svg>
          }
        >
          Campañas
        </Item>
        <Link
          href="/app/nueva"
          className="mt-1.5 flex items-center justify-center gap-2 rounded-xl border border-dashed px-3.5 py-2 text-[0.82rem] font-medium transition hover:brightness-95"
          style={{ borderColor: "var(--border-strong)", color: "var(--cobalto)", background: "var(--surface)" }}
        >
          <svg viewBox="0 0 24 24" className="h-3.5 w-3.5" fill="none" stroke="currentColor" strokeWidth={2.2} strokeLinecap="round">
            <path d="M12 5 v14 M5 12 h14" />
          </svg>
          Crear campaña
        </Link>

        {/* Contexto: campaña activa y sus vistas */}
        {actual && (
          <div className="mt-7">
            <div className="font-mono-data px-3 pb-1 text-[0.6rem] tracking-[0.14em] uppercase" style={{ color: "var(--text-faint)" }}>
              Campaña activa
            </div>
            <div className="flex items-center gap-2 px-3 py-1.5">
              {actual.estado === "activa" && (
                <span className="badge-dot h-1.5 w-1.5 shrink-0 rounded-full" style={{ background: "var(--alza)" }} />
              )}
              <span className="truncate text-[0.88rem] font-semibold" style={{ color: "var(--ink)" }}>
                {actual.nombre}
              </span>
              {campanias.length > 1 && (
                <Link href="/app" className="ml-auto shrink-0 text-[0.66rem] font-medium" style={{ color: "var(--cobalto)" }} title="Cambiar de campaña">
                  cambiar
                </Link>
              )}
            </div>
            <div className="mt-1 ml-4 space-y-0.5 border-l pl-2" style={{ borderColor: "var(--border-strong)" }}>
              {VISTAS.map((v) => (
                <Item key={v.href} href={conCampania(v.href)} activo={pathname === v.href} icon={v.icon} compacto>
                  {v.label}
                </Item>
              ))}
            </div>
          </div>
        )}
      </nav>

      <div className="border-t px-3 py-4" style={{ borderColor: "var(--border)" }}>
        <button
          onClick={logout}
          className="flex w-full items-center gap-3 rounded-xl px-3.5 py-2.5 text-sm transition hover:opacity-70"
          style={{ color: "var(--text-dim)" }}
        >
          <svg viewBox="0 0 24 24" className="h-4.5 w-4.5" fill="none" stroke="currentColor" strokeWidth={1.8} strokeLinecap="round" strokeLinejoin="round">
            <path d="M15 4 h4 v16 h-4 M10 17 l5-5 -5-5 M15 12 H3" />
          </svg>
          Cerrar sesión
        </button>
      </div>
    </aside>
  );
}

function Item({
  href,
  activo,
  icon,
  compacto,
  children,
}: {
  href: string;
  activo: boolean;
  icon: React.ReactNode;
  compacto?: boolean;
  children: React.ReactNode;
}) {
  return (
    <Link
      href={href}
      className={`flex items-center gap-2.5 rounded-xl px-3 font-medium transition ${compacto ? "py-2 text-[0.84rem]" : "py-2.5 text-sm"}`}
      style={
        activo
          ? { background: "var(--surface)", color: "var(--ink)", boxShadow: "var(--shadow-card)" }
          : { color: "var(--text-dim)" }
      }
    >
      <span style={{ color: activo ? "var(--cobalto)" : "var(--text-faint)" }}>{icon}</span>
      {children}
    </Link>
  );
}
