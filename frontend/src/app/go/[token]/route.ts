import { NextRequest, NextResponse } from "next/server";

import { API_URL } from "@/lib/api";

// Link corto medible: /go/{token} → el backend cuenta el click y entrega el
// destino final (tienda de la campaña).
export async function GET(
  _req: NextRequest,
  { params }: { params: Promise<{ token: string }> },
) {
  const { token } = await params;
  const res = await fetch(`${API_URL}/go/${token}`, { redirect: "manual", cache: "no-store" }).catch(
    () => null,
  );
  const destino = res?.headers.get("location");
  if (destino) return NextResponse.redirect(destino, 302);
  return NextResponse.redirect(new URL("/", _req.url), 302);
}
