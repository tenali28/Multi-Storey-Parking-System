"""Database URL configuration for SQLAlchemy.

The existing SQLite connection layer remains active until the PostgreSQL
migration is fully implemented and explicitly enabled.
"""
import os
from urllib.parse import urlsplit, urlunsplit


def get_database_url() -> str:
    """Return a SQLAlchemy-compatible URL without exposing credentials."""
    raw_url = os.getenv("DATABASE_URL", "").strip()
    if not raw_url:
        raise RuntimeError(
            "DATABASE_URL must be configured before using SQLAlchemy."
        )

    # Neon and some hosting providers supply postgres:// or
    # postgresql:// URLs. SQLAlchemy's psycopg driver uses postgresql+psycopg.
    parts = urlsplit(raw_url)
    scheme = parts.scheme.lower()
    if scheme in {"postgres", "postgresql"}:
        scheme = "postgresql+psycopg"

    return urlunsplit(
        (scheme, parts.netloc, parts.path, parts.query, parts.fragment)
    )
