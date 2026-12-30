
from sqlalchemy import Numeric

from backend.db_models import Base


def test_monetary_columns_use_fixed_precision():
    tables = Base.metadata.tables

    parking_amount = tables["parking_sessions"].c.amount.type
    payment_amount = tables["payments"].c.amount.type

    assert isinstance(parking_amount, Numeric)
    assert parking_amount.precision == 10
    assert parking_amount.scale == 2

    assert isinstance(payment_amount, Numeric)
    assert payment_amount.precision == 10
    assert payment_amount.scale == 2


def test_parking_duration_remains_floating_point():
    duration = Base.metadata.tables[
        "parking_sessions"
    ].c.duration_hours.type

    assert duration.python_type is float


def test_username_has_unique_constraint_without_duplicate_index():
    users = Base.metadata.tables["users"]

    assert any(
        constraint.name == "uq_users_username"
        for constraint in users.constraints
    )

    assert not any(
        index.name == "idx_users_username"
        for index in users.indexes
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
