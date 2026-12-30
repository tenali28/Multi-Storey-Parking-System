import pytest

from backend.database_config import get_database_url
from backend.db_models import Base


def test_database_url_is_required(monkeypatch):
    monkeypatch.delenv("DATABASE_URL", raising=False)

    with pytest.raises(
        RuntimeError,
        match="DATABASE_URL must be configured",
    ):
        get_database_url()


@pytest.mark.parametrize(
    ("input_url", "expected_url"),
    [
        (
            "postgres://user:password@localhost:5432/parking",
            "postgresql+psycopg://user:password@localhost:5432/parking",
        ),
        (
            "postgresql://user:password@localhost:5432/parking",
            "postgresql+psycopg://user:password@localhost:5432/parking",
        ),
        (
            "postgresql+psycopg://user:password@localhost:5432/parking",
            "postgresql+psycopg://user:password@localhost:5432/parking",
        ),
    ],
)
def test_database_url_normalization(
    monkeypatch,
    input_url,
    expected_url,
):
    monkeypatch.setenv("DATABASE_URL", input_url)

    assert get_database_url() == expected_url


def test_database_url_is_trimmed(monkeypatch):
    monkeypatch.setenv(
        "DATABASE_URL",
        "  postgresql://user:password@localhost:5432/parking  ",
    )

    assert get_database_url() == (
        "postgresql+psycopg://user:password@localhost:5432/parking"
    )


def test_all_expected_tables_are_registered():
    assert set(Base.metadata.tables) == {
        "floors",
        "slots",
        "vehicles",
        "parking_sessions",
        "payments",
        "users",
    }


def test_important_schema_constraints_are_registered():
    tables = Base.metadata.tables

    assert any(
        constraint.name == "uq_floors_floor_number"
        for constraint in tables["floors"].constraints
    )

    assert any(
        constraint.name == "uq_vehicles_license_plate"
        for constraint in tables["vehicles"].constraints
    )

    assert any(
        constraint.name == "uq_payments_session_id"
        for constraint in tables["payments"].constraints
    )

    assert any(
        constraint.name == "ck_slots_type"
        for constraint in tables["slots"].constraints
    )

    assert any(
        constraint.name == "ck_parking_sessions_status"
        for constraint in tables["parking_sessions"].constraints
    )