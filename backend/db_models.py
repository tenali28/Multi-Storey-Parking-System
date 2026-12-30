
"""SQLAlchemy 2.x models for the parking system PostgreSQL schema."""

from datetime import datetime
from decimal import Decimal

from sqlalchemy import (
    CheckConstraint,
    DateTime,
    Float,
    ForeignKey,
    Index,
    Integer,
    Numeric,
    String,
    UniqueConstraint,
    text,
)
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship


class Base(DeclarativeBase):
    """Base class for application database models."""


class Floor(Base):
    __tablename__ = "floors"
    __table_args__ = (
        UniqueConstraint("floor_number", name="uq_floors_floor_number"),
    )

    floor_id: Mapped[int] = mapped_column(Integer, primary_key=True)
    floor_number: Mapped[int] = mapped_column(Integer, nullable=False)

    slots: Mapped[list["Slot"]] = relationship(
        back_populates="floor",
        cascade="all, delete-orphan",
        passive_deletes=True,
    )


class Slot(Base):
    __tablename__ = "slots"
    __table_args__ = (
        CheckConstraint("slot_type IN ('CAR', 'EV')", name="ck_slots_type"),
        CheckConstraint(
            "status IN ('AVAILABLE', 'OCCUPIED')",
            name="ck_slots_status",
        ),
        UniqueConstraint(
            "floor_id", "slot_number", name="uq_slots_floor_slot_number"
        ),
        Index("idx_slots_floor", "floor_id"),
        Index("idx_slots_status", "status"),
    )

    slot_id: Mapped[int] = mapped_column(Integer, primary_key=True)
    floor_id: Mapped[int] = mapped_column(
        ForeignKey("floors.floor_id", ondelete="CASCADE"),
        nullable=False,
    )
    slot_number: Mapped[int] = mapped_column(Integer, nullable=False)
    slot_type: Mapped[str] = mapped_column(String(3), nullable=False)
    status: Mapped[str] = mapped_column(
        String(9),
        nullable=False,
        server_default=text("'AVAILABLE'"),
    )

    floor: Mapped[Floor] = relationship(back_populates="slots")
    parking_sessions: Mapped[list["ParkingSession"]] = relationship(
        back_populates="slot"
    )


class Vehicle(Base):
    __tablename__ = "vehicles"
    __table_args__ = (
        CheckConstraint("vehicle_type IN ('CAR', 'EV')", name="ck_vehicles_type"),
        UniqueConstraint("license_plate", name="uq_vehicles_license_plate"),
    )

    vehicle_id: Mapped[int] = mapped_column(Integer, primary_key=True)
    license_plate: Mapped[str] = mapped_column(String(20), nullable=False)
    vehicle_type: Mapped[str] = mapped_column(String(3), nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=False),
        nullable=False,
        server_default=text("CURRENT_TIMESTAMP"),
    )

    parking_sessions: Mapped[list["ParkingSession"]] = relationship(
        back_populates="vehicle"
    )


class ParkingSession(Base):
    __tablename__ = "parking_sessions"
    __table_args__ = (
        CheckConstraint(
            "status IN ('ACTIVE', 'COMPLETED')",
            name="ck_parking_sessions_status",
        ),
        Index("idx_sessions_vehicle", "vehicle_id"),
        Index("idx_sessions_status", "status"),
    )

    session_id: Mapped[int] = mapped_column(Integer, primary_key=True)
    vehicle_id: Mapped[int] = mapped_column(
        ForeignKey("vehicles.vehicle_id"),
        nullable=False,
    )
    slot_id: Mapped[int] = mapped_column(
        ForeignKey("slots.slot_id"),
        nullable=False,
    )
    entry_time: Mapped[datetime] = mapped_column(
        DateTime(timezone=False),
        nullable=False,
        server_default=text("CURRENT_TIMESTAMP"),
    )
    exit_time: Mapped[datetime | None] = mapped_column(DateTime(timezone=False))
    duration_hours: Mapped[float | None] = mapped_column(Float)
    amount: Mapped[Decimal | None] = mapped_column(Numeric(10, 2))
    status: Mapped[str] = mapped_column(
        String(9),
        nullable=False,
        server_default=text("'ACTIVE'"),
    )

    vehicle: Mapped[Vehicle] = relationship(back_populates="parking_sessions")
    slot: Mapped[Slot] = relationship(back_populates="parking_sessions")
    payment: Mapped["Payment | None"] = relationship(
        back_populates="parking_session",
        uselist=False,
    )


class Payment(Base):
    __tablename__ = "payments"
    __table_args__ = (
        CheckConstraint(
            "payment_status IN ('PAID', 'PENDING')",
            name="ck_payments_status",
        ),
        UniqueConstraint("session_id", name="uq_payments_session_id"),
    )

    payment_id: Mapped[int] = mapped_column(Integer, primary_key=True)
    session_id: Mapped[int] = mapped_column(
        ForeignKey("parking_sessions.session_id"),
        nullable=False,
    )
    amount: Mapped[Decimal] = mapped_column(Numeric(10, 2), nullable=False)
    payment_status: Mapped[str] = mapped_column(
        String(7),
        nullable=False,
        server_default=text("'PAID'"),
    )
    paid_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=False))

    parking_session: Mapped[ParkingSession] = relationship(
        back_populates="payment"
    )


class User(Base):
    __tablename__ = "users"
    __table_args__ = (
        CheckConstraint("role IN ('ADMIN')", name="ck_users_role"),
        UniqueConstraint("username", name="uq_users_username"),
    )

    user_id: Mapped[int] = mapped_column(Integer, primary_key=True)
    username: Mapped[str] = mapped_column(String(50), nullable=False)
    password_hash: Mapped[str] = mapped_column(String(128), nullable=False)
    password_salt: Mapped[str] = mapped_column(String(64), nullable=False)
    role: Mapped[str] = mapped_column(
        String(5),
        nullable=False,
        server_default=text("'ADMIN'"),
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=False),
        nullable=False,
        server_default=text("CURRENT_TIMESTAMP"),
    )
