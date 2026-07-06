"""Insights y highlights automáticos de campaña.

Genera TODAS las lecturas accionables que los datos reales permitan (voz de
marca docs/09: "qué pasó + qué hacer, en una línea"). Sin LLM en el MVP:
reglas deterministas sobre los KPIs. Cada generador tiene guardas de datos
mínimos — si la señal no existe, el insight no se emite; nunca se inventa.

Categorías: "positivo" (crecimiento/logro), "alerta" (requiere acción),
"oportunidad" (palanca detectada), "dato" (lectura estructural).
"""

from collections import defaultdict
from datetime import date, timedelta
from statistics import median, pstdev

from app.models.publicacion import PublicacionSnapshot
from app.schemas.metrics import InsightOut
from app.services import emv_service, metrics_service

PESO_CATEGORIA = {"alerta": 0, "positivo": 1, "oportunidad": 2, "dato": 3}

DIAS_ES = ["lunes", "martes", "miércoles", "jueves", "viernes", "sábado", "domingo"]
# En plural, los días de semana son invariables salvo sábado/domingo
DIAS_ES_PLURAL = ["lunes", "martes", "miércoles", "jueves", "viernes", "sábados", "domingos"]


def _fmt(n: float) -> str:
    if n >= 1_000_000:
        return f"{n / 1_000_000:.1f}M"
    if n >= 1_000:
        return f"{n / 1_000:.1f}K"
    return f"{n:,.0f}"


def _fecha_es(f: date) -> str:
    return f"{f.day} de {['ene', 'feb', 'mar', 'abr', 'may', 'jun', 'jul', 'ago', 'sep', 'oct', 'nov', 'dic'][f.month - 1]}"


def build_insights(
    posts: list[PublicacionSnapshot],
    nombres: dict[int, str],
    tiers: dict[int, str],
    rate_map: emv_service.RateMap | None = None,
    talentos_totales: int = 0,
    campania_activa: bool = True,
) -> list[InsightOut]:
    insights: list[InsightOut] = []
    if not posts:
        return insights

    eng_de = metrics_service.engagement
    engagement_total = sum(eng_de(p) for p in posts)
    hoy = date.today()
    ultima_fecha = max(p.fecha_publicacion for p in posts)

    por_talento_eng: dict[int, int] = defaultdict(int)
    posts_por_talento: dict[int, list[PublicacionSnapshot]] = defaultdict(list)
    for p in posts:
        por_talento_eng[p.concursante_id] += eng_de(p)
        posts_por_talento[p.concursante_id].append(p)

    def emitir(tipo: str, categoria: str, titulo: str, detalle: str) -> None:
        insights.append(InsightOut(tipo=tipo, categoria=categoria, titulo=titulo, detalle=detalle))

    # ------------------------------------------------------------------
    # 1. Momentum: última semana vs semana anterior (ancladas al último post)
    # ------------------------------------------------------------------
    corte = ultima_fecha - timedelta(days=6)
    previa_ini = corte - timedelta(days=7)
    eng_reciente = sum(eng_de(p) for p in posts if p.fecha_publicacion >= corte)
    eng_previo = sum(
        eng_de(p) for p in posts if previa_ini <= p.fecha_publicacion < corte
    )
    if eng_previo > 0 and eng_reciente > 0:
        delta = (eng_reciente - eng_previo) / eng_previo * 100
        if abs(delta) >= 15:
            subiendo = delta > 0
            emitir(
                "momentum",
                "positivo" if subiendo else "alerta",
                f"El engagement {'creció' if subiendo else 'cayó'} {abs(delta):.0f}% esta semana",
                f"{_fmt(eng_reciente)} interacciones en los últimos 7 días vs {_fmt(eng_previo)} de la semana anterior. "
                + ("La conversación está escalando — es el momento de amplificar con pauta."
                   if subiendo else "Reactiva a los talentos con más audiencia antes de perder tracción."),
            )

    # ------------------------------------------------------------------
    # 2. Inactividad (solo si la campaña sigue activa)
    # ------------------------------------------------------------------
    dias_sin_contenido = (hoy - ultima_fecha).days
    if campania_activa and dias_sin_contenido >= 4:
        emitir(
            "inactividad",
            "alerta",
            f"Sin contenido nuevo hace {dias_sin_contenido} días",
            f"El último contenido es del {_fecha_es(ultima_fecha)}. El algoritmo castiga los silencios: "
            "coordina publicaciones esta semana para sostener el alcance.",
        )

    # ------------------------------------------------------------------
    # 3. Concentración del engagement en el top 3
    # ------------------------------------------------------------------
    ordenados = sorted(por_talento_eng.items(), key=lambda kv: kv[1], reverse=True)
    if engagement_total > 0 and len(ordenados) >= 3:
        top3 = ordenados[:3]
        pct = sum(eng for _, eng in top3) / engagement_total * 100
        nombres_top = ", ".join(f"@{nombres.get(cid, '—')}" for cid, _ in top3)
        emitir(
            "concentracion",
            "alerta" if pct >= 70 else "dato",
            f"3 talentos concentran el {pct:.0f}% del engagement",
            f"{nombres_top} sostienen la conversación. "
            + ("Diversifica activando talentos de tiers medios: la campaña depende de muy pocas voces."
               if pct >= 70 else "La base de engagement está sanamente distribuida."),
        )

    # ------------------------------------------------------------------
    # 4. Activación de talentos (cuántos ya publicaron)
    # ------------------------------------------------------------------
    activos = len(posts_por_talento)
    if talentos_totales > activos:
        pct_act = activos / talentos_totales * 100
        emitir(
            "activacion",
            "alerta" if pct_act < 50 else "dato",
            f"{activos} de {talentos_totales} talentos han publicado ({pct_act:.0f}%)",
            f"{talentos_totales - activos} talentos monitoreados aún no generan contenido de campaña. "
            + ("Actívalos con briefs y fechas: son alcance pagado que no está trabajando."
               if pct_act < 50 else "Buen nivel de activación — mantén el ritmo con los rezagados."),
        )

    # ------------------------------------------------------------------
    # 5. Mejor día de la semana para publicar
    # ------------------------------------------------------------------
    if len(posts) >= 6:
        por_dia: dict[int, list[int]] = defaultdict(list)
        for p in posts:
            por_dia[p.fecha_publicacion.weekday()].append(eng_de(p))
        candidatos = {d: v for d, v in por_dia.items() if len(v) >= 2}
        if len(candidatos) >= 2:
            mejor_dia, engs = max(candidatos.items(), key=lambda kv: median(kv[1]))
            resto = [e for d, v in por_dia.items() if d != mejor_dia for e in v]
            if resto:
                lift = median(engs) / max(median(resto), 1)
                if lift >= 1.4:
                    emitir(
                        "mejor_dia",
                        "oportunidad",
                        f"Los {DIAS_ES_PLURAL[mejor_dia]} rinden {lift:.1f}× más",
                        f"El engagement mediano de los {DIAS_ES_PLURAL[mejor_dia]} es {_fmt(median(engs))} vs "
                        f"{_fmt(median(resto))} del resto de días. Programa los lanzamientos fuertes ese día.",
                    )

    # ------------------------------------------------------------------
    # 6. Día pico de la campaña
    # ------------------------------------------------------------------
    por_fecha: dict[date, dict] = defaultdict(lambda: {"eng": 0, "posts": 0})
    for p in posts:
        por_fecha[p.fecha_publicacion]["eng"] += eng_de(p)
        por_fecha[p.fecha_publicacion]["posts"] += 1
    if len(por_fecha) >= 3 and engagement_total > 0:
        fecha_pico, datos = max(por_fecha.items(), key=lambda kv: kv[1]["eng"])
        pct_pico = datos["eng"] / engagement_total * 100
        if pct_pico >= 25:
            emitir(
                "dia_pico",
                "dato",
                f"El {_fecha_es(fecha_pico)} concentró el {pct_pico:.0f}% del engagement",
                f"{datos['posts']} contenido(s) generaron {_fmt(datos['eng'])} interacciones ese día. "
                "Revisa qué se publicó y replica la mecánica.",
            )

    # ------------------------------------------------------------------
    # 7. Hashtag con mejor rendimiento (lift vs promedio de campaña)
    # ------------------------------------------------------------------
    prom_campania = engagement_total / len(posts)
    por_hashtag: dict[str, list[int]] = defaultdict(list)
    por_mencion: dict[str, list[int]] = defaultdict(list)
    for p in posts:
        e = eng_de(p)
        for h in {h.lower() for h in (p.hashtags or [])}:
            por_hashtag[h].append(e)
        for m in {m.lower().lstrip("@") for m in (p.menciones or [])}:
            por_mencion[m].append(e)

    def _mejor_faceta(acc: dict[str, list[int]]) -> tuple[str, float, int] | None:
        candidatos = {k: v for k, v in acc.items() if len(v) >= 2}
        if not candidatos or prom_campania <= 0:
            return None
        k, v = max(candidatos.items(), key=lambda kv: sum(kv[1]) / len(kv[1]))
        lift = (sum(v) / len(v)) / prom_campania
        return (k, lift, len(v)) if lift >= 1.3 else None

    if (hf := _mejor_faceta(por_hashtag)) is not None:
        tag, lift, n = hf
        emitir(
            "hashtag_lift",
            "oportunidad",
            f"#{tag} rinde {lift:.1f}× el promedio de la campaña",
            f"Los {n} contenidos con #{tag} promedian {_fmt(prom_campania * lift)} de engagement vs "
            f"{_fmt(prom_campania)} general. Pide a los talentos incluirlo en los próximos posts.",
        )
    if (mf := _mejor_faceta(por_mencion)) is not None:
        men, lift, n = mf
        emitir(
            "mencion_lift",
            "oportunidad",
            f"Mencionar a @{men} multiplica el engagement {lift:.1f}×",
            f"Los {n} contenidos que etiquetan a @{men} superan el promedio de campaña. "
            "Las colaboraciones y menciones cruzadas están funcionando — repítelas.",
        )

    # ------------------------------------------------------------------
    # 8. Formato ganador (Video / Reel / Carrusel / Imagen)
    # ------------------------------------------------------------------
    por_formato: dict[str, list[int]] = defaultdict(list)
    for p in posts:
        if p.tipo_contenido:
            por_formato[p.tipo_contenido].append(eng_de(p))
    formatos = {k: v for k, v in por_formato.items() if len(v) >= 2}
    if len(formatos) >= 2:
        mejor_fmt, engs_fmt = max(formatos.items(), key=lambda kv: sum(kv[1]) / len(kv[1]))
        otros = [e for k, v in formatos.items() if k != mejor_fmt for e in v]
        lift = (sum(engs_fmt) / len(engs_fmt)) / max(sum(otros) / len(otros), 1)
        if lift >= 1.3:
            emitir(
                "formato",
                "oportunidad",
                f"El formato {mejor_fmt} rinde {lift:.1f}× más",
                f"{len(engs_fmt)} contenidos en {mejor_fmt} promedian {_fmt(sum(engs_fmt) / len(engs_fmt))} "
                f"de engagement vs {_fmt(sum(otros) / len(otros))} de los demás formatos. Prioriza ese formato en el brief.",
            )

    # ------------------------------------------------------------------
    # 9. Talento más eficiente (ER sobre followers)
    # ------------------------------------------------------------------
    er_por_talento: dict[int, list[float]] = defaultdict(list)
    for p in posts:
        er = metrics_service.er_sobre_followers_pct(p)
        if er is not None:
            er_por_talento[p.concursante_id].append(er)
    if er_por_talento:
        mejor_cid, ers = max(er_por_talento.items(), key=lambda kv: sum(kv[1]) / len(kv[1]))
        er_prom = sum(ers) / len(ers)
        emitir(
            "eficiencia",
            "positivo",
            f"@{nombres.get(mejor_cid, '—')} es el talento más eficiente",
            f"ER promedio de {er_prom:.1f}% sobre seguidores ({tiers.get(mejor_cid, 'tier pendiente')}). "
            "Cada seguidor suyo vale más: priorízalo en pauta y colaboraciones.",
        )

    # ------------------------------------------------------------------
    # 10. Retención: mejor ER sobre views (el contenido que sí se ve completo)
    # ------------------------------------------------------------------
    er_views_talento: dict[int, tuple[int, int]] = {}
    for cid, ps in posts_por_talento.items():
        vs = sum(p.views or 0 for p in ps if p.views is not None)
        es = sum(eng_de(p) for p in ps if p.views is not None)
        if vs > 0:
            er_views_talento[cid] = (es, vs)
    if len(er_views_talento) >= 2:
        cid, (es, vs) = max(er_views_talento.items(), key=lambda kv: kv[1][0] / kv[1][1])
        ratio = es / vs * 100
        emitir(
            "retencion",
            "dato",
            f"@{nombres.get(cid, '—')} convierte views en interacción como nadie",
            f"{ratio:.1f}% de sus reproducciones terminan en like/comentario/share — la señal de contenido "
            "que engancha de verdad. Estudia su estilo narrativo.",
        )

    # ------------------------------------------------------------------
    # 11. Mejor vs peor contenido del mismo talento
    # ------------------------------------------------------------------
    multi = {
        cid: ps
        for cid, ps in posts_por_talento.items()
        if len(ps) >= 2 and min(eng_de(p) for p in ps) >= 10
    }
    if multi:
        def brecha(ps: list[PublicacionSnapshot]) -> float:
            engs = [eng_de(p) for p in ps]
            return (max(engs) - min(engs)) / max(max(engs), 1)

        cid, ps = max(multi.items(), key=lambda kv: brecha(kv[1]))
        ordenados_ps = sorted(ps, key=eng_de, reverse=True)
        mejor, peor = ordenados_ps[0], ordenados_ps[-1]
        veces = eng_de(mejor) / max(eng_de(peor), 1)
        if veces >= 2:
            emitir(
                "comparacion_contenido",
                "oportunidad",
                f"@{nombres.get(cid, '—')}: su mejor contenido rinde {veces:.1f}× más",
                f"'{(mejor.caption or 'Sin caption')[:60]}…' generó {_fmt(eng_de(mejor))} de engagement "
                f"vs {_fmt(eng_de(peor))} del más bajo. Replica el formato del ganador.",
            )

    # ------------------------------------------------------------------
    # 12. Consistencia (talento con rendimiento más parejo, ≥3 posts)
    # ------------------------------------------------------------------
    consistentes = {
        cid: ps for cid, ps in posts_por_talento.items()
        if len(ps) >= 3 and sum(eng_de(p) for p in ps) / len(ps) >= 20
    }
    if len(consistentes) >= 2:
        def cv(ps: list[PublicacionSnapshot]) -> float:
            engs = [float(eng_de(p)) for p in ps]
            prom = sum(engs) / len(engs)
            return pstdev(engs) / prom if prom > 0 else 9.9

        cid, ps = min(consistentes.items(), key=lambda kv: cv(kv[1]))
        if cv(ps) <= 0.45:
            prom = sum(eng_de(p) for p in ps) / len(ps)
            emitir(
                "consistencia",
                "positivo",
                f"@{nombres.get(cid, '—')} es el más consistente de la campaña",
                f"Sus {len(ps)} contenidos rinden parejo (~{_fmt(prom)} de engagement cada uno), sin depender "
                "de un viral. Es la base confiable para compromisos con sponsors.",
            )

    # ------------------------------------------------------------------
    # 13. Plataforma dominante
    # ------------------------------------------------------------------
    por_plataforma: dict[str, int] = defaultdict(int)
    for p in posts:
        por_plataforma[p.plataforma.value] += eng_de(p)
    if len(por_plataforma) > 1 and engagement_total > 0:
        plat, eng = max(por_plataforma.items(), key=lambda kv: kv[1])
        pct = eng / engagement_total * 100
        emitir(
            "plataforma",
            "dato",
            f"{plat.title()} genera el {pct:.0f}% del engagement",
            f"{_fmt(eng)} de {_fmt(engagement_total)} interacciones vienen de {plat.title()}. "
            "Asigna presupuesto y frecuencia de publicación en proporción.",
        )

    # ------------------------------------------------------------------
    # 14. Viral fuera del alcance orgánico
    # ------------------------------------------------------------------
    virales = [
        p for p in posts
        if p.views and p.seguidores_al_momento and p.views > p.seguidores_al_momento * 10
    ]
    if virales:
        top_viral = max(virales, key=lambda p: (p.views or 0) / max(p.seguidores_al_momento or 1, 1))
        ratio = (top_viral.views or 0) / max(top_viral.seguidores_al_momento or 1, 1)
        emitir(
            "viral",
            "positivo",
            f"@{nombres.get(top_viral.concursante_id, '—')} rompió su alcance orgánico {ratio:.0f}×",
            f"{_fmt(top_viral.views or 0)} views con solo {_fmt(top_viral.seguidores_al_momento or 0)} "
            "seguidores — el algoritmo lo está empujando. Amplifica este contenido ahora.",
        )

    # ------------------------------------------------------------------
    # 15. Engagement profundo (shares + saves = intención alta, solo TikTok)
    # ------------------------------------------------------------------
    profundo = sum((p.shares or 0) + (p.saves or 0) for p in posts)
    con_senal = [p for p in posts if p.shares is not None or p.saves is not None]
    if con_senal and engagement_total > 0:
        pct_prof = profundo / engagement_total * 100
        if pct_prof >= 10:
            emitir(
                "engagement_profundo",
                "positivo",
                f"El {pct_prof:.0f}% del engagement es compartir o guardar",
                f"{_fmt(profundo)} shares+saves: la audiencia no solo mira, difunde y colecciona el contenido. "
                "Es la señal de intención más fuerte — úsala en el pitch a sponsors.",
            )

    # ------------------------------------------------------------------
    # 16. Distribución sesgada (pocos contenidos cargan la campaña)
    # ------------------------------------------------------------------
    if len(posts) >= 4:
        engs = [float(eng_de(p)) for p in posts]
        med = median(engs)
        prom = sum(engs) / len(engs)
        if med > 0 and prom / med >= 2:
            emitir(
                "distribucion",
                "dato",
                "Pocos contenidos sostienen el volumen",
                f"El engagement promedio ({_fmt(prom)}) duplica a la mediana ({_fmt(med)}): unos pocos hits "
                "cargan la campaña y la mitad de los contenidos rinde por debajo. Sube el piso replicando los formatos ganadores.",
            )

    # ------------------------------------------------------------------
    # 17. EMV por contenido (quién genera más valor por post)
    # ------------------------------------------------------------------
    if rate_map:
        emv_por_talento = {
            cid: sum(emv_service.calcular_emv(p, rate_map) for p in ps) / len(ps)
            for cid, ps in posts_por_talento.items()
            if ps
        }
        if len(emv_por_talento) >= 2:
            cid, emv_prom = max(emv_por_talento.items(), key=lambda kv: kv[1])
            if emv_prom >= 1:
                emitir(
                    "emv_lider",
                    "dato",
                    f"Cada contenido de @{nombres.get(cid, '—')} vale US$ {emv_prom:,.0f} en medios",
                    f"Es el mayor earned media value por contenido de la campaña "
                    f"({len(posts_por_talento[cid])} posts medidos). Su contenido equivale a pauta que no pagaste.",
                )

    # ------------------------------------------------------------------
    # 18b. Duración óptima (videos TikTok con duración conocida)
    # ------------------------------------------------------------------
    con_duracion = [p for p in posts if p.duracion_seg]
    cortos = [eng_de(p) for p in con_duracion if p.duracion_seg <= 30]
    largos = [eng_de(p) for p in con_duracion if p.duracion_seg > 30]
    if len(cortos) >= 2 and len(largos) >= 2:
        med_c, med_l = median(cortos), median(largos)
        if med_c > 0 and med_l > 0 and max(med_c, med_l) / min(med_c, med_l) >= 1.4:
            ganan_cortos = med_c > med_l
            lift = max(med_c, med_l) / min(med_c, med_l)
            emitir(
                "duracion",
                "oportunidad",
                f"Los videos de {'menos' if ganan_cortos else 'más'} de 30s rinden {lift:.1f}× más",
                f"Mediana de {_fmt(max(med_c, med_l))} de engagement vs {_fmt(min(med_c, med_l))} del otro grupo "
                f"({len(cortos)} cortos, {len(largos)} largos medidos). Ajusta la duración en el brief.",
            )

    # ------------------------------------------------------------------
    # 18c. Audio ganador (mismo sonido en ≥2 posts con lift)
    # ------------------------------------------------------------------
    por_audio: dict[str, list[int]] = defaultdict(list)
    for p in posts:
        if p.musica:
            por_audio[p.musica].append(eng_de(p))
    audios = {a: v for a, v in por_audio.items() if len(v) >= 2}
    if audios and prom_campania > 0:
        audio, engs_a = max(audios.items(), key=lambda kv: sum(kv[1]) / len(kv[1]))
        lift = (sum(engs_a) / len(engs_a)) / prom_campania
        if lift >= 1.3:
            emitir(
                "audio",
                "oportunidad",
                f"El audio “{audio[:50]}” multiplica el engagement {lift:.1f}×",
                f"{len(engs_a)} contenidos con ese sonido superan el promedio de campaña. "
                "Súbete a ese audio mientras siga en tendencia.",
            )

    # ------------------------------------------------------------------
    # 18d. Conversación real (comentarios como % del engagement)
    # ------------------------------------------------------------------
    comentarios_total = sum(p.comentarios for p in posts)
    if engagement_total > 0 and comentarios_total >= 50:
        pct_conv = comentarios_total / engagement_total * 100
        if pct_conv >= 8:
            emitir(
                "conversacion",
                "positivo",
                f"El {pct_conv:.0f}% del engagement son comentarios",
                f"{_fmt(comentarios_total)} comentarios: la audiencia conversa, no solo da like. "
                "Es oro para sponsors — hay comunidad activa, no solo alcance.",
            )

    # ------------------------------------------------------------------
    # 18. Tier que mejor rinde por talento activo
    # ------------------------------------------------------------------
    eng_por_tier: dict[str, dict] = defaultdict(lambda: {"eng": 0, "talentos": set()})
    for cid, ps in posts_por_talento.items():
        tier = tiers.get(cid)
        if tier and tier not in ("pendiente", "sin_tier"):
            eng_por_tier[tier]["eng"] += sum(eng_de(p) for p in ps)
            eng_por_tier[tier]["talentos"].add(cid)
    tiers_validos = {t: d for t, d in eng_por_tier.items() if d["talentos"]}
    if len(tiers_validos) >= 2:
        mejor_tier, d = max(
            tiers_validos.items(), key=lambda kv: kv[1]["eng"] / len(kv[1]["talentos"])
        )
        prom_tier = d["eng"] / len(d["talentos"])
        emitir(
            "tier_rendimiento",
            "dato",
            f"El tier {mejor_tier.title()} promedia {_fmt(prom_tier)} de engagement por talento",
            f"{len(d['talentos'])} talento(s) {mejor_tier} generan más conversación por cabeza que el resto "
            "de la pirámide. Úsalo para negociar el mix de la próxima campaña.",
        )

    insights.sort(key=lambda i: PESO_CATEGORIA.get(i.categoria, 9))
    return insights
