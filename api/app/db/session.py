import os
from typing import Generator

from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker


def _default_sqlite_url() -> str:
    # Local dev fallback (file-based) so backend runs without Docker/Postgres
    # Stored in apps/backend/steadstep_dev.sqlite3
    return "sqlite+pysqlite:///./steadstep_dev.sqlite3"


def _get_database_url() -> str:
    url = os.getenv("DATABASE_URL", "").strip()
    return url if url else _default_sqlite_url()


DATABASE_URL = _get_database_url()

# SQLite needs special connect args
connect_args = {}
if DATABASE_URL.startswith("sqlite"):
    connect_args = {"check_same_thread": False}

engine = create_engine(
    DATABASE_URL,
    connect_args=connect_args,
    pool_pre_ping=True,
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine, expire_on_commit=False)


def get_db() -> Generator[Session, None, None]:
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
