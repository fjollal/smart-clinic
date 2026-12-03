
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError

from app.models.user import User
from app.models.patient import Patient
from app.models.enums import UserRole
from app.core.security import (
    verify_password,
    decode_access_token,
)


REGISTER_DATA = {
    "first_name": "John",
    "last_name": "Doe",
    "email": "john.doe@example.com",
    "password": "SmartClinic123!",
}


# ==========================================
# Registration API Tests
# ==========================================


def test_register_patient_success(client):

    response = client.post(
        "/auth/register",
        json=REGISTER_DATA,
    )

    assert response.status_code == 201

    data = response.json()

    assert data["id"] > 0
    assert data["email"] == REGISTER_DATA["email"]
    assert data["role"] == "patient"


def test_register_creates_patient_profile(client, db_session):

    response = client.post(
        "/auth/register",
        json=REGISTER_DATA,
    )

    assert response.status_code == 201

    user = db_session.scalar(
        select(User).where(
            User.email == REGISTER_DATA["email"]
        )
    )

    assert user is not None
    assert user.role == UserRole.PATIENT
    assert user.is_active is True

    patient = db_session.scalar(
        select(Patient).where(
            Patient.user_id == user.id
        )
    )

    assert patient is not None
    assert patient.first_name == REGISTER_DATA["first_name"]
    assert patient.last_name == REGISTER_DATA["last_name"]
    assert patient.user_id == user.id


def test_register_stores_hashed_password(client, db_session):

    response = client.post(
        "/auth/register",
        json=REGISTER_DATA,
    )

    assert response.status_code == 201

    user = db_session.scalar(
        select(User).where(
            User.email == REGISTER_DATA["email"]
        )
    )

    assert user is not None
    assert user.hashed_password != REGISTER_DATA["password"]

    assert verify_password(
        REGISTER_DATA["password"],
        user.hashed_password,
    )


def test_register_does_not_expose_password(client):

    response = client.post(
        "/auth/register",
        json=REGISTER_DATA,
    )

    assert response.status_code == 201

    data = response.json()

    assert "password" not in data
    assert "hashed_password" not in data
    assert REGISTER_DATA["password"] not in response.text


def test_register_duplicate_email(client):

    first_response = client.post(
        "/auth/register",
        json=REGISTER_DATA,
    )

    assert first_response.status_code == 201

    response = client.post(
        "/auth/register",
        json=REGISTER_DATA,
    )

    assert response.status_code == 409
    assert response.json()["detail"] == (
        "Email address is already registered"
    )


def test_register_invalid_email(client):

    data = {
        **REGISTER_DATA,
        "email": "invalid-email",
    }

    response = client.post(
        "/auth/register",
        json=data,
    )

    assert response.status_code == 422


def test_register_weak_password(client):

    data = {
        **REGISTER_DATA,
        "password": "12345678",
    }

    response = client.post(
        "/auth/register",
        json=data,
    )

    assert response.status_code == 422


def test_register_rejects_admin_role(client):

    data = {
        **REGISTER_DATA,
        "role": "admin",
    }

    response = client.post(
        "/auth/register",
        json=data,
    )

    assert response.status_code == 422


def test_register_missing_required_field(client):

    data = REGISTER_DATA.copy()
    del data["last_name"]

    response = client.post(
        "/auth/register",
        json=data,
    )

    assert response.status_code == 422


def test_register_normalizes_email(client):

    data = {
        **REGISTER_DATA,
        "email": "John.Doe@EXAMPLE.COM",
    }

    response = client.post(
        "/auth/register",
        json=data,
    )

    assert response.status_code == 201
    assert response.json()["email"] == (
        "john.doe@example.com"
    )


# ==========================================
# Login API Tests
# ==========================================


def test_login_success(client):

    registration = client.post(
        "/auth/register",
        json=REGISTER_DATA,
    )

    assert registration.status_code == 201

    response = client.post(
        "/auth/login",
        json={
            "email": REGISTER_DATA["email"],
            "password": REGISTER_DATA["password"],
        },
    )

    assert response.status_code == 200

    data = response.json()

    assert data["access_token"]
    assert data["token_type"] == "bearer"

    payload = decode_access_token(
        data["access_token"]
    )

    assert payload is not None
    assert payload["sub"] == str(
        registration.json()["id"]
    )


def test_login_incorrect_password(client):

    registration = client.post(
        "/auth/register",
        json=REGISTER_DATA,
    )

    assert registration.status_code == 201

    response = client.post(
        "/auth/login",
        json={
            "email": REGISTER_DATA["email"],
            "password": "WrongPassword123!",
        },
    )

    assert response.status_code == 401
    assert response.json()["detail"] == (
        "Invalid email or password"
    )
    assert response.headers["WWW-Authenticate"] == "Bearer"


def test_login_nonexistent_user(client):

    response = client.post(
        "/auth/login",
        json={
            "email": "unknown@example.com",
            "password": "SmartClinic123!",
        },
    )

    assert response.status_code == 401
    assert response.json()["detail"] == (
        "Invalid email or password"
    )


def test_login_inactive_user(client, db_session):

    registration = client.post(
        "/auth/register",
        json=REGISTER_DATA,
    )

    assert registration.status_code == 201

    user = db_session.scalar(
        select(User).where(
            User.email == REGISTER_DATA["email"]
        )
    )

    assert user is not None

    user.is_active = False
    db_session.commit()

    response = client.post(
        "/auth/login",
        json={
            "email": REGISTER_DATA["email"],
            "password": REGISTER_DATA["password"],
        },
    )

    assert response.status_code == 403
    assert response.json()["detail"] == (
        "Account is inactive"
    )


def test_login_case_insensitive_email(client):

    registration = client.post(
        "/auth/register",
        json=REGISTER_DATA,
    )

    assert registration.status_code == 201

    response = client.post(
        "/auth/login",
        json={
            "email": REGISTER_DATA["email"].upper(),
            "password": REGISTER_DATA["password"],
        },
    )

    assert response.status_code == 200
    assert response.json()["access_token"]


# ==========================================
# Security and Data Integrity Tests
# ==========================================


def test_validation_error_does_not_expose_password(client):

    password = "weakpassword"

    response = client.post(
        "/auth/register",
        json={
            **REGISTER_DATA,
            "password": password,
        },
    )

    assert response.status_code == 422
    assert password not in response.text


def test_registration_rolls_back_on_patient_failure(
    client,
    db_session,
    monkeypatch,
):

    original_add = db_session.add

    def failing_add(instance, *args, **kwargs):

        if isinstance(instance, Patient):
            raise IntegrityError(
                "Simulated patient creation failure",
                {},
                Exception("Test error"),
            )

        return original_add(instance, *args, **kwargs)

    monkeypatch.setattr(
        db_session,
        "add",
        failing_add,
    )

    response = client.post(
        "/auth/register",
        json=REGISTER_DATA,
    )

    assert response.status_code == 500
    assert response.json()["detail"] == (
        "Failed to register patient"
    )

    user = db_session.scalar(
        select(User).where(
            User.email == REGISTER_DATA["email"]
        )
    )

    assert user is None

    patient = db_session.scalar(
        select(Patient).where(
            Patient.first_name == REGISTER_DATA["first_name"],
            Patient.last_name == REGISTER_DATA["last_name"],
        )
    )

    assert patient is None
