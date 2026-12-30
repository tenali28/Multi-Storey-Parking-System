
import pytest
from pydantic import ValidationError

from backend.models import (
    LoginRequest,
    VehicleCreate,
    ParkingRequest,
    CheckoutRequest,
)


def test_vehicle_registration_normalizes_license_plate():
    vehicle = VehicleCreate(
        license_plate=" ts09ab1234 ",
        vehicle_type="CAR",
    )

    assert vehicle.license_plate == "TS09AB1234"


def test_vehicle_registration_normalizes_vehicle_type():
    vehicle = VehicleCreate(
        license_plate="TS09AB1234",
        vehicle_type=" car ",
    )

    assert vehicle.vehicle_type == "CAR"


def test_vehicle_registration_rejects_whitespace_license_plate():
    with pytest.raises(ValidationError):
        VehicleCreate(
            license_plate="   ",
            vehicle_type="CAR",
        )


@pytest.mark.parametrize(
    "vehicle_type",
    ["BIKE", "TRUCK", "BUS", "", "INVALID"],
)
def test_vehicle_registration_rejects_unsupported_vehicle_types(
    vehicle_type,
):
    with pytest.raises(ValidationError):
        VehicleCreate(
            license_plate="TS09AB1234",
            vehicle_type=vehicle_type,
        )


def test_parking_request_normalizes_license_plate():
    request = ParkingRequest(
        license_plate=" ts09ab1234 ",
    )

    assert request.license_plate == "TS09AB1234"


def test_checkout_request_normalizes_license_plate():
    request = CheckoutRequest(
        license_plate=" ts09ab1234 ",
    )

    assert request.license_plate == "TS09AB1234"


@pytest.mark.parametrize(
    "request_model",
    [ParkingRequest, CheckoutRequest],
)
def test_parking_and_checkout_reject_whitespace_license_plate(
    request_model,
):
    with pytest.raises(ValidationError):
        request_model(license_plate="   ")


def test_login_rejects_short_username():
    with pytest.raises(ValidationError):
        LoginRequest(
            username="ab",
            password="admin123",
        )


def test_login_rejects_short_password():
    with pytest.raises(ValidationError):
        LoginRequest(
            username="admin",
            password="123",
        )
