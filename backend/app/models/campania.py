from datetime import date, datetime, timezone

from sqlalchemy import BigInteger, Boolean, Date, DateTime, Enum as SAEnum, ForeignKey, Numeric, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.models.concursante import Concursante
from app.models.enums import EstadoCampania, Plataforma


class Campania(Base):
    """Tabla operacional `campanas` — CRUD de bajo volumen, vive fuera de BigQuery
    incluso cuando la capa analítica se migre (ver docs/03-arquitectura-tecnica.md)."""

    __tablename__ = "campanas"

    id: Mapped[int] = mapped_column(primary_key=True)
    nombre: Mapped[str] = mapped_column(String(200))
    fecha_inicio: Mapped[date] = mapped_column(Date)
    fecha_fin: Mapped[date | None] = mapped_column(Date, nullable=True)
    estado: Mapped[EstadoCampania] = mapped_column(
        SAEnum(EstadoCampania), default=EstadoCampania.BORRADOR
    )
    presupuesto_usd: Mapped[float | None] = mapped_column(Numeric(14, 2), nullable=True)
    hide_investment_from_client: Mapped[bool] = mapped_column(Boolean, default=False)
    # "todo": se trackean todas las publicaciones de los talentos;
    # "filtrado": solo contenidos con los # / @ de la campaña (pedido típico
    # de marca: "#Garnier o @garniercolombia"). Este scope define qué se le
    # pide a Apify en cada corrida.
    tracking_scope: Mapped[str] = mapped_column(String(20), default="todo")
    # Resumen ejecutivo generado por la capa de inteligencia (se regenera a
    # demanda; siempre construido SOLO con las cifras reales de la campaña).
    resumen_ia: Mapped[str | None] = mapped_column(Text, nullable=True)
    resumen_ia_en: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    # Módulo de comercio: meta de ventas de la marca + tienda destino. El
    # link_token alimenta el link corto medible (GET /go/{token} → tienda).
    meta_ventas_usd: Mapped[float | None] = mapped_column(Numeric(14, 2), nullable=True)
    ecommerce_url: Mapped[str | None] = mapped_column(String(500), nullable=True)
    link_token: Mapped[str | None] = mapped_column(String(40), nullable=True, index=True)
    link_clicks: Mapped[int] = mapped_column(default=0)
    creado_en: Mapped[datetime] = mapped_column(
        DateTime, default=lambda: datetime.now(timezone.utc)
    )

    talentos: Mapped[list["CampanaTalento"]] = relationship(
        back_populates="campania", cascade="all, delete-orphan"
    )
    hashtags: Mapped[list["CampanaHashtag"]] = relationship(
        back_populates="campania", cascade="all, delete-orphan"
    )


class CampanaTalento(Base):
    """`campana_talentos` — relación N:M campaña↔talento. `seguidores` se
    ingresa manualmente hasta que exista un actor de perfil de Apify probado
    (ver docs/04-integracion-apify.md, pendiente #52/#56)."""

    __tablename__ = "campana_talentos"

    id: Mapped[int] = mapped_column(primary_key=True)
    campania_id: Mapped[int] = mapped_column(ForeignKey("campanas.id"))
    concursante_id: Mapped[int] = mapped_column(ForeignKey("dim_concursante.id"))
    plataforma: Mapped[Plataforma] = mapped_column(SAEnum(Plataforma))
    # Nullable a propósito: sin actor de perfil de Apify confirmado (docs/04
    # #52/#56) no siempre se conoce el conteo de seguidores. No se inventa.
    seguidores: Mapped[int | None] = mapped_column(nullable=True)
    # Perfil extendido — TikTok lo expone en cada item; IG no (quedan None)
    siguiendo: Mapped[int | None] = mapped_column(nullable=True)
    likes_perfil: Mapped[int | None] = mapped_column(BigInteger, nullable=True)
    videos_perfil: Mapped[int | None] = mapped_column(nullable=True)
    # Entregables: contenidos comprometidos por el talento en esta campaña
    # (se asigna masivo o individual; el cumplimiento se mide contra posts reales)
    entregables_meta: Mapped[int | None] = mapped_column(nullable=True)
    tier: Mapped[str | None] = mapped_column(String(20), nullable=True)
    fecha_ingreso_campana: Mapped[date] = mapped_column(
        Date, default=lambda: datetime.now(timezone.utc).date()
    )
    activo: Mapped[bool] = mapped_column(Boolean, default=True)

    campania: Mapped["Campania"] = relationship(back_populates="talentos")
    concursante: Mapped["Concursante"] = relationship()


class VentaRegistro(Base):
    """Registro de resultados comerciales de la campaña. Entra por webhook de
    la tienda (fuente=webhook) o registro manual del analista (fuente=manual).
    Nunca se estiman ventas: solo lo reportado por la fuente."""

    __tablename__ = "ventas_registros"

    id: Mapped[int] = mapped_column(primary_key=True)
    campania_id: Mapped[int] = mapped_column(ForeignKey("campanas.id"), index=True)
    fecha: Mapped[date] = mapped_column(
        Date, default=lambda: datetime.now(timezone.utc).date()
    )
    pedidos: Mapped[int] = mapped_column(default=0)
    ingresos_usd: Mapped[float] = mapped_column(Numeric(14, 2), default=0)
    visitas: Mapped[int | None] = mapped_column(nullable=True)
    clicks: Mapped[int | None] = mapped_column(nullable=True)
    fuente: Mapped[str] = mapped_column(String(20), default="manual")
    creado_en: Mapped[datetime] = mapped_column(
        DateTime, default=lambda: datetime.now(timezone.utc)
    )

    campania: Mapped["Campania"] = relationship()


class CampanaHashtag(Base):
    __tablename__ = "campana_hashtags"

    id: Mapped[int] = mapped_column(primary_key=True)
    campania_id: Mapped[int] = mapped_column(ForeignKey("campanas.id"))
    hashtag: Mapped[str] = mapped_column(String(100))
    creado_en: Mapped[datetime] = mapped_column(
        DateTime, default=lambda: datetime.now(timezone.utc)
    )

    campania: Mapped["Campania"] = relationship(back_populates="hashtags")


class CampanaMencion(Base):
    """@menciones oficiales a trackear (equivalente a campana_hashtags pero
    para arrobas — el caso "@garniercolombia" del scope filtrado)."""

    __tablename__ = "campana_menciones"

    id: Mapped[int] = mapped_column(primary_key=True)
    campania_id: Mapped[int] = mapped_column(ForeignKey("campanas.id"))
    mencion: Mapped[str] = mapped_column(String(100))
    creado_en: Mapped[datetime] = mapped_column(
        DateTime, default=lambda: datetime.now(timezone.utc)
    )
