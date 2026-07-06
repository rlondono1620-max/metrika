import Link from "next/link";
import { redirect } from "next/navigation";

import { ContentGallery } from "@/components/ContentGallery";
import { SectionHeader } from "@/components/ui";
import { ApiError, getCampaigns, getContent } from "@/lib/api";
import { getSessionToken } from "@/lib/auth";

export const metadata = { title: "Contenidos — Metrika" };

type Search = Promise<{ q?: string; plat?: string; c?: string }>;

export default async function ContenidosPage({ searchParams }: { searchParams: Search }) {
  const token = await getSessionToken();
  if (!token) redirect("/login");

  const params = await searchParams;
  const campanias = await getCampaigns(token);
  if (campanias.length === 0) redirect("/app");
  const campania = params.c
    ? (campanias.find((x) => x.id === Number(params.c)) ?? campanias[0])
    : campanias[0];

  const contentParams: Record<string, string> = {};
  if (params.q) contentParams.q = params.q;
  if (params.plat) contentParams.platform = params.plat;
  let posts;
  try {
    posts = await getContent(token, campania.id, contentParams);
  } catch (e) {
    if (e instanceof ApiError && e.status === 404) redirect("/app");
    throw e;
  }
  const ordenados = [...posts].sort((a, b) => (b.score ?? -1) - (a.score ?? -1));

  const qs = (extra: Record<string, string>) => {
    const merged = { ...params, ...extra } as Record<string, string>;
    const clean = Object.fromEntries(Object.entries(merged).filter(([, v]) => v));
    const s = new URLSearchParams(clean).toString();
    return s ? `?${s}` : "";
  };

  return (
    <div className="px-6 py-8 md:px-10">
      <div className="mb-8">
        <div className="font-mono-data text-[0.66rem] tracking-[0.12em] uppercase" style={{ color: "var(--text-faint)" }}>
          {campania.nombre}
        </div>
        <h1 className="font-display mt-1 text-2xl font-bold tracking-tight" style={{ color: "var(--ink)" }}>
          Galería de contenidos
        </h1>
        <p className="mt-1.5 text-sm" style={{ color: "var(--text-dim)" }}>
          Reproduce cada contenido sin salir de Metrika, con sus métricas al lado. Ordenados por Score.
        </p>
      </div>

      <SectionHeader
        title={`${ordenados.length} contenidos${params.q ? ` · "${params.q}"` : ""}`}
        right={
          <form method="GET" className="flex items-center gap-2">
            {params.plat && <input type="hidden" name="plat" value={params.plat} />}
            <input name="q" defaultValue={params.q ?? ""} placeholder="Buscar #hashtag o @talento…" className="input-field !w-64 !py-2 text-sm" />
            <button type="submit" className="btn-ghost !px-4 !py-2 text-sm">Buscar</button>
          </form>
        }
      />

      <div className="mb-6 flex gap-2">
        {[
          ["", "Todas"],
          ["tiktok", "TikTok"],
          ["instagram", "Instagram"],
        ].map(([v, label]) => (
          <Link
            key={v}
            href={`/app/contenidos${qs({ plat: v })}`}
            className="rounded-full border px-3.5 py-1.5 text-xs font-medium transition"
            style={
              (params.plat ?? "") === v
                ? { borderColor: "var(--cobalto)", background: "var(--cobalto-soft)", color: "var(--cobalto)" }
                : { borderColor: "var(--border-strong)", color: "var(--text-dim)" }
            }
          >
            {label}
          </Link>
        ))}
      </div>

      <ContentGallery posts={ordenados} />
    </div>
  );
}
