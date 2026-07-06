import { NextRequest, NextResponse } from "next/server";

import { apiLogin, apiRegister } from "@/lib/api";
import { SESSION_COOKIE } from "@/lib/auth";

export async function POST(req: NextRequest) {
  const body = await req.json();
  try {
    const result =
      body.mode === "register"
        ? await apiRegister(body.nombre, body.email)
        : await apiLogin(body.email);

    const res = NextResponse.json({ ok: true, rol: result.rol });
    res.cookies.set(SESSION_COOKIE, result.access_token, {
      httpOnly: true,
      sameSite: "lax",
      secure: process.env.NODE_ENV === "production",
      maxAge: 60 * 60 * 8,
      path: "/",
    });
    return res;
  } catch (e) {
    const err = e as { status?: number; message?: string };
    return NextResponse.json(
      { ok: false, message: err.message ?? "Error de autenticación" },
      { status: err.status ?? 500 },
    );
  }
}

export async function DELETE() {
  const res = NextResponse.json({ ok: true });
  res.cookies.delete(SESSION_COOKIE);
  return res;
}
