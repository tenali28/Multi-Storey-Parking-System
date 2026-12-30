"""SQLite repository for vehicle data access."""

import sqlite3
from collections.abc import Callable

from backend.database import get_connection


class DuplicateVehicleError(Exception):
    """Raised when a vehicle registration number already exists."""


class SQLiteVehicleRepository:
    """Encapsulate SQLite queries related to registered vehicles."""

    def __init__(
        self,
        connection_factory: Callable[
            [], sqlite3.Connection
        ] = get_connection,
    ) -> None:
        self._connection_factory = connection_factory

    def create_vehicle(
        self,
        license_plate: str,
        vehicle_type: str,
    ) -> dict:
        """Register a vehicle and return its database record."""
        connection = self._connection_factory()

        try:
            cursor = connection.execute(
                """
                INSERT INTO vehicles (
                    license_plate,
                    vehicle_type
                )
                VALUES (?, ?)
                """,
                (
                    license_plate,
                    vehicle_type,
                ),
            )

            vehicle_id = cursor.lastrowid

            row = connection.execute(
                """
                SELECT
                    vehicle_id,
                    license_plate,
                    vehicle_type,
                    created_at
                FROM vehicles
                WHERE vehicle_id = ?
                """,
                (vehicle_id,),
            ).fetchone()

            connection.commit()

            if row is None:
                raise RuntimeError(
                    "Created vehicle could not be retrieved."
                )

            return dict(row)

        except sqlite3.IntegrityError as exc:
            connection.rollback()

            if (
                "UNIQUE constraint failed: vehicles.license_plate"
                in str(exc)
            ):
                raise DuplicateVehicleError(
                    "Vehicle with this license plate already exists."
                ) from exc

            raise

        except Exception:
            connection.rollback()
            raise

        finally:
            connection.close()

    def get_vehicle_by_license_plate(
        self,
        license_plate: str,
    ) -> dict | None:
        """Find a vehicle using its registration number."""
        connection = self._connection_factory()

        try:
            row = connection.execute(
                """
                SELECT
                    vehicle_id,
                    license_plate,
                    vehicle_type,
                    created_at
                FROM vehicles
                WHERE license_plate = ?
                """,
                (license_plate,),
            ).fetchone()

            return dict(row) if row is not None else None

        finally:
            connection.close()

    def list_vehicles(self) -> list[dict]:
        """Return all registered vehicles in ID order."""
        connection = self._connection_factory()

        try:
            rows = connection.execute(
                """
                SELECT
                    vehicle_id,
                    license_plate,
                    vehicle_type,
                    created_at
                FROM vehicles
                ORDER BY vehicle_id
                """
            ).fetchall()

            return [dict(row) for row in rows]

        finally:
            connection.close()
