import Link from "next/link";

import { BrandMark, BrandMarkAnimated, Wordmark } from "@/components/BrandMark";

/* Landing pública de Metrika — blanca, premium, sin manual de marca. */

export default function Landing() {
  return (
    <div className="flex min-h-screen flex-col" style={{ background: "var(--bg)" }}>
      <TopNav />
      <main className="flex-1">
        <Hero />
        <ProblemBand />
        <QueHacemos />
        <Indicadores />
        <ComoLoHacemos />
        <CasoReality />
        <VisionBand />
        <CtaFinal />
      </main>
      <Footer />
    </div>
  );
}

function TopNav() {
  return (
    <header
      className="sticky top-0 z-40 border-b backdrop-blur-xl"
      style={{ borderColor: "var(--border)", background: "rgba(255,255,255,0.82)" }}
    >
      <div className="mx-auto flex h-16 max-w-6xl items-center justify-between px-6">
        <Link href="/" className="flex items-center gap-2.5">
          <BrandMark size={26} />
          <Wordmark />
        </Link>
        <nav className="hidden items-center gap-8 text-sm md:flex" style={{ color: "var(--text-dim)" }}>
          <a href="#que-hacemos" className="transition hover:opacity-70">Producto</a>
          <a href="#como" className="transition hover:opacity-70">Cómo funciona</a>
          <a href="#vision" className="transition hover:opacity-70">Visión</a>
        </nav>
        <div className="flex items-center gap-3">
          <Link href="/login" className="btn-ghost !px-4 !py-2 text-sm">
            Ingresar
          </Link>
          <Link href="/register" className="btn-primary !px-4 !py-2 text-sm">
            Prueba gratis
          </Link>
        </div>
      </div>
    </header>
  );
}

function Hero() {
  return (
    <section className="relative overflow-hidden">
      {/* Glow sutil de fondo — profundidad sin ruido */}
      <div
        aria-hidden
        className="pointer-events-none absolute inset-x-0 top-0 h-[560px]"
        style={{
          background:
            "radial-gradient(720px 340px at 50% -80px, rgba(59,110,246,0.10), transparent 70%)",
        }}
      />
      <div className="relative mx-auto max-w-6xl px-6 pt-24 pb-20 text-center md:pt-32">
        <div className="rise-in mx-auto mb-8 flex h-16 w-16 items-center justify-center rounded-2xl border"
          style={{ borderColor: "var(--border)", boxShadow: "var(--shadow-card)" }}
        >
          <BrandMarkAnimated className="h-[68%] w-[68%]" />
        </div>
        <h1
          className="rise-in font-display balance mx-auto max-w-3xl text-5xl leading-[1.05] font-bold tracking-tight md:text-7xl"
          style={{ color: "var(--ink)" }}
        >
          La medida de la influencia.
        </h1>
        <p
          className="rise-in-2 mx-auto mt-6 max-w-2xl text-lg leading-relaxed md:text-xl"
          style={{ color: "var(--text-dim)" }}
        >
          Metrika convierte el dato social en decisión anticipada: mide cada contenido
          de tus talentos en TikTok e Instagram, lo clasifica y te dice qué hacer —
          no solo qué pasó.
        </p>
        <p
          className="rise-in-2 mx-auto mt-4 max-w-2xl text-[0.98rem] leading-relaxed"
          style={{ color: "var(--text-faint)" }}
        >
          El software de influencer marketing analytics para marcas y agencias que
          apuestan al contenido: consolida la data de todas tus campañas con creadores,
          la interpreta por ti y te entrega los indicadores que hoy armas a mano en hojas de cálculo.
        </p>
        <div className="rise-in-3 mt-10 flex flex-wrap items-center justify-center gap-4">
          <Link href="/register" className="btn-primary text-base !px-8 !py-3.5">
            Empieza tu prueba gratis
          </Link>
          <Link href="/login" className="btn-ghost text-base !px-8 !py-3.5">
            Ver demo en vivo
          </Link>
        </div>
        <p className="rise-in-3 mt-5 text-sm" style={{ color: "var(--text-faint)" }}>
          Sin tarjeta de crédito · Datos reales desde el primer minuto
        </p>
      </div>
    </section>
  );
}

function ProblemBand() {
  return (
    <section className="border-y" style={{ borderColor: "var(--border)", background: "var(--bg-soft)" }}>
      <div className="mx-auto grid max-w-6xl gap-10 px-6 py-16 md:grid-cols-2 md:items-center">
        <div>
          <div className="font-mono-data text-xs tracking-[0.14em] uppercase" style={{ color: "var(--cobalto)" }}>
            El problema
          </div>
          <h2 className="font-display balance mt-3 text-2xl font-bold tracking-tight md:text-3xl" style={{ color: "var(--ink)" }}>
            Nunca hubo tantas marcas apostando al contenido — ni tan pocas
            entendiendo qué les está funcionando.
          </h2>
        </div>
        <div className="space-y-4 text-[0.95rem] leading-relaxed" style={{ color: "var(--text-dim)" }}>
          <p>
            Campañas con decenas de creadores, dos plataformas, cientos de publicaciones —
            y los resultados repartidos en screenshots, exportes sueltos y reportes que
            llegan cuando ya no se puede corregir nada.
          </p>
          <p>
            Metrika consolida toda esa información en un solo lugar, la lee por ti y la
            convierte en indicadores accionables: sabes qué talento está funcionando,
            qué contenido replicar y dónde poner el presupuesto — mientras la campaña
            sigue viva.
          </p>
        </div>
      </div>
    </section>
  );
}

const INDICADORES = [
  { nombre: "EMV", desc: "El valor en dólares de los medios ganados por cada contenido y campaña." },
  { nombre: "Engagement", desc: "Likes, comentarios, shares y saves consolidados por talento, tier y plataforma." },
  { nombre: "ER sobre seguidores", desc: "La eficiencia real de cada creador frente a su propia audiencia." },
  { nombre: "ER sobre views", desc: "Qué tanto convierte cada reproducción en interacción." },
  { nombre: "Visibility rate", desc: "Views versus audiencia: ¿estás llegando a menos, igual o más gente de la que te sigue?" },
  { nombre: "Share of voice", desc: "Qué porcentaje de la conversación aporta cada talento a la campaña." },
  { nombre: "Pirámide de tiers", desc: "VIP, Mega, Macro, Mid, Micro y Nano — clasificación automática por seguidores." },
  { nombre: "Score Metrika", desc: "Un número único 0–100 que rankea contenidos y talentos, auditable y comparable." },
  { nombre: "Frecuencia y medianas", desc: "Ritmo de publicación y valores típicos, sin que los virales distorsionen la lectura." },
];

function Indicadores() {
  return (
    <section className="mx-auto max-w-6xl px-6 py-24">
      <div className="mx-auto max-w-2xl text-center">
        <div className="font-mono-data text-xs tracking-[0.14em] uppercase" style={{ color: "var(--cobalto)" }}>
          Indicadores de valor
        </div>
        <h2 className="font-display balance mt-3 text-3xl font-bold tracking-tight md:text-4xl" style={{ color: "var(--ink)" }}>
          Las métricas que te ayudan a decidir, calculadas por ti
        </h2>
        <p className="mt-4 text-base leading-relaxed" style={{ color: "var(--text-dim)" }}>
          Desde el costo estimado de tus contenidos hasta la distribución por plataforma
          y tier — cada indicador es trazable hasta la publicación que lo generó.
        </p>
      </div>
      <div className="mt-14 grid gap-px overflow-hidden rounded-2xl border md:grid-cols-3" style={{ background: "var(--border)", borderColor: "var(--border)" }}>
        {INDICADORES.map((ind) => (
          <div key={ind.nombre} className="p-7" style={{ background: "var(--surface)" }}>
            <div className="font-mono-data text-[0.8rem] font-medium" style={{ color: "var(--cobalto)" }}>
              {ind.nombre}
            </div>
            <p className="mt-2 text-[0.88rem] leading-relaxed" style={{ color: "var(--text-dim)" }}>
              {ind.desc}
            </p>
          </div>
        ))}
      </div>
    </section>
  );
}

function QueHacemos() {
  const pilares = [
    {
      titulo: "Mide lo que importa",
      texto:
        "Engagement real, ER sobre seguidores y sobre views, EMV en dólares y ROI de campaña. Cada cifra es trazable hasta la publicación que la generó.",
      icono: (
        <svg viewBox="0 0 24 24" className="h-6 w-6" fill="none" stroke="var(--cobalto)" strokeWidth={1.8} strokeLinecap="round">
          <path d="M4 19 L4 12 M10 19 L10 7 M16 19 L16 10 M21 19 L21 4" />
        </svg>
      ),
    },
    {
      titulo: "Clasifica a cada talento",
      texto:
        "Pirámide Traackr automática: VIP, Mega, Macro, Mid, Micro y Nano según seguidores reales, por plataforma. Compara peras con peras.",
      icono: (
        <svg viewBox="0 0 24 24" className="h-6 w-6" fill="none" stroke="var(--cobalto)" strokeWidth={1.8} strokeLinecap="round" strokeLinejoin="round">
          <path d="M12 3 L20 20 L4 20 Z M8.5 14 h7 M6.6 17.5 h10.8" />
        </svg>
      ),
    },
    {
      titulo: "Decide con anticipación",
      texto:
        "Insights automáticos: quién concentra la conversación, qué contenido rompió su alcance orgánico y dónde reasignar presupuesto. Qué pasó + qué hacer, en una línea.",
      icono: (
        <svg viewBox="0 0 24 24" className="h-6 w-6" fill="none" stroke="var(--cobalto)" strokeWidth={1.8} strokeLinecap="round" strokeLinejoin="round">
          <path d="M5 17 L10 12 L14 15 L20 7 M20 7 h-5 M20 7 v5" />
        </svg>
      ),
    },
  ];
  return (
    <section id="que-hacemos" className="mx-auto max-w-6xl px-6 py-24">
      <div className="mx-auto max-w-2xl text-center">
        <div className="font-mono-data text-xs tracking-[0.14em] uppercase" style={{ color: "var(--cobalto)" }}>
          Qué hacemos
        </div>
        <h2 className="font-display balance mt-3 text-3xl font-bold tracking-tight md:text-4xl" style={{ color: "var(--ink)" }}>
          Social data intelligence para campañas con creadores
        </h2>
        <p className="mt-4 text-base leading-relaxed" style={{ color: "var(--text-dim)" }}>
          La liga de Traackr y HypeAuditor, con foco en tiempo real y accionabilidad.
          Nuestro enemigo: el reporte que solo describe lo que ya no se puede cambiar.
        </p>
      </div>
      <div className="mt-14 grid gap-6 md:grid-cols-3">
        {pilares.map((p) => (
          <div key={p.titulo} className="card p-8">
            <div
              className="flex h-12 w-12 items-center justify-center rounded-xl"
              style={{ background: "var(--cobalto-soft)" }}
            >
              {p.icono}
            </div>
            <h3 className="font-display mt-5 text-lg font-semibold" style={{ color: "var(--ink)" }}>
              {p.titulo}
            </h3>
            <p className="mt-2.5 text-[0.94rem] leading-relaxed" style={{ color: "var(--text-dim)" }}>
              {p.texto}
            </p>
          </div>
        ))}
      </div>
    </section>
  );
}

function ComoLoHacemos() {
  const pasos = [
    {
      n: "01",
      titulo: "Conecta tu campaña",
      texto: "Crea la campaña, agrega los @usuarios de tus talentos por red social y define los hashtags oficiales. Dos minutos, sin fricción.",
    },
    {
      n: "02",
      titulo: "Metrika escucha 24/7",
      texto: "Ingesta automática de datos públicos de TikTok e Instagram. Cada publicación entra con su historial completo: likes, comentarios, shares, saves y views.",
    },
    {
      n: "03",
      titulo: "Tú decides con ventaja",
      texto: "Mega-reporte en vivo, pirámide de talentos, búsqueda por # o @, exportables para el cliente y un link de solo lectura para cada sponsor.",
    },
  ];
  return (
    <section id="como" className="border-t" style={{ borderColor: "var(--border)", background: "var(--bg-soft)" }}>
      <div className="mx-auto max-w-6xl px-6 py-24">
        <div className="mx-auto max-w-2xl text-center">
          <div className="font-mono-data text-xs tracking-[0.14em] uppercase" style={{ color: "var(--cobalto)" }}>
            Cómo lo hacemos
          </div>
          <h2 className="font-display balance mt-3 text-3xl font-bold tracking-tight md:text-4xl" style={{ color: "var(--ink)" }}>
            De cuentas conectadas a decisiones, en tres pasos
          </h2>
        </div>
        <div className="mt-14 grid gap-6 md:grid-cols-3">
          {pasos.map((p) => (
            <div key={p.n} className="card relative overflow-hidden p-8">
              <div
                className="font-mono-data absolute -top-3 -right-2 text-[5.5rem] font-medium select-none"
                style={{ color: "var(--cobalto)", opacity: 0.07 }}
              >
                {p.n}
              </div>
              <div className="font-mono-data text-sm" style={{ color: "var(--cobalto)" }}>
                {p.n}
              </div>
              <h3 className="font-display mt-3 text-lg font-semibold" style={{ color: "var(--ink)" }}>
                {p.titulo}
              </h3>
              <p className="mt-2.5 text-[0.94rem] leading-relaxed" style={{ color: "var(--text-dim)" }}>
                {p.texto}
              </p>
            </div>
          ))}
        </div>
      </div>
    </section>
  );
}

function CasoReality() {
  const stats: [string, string][] = [
    ["100", "creadores UGC en simultáneo"],
    ["100", "días de competencia"],
    ["100", "retos con ADN de sponsor"],
    ["4", "etapas eliminatorias"],
    ["$100M", "COP en premio final"],
    ["500", "videos diarios de impacto orgánico"],
  ];
  const capacidades = [
    {
      titulo: "La audiencia es el jurado — y eso hay que medirlo bien",
      texto:
        "En cada etapa avanza quien más interacción genera. El Score Metrika convierte likes, comentarios, shares y views en un ranking percentilado y auditable — la mecánica exacta de eliminación, sin hojas de cálculo ni discusiones.",
    },
    {
      titulo: "El screenshot inicial que nadie más toma",
      texto:
        "Al arrancar el concurso, Metrika captura la línea base de seguidores de cada participante y mide el crecimiento real por etapa: quién ganó audiencia, cuánto y qué % representa. La historia de crecimiento ES el producto que compra el sponsor.",
    },
    {
      titulo: "Cada reto, un sponsor; cada sponsor, su reporte",
      texto:
        "Retos patrocinados con # y @ oficiales: cada marca recibe su vista filtrada con engagement, EMV, alcance y ventas atribuibles — con link medible a su tienda y meta comercial visible en vivo.",
    },
  ];
  return (
    <section id="realities" className="border-t" style={{ borderColor: "var(--border)" }}>
      <div className="mx-auto max-w-6xl px-6 py-24">
        <div className="font-mono-data text-xs tracking-[0.14em] uppercase" style={{ color: "var(--cobalto)" }}>
          Construido para realities y competencias UGC
        </div>
        <h2 className="font-display balance mt-4 max-w-2xl text-3xl leading-tight font-bold tracking-tight md:text-4xl" style={{ color: "var(--ink)" }}>
          Caso: el reality más viral de LATAM,
          <span style={{ color: "var(--cobalto)" }}> medido en tiempo real</span>
        </h2>
        <p className="mt-4 max-w-2xl text-base leading-relaxed" style={{ color: "var(--text-dim)" }}>
          100 experiencias reales de producto convertidas en contenido orgánico diario.
          Un formato así no se administra con reportes semanales: se opera con datos vivos,
          score auditable y valor demostrable para cada sponsor.
        </p>

        <div className="mt-10 grid grid-cols-2 gap-px overflow-hidden rounded-2xl border md:grid-cols-3 xl:grid-cols-6" style={{ background: "var(--border)", borderColor: "var(--border)" }}>
          {stats.map(([valor, etiqueta]) => (
            <div key={etiqueta} className="px-6 py-6 text-center" style={{ background: "var(--surface)" }}>
              <div className="font-mono-data text-2xl font-semibold" style={{ color: "var(--cobalto)" }}>{valor}</div>
              <div className="mt-1 text-[0.72rem] leading-snug" style={{ color: "var(--text-faint)" }}>{etiqueta}</div>
            </div>
          ))}
        </div>

        <div className="mt-10 grid gap-5 md:grid-cols-3">
          {capacidades.map((c) => (
            <div key={c.titulo} className="card p-7" style={{ boxShadow: "var(--shadow-card)" }}>
              <h3 className="font-display text-[1.05rem] leading-snug font-bold" style={{ color: "var(--ink)" }}>
                {c.titulo}
              </h3>
              <p className="mt-2.5 text-[0.94rem] leading-relaxed" style={{ color: "var(--text-dim)" }}>
                {c.texto}
              </p>
            </div>
          ))}
        </div>
      </div>
    </section>
  );
}

function VisionBand() {
  return (
    <section id="vision" style={{ background: "var(--ink)" }}>
      <div className="mx-auto max-w-4xl px-6 py-24 text-center">
        <div className="font-mono-data text-xs tracking-[0.14em] uppercase" style={{ color: "var(--lima)" }}>
          Nuestra visión
        </div>
        <p className="font-display balance mt-6 text-3xl leading-snug font-bold tracking-tight text-white md:text-4xl">
          Darle a cada equipo la medida exacta de la influencia —
          <span style={{ color: "var(--lima)" }}> y su próxima jugada.</span>
        </p>
        <p className="mx-auto mt-6 max-w-xl text-base leading-relaxed" style={{ color: "rgba(255,255,255,0.6)" }}>
          Proyectamos el siguiente punto de la curva, no solo graficamos el último.
          Precisión, tiempo real y claridad sobre el ruido.
        </p>
      </div>
    </section>
  );
}

function CtaFinal() {
  return (
    <section className="mx-auto max-w-6xl px-6 py-24">
      <div
        className="card relative overflow-hidden p-12 text-center md:p-16"
        style={{ boxShadow: "var(--shadow-float)" }}
      >
        <div
          aria-hidden
          className="pointer-events-none absolute inset-x-0 -top-24 h-64"
          style={{
            background: "radial-gradient(480px 200px at 50% 0, rgba(59,110,246,0.12), transparent 70%)",
          }}
        />
        <h2 className="font-display balance relative text-3xl font-bold tracking-tight md:text-4xl" style={{ color: "var(--ink)" }}>
          Tu próxima campaña merece más que un reporte.
        </h2>
        <p className="relative mx-auto mt-4 max-w-xl text-base" style={{ color: "var(--text-dim)" }}>
          Crea tu cuenta, conecta tus talentos y mira los datos moverse en vivo.
        </p>
        <div className="relative mt-8 flex flex-wrap items-center justify-center gap-4">
          <Link href="/register" className="btn-primary text-base !px-8 !py-3.5">
            Crear cuenta gratis
          </Link>
          <Link href="/login" className="btn-ghost text-base !px-8 !py-3.5">
            Ingresar
          </Link>
        </div>
      </div>
    </section>
  );
}

function Footer() {
  return (
    <footer className="border-t" style={{ borderColor: "var(--border)" }}>
      <div className="mx-auto flex max-w-6xl flex-wrap items-center justify-between gap-4 px-6 py-8 text-sm" style={{ color: "var(--text-faint)" }}>
        <div className="flex items-center gap-2.5">
          <BrandMark size={20} />
          <span className="font-display font-semibold" style={{ color: "var(--text-dim)" }}>
            Metrika
          </span>
          <span>· social data intelligence</span>
        </div>
        <span>© 2026 Metrika. La medida de la influencia.</span>
      </div>
    </footer>
  );
}
