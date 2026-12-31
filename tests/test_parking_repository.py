import sqlite3

import pytest

from backend.repositories.parking_repository import (
    SQLiteParkingRepository,
)


@pytest.fixture
def repository_database(tmp_path):
    database_path = tmp_path / "parking_repository_test.db"

    connection = sqlite3.connect(database_path)
    connection.row_factory = sqlite3.Row

    connection.executescript(
        """
        CREATE TABLE floors (
            floor_id INTEGER PRIMARY KEY,
            floor_number INTEGER NOT NULL
        );

        CREATE TABLE slots (
            slot_id INTEGER PRIMARY KEY,
            floor_id INTEGER NOT NULL,
            slot_number INTEGER NOT NULL,
            slot_type TEXT NOT NULL,
            status TEXT NOT NULL
        );

        CREATE TABLE parking_sessions (
            session_id INTEGER PRIMARY KEY,
            slot_id INTEGER NOT NULL,
            status TEXT NOT NULL
        );

        INSERT INTO floors (floor_id, floor_number)
        VALUES (1, 1), (2, 2);

        INSERT INTO slots (
            slot_id,
            floor_id,
            slot_number,
            slot_type,
            status
        )
        VALUES
            (3, 2, 1, 'CAR', 'AVAILABLE'),
            (1, 1, 1, 'CAR', 'OCCUPIED'),
            (2, 1, 2, 'EV', 'AVAILABLE');
        """
    )

    connection.commit()
    connection.close()

    return database_path


def create_connection_factory(database_path):
    def connect():
        connection = sqlite3.connect(database_path)
        connection.row_factory = sqlite3.Row
        return connection

    return connect


def test_list_parking_slots_returns_all_slots_in_order(
    repository_database,
):
    repository = SQLiteParkingRepository(
        create_connection_factory(repository_database)
    )

    slots = repository.list_parking_slots()

    assert len(slots) == 3

    assert [slot["slot_id"] for slot in slots] == [1, 2, 3]

    assert slots[0] == {
        "slot_id": 1,
        "floor_id": 1,
        "slot_number": 1,
        "slot_type": "CAR",
        "status": "OCCUPIED",
    }


def test_list_parking_slots_returns_empty_list_when_no_slots_exist(
    tmp_path,
):
    database_path = tmp_path / "empty_parking_repository_test.db"

    connection = sqlite3.connect(database_path)
    connection.executescript(
        """
        CREATE TABLE slots (
            slot_id INTEGER PRIMARY KEY,
            floor_id INTEGER NOT NULL,
            slot_number INTEGER NOT NULL,
            slot_type TEXT NOT NULL,
            status TEXT NOT NULL
        );

        CREATE TABLE parking_sessions (
            session_id INTEGER PRIMARY KEY,
            slot_id INTEGER NOT NULL,
            status TEXT NOT NULL
        );
        """
    )
    connection.commit()
    connection.close()

    repository = SQLiteParkingRepository(
        create_connection_factory(database_path)
    )

    assert repository.list_parking_slots() == []


def test_list_parking_slots_closes_connection(repository_database):
    class TrackingConnection:
        def __init__(self, connection):
            self.connection = connection
            self.closed = False

        def execute(self, *args, **kwargs):
            return self.connection.execute(*args, **kwargs)

        def close(self):
            self.closed = True
            self.connection.close()

    connections = []

    def connection_factory():
        connection = TrackingConnection(
            sqlite3.connect(repository_database)
        )
        connection.connection.row_factory = sqlite3.Row
        connections.append(connection)
        return connection

    repository = SQLiteParkingRepository(connection_factory)

    repository.list_parking_slots()

    assert len(connections) == 1
    assert connections[0].closed is True


def test_list_parking_slots_reports_active_session_as_occupied(
    repository_database,
):
    connection = sqlite3.connect(repository_database)
    connection.execute(
        """
        INSERT INTO parking_sessions (session_id, slot_id, status)
        VALUES (1, 2, 'ACTIVE')
        """
    )
    connection.commit()
    connection.close()

    repository = SQLiteParkingRepository(
        create_connection_factory(repository_database)
    )

    slots = repository.list_parking_slots()
    slot = next(item for item in slots if item["slot_id"] == 2)

    assert slot["status"] == "OCCUPIED"
