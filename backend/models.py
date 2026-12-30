
import re

from pydantic import BaseModel, Field, field_validator


# Standard Indian registration:
# Examples: TS09AB1234, DL1CAB1234, MH12ABC1234
STANDARD_INDIAN_PLATE = re.compile(
    r"^[A-Z]{2}[0-9]{1,2}[A-Z]{1,3}[0-9]{1,4}$"
)

# Bharat Series registration:
# Examples: 22BH1234AA, 24BH5678AB
BHARAT_SERIES_PLATE = re.compile(
    r"^[0-9]{2}BH[0-9]{4}[A-Z]{1,2}$"
)


def normalize_and_validate_license_plate(value: str) -> str:
    value = value.strip().upper()

    if not value:
        raise ValueError("License plate cannot be empty.")

    if not (
        STANDARD_INDIAN_PLATE.fullmatch(value)
        or BHARAT_SERIES_PLATE.fullmatch(value)
    ):
        raise ValueError(
            "Enter a valid Indian vehicle registration number, "
            "such as TS09AB1234 or 22BH1234AA."
        )

    return value


class LoginRequest(BaseModel):
    username: str = Field(
        ...,
        min_length=3,
        max_length=50
    )

    password: str = Field(
        ...,
        min_length=4,
        max_length=100
    )


class VehicleCreate(BaseModel):
    license_plate: str = Field(
        ...,
        min_length=2,
        max_length=20
    )

    vehicle_type: str

    @field_validator("license_plate")
    @classmethod
    def validate_license_plate(cls, value: str) -> str:
        return normalize_and_validate_license_plate(value)

    @field_validator("vehicle_type")
    @classmethod
    def validate_vehicle_type(cls, value: str) -> str:
        value = value.strip().upper()

        if value not in {"CAR", "EV"}:
            raise ValueError(
                "Vehicle type must be CAR or EV."
            )

        return value


class ParkingRequest(BaseModel):
    license_plate: str = Field(
        ...,
        min_length=2,
        max_length=20
    )

    @field_validator("license_plate")
    @classmethod
    def validate_license_plate(cls, value: str) -> str:
        return normalize_and_validate_license_plate(value)


class CheckoutRequest(BaseModel):
    license_plate: str = Field(
        ...,
        min_length=2,
        max_length=20
    )

    @field_validator("license_plate")
    @classmethod
    def validate_license_plate(cls, value: str) -> str:
        return normalize_and_validate_license_plate(value)
