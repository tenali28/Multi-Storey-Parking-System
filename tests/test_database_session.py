
"""Tests for SQLAlchemy engine and session lifecycle management."""

from unittest.mock import MagicMock

import pytest
from sqlalchemy import create_engine

from backend import database_session


@pytest.fixture(autouse=True)
def clear_database_caches():
    """Keep cached engines and session factories isolated between tests."""
    database_session.get_session_factory.cache_clear()
    database_session.get_database_engine.cache_clear()

    yield

    database_session.get_session_factory.cache_clear()
    database_session.get_database_engine.cache_clear()


def test_database_engine_is_cached(monkeypatch):
    engine = MagicMock()
    create_engine_mock = MagicMock(return_value=engine)

    monkeypatch.setattr(
        database_session,
        "create_database_engine",
        create_engine_mock,
    )

    first_engine = database_session.get_database_engine()
    second_engine = database_session.get_database_engine()

    assert first_engine is engine
    assert second_engine is engine
    create_engine_mock.assert_called_once_with()


def test_session_factory_is_cached_and_uses_expected_options(monkeypatch):
    engine = create_engine("sqlite:///:memory:")

    monkeypatch.setattr(
        database_session,
        "get_database_engine",
        lambda: engine,
    )

    first_factory = database_session.get_session_factory()
    second_factory = database_session.get_session_factory()

    assert first_factory is second_factory
    assert first_factory.kw["bind"] is engine
    assert first_factory.kw["autoflush"] is False
    assert first_factory.kw["expire_on_commit"] is False

    engine.dispose()


def test_database_session_closes_session(monkeypatch):
    session = MagicMock()
    session_factory = MagicMock(return_value=session)

    monkeypatch.setattr(
        database_session,
        "get_session_factory",
        lambda: session_factory,
    )

    session_generator = database_session.get_database_session()

    yielded_session = next(session_generator)

    assert yielded_session is session
    session.close.assert_not_called()

    session_generator.close()

    session.close.assert_called_once_with()


def test_dispose_database_engine_disposes_engine_and_clears_caches(
    monkeypatch,
):
    engine = MagicMock()

    monkeypatch.setattr(
        database_session,
        "create_database_engine",
        lambda: engine,
    )

    database_session.get_database_engine()
    database_session.get_session_factory()

    assert database_session.get_database_engine.cache_info().currsize == 1
    assert database_session.get_session_factory.cache_info().currsize == 1

    database_session.dispose_database_engine()

    engine.dispose.assert_called_once_with()

    assert database_session.get_database_engine.cache_info().currsize == 0
    assert database_session.get_session_factory.cache_info().currsize == 0
