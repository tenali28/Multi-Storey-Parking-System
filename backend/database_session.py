
"""SQLAlchemy engine and session management for PostgreSQL."""

from collections.abc import Iterator
from functools import lru_cache

from sqlalchemy import Engine, create_engine
from sqlalchemy.orm import Session, sessionmaker

from backend.database_config import get_database_url


def create_database_engine(database_url: str | None = None) -> Engine:
    """Create a SQLAlchemy engine for the configured database."""
    resolved_url = database_url or get_database_url()

    return create_engine(
        resolved_url,
        pool_pre_ping=True,
        pool_recycle=300,
    )


@lru_cache(maxsize=1)
def get_database_engine() -> Engine:
    """Return the application's cached database engine."""
    return create_database_engine()


@lru_cache(maxsize=1)
def get_session_factory() -> sessionmaker[Session]:
    """Return the application's cached SQLAlchemy session factory."""
    return sessionmaker(
        bind=get_database_engine(),
        autoflush=False,
        expire_on_commit=False,
    )


def get_database_session() -> Iterator[Session]:
    """Yield a database session and always close it."""
    session = get_session_factory()()

    try:
        yield session
    finally:
        session.close()


def dispose_database_engine() -> None:
    """Dispose of cached database resources and clear their factories."""
    engine = get_database_engine.cache_info().currsize

    if engine:
        get_database_engine().dispose()

    get_session_factory.cache_clear()
    get_database_engine.cache_clear()
