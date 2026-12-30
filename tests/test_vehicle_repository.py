
import sqlite3

import pytest

from backend.repositories.vehicle_repository import (
    DuplicateVehicleError,
    SQLiteVehicleRepository,
)


@pytest.fixture
def repository_database(tmp_path):
    database_path = tmp_path / "vehicle_repository_test.db"

    connection = sqlite3.connect(database_path)
    connection.row_factory = sqlite3.Row

    connection.executescript(
        """
        CREATE TABLE vehicles (
            vehicle_id INTEGER PRIMARY KEY AUTOINCREMENT,
            license_plate TEXT NOT NULL UNIQUE,
            vehicle_type TEXT NOT NULL CHECK (
                vehicle_type IN ('CAR', 'EV')
            ),
            created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
        );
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


def test_create_vehicle_returns_created_record(repository_database):
    repository = SQLiteVehicleRepository(
        create_connection_factory(repository_database)
    )

    vehicle = repository.create_vehicle(
        "TS09AB1234",
        "CAR",
    )

    assert vehicle["vehicle_id"] == 1
    assert vehicle["license_plate"] == "TS09AB1234"
    assert vehicle["vehicle_type"] == "CAR"
    assert vehicle["created_at"] is not None


def test_create_vehicle_rejects_duplicate_license_plate(
    repository_database,
):
    repository = SQLiteVehicleRepository(
        create_connection_factory(repository_database)
    )

    repository.create_vehicle(
        "TS09AB1234",
        "CAR",
    )

    with pytest.raises(DuplicateVehicleError):
        repository.create_vehicle(
            "TS09AB1234",
            "EV",
        )

    vehicles = repository.list_vehicles()

    assert len(vehicles) == 1
    assert vehicles[0]["vehicle_type"] == "CAR"


def test_get_vehicle_by_license_plate_returns_vehicle(
    repository_database,
):
    repository = SQLiteVehicleRepository(
        create_connection_factory(repository_database)
    )

    repository.create_vehicle(
        "TS09AB1234",
        "CAR",
    )

    vehicle = repository.get_vehicle_by_license_plate(
        "TS09AB1234"
    )

    assert vehicle is not None
    assert vehicle["license_plate"] == "TS09AB1234"


def test_get_vehicle_by_license_plate_returns_none_when_missing(
    repository_database,
):
    repository = SQLiteVehicleRepository(
        create_connection_factory(repository_database)
    )

    vehicle = repository.get_vehicle_by_license_plate(
        "TS99ZZ9999"
    )

    assert vehicle is None


def test_list_vehicles_returns_all_vehicles_in_order(
    repository_database,
):
    repository = SQLiteVehicleRepository(
        create_connection_factory(repository_database)
    )

    repository.create_vehicle("TS09AB1234", "CAR")
    repository.create_vehicle("TS09CD5678", "EV")

    vehicles = repository.list_vehicles()

    assert len(vehicles) == 2
    assert [
        vehicle["license_plate"]
        for vehicle in vehicles
    ] == [
        "TS09AB1234",
        "TS09CD5678",
    ]


def test_list_vehicles_returns_empty_list_when_no_vehicles_exist(
    repository_database,
):
    repository = SQLiteVehicleRepository(
        create_connection_factory(repository_database)
    )

    assert repository.list_vehicles() == []


def test_repository_closes_connection_after_successful_query(
    repository_database,
):
    connections = []

    class TrackingConnection:
        def __init__(self, connection):
            self.connection = connection
            self.closed = False

        def execute(self, *args, **kwargs):
            return self.connection.execute(*args, **kwargs)

        def close(self):
            self.closed = True
            self.connection.close()

    def connection_factory():
        connection = sqlite3.connect(repository_database)
        connection.row_factory = sqlite3.Row

        tracking_connection = TrackingConnection(connection)
        connections.append(tracking_connection)

        return tracking_connection

    repository = SQLiteVehicleRepository(connection_factory)

    repository.list_vehicles()

    assert len(connections) == 1
    assert connections[0].closed is True


def test_repository_closes_connection_after_query_failure(
    tmp_path,
):
    database_path = tmp_path / "database_without_vehicles.db"

    # Intentionally create a database without the vehicles table.
    connection = sqlite3.connect(database_path)
    connection.close()

    connections = []

    class TrackingConnection:
        def __init__(self, connection):
            self.connection = connection
            self.closed = False

        def execute(self, *args, **kwargs):
            return self.connection.execute(*args, **kwargs)

        def close(self):
            self.closed = True
            self.connection.close()

    def connection_factory():
        connection = sqlite3.connect(database_path)
        connection.row_factory = sqlite3.Row

        tracking_connection = TrackingConnection(connection)
        connections.append(tracking_connection)

        return tracking_connection

    repository = SQLiteVehicleRepository(connection_factory)

    with pytest.raises(sqlite3.OperationalError):
        repository.get_vehicle_by_license_plate(
            "TS09AB1234"
        )

    assert len(connections) == 1
    assert connections[0].closed is True
