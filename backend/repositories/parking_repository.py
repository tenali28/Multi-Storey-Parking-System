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
                    slots.slot_id,
                    slots.floor_id,
                    slots.slot_number,
                    slots.slot_type,
                    CASE
                        WHEN EXISTS (
                            SELECT 1
                            FROM parking_sessions
                            WHERE parking_sessions.slot_id = slots.slot_id
                              AND parking_sessions.status = 'ACTIVE'
                        )
                        THEN 'OCCUPIED'
                        ELSE slots.status
                    END AS status
                FROM slots
                ORDER BY slots.floor_id, slots.slot_id
                """
            ).fetchall()

            return [dict(row) for row in rows]

        finally:
            connection.close()