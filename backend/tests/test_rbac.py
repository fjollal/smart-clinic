
from datetime import timedelta

import pytest

from app.models.user import User
from app.models.enums import UserRole
from app.core.security import (
    hash_password,
    create_access_token,
)


TEST_PASSWORD = "SmartClinic123!"


@pytest.fixture
def create_user(db_session):

    def _create_user(role, is_active=True):
        user = User(
            email=f"{role.value}@example.com",
            hashed_password=hash_password(TEST_PASSWORD),
            role=role,
            is_active=is_active,
        )

        db_session.add(user)
        db_session.commit()
        db_session.refresh(user)

        return user

    return _create_user


def auth_headers(user):
    token = create_access_token(subject=str(user.id))

    return {"Authorization": f"Bearer {token}"}


# Authentication tests


def test_get_current_user_success(client, create_user):
    user = create_user(UserRole.PATIENT)

    response = client.get(
        "/auth/me",
        headers=auth_headers(user),
    )

    assert response.status_code == 200

    data = response.json()

    assert data["id"] == user.id
    assert data["email"] == user.email
    assert data["role"] == "patient"
    assert "hashed_password" not in data
    assert "password" not in data


def test_missing_token(client):
    response = client.get("/auth/me")

    assert response.status_code == 401
    assert response.headers["WWW-Authenticate"] == "Bearer"


def test_invalid_token(client):
    response = client.get(
        "/auth/me",
        headers={"Authorization": "Bearer invalid-token"},
    )

    assert response.status_code == 401


def test_expired_token(client, create_user):
    user = create_user(UserRole.PATIENT)

    token = create_access_token(
        subject=str(user.id),
        expires_delta=timedelta(minutes=-1),
    )

    response = client.get(
        "/auth/me",
        headers={"Authorization": f"Bearer {token}"},
    )

    assert response.status_code == 401


def test_token_with_invalid_subject(client):
    token = create_access_token(subject="invalid-user-id")

    response = client.get(
        "/auth/me",
        headers={"Authorization": f"Bearer {token}"},
    )

    assert response.status_code == 401


def test_token_for_nonexistent_user(client):
    token = create_access_token(subject="999999")

    response = client.get(
        "/auth/me",
        headers={"Authorization": f"Bearer {token}"},
    )

    assert response.status_code == 401


def test_inactive_user_cannot_access_endpoint(
    client, create_user
):
    user = create_user(UserRole.PATIENT, is_active=False)

    response = client.get(
        "/auth/me",
        headers=auth_headers(user),
    )

    assert response.status_code == 403
    assert response.json()["detail"] == "Account is inactive"


# Role authorization tests


@pytest.mark.parametrize(
    "role, endpoint, expected_status",
    [
        (UserRole.PATIENT, "/patient/dashboard", 200),
        (UserRole.PATIENT, "/doctor/dashboard", 403),
        (UserRole.PATIENT, "/admin/dashboard", 403),

        (UserRole.DOCTOR, "/patient/dashboard", 403),
        (UserRole.DOCTOR, "/doctor/dashboard", 200),
        (UserRole.DOCTOR, "/admin/dashboard", 403),

        (UserRole.ADMIN, "/patient/dashboard", 403),
        (UserRole.ADMIN, "/doctor/dashboard", 403),
        (UserRole.ADMIN, "/admin/dashboard", 200),
    ],
)
def test_role_permissions(
    client, create_user, role, endpoint, expected_status
):
    user = create_user(role)

    response = client.get(
        endpoint,
        headers=auth_headers(user),
    )

    assert response.status_code == expected_status

    if expected_status == 200:
        assert response.json()["user_id"] == user.id

    if expected_status == 403:
        assert response.json()["detail"] == (
            "Insufficient permissions"
        )


@pytest.mark.parametrize(
    "endpoint",
    [
        "/patient/dashboard",
        "/doctor/dashboard",
        "/admin/dashboard",
    ],
)
def test_protected_endpoints_require_authentication(
    client, endpoint
):
    response = client.get(endpoint)

    assert response.status_code == 401


# Dynamic permission tests


def test_deactivated_user_with_existing_token(
    client, create_user, db_session
):
    user = create_user(UserRole.PATIENT)
    headers = auth_headers(user)

    response = client.get(
        "/patient/dashboard",
        headers=headers,
    )

    assert response.status_code == 200

    user.is_active = False
    db_session.commit()

    response = client.get(
        "/patient/dashboard",
        headers=headers,
    )

    assert response.status_code == 403
    assert response.json()["detail"] == "Account is inactive"


def test_role_change_with_existing_token(
    client, create_user, db_session
):
    user = create_user(UserRole.PATIENT)
    headers = auth_headers(user)

    response = client.get(
        "/patient/dashboard",
        headers=headers,
    )

    assert response.status_code == 200

    user.role = UserRole.DOCTOR
    db_session.commit()

    patient_response = client.get(
        "/patient/dashboard",
        headers=headers,
    )

    doctor_response = client.get(
        "/doctor/dashboard",
        headers=headers,
    )

    assert patient_response.status_code == 403
    assert doctor_response.status_code == 200
