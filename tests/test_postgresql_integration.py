
"""Opt-in integration tests for the PostgreSQL database layer."""

import os
from decimal import Decimal

import pytest
from sqlalchemy import create_engine, select, text
from sqlalchemy.engine import make_url
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from backend.db_models import (
    Floor,
    ParkingSession,
    Payment,
    Slot,
    Vehicle,
)


@pytest.fixture
def postgres_session():
    raw_url = os.getenv("POSTGRESQL_TEST_DATABASE_URL", "").strip()
    if not raw_url:
        pytest.skip("POSTGRESQL_TEST_DATABASE_URL is not configured.")

    database_url = make_url(raw_url)

    if database_url.drivername in {"postgres", "postgresql"}:
        database_url = database_url.set(drivername="postgresql+psycopg")

    if database_url.drivername != "postgresql+psycopg":
        pytest.fail("Integration tests require the psycopg PostgreSQL driver.")

    engine = create_engine(
        database_url,
        pool_pre_ping=True,
        pool_recycle=300,
    )
    connection = engine.connect()
    transaction = connection.begin()

    session = Session(
        bind=connection,
        autoflush=False,
        expire_on_commit=False,
        join_transaction_mode="create_savepoint",
    )

    try:
        yield session
    finally:
        session.close()
        if transaction.is_active:
            transaction.rollback()
        connection.close()
        engine.dispose()


def test_postgresql_connection_and_schema(postgres_session):
    tables = postgres_session.execute(
        text(
            """
            SELECT table_name
            FROM information_schema.tables
            WHERE table_schema = 'public'
            """
        )
    ).fetchall()

    table_names = {row[0] for row in tables}

    assert {
        "floors",
        "slots",
        "vehicles",
        "parking_sessions",
        "payments",
        "users",
        "alembic_version",
    }.issubset(table_names)


def test_insert_and_read_related_parking_records(postgres_session):
    floor = Floor(floor_number=900001)
    slot = Slot(
        floor=floor,
        slot_number=900001,
        slot_type="CAR",
        status="AVAILABLE",
    )
    vehicle = Vehicle(
        license_plate="PGTEST900001",
        vehicle_type="CAR",
    )

    postgres_session.add_all([floor, vehicle])
    postgres_session.flush()

    parking_session = ParkingSession(
        vehicle=vehicle,
        slot=slot,
        duration_hours=2.5,
        amount=Decimal("125.50"),
        status="COMPLETED",
    )
    payment = Payment(
        parking_session=parking_session,
        amount=Decimal("125.50"),
        payment_status="PAID",
    )

    postgres_session.add_all([parking_session, payment])
    postgres_session.flush()

    saved_session = postgres_session.execute(
        select(ParkingSession).where(
            ParkingSession.session_id == parking_session.session_id
        )
    ).scalar_one()

    assert saved_session.vehicle.license_plate == "PGTEST900001"
    assert saved_session.slot.slot_number == 900001
    assert saved_session.payment.amount == Decimal("125.50")
    assert saved_session.amount == Decimal("125.50")


def test_unique_vehicle_license_plate_is_enforced(postgres_session):
    vehicle_one = Vehicle(
        license_plate="PGTEST900002",
        vehicle_type="CAR",
    )
    postgres_session.add(vehicle_one)
    postgres_session.flush()

    vehicle_two = Vehicle(
        license_plate="PGTEST900002",
        vehicle_type="CAR",
    )
    postgres_session.add(vehicle_two)

    with pytest.raises(IntegrityError):
        postgres_session.flush()

    postgres_session.rollback()


def test_foreign_key_constraint_is_enforced(postgres_session):
    parking_session = ParkingSession(
        vehicle_id=999999999,
        slot_id=999999999,
        status="ACTIVE",
    )
    postgres_session.add(parking_session)

    with pytest.raises(IntegrityError):
        postgres_session.flush()

    postgres_session.rollback()


def test_invalid_slot_type_is_rejected(postgres_session):
    floor = Floor(floor_number=900003)
    postgres_session.add(floor)
    postgres_session.flush()

    slot = Slot(
        floor_id=floor.floor_id,
        slot_number=900003,
        slot_type="BUS",
        status="AVAILABLE",
    )
    postgres_session.add(slot)

    with pytest.raises(IntegrityError):
        postgres_session.flush()

    postgres_session.rollback()


def test_decimal_money_precision(postgres_session):
    floor = Floor(floor_number=900004)
    slot = Slot(
        floor=floor,
        slot_number=900004,
        slot_type="EV",
        status="AVAILABLE",
    )
    vehicle = Vehicle(
        license_plate="PGTEST900004",
        vehicle_type="EV",
    )

    postgres_session.add_all([floor, vehicle])
    postgres_session.flush()

    parking_session = ParkingSession(
        vehicle=vehicle,
        slot=slot,
        duration_hours=1.25,
        amount=Decimal("999.99"),
        status="COMPLETED",
    )
    postgres_session.add(parking_session)
    postgres_session.flush()

    payment = Payment(
        parking_session=parking_session,
        amount=Decimal("999.99"),
        payment_status="PAID",
    )
    postgres_session.add(payment)
    postgres_session.flush()

    postgres_session.expire_all()

    saved_payment = postgres_session.execute(
        select(Payment).where(
            Payment.session_id == parking_session.session_id
        )
    ).scalar_one()

    assert saved_payment.amount == Decimal("999.99")
    assert saved_payment.amount.as_tuple().exponent == -2
