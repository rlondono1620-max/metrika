from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.api.routes import auth, campaigns, comercio, config, media, metrics, shares, sync, webhooks
from app.core.config import get_settings
from app.db.base import Base
from app.db.migrations import run_light_migrations
from app.db.persistence import restore_db, save_db
from app.db.seed import seed
from app.db.session import SessionLocal, engine

settings = get_settings()

app = FastAPI(title="Metrika API", version="0.1.0")

# Orden de arranque (module-level para runtimes serverless):
# 1. restaurar la base persistida (instancias efímeras de Vercel),
# 2. crear tablas faltantes, 3. columnas nuevas en tablas existentes,
# 4. sembrar datos base (idempotente).
restore_db()
Base.metadata.create_all(bind=engine)
run_light_migrations(engine)
with SessionLocal() as _session:
    seed(_session)


@app.middleware("http")
async def persist_after_mutations(request: Request, call_next):
    """Respalda la base tras cualquier mutación exitosa (y tras el polling de
    sincronización, que importa datos aunque sea GET)."""
    response = await call_next(request)
    es_mutacion = request.method in ("POST", "PATCH", "PUT", "DELETE")
    es_import = request.url.path.endswith("/sync/status")
    if response.status_code < 400 and (es_mutacion or es_import):
        save_db()
    return response

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException) -> JSONResponse:
    """Uniforma el error al contrato de docs/05-api-backend-metria.md:
    { "error": { "type": ..., "message": ... } }."""
    detail = exc.detail
    if isinstance(detail, dict) and "type" in detail and "message" in detail:
        error_body = detail
    else:
        error_body = {"type": "error", "message": str(detail)}
    return JSONResponse(status_code=exc.status_code, content={"error": error_body})


@app.get("/health")
def health():
    return {"status": "ok"}


app.include_router(auth.router, prefix="/v1")
app.include_router(campaigns.router, prefix="/v1")
app.include_router(metrics.router, prefix="/v1")
app.include_router(config.router, prefix="/v1")
app.include_router(config.users_router, prefix="/v1")
app.include_router(shares.router, prefix="/v1")
app.include_router(sync.router, prefix="/v1")
app.include_router(webhooks.router, prefix="/v1")
app.include_router(comercio.router, prefix="/v1")
app.include_router(media.router, prefix="/v1")
