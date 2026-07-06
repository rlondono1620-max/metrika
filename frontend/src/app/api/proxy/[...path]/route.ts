import { NextRequest, NextResponse } from "next/server";

import { API_URL } from "@/lib/api";
import { SESSION_COOKIE } from "@/lib/auth";

/* Proxy autenticado navegador → backend: adjunta el Bearer token de la
   cookie httpOnly para que el token nunca viva en el cliente. Lo usan el
   wizard de campaña, el modal de compartir y el export XLSX. */

async function forward(req: NextRequest, path: string[]) {
  const token = req.cookies.get(SESSION_COOKIE)?.value;
  if (!token) {
    return NextResponse.json(
      { error: { type: "no_session", message: "Sesión expirada — vuelve a ingresar" } },
      { status: 401 },
    );
  }

  const url = `${API_URL}/${path.join("/")}${req.nextUrl.search}`;
  const backendRes = await fetch(url, {
    method: req.method,
    headers: {
      Authorization: `Bearer ${token}`,
      ...(req.method !== "GET" ? { "Content-Type": "application/json" } : {}),
    },
    body: req.method !== "GET" ? await req.text() : undefined,
    cache: "no-store",
  });

  const contentType = backendRes.headers.get("content-type") ?? "";
  if (!contentType.includes("application/json")) {
    // Binarios (export XLSX): reenviar tal cual
    return new NextResponse(backendRes.body, {
      status: backendRes.status,
      headers: {
        "content-type": contentType,
        "content-disposition": backendRes.headers.get("content-disposition") ?? "",
      },
    });
  }
  return NextResponse.json(await backendRes.json(), { status: backendRes.status });
}

export async function GET(req: NextRequest, ctx: { params: Promise<{ path: string[] }> }) {
  return forward(req, (await ctx.params).path);
}
export async function POST(req: NextRequest, ctx: { params: Promise<{ path: string[] }> }) {
  return forward(req, (await ctx.params).path);
}
export async function PATCH(req: NextRequest, ctx: { params: Promise<{ path: string[] }> }) {
  return forward(req, (await ctx.params).path);
}
export async function DELETE(req: NextRequest, ctx: { params: Promise<{ path: string[] }> }) {
  return forward(req, (await ctx.params).path);
}
