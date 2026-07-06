# METRIKA — Fundación de marca

> Brandbook v1 (actualizado). Reemplaza la versión anterior con nombre "Metria" — el nombre de marca vigente es **Metrika**. El nombre interno del repositorio/carpeta (`metria/`) se mantiene por compatibilidad de rutas, pero toda referencia visible al producto usa "Metrika".

## Resumen

- **Nombre**: Metrika — social data intelligence.
- **Tagline hero**: *La medida de la influencia.*
- **Propósito**: darle a cada equipo la medida exacta de la influencia — y su próxima jugada.
- **Promesa**: convertir el dato social en decisión anticipada.
- **Enemigo de categoría**: el reporte que solo describe lo que ya no se puede cambiar.
- **Frente competitivo**: juega en la liga de Traackr / HypeAuditor; gana en la capa predictiva y de tiempo real.

## Pilares de marca

1. **Precisión** — la medida correcta, siempre trazable.
2. **Tiempo real** — el pulso vivo del contenido y las audiencias.
3. **Predicción** — proyecta el siguiente punto, no solo grafica el último.
4. **Claridad sobre el ruido** — insights, no volcados de datos.
5. **Autoridad en el dato** — la fuente de verdad de la influencia.

## Voz y tono

Experto preciso y confiable. Autoridad tranquila, sin adornos. Sentence case siempre (sin ALL CAPS salvo el logotipo). Verbo primero, directo. Las alertas dicen **qué pasó + qué hacer**, en una línea. Cero relleno corporativo ("potenciar", "seamless", "sinergia").

Atributos de voz: preciso · experto · claro · confiable · anticipado.

| Do | Don't |
|---|---|
| "CPE 22% sobre benchmark. Reasigna presupuesto." | "Los datos sugieren una posible oportunidad potencial." |
| "Proyección: pico en 48h. Prepara pauta." | "Se han identificado exitosamente tendencias." |
| "Revisa la caída de ER en 3 creadores." | "Se ha detectado un posible descenso." |

## Logo e iconografía

Concepto: una **trayectoria medida** — tres puntos reales que ascienden sobre una línea base (lo medido, lo real) y una proyección punteada hacia un cuarto punto (lo que viene).

Construcción (SVG, `viewBox 0 0 64 64`):
- Línea base: `10,48 → 54,48`, color Bruma, opacidad 0.5.
- Trayectoria sólida: polyline `14,42 → 26,33 → 38,23`, width 2.5, caps/joins redondos.
- Puntos medidos: círculos r3 en cada vértice.
- Proyección (predictivo): línea punteada `38,23 → 52,12`, `stroke-dasharray: 2.5 3.5`.
- Punto proyectado: anillo hueco r4 en `52,12`.

Color del ícono:
- Sobre claro: trayectoria y puntos en Ink; proyección y anillo en Cobalto.
- Sobre oscuro: trayectoria y puntos en Niebla; proyección y anillo en Lima.

Área de respeto: margen mínimo = altura de la "M" del wordmark. Tamaño mínimo: ícono 24px, lockup 100px de ancho.

**Don'ts**: no rotar el ícono, no invertir el sentido de la proyección (siempre arriba-derecha), no aplicar sombras/glow, no alterar el tracking del wordmark (`-0.01em`), no usar sobre fondos de bajo contraste sin capa de oscurecimiento.

## Color

**Cobalto es el color principal de marca y de UI.** Lima es el acento del dato vivo (tiempo real / proyección) y se usa con moderación — nunca como fondo de párrafo ni color dominante.

| Nombre | Hex | RGB | Rol |
|---|---|---|---|
| Cobalto | `#3B6EF6` | 59, 110, 246 | **Principal** — UI, acciones, enlaces, gráficos, wordmark sobre claro |
| Lima | `#C6F24A` | 198, 242, 74 | Acento — la lectura viva (real-time / proyección). Uso moderado |
| Ink | `#0F1217` | 15, 18, 23 | Texto principal · fondo dark |
| Grafito | `#191E28` | 25, 30, 40 | Superficies / cards en dark |
| Claro | `#F6F8FB` | 246, 248, 251 | Fondo base (light) · surfaces |
| Bruma | `#8A93A6` | 138, 147, 166 | Texto secundario / muted |

Semánticos (solo datos):

| Nombre | Hex | Rol |
|---|---|---|
| Alza | `#34D399` | Positivo / tendencia al alza |
| Alerta | `#FB7185` | Riesgo / caída / anomalía |

**Combinaciones válidas**: texto Niebla sobre Cobalto · texto Ink sobre Lima · Ink sobre Claro. Validar todos los pares en AA (≥4.5:1).

**Combinaciones prohibidas**: texto Niebla sobre Lima · Lima como fondo de párrafo · Lima sobre Cobalto. Verde/coral (Alza/Alerta) solo para semántica de métricas, nunca decorativo.

## Tipografía

| Uso | Fuente | Pesos | Notas |
|---|---|---|---|
| Titulares y marca | Sora | 500, 600, 700 | Geométrica, precisa, con carácter |
| Cuerpo e interfaz | Inter | 400, 500 | Estándar de dashboards |
| Métricas y datos | IBM Plex Mono | 500 | Cifras tabulares, alineación de números |

Las tres son open-source (Google Fonts / OFL), libres para producto y comercialización.

Escala UI: Display 32/1.2 · H1 24/1.3 · H2 20/1.4 · Body/H3 16/1.6 · Small 14/1.5 · Caption 12/1.5.

## Aplicaciones de referencia

El sistema en producto es **dark-first**: dashboard con tarjetas de métrica sobre Ink/Grafito, cifras en IBM Plex Mono, alertas con borde Lima y CTA en Lima sobre Ink. App-icon y favicon usan el ícono solo, mono, sobre Ink.

## Próximos pasos de marca

1. Validar dominio (metrika.io / getmetrika / usemetrika) y registro de marca antes de producción pública.
2. Confirmar con el cliente de la licitación si "100 La Fraternidad" usa el nombre Metrika de cara al talento/audiencia, o si Metrika queda como marca del sistema interno de producción (son decisiones de negocio distintas, no asumir).
3. Definir la capa predictiva del producto (qué señales trackea, qué dispara alerta, qué modelo da forecast desde el día 1) — pendiente en `08-mvp-roadmap.md`.
