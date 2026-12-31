import uuid

import pytest
from fastapi.testclient import TestClient

import backend.database as database
from backend.main import app


@pytest.fixture
def client(tmp_path, monkeypatch):
    database_path = tmp_path / "parking_session_consistency_test.db"
    monkeypatch.setattr(database, "DATABASE_PATH", database_path)

    database.initialize_database()
    database.seed_parking_data()
    database.seed_admin_user()

    with TestClient(app) as test_client:
        yield test_client


@pytest.fixture
def auth_headers(client):
    response = client.post(
        "/auth/login",
        json={
            "username": "admin",
            "password": "admin123",
        },
    )

    assert response.status_code == 200
    return {
        "Authorization": f"Bearer {response.json()['access_token']}",
    }


def register_car(client, auth_headers):
    license_plate = f"TS09AB{uuid.uuid4().int % 10000:04d}"

    response = client.post(
        "/vehicles",
        headers=auth_headers,
        json={
            "license_plate": license_plate,
            "vehicle_type": "CAR",
        },
    )

    assert response.status_code == 200
    return license_plate


def test_parking_does_not_allocate_slot_with_active_session_when_status_is_stale(
    client,
    auth_headers,
):
    first_license_plate = register_car(client, auth_headers)
    second_license_plate = register_car(client, auth_headers)

    first_parking_response = client.post(
        "/parking",
        headers=auth_headers,
        json={"license_plate": first_license_plate},
    )

    assert first_parking_response.status_code == 200
    occupied_slot_id = first_parking_response.json()["parking_session"]["slot_id"]

    connection = database.get_connection()
    try:
        connection.execute(
            "UPDATE slots SET status = 'AVAILABLE' WHERE slot_id = ?",
            (occupied_slot_id,),
        )
        connection.commit()
    finally:
        connection.close()

    second_parking_response = client.post(
        "/parking",
        headers=auth_headers,
        json={"license_plate": second_license_plate},
    )

    assert second_parking_response.status_code == 200
    second_slot_id = second_parking_response.json()["parking_session"]["slot_id"]

    assert second_slot_id != occupied_slot_id


def test_checkout_does_not_release_slot_referenced_by_another_active_session(
    client,
    auth_headers,
):
    first_license_plate = register_car(client, auth_headers)
    second_license_plate = register_car(client, auth_headers)

    first_parking_response = client.post(
        "/parking",
        headers=auth_headers,
        json={"license_plate": first_license_plate},
    )

    assert first_parking_response.status_code == 200
    first_session = first_parking_response.json()["parking_session"]
    shared_slot_id = first_session["slot_id"]

    connection = database.get_connection()
    try:
        second_vehicle = connection.execute(
            """
            SELECT vehicle_id
            FROM vehicles
            WHERE license_plate = ?
            """,
            (second_license_plate,),
        ).fetchone()

        connection.execute(
            """
            INSERT INTO parking_sessions (vehicle_id, slot_id, status)
            VALUES (?, ?, 'ACTIVE')
            """,
            (second_vehicle["vehicle_id"], shared_slot_id),
        )
        connection.commit()
    finally:
        connection.close()

    checkout_response = client.post(
        "/checkout",
        headers=auth_headers,
        json={"license_plate": first_license_plate},
    )

    assert checkout_response.status_code == 200

    connection = database.get_connection()
    try:
        slot = connection.execute(
            "SELECT status FROM slots WHERE slot_id = ?",
            (shared_slot_id,),
        ).fetchone()

        active_sessions = connection.execute(
            """
            SELECT COUNT(*) AS session_count
            FROM parking_sessions
            WHERE slot_id = ?
              AND status = 'ACTIVE'
            """,
            (shared_slot_id,),
        ).fetchone()
    finally:
        connection.close()

    assert active_sessions["session_count"] == 1
    assert slot["status"] == "OCCUPIED"
