from contextlib import asynccontextmanager
import logging
import os
from pathlib import Path
from urllib.parse import urlparse

from fastapi import FastAPI
from slowapi import Limiter
from slowapi.errors import RateLimitExceeded
from slowapi.middleware import SlowAPIMiddleware
from slowapi.util import get_remote_address
from sqlalchemy import text
from starlette.middleware.cors import CORSMiddleware
from starlette.responses import JSONResponse

from app.api.router import api_router
from app.db.session import DATABASE_URL, engine


logger = logging.getLogger("steadstep.backend")


def _should_auto_migrate() -> bool:
    val = os.getenv("STEADSTEP_AUTO_MIGRATE", "1").strip().lower()
    return val in {"1", "true", "yes", "on"}


def _run_migrations() -> None:
    if not _should_auto_migrate():
        return

    try:
        from alembic import command
        from alembic.config import Config

        backend_dir = Path(__file__).resolve().parents[1]
        alembic_ini = backend_dir / "alembic.ini"
        alembic_dir = backend_dir / "alembic"

        cfg = Config(str(alembic_ini))
        cfg.set_main_option("script_location", str(alembic_dir))

        db_url = os.getenv("DATABASE_URL", "").strip()
        if db_url:
            cfg.set_main_option("sqlalchemy.url", db_url)

        command.upgrade(cfg, "head")
    except Exception:
        raise


def _database_host_for_log(database_url: str) -> str:
    if not database_url:
        return "not-set"

    if database_url.startswith("sqlite"):
        return "sqlite"

    parsed = urlparse(database_url)
    return parsed.hostname or "unknown"


limiter = Limiter(key_func=get_remote_address)

@asynccontextmanager
async def lifespan(app: FastAPI):
    _run_migrations()
    yield
    engine.dispose()


app = FastAPI(lifespan=lifespan, title=os.getenv("APP_NAME", "STEADSTEP Backend"), version=os.getenv("APP_VERSION", "0.1.0"))

app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, lambda r, e: JSONResponse({"detail": "Rate limit exceeded"}, status_code=429))
app.add_middleware(SlowAPIMiddleware)

cors_origins = [o.strip() for o in os.getenv("CORS_ORIGINS", "http://localhost:3000").split(",") if o.strip()]

if "http://localhost:3000" in cors_origins and "http://127.0.0.1:3000" not in cors_origins:
    cors_origins.append("http://127.0.0.1:3000")

app.add_middleware(
    CORSMiddleware,
    allow_origins=cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

from app.api.health import router as health_router

app.include_router(health_router)
app.include_router(api_router)


@app.get("/healthz")
def healthz() -> dict:
    try:
        with engine.connect() as connection:
            connection.execute(text("SELECT 1"))
        return {"ok": True, "db": "ok"}
    except Exception as exc:
        return JSONResponse({"ok": False, "db": "down"}, status_code=503)
