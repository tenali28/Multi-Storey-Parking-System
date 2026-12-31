"""Public recruiter demo API backed by an isolated SQLite database.

The demo database is deliberately separate from the administrator database.
It can be reset independently and contains disposable sample records only.
"""
import os
import sqlite3
from math import ceil
from pathlib import Path

from fastapi import APIRouter, HTTPException

from backend.cpp_engine import parking_engine
from backend.models import VehicleCreate, CheckoutRequest


router = APIRouter(prefix="/demo", tags=["Public Demo"])

DEMO_DATABASE_PATH = Path(
    os.getenv("DEMO_DATABASE_PATH", "/tmp/smart-parking-demo.db")
)


def get_demo_connection():
    DEMO_DATABASE_PATH.parent.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(DEMO_DATABASE_PATH, timeout=15)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    return connection


def initialize_demo_database():
    connection = get_demo_connection()
    connection.executescript(
        """
        CREATE TABLE IF NOT EXISTS slots (
            slot_id INTEGER PRIMARY KEY,
            floor_id INTEGER NOT NULL,
            slot_number INTEGER NOT NULL,
            slot_type TEXT NOT NULL CHECK(slot_type IN ('CAR', 'EV')),
            status TEXT NOT NULL DEFAULT 'AVAILABLE'
                CHECK(status IN ('AVAILABLE', 'OCCUPIED')),
            UNIQUE(floor_id, slot_number)
        );
        CREATE TABLE IF NOT EXISTS vehicles (
            vehicle_id INTEGER PRIMARY KEY AUTOINCREMENT,
            license_plate TEXT NOT NULL UNIQUE,
            vehicle_type TEXT NOT NULL CHECK(vehicle_type IN ('CAR', 'EV'))
        );
        CREATE TABLE IF NOT EXISTS parking_sessions (
            session_id INTEGER PRIMARY KEY AUTOINCREMENT,
            vehicle_id INTEGER NOT NULL REFERENCES vehicles(vehicle_id),
            slot_id INTEGER NOT NULL REFERENCES slots(slot_id),
            entry_time TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
            exit_time TEXT,
            duration_hours REAL,
            amount REAL,
            status TEXT NOT NULL DEFAULT 'ACTIVE'
                CHECK(status IN ('ACTIVE', 'COMPLETED'))
        );
        CREATE TABLE IF NOT EXISTS payments (
            payment_id INTEGER PRIMARY KEY AUTOINCREMENT,
            session_id INTEGER NOT NULL UNIQUE
                REFERENCES parking_sessions(session_id),
            amount REAL NOT NULL,
            payment_status TEXT NOT NULL DEFAULT 'PAID',
            paid_at TEXT
        );
        """
    )

    # Serialize first-time sample seeding across simultaneous public visitors.
    connection.execute("BEGIN IMMEDIATE")
    slot_count = connection.execute(
        "SELECT COUNT(*) FROM slots"
    ).fetchone()[0]

    if slot_count == 0:
        for floor_id in range(1, 4):
            for slot_number in range(1, 6):
                slot_type = "CAR" if slot_number <= 3 else "EV"
                slot_id = (floor_id - 1) * 5 + slot_number
                connection.execute(
                    """
                    INSERT INTO slots(slot_id, floor_id, slot_number, slot_type)
                    VALUES (?, ?, ?, ?)
                    """,
                    (slot_id, floor_id, slot_number, slot_type),
                )

        # Clearly labelled sample vehicles make the first demo visit useful.
        for plate, vehicle_type, slot_id in (
            ("TS09AB1234", "CAR", 1),
            ("TS09EV1234", "EV", 4),
        ):
            cursor = connection.execute(
                "INSERT INTO vehicles(license_plate, vehicle_type) VALUES (?, ?)",
                (plate, vehicle_type),
            )
            connection.execute(
                """
                INSERT INTO parking_sessions(vehicle_id, slot_id, status)
                VALUES (?, ?, 'ACTIVE')
                """,
                (cursor.lastrowid, slot_id),
            )
            connection.execute(
                "UPDATE slots SET status = 'OCCUPIED' WHERE slot_id = ?",
                (slot_id,),
            )

    connection.commit()
    connection.close()


def ensure_demo_database():
    initialize_demo_database()


def dashboard_payload(connection):
    slots = connection.execute(
        """
        SELECT slot_id, floor_id, slot_number, slot_type,
            CASE WHEN EXISTS (
                SELECT 1 FROM parking_sessions ps
                WHERE ps.slot_id = slots.slot_id AND ps.status = 'ACTIVE'
            ) THEN 'OCCUPIED' ELSE 'AVAILABLE' END AS status
        FROM slots ORDER BY floor_id, slot_id
        """
    ).fetchall()

    active = connection.execute(
        """
        SELECT ps.session_id, v.license_plate, v.vehicle_type,
            ps.entry_time, s.floor_id, s.slot_id, s.slot_number,
            s.slot_type, ps.status
        FROM parking_sessions ps
        JOIN vehicles v ON v.vehicle_id = ps.vehicle_id
        JOIN slots s ON s.slot_id = ps.slot_id
        WHERE ps.status = 'ACTIVE' ORDER BY ps.entry_time
        """
    ).fetchall()

    history = connection.execute(
        """
        SELECT ps.session_id, v.license_plate, v.vehicle_type,
            ps.entry_time, ps.exit_time, ps.duration_hours, ps.amount,
            s.floor_id, s.slot_number, p.payment_status, p.paid_at
        FROM parking_sessions ps
        JOIN vehicles v ON v.vehicle_id = ps.vehicle_id
        JOIN slots s ON s.slot_id = ps.slot_id
        LEFT JOIN payments p ON p.session_id = ps.session_id
        WHERE ps.status = 'COMPLETED'
        ORDER BY ps.session_id DESC
        """
    ).fetchall()

    return {
        "total_slots": len(slots),
        "slots": [dict(row) for row in slots],
        "total_active_vehicles": len(active),
        "vehicles": [dict(row) for row in active],
        "total_completed_sessions": len(history),
        "history": [dict(row) for row in history],
    }


@router.get("/dashboard")
def get_demo_dashboard():
    ensure_demo_database()
    connection = get_demo_connection()
    try:
        return dashboard_payload(connection)
    finally:
        connection.close()


@router.post("/parking")
def demo_park_vehicle(request: VehicleCreate):
    ensure_demo_database()
    connection = get_demo_connection()
    try:
        connection.execute("BEGIN IMMEDIATE")
        existing = connection.execute(
            "SELECT vehicle_id, vehicle_type FROM vehicles WHERE license_plate = ?",
            (request.license_plate,),
        ).fetchone()

        if existing and existing["vehicle_type"] != request.vehicle_type:
            raise HTTPException(409, "This demo plate is already registered with another vehicle type.")

        if existing:
            vehicle_id = existing["vehicle_id"]
        else:
            cursor = connection.execute(
                "INSERT INTO vehicles(license_plate, vehicle_type) VALUES (?, ?)",
                (request.license_plate, request.vehicle_type),
            )
            vehicle_id = cursor.lastrowid

        active = connection.execute(
            "SELECT session_id FROM parking_sessions WHERE vehicle_id = ? AND status = 'ACTIVE'",
            (vehicle_id,),
        ).fetchone()
        if active:
            raise HTTPException(409, "This vehicle is already parked in the demo.")

        slot = connection.execute(
            """
            SELECT s.slot_id, s.floor_id, s.slot_number
            FROM slots s
            WHERE s.slot_type = ?
              AND NOT EXISTS (
                SELECT 1 FROM parking_sessions ps
                WHERE ps.slot_id = s.slot_id AND ps.status = 'ACTIVE'
              )
            ORDER BY s.floor_id, s.slot_id LIMIT 1
            """,
            (request.vehicle_type,),
        ).fetchone()
        if slot is None:
            raise HTTPException(409, "No compatible demo parking slot is available.")

        connection.execute(
            "INSERT INTO parking_sessions(vehicle_id, slot_id) VALUES (?, ?)",
            (vehicle_id, slot["slot_id"]),
        )
        connection.execute(
            "UPDATE slots SET status = 'OCCUPIED' WHERE slot_id = ?",
            (slot["slot_id"],),
        )
        connection.commit()
        return {
            "message": "Demo vehicle parked successfully.",
            "parking_session": {
                "license_plate": request.license_plate,
                "vehicle_type": request.vehicle_type,
                "floor_id": slot["floor_id"],
                "slot_id": slot["slot_id"],
                "slot_number": slot["slot_number"],
                "status": "ACTIVE",
            },
        }
    except HTTPException:
        connection.rollback()
        raise
    except sqlite3.IntegrityError:
        connection.rollback()
        raise HTTPException(409, "Unable to register this demo vehicle.")
    finally:
        connection.close()


@router.post("/checkout")
def demo_checkout_vehicle(request: CheckoutRequest):
    ensure_demo_database()
    connection = get_demo_connection()
    try:
        connection.execute("BEGIN IMMEDIATE")
        record = connection.execute(
            """
            SELECT ps.session_id, ps.vehicle_id, ps.slot_id, ps.entry_time,
                v.license_plate, v.vehicle_type, s.floor_id, s.slot_number
            FROM parking_sessions ps
            JOIN vehicles v ON v.vehicle_id = ps.vehicle_id
            JOIN slots s ON s.slot_id = ps.slot_id
            WHERE v.license_plate = ? AND ps.status = 'ACTIVE'
            """,
            (request.license_plate,),
        ).fetchone()
        if record is None:
            raise HTTPException(404, "Vehicle is not currently parked in the demo.")

        duration = connection.execute(
            "SELECT MAX(0, (julianday('now') - julianday(?)) * 24.0) AS hours",
            (record["entry_time"],),
        ).fetchone()["hours"]
        duration = float(duration or 0)
        amount = float(parking_engine.calculate_fee(record["vehicle_type"], duration))
        billable_hours = max(1, ceil(duration))
        hourly_rate = amount / billable_hours

        connection.execute(
            """
            UPDATE parking_sessions
            SET exit_time = CURRENT_TIMESTAMP, duration_hours = ?,
                amount = ?, status = 'COMPLETED'
            WHERE session_id = ?
            """,
            (duration, amount, record["session_id"]),
        )
        connection.execute(
            "UPDATE slots SET status = 'AVAILABLE' WHERE slot_id = ?",
            (record["slot_id"],),
        )
        connection.execute(
            """
            INSERT INTO payments(session_id, amount, payment_status, paid_at)
            VALUES (?, ?, 'PAID', CURRENT_TIMESTAMP)
            """,
            (record["session_id"], amount),
        )
        connection.commit()
        return {
            "message": "Demo checkout completed.",
            "receipt": {
                "session_id": record["session_id"],
                "license_plate": record["license_plate"],
                "vehicle_type": record["vehicle_type"],
                "floor_id": record["floor_id"],
                "slot_number": record["slot_number"],
                "duration_hours": round(duration, 2),
                "billable_hours": billable_hours,
                "hourly_rate": hourly_rate,
                "amount": amount,
                "payment_status": "PAID",
            },
        }
    except HTTPException:
        connection.rollback()
        raise
    finally:
        connection.close()
