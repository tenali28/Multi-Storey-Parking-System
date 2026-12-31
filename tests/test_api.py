
import uuid

import pytest
from fastapi.testclient import TestClient

from backend.main import app
from backend.database import (
    DATABASE_DIR,
    initialize_database,
    seed_admin_user,
    seed_parking_data,
)


TEST_DATABASE_PATH = DATABASE_DIR / "test_parking.db"


@pytest.fixture(scope="session", autouse=True)
def setup_test_database():
    import backend.database as database

    original_database_path = database.DATABASE_PATH
    database.DATABASE_PATH = TEST_DATABASE_PATH

    if TEST_DATABASE_PATH.exists():
        TEST_DATABASE_PATH.unlink()

    try:
        initialize_database()
        seed_parking_data()
        seed_admin_user()

        yield

    finally:
        if TEST_DATABASE_PATH.exists():
            TEST_DATABASE_PATH.unlink()

        database.DATABASE_PATH = original_database_path


@pytest.fixture
def client():
    with TestClient(app) as test_client:
        yield test_client


@pytest.fixture
def auth_token(client):
    response = client.post(
        "/auth/login",
        json={
            "username": "admin",
            "password": "admin123",
        },
    )

    assert response.status_code == 200
    return response.json()["access_token"]


@pytest.fixture
def auth_headers(auth_token):
    return {
        "Authorization": f"Bearer {auth_token}",
    }


def generate_license_plate():
    unique_number = uuid.uuid4().int % 10000
    return f"TS09AB{unique_number:04d}"


def test_health_endpoint(client):
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "healthy"}


def test_successful_login(client):
    response = client.post(
        "/auth/login",
        json={
            "username": "admin",
            "password": "admin123",
        },
    )

    assert response.status_code == 200

    data = response.json()

    assert data["message"] == "Login successful."
    assert data["token_type"] == "bearer"
    assert "access_token" in data
    assert data["user"]["username"] == "admin"
    assert data["user"]["role"] == "ADMIN"


def test_invalid_login(client):
    response = client.post(
        "/auth/login",
        json={
            "username": "admin",
            "password": "wrong-password",
        },
    )

    assert response.status_code == 401
    assert response.json()["detail"] == "Invalid username or password."


def test_protected_endpoint_requires_authentication(client):
    response = client.get("/parking-slots")

    assert response.status_code == 401


def test_authenticated_user_profile(client, auth_headers):
    response = client.get(
        "/auth/me",
        headers=auth_headers,
    )

    assert response.status_code == 200

    user = response.json()["user"]

    assert user["username"] == "admin"
    assert user["role"] == "ADMIN"


def test_parking_slots_endpoint(client, auth_headers):
    response = client.get(
        "/parking-slots",
        headers=auth_headers,
    )

    assert response.status_code == 200

    data = response.json()

    assert data["total_slots"] == 15
    assert len(data["slots"]) == 15


def test_vehicle_registration(client, auth_headers):
    license_plate = generate_license_plate()

    response = client.post(
        "/vehicles",
        headers=auth_headers,
        json={
            "license_plate": license_plate,
            "vehicle_type": "CAR",
        },
    )

    assert response.status_code == 200

    data = response.json()

    assert data["message"] == "Vehicle registered successfully."

    vehicle = data["vehicle"]

    assert vehicle["license_plate"] == license_plate
    assert vehicle["vehicle_type"] == "CAR"


def test_complete_parking_flow(client, auth_headers):
    license_plate = generate_license_plate()

    register_response = client.post(
        "/vehicles",
        headers=auth_headers,
        json={
            "license_plate": license_plate,
            "vehicle_type": "CAR",
        },
    )

    assert register_response.status_code == 200

    parking_response = client.post(
        "/parking",
        headers=auth_headers,
        json={
            "license_plate": license_plate,
        },
    )

    assert parking_response.status_code == 200

    parking_data = parking_response.json()

    assert parking_data["message"] == "Vehicle parked successfully."

    parking_session = parking_data["parking_session"]

    assert parking_session["license_plate"] == license_plate
    assert parking_session["vehicle_type"] == "CAR"
    assert parking_session["status"] == "ACTIVE"

    active_response = client.get(
        "/active-parking",
        headers=auth_headers,
    )

    assert active_response.status_code == 200

    active_vehicles = active_response.json()["vehicles"]

    matching_vehicle = [
        vehicle
        for vehicle in active_vehicles
        if vehicle["license_plate"] == license_plate
    ]

    assert len(matching_vehicle) == 1

    checkout_response = client.post(
        "/checkout",
        headers=auth_headers,
        json={
            "license_plate": license_plate,
        },
    )

    assert checkout_response.status_code == 200

    receipt = checkout_response.json()["receipt"]

    assert receipt["license_plate"] == license_plate
    assert receipt["vehicle_type"] == "CAR"
    assert receipt["payment_status"] == "PAID"
    assert receipt["amount"] >= 50.0

    history_response = client.get(
        "/parking-history",
        headers=auth_headers,
    )

    assert history_response.status_code == 200

    history = history_response.json()["history"]

    matching_history = [
        record
        for record in history
        if record["license_plate"] == license_plate
    ]

    assert len(matching_history) == 1
    assert matching_history[0]["payment_status"] == "PAID"


def test_duplicate_vehicle_registration(client, auth_headers):
    license_plate = generate_license_plate()

    first_response = client.post(
        "/vehicles",
        headers=auth_headers,
        json={
            "license_plate": license_plate,
            "vehicle_type": "EV",
        },
    )

    assert first_response.status_code == 200

    second_response = client.post(
        "/vehicles",
        headers=auth_headers,
        json={
            "license_plate": license_plate,
            "vehicle_type": "EV",
        },
    )

    assert second_response.status_code == 409


def test_invalid_vehicle_type(client, auth_headers):
    license_plate = generate_license_plate()

    response = client.post(
        "/vehicles",
        headers=auth_headers,
        json={
            "license_plate": license_plate,
            "vehicle_type": "BIKE",
        },
    )

    assert response.status_code == 422


INVALID_LICENSE_PLATES = [
    "123",
    "A",
    "ABCDE",
    "TS09AB",
    "TS09AB12345",
    "TS09-AB-1234",
    "TS 09 AB 1234",
]


@pytest.mark.parametrize(
    "license_plate",
    INVALID_LICENSE_PLATES,
)
def test_invalid_indian_license_plate_formats(
    client,
    auth_headers,
    license_plate,
):
    response = client.post(
        "/vehicles",
        headers=auth_headers,
        json={
            "license_plate": license_plate,
            "vehicle_type": "CAR",
        },
    )

    assert response.status_code == 422


@pytest.mark.parametrize(
    "endpoint",
    [
        "/vehicles",
        "/parking",
        "/checkout",
    ],
)
@pytest.mark.parametrize(
    "license_plate",
    INVALID_LICENSE_PLATES,
)
def test_invalid_license_plate_rejected_by_all_endpoints(
    client,
    auth_headers,
    endpoint,
    license_plate,
):
    if endpoint == "/vehicles":
        payload = {
            "license_plate": license_plate,
            "vehicle_type": "CAR",
        }
    else:
        payload = {
            "license_plate": license_plate,
        }

    response = client.post(
        endpoint,
        headers=auth_headers,
        json=payload,
    )

    assert response.status_code == 422


def test_bharat_series_license_plate_registration(client, auth_headers):
    license_plate = "22BH1234AA"

    response = client.post(
        "/vehicles",
        headers=auth_headers,
        json={
            "license_plate": license_plate,
            "vehicle_type": "CAR",
        },
    )

    assert response.status_code == 200
    assert response.json()["vehicle"]["license_plate"] == license_plate


def test_license_plate_is_normalized(client, auth_headers):
    license_plate = generate_license_plate().lower()

    response = client.post(
        "/vehicles",
        headers=auth_headers,
        json={
            "license_plate": license_plate,
            "vehicle_type": "CAR",
        },
    )

    assert response.status_code == 200
    assert response.json()["vehicle"]["license_plate"] == license_plate.upper()


def test_parking_unregistered_vehicle_returns_404(client, auth_headers):
    response = client.post(
        "/parking",
        headers=auth_headers,
        json={
            "license_plate": "TS99ZZ9999",
        },
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Vehicle is not registered."


def test_checkout_nonexistent_vehicle(client, auth_headers):
    response = client.post(
        "/checkout",
        headers=auth_headers,
        json={
            "license_plate": "TS99ZZ9999",
        },
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Vehicle is not currently parked."


def test_list_vehicles_endpoint(client, auth_headers):
    license_plate = generate_license_plate()

    registration_response = client.post(
        "/vehicles",
        headers=auth_headers,
        json={
            "license_plate": license_plate,
            "vehicle_type": "EV",
        },
    )

    assert registration_response.status_code == 200

    response = client.get(
        "/vehicles",
        headers=auth_headers,
    )

    assert response.status_code == 200

    data = response.json()

    assert data["total_vehicles"] >= 1
    assert isinstance(data["vehicles"], list)

    matching_vehicles = [
        vehicle
        for vehicle in data["vehicles"]
        if vehicle["license_plate"] == license_plate
    ]

    assert len(matching_vehicles) == 1
    assert matching_vehicles[0]["vehicle_type"] == "EV"


def test_list_vehicles_requires_authentication(client):
    response = client.get("/vehicles")

    assert response.status_code == 401

def test_active_session_keeps_slot_effectively_occupied_and_blocks_reparking(
    client,
    auth_headers,
):
    license_plate = generate_license_plate()

    registration_response = client.post(
        "/vehicles",
        headers=auth_headers,
        json={
            "license_plate": license_plate,
            "vehicle_type": "CAR",
        },
    )
    assert registration_response.status_code == 200

    parking_response = client.post(
        "/parking",
        headers=auth_headers,
        json={"license_plate": license_plate},
    )
    assert parking_response.status_code == 200

    slot_id = parking_response.json()["parking_session"]["slot_id"]

    import backend.database as database

    connection = database.get_connection()
    try:
        connection.execute(
            "UPDATE slots SET status = 'AVAILABLE' WHERE slot_id = ?",
            (slot_id,),
        )
        connection.commit()
    finally:
        connection.close()

    slots_response = client.get(
        "/parking-slots",
        headers=auth_headers,
    )
    assert slots_response.status_code == 200

    matching_slot = next(
        slot
        for slot in slots_response.json()["slots"]
        if slot["slot_id"] == slot_id
    )
    assert matching_slot["status"] == "OCCUPIED"

    second_parking_response = client.post(
        "/parking",
        headers=auth_headers,
        json={"license_plate": license_plate},
    )
    assert second_parking_response.status_code == 409
    assert second_parking_response.json()["detail"] == "Vehicle is already parked."
