from datetime import date, datetime, timezone

from sqlalchemy import (
    Boolean,
    Date,
    DateTime,
    Enum as SAEnum,
    ForeignKey,
    JSON,
    String,
    Text,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.models.campania import Campania
from app.models.concursante import Concursante
from app.models.enums import Plataforma


class PublicacionSnapshot(Base):
    """`fact_metricas_publicacion_snapshot` — 1 fila por publicación por
    snapshot de scraping. Solo se guardan valores crudos (likes, comentarios,
    shares, saves, views); ER/visibility/EMV se calculan en
    app/services/metrics_service.py y emv_service.py a partir de estos datos,
    para no duplicar lógica de negocio en dos lugares (ver docs/02 y docs/06).
    """

    __tablename__ = "fact_metricas_publicacion_snapshot"

    id: Mapped[int] = mapped_column(primary_key=True)
    post_id: Mapped[str] = mapped_column(String(50), index=True)
    campania_id: Mapped[int] = mapped_column(ForeignKey("campanas.id"))
    concursante_id: Mapped[int] = mapped_column(ForeignKey("dim_concursante.id"))
    plataforma: Mapped[Plataforma] = mapped_column(SAEnum(Plataforma))
    url: Mapped[str | None] = mapped_column(String(500), nullable=True)
    caption: Mapped[str | None] = mapped_column(Text, nullable=True)
    tipo_contenido: Mapped[str | None] = mapped_column(String(30), nullable=True)
    fecha_publicacion: Mapped[date] = mapped_column(Date)
    pinned: Mapped[bool] = mapped_column(Boolean, default=False)

    likes: Mapped[int] = mapped_column(default=0)
    comentarios: Mapped[int] = mapped_column(default=0)
    shares: Mapped[int | None] = mapped_column(nullable=True)
    saves: Mapped[int | None] = mapped_column(nullable=True)
    views: Mapped[int | None] = mapped_column(nullable=True)
    # TikTok los expone; IG no → None (nunca 0). Reposts NO suma al engagement
    # (fórmula documentada en docs/02) — es una métrica de difusión aparte.
    reposts: Mapped[int | None] = mapped_column(nullable=True)
    duracion_seg: Mapped[int | None] = mapped_column(nullable=True)
    musica: Mapped[str | None] = mapped_column(String(300), nullable=True)
    hashtags: Mapped[list[str]] = mapped_column(JSON, default=list)
    menciones: Mapped[list[str]] = mapped_column(JSON, default=list)
    cover_url: Mapped[str | None] = mapped_column(String(1000), nullable=True)

    # Nullable: solo se conoce si el talento tiene seguidores registrados en
    # la campaña al momento de la publicación (ver CampanaTalento.seguidores).
    seguidores_al_momento: Mapped[int | None] = mapped_column(nullable=True)
    snapshot_ts: Mapped[datetime] = mapped_column(
        DateTime, default=lambda: datetime.now(timezone.utc)
    )

    campania: Mapped["Campania"] = relationship()
    concursante: Mapped["Concursante"] = relationship()
