
"""Create the initial PostgreSQL schema for the parking system.

Revision ID: 0001_initial_schema
Revises:
"""

from alembic import op
import sqlalchemy as sa


revision = "0001_initial_schema"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "floors",
        sa.Column("floor_id", sa.Integer(), primary_key=True),
        sa.Column("floor_number", sa.Integer(), nullable=False),
        sa.UniqueConstraint("floor_number", name="uq_floors_floor_number"),
    )

    op.create_table(
        "slots",
        sa.Column("slot_id", sa.Integer(), primary_key=True),
        sa.Column("floor_id", sa.Integer(), nullable=False),
        sa.Column("slot_number", sa.Integer(), nullable=False),
        sa.Column("slot_type", sa.String(length=3), nullable=False),
        sa.Column(
            "status",
            sa.String(length=9),
            server_default=sa.text("'AVAILABLE'"),
            nullable=False,
        ),
        sa.CheckConstraint("slot_type IN ('CAR', 'EV')", name="ck_slots_type"),
        sa.CheckConstraint(
            "status IN ('AVAILABLE', 'OCCUPIED')",
            name="ck_slots_status",
        ),
        sa.ForeignKeyConstraint(
            ["floor_id"],
            ["floors.floor_id"],
            name="fk_slots_floor_id_floors",
            ondelete="CASCADE",
        ),
        sa.UniqueConstraint(
            "floor_id",
            "slot_number",
            name="uq_slots_floor_slot_number",
        ),
    )
    op.create_index("idx_slots_floor", "slots", ["floor_id"])
    op.create_index("idx_slots_status", "slots", ["status"])

    op.create_table(
        "vehicles",
        sa.Column("vehicle_id", sa.Integer(), primary_key=True),
        sa.Column("license_plate", sa.String(length=20), nullable=False),
        sa.Column("vehicle_type", sa.String(length=3), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=False),
            server_default=sa.text("CURRENT_TIMESTAMP"),
            nullable=False,
        ),
        sa.CheckConstraint(
            "vehicle_type IN ('CAR', 'EV')",
            name="ck_vehicles_type",
        ),
        sa.UniqueConstraint(
            "license_plate",
            name="uq_vehicles_license_plate",
        ),
    )

    op.create_table(
        "parking_sessions",
        sa.Column("session_id", sa.Integer(), primary_key=True),
        sa.Column("vehicle_id", sa.Integer(), nullable=False),
        sa.Column("slot_id", sa.Integer(), nullable=False),
        sa.Column(
            "entry_time",
            sa.DateTime(timezone=False),
            server_default=sa.text("CURRENT_TIMESTAMP"),
            nullable=False,
        ),
        sa.Column("exit_time", sa.DateTime(timezone=False), nullable=True),
        sa.Column("duration_hours", sa.Float(), nullable=True),
        sa.Column("amount", sa.Numeric(10, 2), nullable=True),
        sa.Column(
            "status",
            sa.String(length=9),
            server_default=sa.text("'ACTIVE'"),
            nullable=False,
        ),
        sa.CheckConstraint(
            "status IN ('ACTIVE', 'COMPLETED')",
            name="ck_parking_sessions_status",
        ),
        sa.ForeignKeyConstraint(
            ["vehicle_id"],
            ["vehicles.vehicle_id"],
            name="fk_parking_sessions_vehicle_id_vehicles",
        ),
        sa.ForeignKeyConstraint(
            ["slot_id"],
            ["slots.slot_id"],
            name="fk_parking_sessions_slot_id_slots",
        ),
    )
    op.create_index(
        "idx_sessions_vehicle",
        "parking_sessions",
        ["vehicle_id"],
    )
    op.create_index(
        "idx_sessions_status",
        "parking_sessions",
        ["status"],
    )

    op.create_table(
        "payments",
        sa.Column("payment_id", sa.Integer(), primary_key=True),
        sa.Column("session_id", sa.Integer(), nullable=False),
        sa.Column("amount", sa.Numeric(10, 2), nullable=False),
        sa.Column(
            "payment_status",
            sa.String(length=7),
            server_default=sa.text("'PAID'"),
            nullable=False,
        ),
        sa.Column("paid_at", sa.DateTime(timezone=False), nullable=True),
        sa.CheckConstraint(
            "payment_status IN ('PAID', 'PENDING')",
            name="ck_payments_status",
        ),
        sa.ForeignKeyConstraint(
            ["session_id"],
            ["parking_sessions.session_id"],
            name="fk_payments_session_id_parking_sessions",
        ),
        sa.UniqueConstraint(
            "session_id",
            name="uq_payments_session_id",
        ),
    )

    op.create_table(
        "users",
        sa.Column("user_id", sa.Integer(), primary_key=True),
        sa.Column("username", sa.String(length=50), nullable=False),
        sa.Column("password_hash", sa.String(length=128), nullable=False),
        sa.Column("password_salt", sa.String(length=64), nullable=False),
        sa.Column(
            "role",
            sa.String(length=5),
            server_default=sa.text("'ADMIN'"),
            nullable=False,
        ),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=False),
            server_default=sa.text("CURRENT_TIMESTAMP"),
            nullable=False,
        ),
        sa.CheckConstraint("role IN ('ADMIN')", name="ck_users_role"),
        sa.UniqueConstraint("username", name="uq_users_username"),
    )


def downgrade() -> None:
    op.drop_table("users")
    op.drop_table("payments")
    op.drop_index("idx_sessions_status", table_name="parking_sessions")
    op.drop_index("idx_sessions_vehicle", table_name="parking_sessions")
    op.drop_table("parking_sessions")
    op.drop_table("vehicles")
    op.drop_index("idx_slots_status", table_name="slots")
    op.drop_index("idx_slots_floor", table_name="slots")
    op.drop_table("slots")
    op.drop_table("floors")
