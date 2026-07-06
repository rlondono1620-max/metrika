"use client";

/* Avatar con foto real y triple respaldo:
   1. proxy propio (/api/img/avatar/{id}) — el backend descarga la foto del
      CDN de la plataforma, que bloquea el hotlink directo del navegador,
   2. para Instagram, resolvedor público de avatares (404 limpio si falla),
   3. monograma de iniciales — nunca un ícono roto. */

import { useMemo, useState } from "react";

import { Avatar } from "@/components/ui";

export function AvatarFoto({
  nombre,
  src,
  concursanteId,
  plataforma,
  size = 40,
}: {
  nombre: string;
  src?: string | null;
  concursanteId?: number;
  plataforma?: "tiktok" | "instagram";
  size?: number;
}) {
  const candidatos = useMemo(() => {
    const lista: string[] = [];
    if (concursanteId && src) lista.push(`/api/img/avatar/${concursanteId}`);
    if (plataforma === "instagram") {
      const usuario = nombre.replace(/^@/, "").trim();
      if (usuario) lista.push(`https://unavatar.io/instagram/${encodeURIComponent(usuario)}?fallback=false`);
    }
    return lista;
  }, [concursanteId, src, plataforma, nombre]);
  const [idx, setIdx] = useState(0);

  if (idx >= candidatos.length) return <Avatar nombre={nombre} size={size} />;
  return (
    // eslint-disable-next-line @next/next/no-img-element
    <img
      src={candidatos[idx]}
      alt=""
      width={size}
      height={size}
      referrerPolicy="no-referrer"
      loading="lazy"
      onError={() => setIdx((i) => i + 1)}
      className="shrink-0 rounded-full object-cover"
      style={{ width: size, height: size, background: "var(--surface-2)" }}
    />
  );
}
