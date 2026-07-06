/* Parsing de perfiles para el wizard: acepta URLs completas (con basura de
   tracking tipo ?sharing=..., ?igsh=..., utm_*) o @handles en bloque
   separados por espacios/comas/saltos de línea. Toda URL se normaliza a su
   forma base — https://www.instagram.com/usuario/ — antes de guardar. */

export type PerfilParseado = {
  username: string;
  plataforma: "tiktok" | "instagram";
  origen: "url" | "handle";
};

const SEGMENTOS_NO_PERFIL = new Set([
  "p",
  "reel",
  "reels",
  "stories",
  "explore",
  "tv",
  "video",
  "share",
  "discover",
  "tag",
  "music",
  "hashtag",
]);

function parseUrl(raw: string): PerfilParseado | null {
  let url: URL;
  try {
    url = new URL(raw.startsWith("http") ? raw : `https://${raw}`);
  } catch {
    return null;
  }
  const host = url.hostname.toLowerCase().replace(/^www\./, "");
  // Se ignora todo query param y fragmento: la URL base es la única fuente
  const segmentos = url.pathname.split("/").filter(Boolean);

  if (host.endsWith("tiktok.com")) {
    const conArroba = segmentos.find((s) => s.startsWith("@"));
    if (conArroba) {
      return { username: conArroba.slice(1).toLowerCase(), plataforma: "tiktok", origen: "url" };
    }
    return null;
  }
  if (host.endsWith("instagram.com")) {
    const primero = segmentos[0]?.toLowerCase();
    if (!primero || SEGMENTOS_NO_PERFIL.has(primero)) return null;
    return { username: primero.replace(/^@/, ""), plataforma: "instagram", origen: "url" };
  }
  return null;
}

export function parsePerfiles(
  texto: string,
  plataformaParaHandles: "tiktok" | "instagram",
): { perfiles: PerfilParseado[]; invalidos: string[] } {
  const tokens = texto
    .split(/[\s,;]+/)
    .map((t) => t.trim())
    .filter(Boolean);

  const perfiles: PerfilParseado[] = [];
  const invalidos: string[] = [];
  const vistos = new Set<string>();

  for (const token of tokens) {
    let perfil: PerfilParseado | null = null;
    if (token.includes("instagram.com") || token.includes("tiktok.com") || token.startsWith("http")) {
      perfil = parseUrl(token);
    } else {
      const username = token.replace(/^@/, "").toLowerCase();
      if (/^[a-z0-9._]{2,60}$/.test(username)) {
        perfil = { username, plataforma: plataformaParaHandles, origen: "handle" };
      }
    }

    if (perfil === null) {
      invalidos.push(token);
      continue;
    }
    const clave = `${perfil.plataforma}:${perfil.username}`;
    if (!vistos.has(clave)) {
      vistos.add(clave);
      perfiles.push(perfil);
    }
  }
  return { perfiles, invalidos };
}

export function urlBase(perfil: PerfilParseado): string {
  return perfil.plataforma === "tiktok"
    ? `https://www.tiktok.com/@${perfil.username}`
    : `https://www.instagram.com/${perfil.username}/`;
}
