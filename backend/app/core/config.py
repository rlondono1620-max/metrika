from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    database_url: str = "sqlite:///./metrika.db"
    # Inyectada por la integración Neon de Vercel (prefijo NEON_). Si existe,
    # manda sobre database_url — así el sqlite legado no bloquea el switch.
    neon_database_url: str | None = None
    jwt_secret: str = "cambia-esto-en-produccion"
    jwt_expire_minutes: int = 480
    cors_origins: str = "http://localhost:3000"

    # Integración Apify (docs del usuario 2026-07-05). Sin token, el endpoint
    # de sincronización responde con un error claro — nunca se simulan datos.
    apify_token: str | None = None
    apify_actor_tiktok: str = "OtzYfK1ndEGdwWFKQ"  # TikTok Data Extractor
    apify_actor_instagram: str = "nH2AHrwxeTRJoN5hX"  # Instagram Post Scraper
    apify_actor_instagram_perfil: str = "dSCLg0C3YEZ83HzYX"  # Instagram Profile Scraper
    apify_results_limit: int = 20  # posts por perfil/hashtag — controla costo PPR

    # Fuente de datos central del equipo (Cloud Run, GCP): cuando está
    # configurada, el contenido de talentos se lee de ahí (su pipeline ya
    # integra las plataformas). Apify queda solo para perfiles IG (followers)
    # y descubrimiento por hashtag. La key habilita el auto-registro de
    # cuentas nuevas en esa fuente.
    los100_api_url: str | None = None
    los100_api_key: str | None = None

    # Capa generativa (resumen ejecutivo). Sin llave, la función queda oculta.
    gemini_api_key: str | None = None
    gemini_model: str = "gemini-flash-latest"

    @property
    def cors_origin_list(self) -> list[str]:
        return [o.strip() for o in self.cors_origins.split(",") if o.strip()]

    @property
    def effective_database_url(self) -> str:
        url = self.neon_database_url or self.database_url
        # Neon entrega postgres:// — SQLAlchemy requiere el dialecto explícito
        if url.startswith("postgres://"):
            url = url.replace("postgres://", "postgresql+psycopg2://", 1)
        elif url.startswith("postgresql://"):
            url = url.replace("postgresql://", "postgresql+psycopg2://", 1)
        return url


@lru_cache
def get_settings() -> Settings:
    return Settings()
