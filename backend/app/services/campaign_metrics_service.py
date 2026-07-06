"""Orquesta los servicios de KPI para armar las respuestas de
GET /campaigns/{id}/metrics, /content y /talents/by-tier — mantiene las
rutas delgadas. Todo se calcula desde snapshots crudos, nunca se persiste
un KPI derivado (docs/02-reglas-negocio.md #9)."""

from collections import defaultdict

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.campania import Campania, CampanaTalento
from app.models.concursante import ConcursanteSnapshot
from app.models.enums import Tier
from app.models.publicacion import PublicacionSnapshot
from app.repositories import campania_repository, config_repository, metrics_repository
from app.schemas.metrics import (
    CampaignMetricsOut,
    EngagementBreakdown,
    FacetEntry,
    PlataformaSplit,
    PostMetricsOut,
    ShareOfVoiceEntry,
    TalentoTierEntry,
    TierGroup,
    TierResumen,
    TimeseriesPoint,
    TopContenido,
    TopTalento,
)
from app.services import (
    emv_service,
    metrics_service,
    roi_service,
    score_service,
    share_of_voice_service,
)

TIER_ORDEN = ["vip", "mega", "macro", "mid", "micro", "nano", "sin_tier", "pendiente"]
TIER_ETIQUETAS = {
    "vip": ("VIP", "≥ 5M seguidores"),
    "mega": ("Mega / Top", "1M – 5M"),
    "macro": ("Macro", "500K – 1M"),
    "mid": ("Mid-Tier", "50K – 500K"),
    "micro": ("Micro", "10K – 50K"),
    "nano": ("Nano", "1K – 10K"),
    "sin_tier": ("Sin tier", "< 1K seguidores"),
    "pendiente": ("Pendiente", "seguidores por confirmar"),
}


def _tier_de(talento: CampanaTalento) -> str:
    return talento.tier if talento.tier is not None else "pendiente"


def _username_de(post: PublicacionSnapshot) -> str:
    concursante = post.concursante
    return (
        concursante.handle_tiktok
        if post.plataforma.value == "tiktok"
        else concursante.handle_instagram
    ) or concursante.nombre


def _crecimiento_seguidores(
    db: Session, campania: Campania, talentos: list[CampanaTalento]
) -> dict[tuple[int, str], tuple[int, int]]:
    """{(concursante_id, plataforma): (seguidores_inicio, seguidores_actual)}
    a partir del historial de snapshots. El baseline es el PRIMER snapshot
    dentro de la ventana de campaña (el 'screenshot' inicial del reality);
    solo se reporta crecimiento cuando existen ≥2 mediciones — nunca se
    aproxima."""
    ids = {t.concursante_id for t in talentos}
    if not ids:
        return {}
    snaps = db.scalars(
        select(ConcursanteSnapshot)
        .where(ConcursanteSnapshot.concursante_id.in_(ids))
        .order_by(ConcursanteSnapshot.fecha_snapshot, ConcursanteSnapshot.id)
    ).all()
    por_par: dict[tuple[int, str], list[ConcursanteSnapshot]] = defaultdict(list)
    for s in snaps:
        if s.fecha_snapshot >= campania.fecha_inicio:
            por_par[(s.concursante_id, s.plataforma.value)].append(s)
    return {
        par: (serie[0].seguidores, serie[-1].seguidores)
        for par, serie in por_par.items()
        if len(serie) >= 2
    }


def _mediana(valores: list[float]) -> float | None:
    if not valores:
        return None
    ordenados = sorted(valores)
    n = len(ordenados)
    mitad = n // 2
    if n % 2 == 1:
        return float(ordenados[mitad])
    return (ordenados[mitad - 1] + ordenados[mitad]) / 2


def build_post_metrics(
    db: Session,
    post: PublicacionSnapshot,
    rate_map: emv_service.RateMap,
    tier_por_concursante: dict[int, str] | None = None,
    content_scores: dict[str, float] | None = None,
) -> PostMetricsOut:
    otros = metrics_repository.list_posts_por_talento(
        db, post.concursante_id, excluir_post_id=post.post_id
    )
    ratio, categoria = metrics_service.desempeno_relativo(post, otros)
    concursante = post.concursante
    username = _username_de(post)
    score = (content_scores or {}).get(f"{post.plataforma.value}:{post.post_id}")
    return PostMetricsOut(
        post_id=post.post_id,
        concursante_id=post.concursante_id,
        talento_nombre=concursante.nombre,
        plataforma=post.plataforma,
        url=post.url,
        caption=post.caption,
        tipo_contenido=post.tipo_contenido,
        fecha_publicacion=post.fecha_publicacion,
        pinned=post.pinned,
        likes=post.likes,
        comentarios=post.comentarios,
        shares=post.shares,
        saves=post.saves,
        views=post.views,
        reposts=post.reposts,
        duracion_seg=post.duracion_seg,
        musica=post.musica,
        hashtags=post.hashtags,
        menciones=post.menciones,
        cover_url=post.cover_url,
        username=username,
        avatar_autor=concursante.avatar_url,
        seguidores_autor=post.seguidores_al_momento,
        tier_autor=(tier_por_concursante or {}).get(post.concursante_id),
        engagement=metrics_service.engagement(post),
        er_followers_pct=(
            round(v, 3) if (v := metrics_service.er_sobre_followers_pct(post)) is not None else None
        ),
        er_views_pct=(
            round(v, 3) if (v := metrics_service.er_sobre_views_pct(post)) is not None else None
        ),
        visibility_rate_pct=(
            round(v, 3) if (v := metrics_service.visibility_rate_pct(post)) is not None else None
        ),
        emv_usd=emv_service.calcular_emv(post, rate_map),
        desempeno_relativo=round(ratio, 3) if ratio is not None else None,
        desempeno_categoria=categoria,
        score=score,
    )


def build_campaign_metrics(
    db: Session, campania: Campania, posts: list[PublicacionSnapshot]
) -> CampaignMetricsOut:
    rate_map = emv_service.build_rate_map(config_repository.list_emv_rates(db))
    talentos = campania_repository.list_talentos(db, campania.id)

    emv_total = round(sum(emv_service.calcular_emv(p, rate_map) for p in posts), 2)
    roi_pct, roi_status = roi_service.calcular_roi(
        emv_total, float(campania.presupuesto_usd) if campania.presupuesto_usd else None
    )
    engagement_total = sum(metrics_service.engagement(p) for p in posts)
    views_totales = sum(p.views or 0 for p in posts)

    ers_views = [v for p in posts if (v := metrics_service.er_sobre_views_pct(p)) is not None]

    breakdown = EngagementBreakdown(
        likes=sum(p.likes for p in posts),
        comentarios=sum(p.comentarios for p in posts),
        shares=sum(p.shares or 0 for p in posts),
        saves=sum(p.saves or 0 for p in posts),
    )

    audiencia_por_plataforma: dict = defaultdict(int)
    for t in talentos:
        if t.seguidores:
            audiencia_por_plataforma[t.plataforma] += t.seguidores
    audiencia_total = sum(audiencia_por_plataforma.values())

    # ER/visibility de campaña solo sobre lo MEDIBLE: engagement y views de
    # creadores con seguidores conocidos vs la audiencia de esos mismos
    # creadores. Mezclar el engagement de todos contra la audiencia de unos
    # pocos infla el ER a cifras absurdas (caso real: 80,475%).
    pares_con_posts = {(p.concursante_id, p.plataforma) for p in posts}
    pares_medibles = {
        (t.concursante_id, t.plataforma)
        for t in talentos
        if t.seguidores and (t.concursante_id, t.plataforma) in pares_con_posts
    }
    audiencia_medible = sum(
        t.seguidores
        for t in talentos
        if t.seguidores and (t.concursante_id, t.plataforma) in pares_medibles
    )
    posts_medibles = [
        p for p in posts if (p.concursante_id, p.plataforma) in pares_medibles
    ]
    eng_medible = sum(metrics_service.engagement(p) for p in posts_medibles)
    views_medibles = sum(p.views or 0 for p in posts_medibles)

    por_plataforma_acc: dict = defaultdict(lambda: {"posts": 0, "eng": 0, "views": 0, "emv": 0.0})
    for p in posts:
        acc = por_plataforma_acc[p.plataforma]
        acc["posts"] += 1
        acc["eng"] += metrics_service.engagement(p)
        acc["views"] += p.views or 0
        acc["emv"] += emv_service.calcular_emv(p, rate_map)

    concursantes_con_posts = {p.concursante_id for p in posts}
    posts_por_concursante: dict[int, list[PublicacionSnapshot]] = defaultdict(list)
    for p in posts:
        posts_por_concursante[p.concursante_id].append(p)

    por_tier_acc: dict = defaultdict(
        lambda: {"talentos": 0, "con_contenido": 0, "posts": 0, "eng": 0, "views": 0, "emv": 0.0, "seguidores": 0}
    )
    for t in talentos:
        tier = _tier_de(t)
        acc = por_tier_acc[tier]
        acc["talentos"] += 1
        acc["seguidores"] += t.seguidores or 0
        if t.concursante_id in concursantes_con_posts:
            propios = posts_por_concursante[t.concursante_id]
            acc["con_contenido"] += 1
            acc["posts"] += len(propios)
            acc["eng"] += sum(metrics_service.engagement(p) for p in propios)
            acc["views"] += sum(p.views or 0 for p in propios)
            acc["emv"] += sum(emv_service.calcular_emv(p, rate_map) for p in propios)

    # Top # y @ de la campaña (para insights de conversación y el share modal)
    hashtags_acc: dict[str, dict] = defaultdict(lambda: {"posts": 0, "eng": 0})
    menciones_acc: dict[str, dict] = defaultdict(lambda: {"posts": 0, "eng": 0})
    for p in posts:
        eng = metrics_service.engagement(p)
        for h in {h.lower() for h in (p.hashtags or [])}:
            hashtags_acc[h]["posts"] += 1
            hashtags_acc[h]["eng"] += eng
        for m in {m.lower().lstrip("@") for m in (p.menciones or [])}:
            menciones_acc[m]["posts"] += 1
            menciones_acc[m]["eng"] += eng

    def _top_facets(acc: dict[str, dict], limite: int = 12) -> list[FacetEntry]:
        return [
            FacetEntry(valor=v, posts=d["posts"], engagement=d["eng"])
            for v, d in sorted(acc.items(), key=lambda kv: kv[1]["posts"], reverse=True)[:limite]
        ]

    # Frecuencia: un contenido nuevo cada X días, sobre la ventana observada
    frecuencia_dias = None
    if len(posts) >= 2:
        fechas = sorted(p.fecha_publicacion for p in posts)
        rango_dias = (fechas[-1] - fechas[0]).days
        frecuencia_dias = round(rango_dias / (len(posts) - 1), 2) if rango_dias > 0 else 0.0

    # Crecimiento de audiencia (reality): baseline vs último snapshot
    crecimiento = _crecimiento_seguidores(db, campania, talentos)
    seguidores_ganados = None
    crecimiento_pct = None
    if crecimiento:
        base_total = sum(inicio for inicio, _ in crecimiento.values())
        actual_total = sum(actual for _, actual in crecimiento.values())
        seguidores_ganados = actual_total - base_total
        if base_total > 0:
            crecimiento_pct = round((actual_total - base_total) / base_total * 100, 2)

    # Reproducción estimada: views × duración (solo con ambos datos reales)
    con_ambos = [p for p in posts if p.views and p.duracion_seg]
    horas_est = (
        round(sum(p.views * p.duracion_seg for p in con_ambos) / 3600, 1)
        if con_ambos
        else None
    )
    duraciones = [p.duracion_seg for p in posts if p.duracion_seg]
    duracion_prom = round(sum(duraciones) / len(duraciones), 1) if duraciones else None

    # Entregables: cada talento aporta como máximo su meta (un sobre-cumplidor
    # no puede tapar el incumplimiento de otro)
    con_meta = [t for t in talentos if t.entregables_meta]
    entregables_meta_total = sum(t.entregables_meta for t in con_meta) if con_meta else None
    entregables_completados = (
        sum(
            min(
                sum(
                    1
                    for p in posts_por_concursante.get(t.concursante_id, [])
                    if p.plataforma == t.plataforma
                ),
                t.entregables_meta,
            )
            for t in con_meta
        )
        if con_meta
        else None
    )
    cumplimiento_pct = (
        round(entregables_completados / entregables_meta_total * 100, 1)
        if entregables_meta_total
        else None
    )

    # Scores para los rankings del concurso
    content_scores = score_service.compute_content_scores(posts)
    talent_scores = score_service.compute_talent_scores(posts)

    posts_por_score = sorted(
        posts,
        key=lambda p: content_scores.get(f"{p.plataforma.value}:{p.post_id}", 0),
        reverse=True,
    )
    top_contenidos = [
        TopContenido(
            post_id=p.post_id,
            plataforma=p.plataforma,
            username=_username_de(p),
            caption=p.caption,
            score=content_scores[f"{p.plataforma.value}:{p.post_id}"],
            engagement=metrics_service.engagement(p),
        )
        for p in posts_por_score[:5]
    ]
    top_talentos = [
        TopTalento(
            concursante_id=cid,
            username=_username_de(posts_por_concursante[cid][0]),
            nombre=posts_por_concursante[cid][0].concursante.nombre,
            plataforma=posts_por_concursante[cid][0].plataforma,
            avatar_url=posts_por_concursante[cid][0].concursante.avatar_url,
            score=score,
            engagement=sum(metrics_service.engagement(p) for p in posts_por_concursante[cid]),
            posts=len(posts_por_concursante[cid]),
        )
        for cid, score in sorted(talent_scores.items(), key=lambda kv: kv[1], reverse=True)[:5]
    ]

    sov = share_of_voice_service.calcular_share_of_voice(posts)
    nombres = {p.concursante_id: p.concursante.nombre for p in posts}

    return CampaignMetricsOut(
        campania_id=campania.id,
        emv_total_usd=emv_total,
        inversion_usd=float(campania.presupuesto_usd) if campania.presupuesto_usd else None,
        roi_pct=roi_pct,
        roi_status=roi_status,
        engagement_total=engagement_total,
        posts_analizados=len(posts),
        talentos_totales=len(talentos),
        talentos_con_contenido=len(concursantes_con_posts),
        avg_contenidos_por_creador=(
            round(len(posts) / len(concursantes_con_posts), 2) if concursantes_con_posts else None
        ),
        audiencia_total=audiencia_total,
        views_totales=views_totales,
        visibility_rate_agregado_pct=(
            round(views_medibles / audiencia_medible * 100, 1)
            if audiencia_medible > 0 and views_medibles > 0
            else None
        ),
        # ER de campaña = engagement medible / audiencia medible (creadores con
        # seguidores conocidos). Feedback 2026-07-05: promediar ratios por post
        # se disparaba con virales; y comparar el engagement de TODOS contra la
        # audiencia de unos pocos daba 80,475% — solo se mide lo comparable.
        er_followers_promedio_pct=(
            round(eng_medible / audiencia_medible * 100, 2)
            if audiencia_medible > 0
            else None
        ),
        er_views_promedio_pct=(
            round(sum(ers_views) / len(ers_views), 2) if ers_views else None
        ),
        mediana_views=_mediana([float(p.views) for p in posts if p.views is not None]),
        mediana_engagement=_mediana([float(metrics_service.engagement(p)) for p in posts]),
        frecuencia_dias=frecuencia_dias,
        seguidores_ganados=seguidores_ganados,
        crecimiento_audiencia_pct=crecimiento_pct,
        horas_reproduccion_estimadas=horas_est,
        duracion_promedio_seg=duracion_prom,
        entregables_meta_total=entregables_meta_total,
        entregables_completados=entregables_completados,
        cumplimiento_entregables_pct=cumplimiento_pct,
        breakdown=breakdown,
        por_plataforma=[
            PlataformaSplit(
                plataforma=plat,
                posts=acc["posts"],
                engagement=acc["eng"],
                views=acc["views"],
                emv_usd=round(acc["emv"], 2),
                audiencia=audiencia_por_plataforma.get(plat, 0),
            )
            for plat, acc in por_plataforma_acc.items()
        ],
        por_tier=[
            TierResumen(
                tier=tier,
                talentos=acc["talentos"],
                con_contenido=acc["con_contenido"],
                posts=acc["posts"],
                engagement=acc["eng"],
                views=acc["views"],
                emv_usd=round(acc["emv"], 2),
                seguidores_totales=acc["seguidores"],
            )
            for tier in TIER_ORDEN
            if (acc := por_tier_acc.get(tier)) is not None
        ],
        top_hashtags=_top_facets(hashtags_acc),
        top_menciones=_top_facets(menciones_acc),
        top_contenidos=top_contenidos,
        top_talentos=top_talentos,
        share_of_voice=sorted(
            [
                ShareOfVoiceEntry(
                    concursante_id=cid,
                    talento_nombre=nombres.get(cid, "—"),
                    engagement_total=eng,
                    share_of_voice_pct=pct,
                )
                for cid, (eng, pct) in sov.items()
            ],
            key=lambda e: e.engagement_total,
            reverse=True,
        ),
    )


def build_talents_by_tier(
    db: Session, campania: Campania, posts: list[PublicacionSnapshot]
) -> list[TierGroup]:
    """Pirámide Traackr: talentos agrupados por tier con sus resultados
    agregados (historia de usuario: vista de talentos por tier)."""
    rate_map = emv_service.build_rate_map(config_repository.list_emv_rates(db))
    talentos = campania_repository.list_talentos(db, campania.id)

    posts_por_concursante: dict[int, list[PublicacionSnapshot]] = defaultdict(list)
    for p in posts:
        posts_por_concursante[p.concursante_id].append(p)

    talent_scores = score_service.compute_talent_scores(posts)
    crecimiento = _crecimiento_seguidores(db, campania, talentos)

    grupos: dict[str, list[TalentoTierEntry]] = defaultdict(list)
    for t in talentos:
        propios = posts_por_concursante.get(t.concursante_id, [])
        engagement = sum(metrics_service.engagement(p) for p in propios)
        ers = [
            v for p in propios if (v := metrics_service.er_sobre_followers_pct(p)) is not None
        ]
        con_views = [p for p in propios if p.views is not None]
        views_conocidas = sum(p.views or 0 for p in con_views)
        eng_con_views = sum(metrics_service.engagement(p) for p in con_views)
        username = (
            t.concursante.handle_tiktok
            if t.plataforma.value == "tiktok"
            else t.concursante.handle_instagram
        ) or t.concursante.nombre
        grupos[_tier_de(t)].append(
            TalentoTierEntry(
                concursante_id=t.concursante_id,
                nombre=t.concursante.nombre,
                username=username,
                plataforma=t.plataforma,
                avatar_url=t.concursante.avatar_url,
                bio=t.concursante.bio,
                verificado=bool(t.concursante.verificado),
                seguidores=t.seguidores,
                seguidores_inicio=(
                    crec[0] if (crec := crecimiento.get((t.concursante_id, t.plataforma.value))) else None
                ),
                seguidores_delta=(crec[1] - crec[0]) if crec else None,
                crecimiento_pct=(
                    round((crec[1] - crec[0]) / crec[0] * 100, 2)
                    if crec and crec[0] > 0
                    else None
                ),
                siguiendo=t.siguiendo,
                likes_perfil=t.likes_perfil,
                videos_perfil=t.videos_perfil,
                entregables_meta=t.entregables_meta,
                cumplimiento_pct=(
                    round(
                        sum(1 for p in propios if p.plataforma == t.plataforma)
                        / t.entregables_meta
                        * 100,
                        1,
                    )
                    if t.entregables_meta
                    else None
                ),
                tier=_tier_de(t),
                posts=len(propios),
                engagement=engagement,
                engagement_promedio=(
                    round(engagement / len(propios), 1) if propios else None
                ),
                views=sum(p.views or 0 for p in propios),
                views_promedio=(
                    round(views_conocidas / len(con_views), 0) if con_views else None
                ),
                er_followers_pct=round(sum(ers) / len(ers), 2) if ers else None,
                er_views_pct=(
                    round(eng_con_views / views_conocidas * 100, 2)
                    if views_conocidas > 0
                    else None
                ),
                emv_usd=round(sum(emv_service.calcular_emv(p, rate_map) for p in propios), 2),
                score=talent_scores.get(t.concursante_id),
            )
        )

    resultado = []
    for tier in TIER_ORDEN:
        if tier not in grupos:
            continue
        etiqueta, rango = TIER_ETIQUETAS[tier]
        resultado.append(
            TierGroup(
                tier=tier,
                etiqueta=etiqueta,
                rango=rango,
                talentos=sorted(grupos[tier], key=lambda t: t.engagement, reverse=True),
            )
        )
    return resultado


def build_timeseries(
    posts: list[PublicacionSnapshot], rate_map: emv_service.RateMap
) -> list[TimeseriesPoint]:
    por_fecha: dict = defaultdict(lambda: {"posts": 0, "engagement": 0, "emv": 0.0})
    for post in posts:
        bucket = por_fecha[post.fecha_publicacion]
        bucket["posts"] += 1
        bucket["engagement"] += metrics_service.engagement(post)
        bucket["emv"] += emv_service.calcular_emv(post, rate_map)

    return [
        TimeseriesPoint(
            fecha=fecha,
            posts=data["posts"],
            engagement_total=data["engagement"],
            emv_total_usd=round(data["emv"], 2),
        )
        for fecha, data in sorted(por_fecha.items())
    ]
