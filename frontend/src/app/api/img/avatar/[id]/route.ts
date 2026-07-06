import { NextRequest, NextResponse } from "next/server";

import { API_URL } from "@/lib/api";

// Proxy de avatares: el backend descarga la foto del CDN (que bloquea el
// hotlink del navegador) y aquí se re-sirve mismo-origen con caché.
export async function GET(
  _req: NextRequest,
  { params }: { params: Promise<{ id: string }> },
) {
  const { id } = await params;
  const res = await fetch(`${API_URL}/media/avatar/${id}`, {
    next: { revalidate: 21600 },
  }).catch(() => null);
  if (!res || !res.ok) {
    return new NextResponse(null, { status: 404 });
  }
  const buf = await res.arrayBuffer();
  return new NextResponse(buf, {
    status: 200,
    headers: {
      "Content-Type": res.headers.get("content-type") ?? "image/jpeg",
      "Cache-Control": "public, max-age=21600",
    },
  });
}
