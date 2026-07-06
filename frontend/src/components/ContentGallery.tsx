"use client";

/* Galería de contenidos: cada tarjeta monta directamente el reproductor
   embebido oficial de la plataforma (iframe público, sin API keys) — el
   contenido se ve de inmediato, sin click previo. "Ver métricas" abre el
   detalle completo. Los iframes cargan lazy para no pesar la página. */

import { useState } from "react";

import { AvatarFoto } from "@/components/AvatarFoto";
import { PlatChip, ScoreBadge } from "@/components/ui";
import type { PostMetrics } from "@/lib/api";
import { fmt, fmtFecha, fmtPct, fmtUSD } from "@/lib/format";

function embedUrl(p: PostMetrics): string {
  return p.plataforma === "tiktok"
    ? `https://www.tiktok.com/embed/v2/${p.post_id}`
    : `https://www.instagram.com/p/${p.post_id}/embed`;
}

export function ContentGallery({ posts }: { posts: PostMetrics[] }) {
  const [activo, setActivo] = useState<PostMetrics | null>(null);

  return (
    <>
      <div className="grid gap-6 sm:grid-cols-2 xl:grid-cols-3">
        {posts.map((p) => (
          <article key={`${p.plataforma}-${p.post_id}`} className="card flex flex-col overflow-hidden" style={{ boxShadow: "var(--shadow-card)" }}>
            {/* Reproductor embebido visible de una vez. En Instagram el embed
                trae header, botones y caja de comentarios: se recorta con
                overflow para mostrar SOLO el área del contenido — el detalle
                completo vive en "Abrir en Instagram". */}
            <div
              className="relative w-full overflow-hidden"
              style={{
                background: "var(--surface-2)",
                height: p.plataforma === "tiktok" ? 620 : 500,
              }}
            >
              {p.plataforma === "tiktok" ? (
                <iframe
                  src={embedUrl(p)}
                  title={p.caption ?? p.post_id}
                  loading="lazy"
                  allow="encrypted-media; fullscreen; picture-in-picture"
                  allowFullScreen
                  className="h-full w-full border-0"
                  style={{ background: "var(--surface-2)" }}
                />
              ) : (
                <iframe
                  src={embedUrl(p)}
                  title={p.caption ?? p.post_id}
                  loading="lazy"
                  allow="encrypted-media; fullscreen; picture-in-picture"
                  allowFullScreen
                  className="absolute left-0 w-full border-0"
                  style={{
                    background: "var(--surface-2)",
                    top: -55,
                    height: "calc(100% + 55px + 220px)",
                  }}
                />
              )}
            </div>

            <div className="flex flex-1 flex-col p-5">
              <div className="flex items-center gap-2.5">
                <AvatarFoto nombre={p.username} src={p.avatar_autor} concursanteId={p.concursante_id} plataforma={p.plataforma} size={30} />
                <span className="min-w-0 flex-1 truncate text-sm font-semibold" style={{ color: "var(--ink)" }}>
                  @{p.username}
                </span>
                <PlatChip plataforma={p.plataforma} />
                <span className="font-mono-data text-[0.7rem]" style={{ color: "var(--text-faint)" }}>
                  {fmtFecha(p.fecha_publicacion)}
                </span>
              </div>
              <div className="mt-3.5 grid grid-cols-4 gap-2 border-t pt-3.5" style={{ borderColor: "var(--border)" }}>
                <MiniStat label="Views" value={p.views !== null ? fmt(p.views) : "—"} />
                <MiniStat label="Eng." value={fmt(p.engagement)} />
                <MiniStat label="ER" value={fmtPct(p.er_followers_pct, 1)} />
                <MiniStat label="EMV" value={fmtUSD(p.emv_usd)} />
              </div>
              <div className="mt-3.5 flex items-center justify-between border-t pt-3.5" style={{ borderColor: "var(--border)" }}>
                <ScoreBadge score={p.score} />
                <button
                  onClick={() => setActivo(p)}
                  className="text-sm font-medium transition hover:opacity-75"
                  style={{ color: "var(--cobalto)" }}
                >
                  Ver métricas completas →
                </button>
              </div>
            </div>
          </article>
        ))}
      </div>

      {activo && (
        <div
          className="fixed inset-0 z-50 flex items-center justify-center p-4"
          style={{ background: "rgba(15,18,23,0.55)", backdropFilter: "blur(6px)" }}
          onClick={() => setActivo(null)}
        >
          <div
            className="card w-full max-w-sm p-6"
            style={{ boxShadow: "var(--shadow-float)" }}
            onClick={(e) => e.stopPropagation()}
          >
            <div className="flex items-center justify-between">
              <div className="flex items-center gap-2.5">
                <AvatarFoto nombre={activo.username} src={activo.avatar_autor} concursanteId={activo.concursante_id} plataforma={activo.plataforma} size={34} />
                <div>
                  <div className="text-sm font-semibold" style={{ color: "var(--ink)" }}>@{activo.username}</div>
                  <div className="font-mono-data text-[0.68rem]" style={{ color: "var(--text-faint)" }}>
                    {fmtFecha(activo.fecha_publicacion)} · {activo.tipo_contenido ?? "contenido"}
                  </div>
                </div>
              </div>
              <button onClick={() => setActivo(null)} className="text-sm hover:opacity-70" style={{ color: "var(--text-faint)" }}>
                ✕
              </button>
            </div>
            {activo.caption && (
              <p className="mt-3 line-clamp-3 text-[0.82rem] leading-relaxed" style={{ color: "var(--text-dim)" }}>
                {activo.caption}
              </p>
            )}
            <div className="mt-4 space-y-2.5 border-t pt-4 text-sm" style={{ borderColor: "var(--border)" }}>
              <Fila k="Score Metrika" v={activo.score !== null ? activo.score.toFixed(1) : "—"} />
              <Fila k="Views" v={activo.views !== null ? fmt(activo.views) : "—"} />
              <Fila k="Likes" v={fmt(activo.likes)} />
              <Fila k="Comentarios" v={fmt(activo.comentarios)} />
              <Fila k="Shares" v={activo.shares !== null ? fmt(activo.shares) : "—"} />
              <Fila k="Saves" v={activo.saves !== null ? fmt(activo.saves) : "—"} />
              <Fila k="Reposts" v={activo.reposts !== null ? fmt(activo.reposts) : "—"} />
              <Fila k="Duración" v={activo.duracion_seg !== null ? fmtDuracion(activo.duracion_seg) : "—"} />
              <Fila k="Engagement" v={fmt(activo.engagement)} />
              <Fila k="ER s/followers" v={fmtPct(activo.er_followers_pct, 2)} />
              <Fila k="ER s/views" v={fmtPct(activo.er_views_pct, 2)} />
              <Fila k="Visibility" v={fmtPct(activo.visibility_rate_pct, 1)} />
              <Fila k="EMV" v={fmtUSD(activo.emv_usd)} />
            </div>
            {activo.musica && (
              <p className="mt-3 flex items-center gap-1.5 text-[0.72rem]" style={{ color: "var(--text-dim)" }}>
                <svg viewBox="0 0 24 24" className="h-3.5 w-3.5 shrink-0" fill="none" stroke="currentColor" strokeWidth={2} strokeLinecap="round">
                  <path d="M9 18 V5 l11-2 v13 M9 18 a2.5 2.5 0 1 1-5 0 a2.5 2.5 0 0 1 5 0 Z M20 16 a2.5 2.5 0 1 1-5 0 a2.5 2.5 0 0 1 5 0 Z" />
                </svg>
                <span className="truncate">{activo.musica}</span>
              </p>
            )}
            <p className="mt-3 text-[0.68rem] leading-snug" style={{ color: "var(--text-faint)" }}>
              “—” = la plataforma no expone ese dato públicamente; nunca lo mostramos como cero.
            </p>
            {activo.url && (
              <a href={activo.url} target="_blank" rel="noreferrer" className="btn-ghost mt-4 w-full !py-2 text-xs">
                Abrir en {activo.plataforma === "tiktok" ? "TikTok" : "Instagram"} ↗
              </a>
            )}
          </div>
        </div>
      )}
    </>
  );
}

function fmtDuracion(seg: number): string {
  const m = Math.floor(seg / 60);
  const s = seg % 60;
  return m > 0 ? `${m}:${String(s).padStart(2, "0")} min` : `${s}s`;
}

function MiniStat({ label, value }: { label: string; value: string }) {
  return (
    <div>
      <div className="font-mono-data text-[0.58rem] tracking-[0.08em] uppercase" style={{ color: "var(--text-faint)" }}>
        {label}
      </div>
      <div className="font-mono-data mt-0.5 truncate text-[0.82rem] font-medium" style={{ color: "var(--ink)" }}>
        {value}
      </div>
    </div>
  );
}

function Fila({ k, v }: { k: string; v: string }) {
  return (
    <div className="flex items-baseline justify-between gap-3">
      <span className="text-xs" style={{ color: "var(--text-faint)" }}>{k}</span>
      <span className="font-mono-data text-[0.84rem] font-medium" style={{ color: "var(--ink)" }}>{v}</span>
    </div>
  );
}
