import uuid

import pytest
from fastapi.testclient import TestClient

from backend.main import app
import backend.database as database
import backend.demo as demo_module


TEST_DATABASE_PATH = database.DATABASE_DIR / "test_demo_admin.db"


@pytest.fixture(scope="session", autouse=True)
def setup_admin_test_database():
    original_database_path = database.DATABASE_PATH
    database.DATABASE_PATH = TEST_DATABASE_PATH

    if TEST_DATABASE_PATH.exists():
        TEST_DATABASE_PATH.unlink()

    try:
        database.initialize_database()
        database.seed_parking_data()
        database.seed_admin_user()
        yield
    finally:
        if TEST_DATABASE_PATH.exists():
            TEST_DATABASE_PATH.unlink()
        database.DATABASE_PATH = original_database_path


@pytest.fixture(autouse=True)
def isolated_demo_database(tmp_path, monkeypatch):
    monkeypatch.setattr(
        demo_module,
        "DEMO_DATABASE_PATH",
        tmp_path / "public-demo.db",
    )


@pytest.fixture
def client():
    with TestClient(app) as test_client:
        yield test_client


@pytest.fixture
def auth_headers(client):
    response = client.post(
        "/auth/login",
        json={"username": "admin", "password": "admin123"},
    )
    assert response.status_code == 200
    return {
        "Authorization": f"Bearer {response.json()['access_token']}",
    }


def test_public_demo_dashboard_requires_no_login(client):
    response = client.get("/demo/dashboard")

    assert response.status_code == 200
    data = response.json()
    assert data["total_slots"] == 15
    assert len(data["slots"]) == 15
    assert len(data["vehicles"]) == 2
    assert all(
        slot["status"] in {"AVAILABLE", "OCCUPIED"}
        for slot in data["slots"]
    )


def test_demo_parking_and_checkout_do_not_require_admin_auth(client, auth_headers):
    plate = f"TS09AB{uuid.uuid4().int % 10000:04d}"

    admin_before = client.get(
        "/parking-slots",
        headers=auth_headers,
    ).json()["slots"]

    parked = client.post(
        "/demo/parking",
        json={"license_plate": plate, "vehicle_type": "CAR"},
    )
    assert parked.status_code == 200
    assert parked.json()["parking_session"]["license_plate"] == plate

    demo_dashboard = client.get("/demo/dashboard").json()
    assert any(
        vehicle["license_plate"] == plate
        for vehicle in demo_dashboard["vehicles"]
    )

    checked_out = client.post(
        "/demo/checkout",
        json={"license_plate": plate},
    )
    assert checked_out.status_code == 200
    assert checked_out.json()["receipt"]["payment_status"] == "PAID"

    final_demo = client.get("/demo/dashboard").json()
    assert not any(
        vehicle["license_plate"] == plate
        for vehicle in final_demo["vehicles"]
    )
    assert any(
        record["license_plate"] == plate
        for record in final_demo["history"]
    )

    admin_after = client.get(
        "/parking-slots",
        headers=auth_headers,
    ).json()["slots"]

    assert admin_after == admin_before
