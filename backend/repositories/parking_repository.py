"""SQLite repository for parking-slot data access."""

from collections.abc import Callable
import sqlite3

from backend.database import get_connection


class SQLiteParkingRepository:
    """Encapsulate SQLite queries related to parking slots."""

    def __init__(
        self,
        connection_factory: Callable[[], sqlite3.Connection] = get_connection,
    ) -> None:
        self._connection_factory = connection_factory

    def list_parking_slots(self) -> list[dict]:
        """Return all parking slots in the established display order."""
        connection = self._connection_factory()

        try:
            rows = connection.execute(
                """
                SELECT
                    slot_id,
                    floor_id,
                    slot_number,
                    slot_type,
                    status
                FROM slots
                ORDER BY floor_id, slot_id
                """
            ).fetchall()

            return [dict(row) for row in rows]

        finally:
            connection.close()