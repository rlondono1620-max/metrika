# Metrika — frontend

Next.js 16 (App Router) + React 19 + TypeScript + Tailwind v4. Página de referencia visual: hero de marca + dashboard de campaña construido con datos reales del actor `instagram-scraper` de Apify (ver `src/lib/posts.ts`).

## Correr en local

```bash
npm install
npm run dev
```

Abre [http://localhost:3000](http://localhost:3000).

## Estructura

```
src/
├── app/
│   ├── layout.tsx      ← fuentes de marca (Sora, Inter, IBM Plex Mono) + metadata
│   ├── page.tsx         ← nav, hero, dashboard de campaña, sección de marca, footer
│   └── globals.css      ← tokens de color (ver docs/09-marca-metrika.md), soporta modo claro/oscuro
├── components/
│   ├── BrandMark.tsx     ← ícono de marca (estático + versión animada del hero)
│   └── ThemeToggle.tsx   ← selector de tema, respeta preferencia del sistema
└── lib/
    └── posts.ts          ← datos reales de @los100lafraternidad/@los100reality (corrida Apify 2026-07-04)
```

## Notas

- Los colores viven como variables CSS en `globals.css`, no en `tailwind.config` — se referencian con clases arbitrarias (`bg-[var(--surface)]`, etc.) para poder alternar tema claro/oscuro sin duplicar la paleta.
- `posts.ts` contiene solo publicaciones reales tomadas del dataset de Apify — no agregar datos inventados ahí; si se necesitan más filas, deben salir de una corrida real del actor.
- Cuando se conecte el backend real (`docs/05-api-backend-metria.md`), esta página pasa de datos estáticos a `fetch` contra `/campaigns/{id}/metrics` y `/campaigns/{id}/content`.
