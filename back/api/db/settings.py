"""Where the app database is: one function, used by Alembic now and by the API (T32)."""

import os


def database_url() -> str:
    """The SQLAlchemy URL from DATABASE_URL (docker-compose builds it from `.env`)."""
    url = os.environ.get("DATABASE_URL")
    if not url:
        raise RuntimeError(
            "DATABASE_URL is not set. Copy .env.example to .env and run through docker compose, "
            "or export DATABASE_URL (e.g. postgresql+psycopg://user:password@host:5432/dbname)."
        )
    # Render gives "postgresql://", which SQLAlchemy reads as psycopg2: not installed here.
    return url.replace("postgresql://", "postgresql+psycopg://", 1)
