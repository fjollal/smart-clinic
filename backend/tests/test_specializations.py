
import pytest

from sqlalchemy import select

from app.core.security import (
    hash_password,
    create_access_token,
)
from app.models.user import User
from app.models.enums import UserRole
from app.models.specialization import Specialization


BASE_URL = "/specializations"
ADMIN_URL = "/admin/specializations"


@pytest.fixture
def create_user(db_session):

    def _create_user(role: UserRole):
        user = User(
            email=f"{role.value}@example.com",
            hashed_password=hash_password(
                "SmartClinic123!"
            ),
            role=role,
            is_active=True,
        )

        db_session.add(user)
        db_session.commit()
        db_session.refresh(user)

        return user

    return _create_user


@pytest.fixture
def admin_headers(create_user):
    admin = create_user(UserRole.ADMIN)

    token = create_access_token(
        subject=str(admin.id)
    )

    return {
        "Authorization": f"Bearer {token}"
    }


@pytest.fixture
def specialization_data():
    return {
        "name": "Cardiology",
        "description": "Treatment of heart conditions.",
    }


@pytest.fixture
def create_specialization(db_session):

    def _create_specialization(
        name="Cardiology",
        description=None,
    ):
        specialization = Specialization(
            name=name,
            description=description,
        )

        db_session.add(specialization)
        db_session.commit()
        db_session.refresh(specialization)

        return specialization

    return _create_specialization


# -----------------------------------------
# CREATE SPECIALIZATION
# -----------------------------------------

def test_create_specialization(
    client,
    admin_headers,
    specialization_data,
    db_session,
):
    response = client.post(
        ADMIN_URL,
        json=specialization_data,
        headers=admin_headers,
    )

    assert response.status_code == 201

    data = response.json()

    assert data["id"] > 0
    assert data["name"] == specialization_data["name"]
    assert data["description"] == specialization_data["description"]

    specialization = db_session.get(
        Specialization,
        data["id"],
    )

    assert specialization is not None
    assert specialization.name == "Cardiology"


def test_create_specialization_without_description(
    client,
    admin_headers,
):
    response = client.post(
        ADMIN_URL,
        json={"name": "Neurology"},
        headers=admin_headers,
    )

    assert response.status_code == 201
    assert response.json()["description"] is None


def test_create_duplicate_specialization(
    client,
    admin_headers,
    create_specialization,
):
    create_specialization("Cardiology")

    response = client.post(
        ADMIN_URL,
        json={"name": "Cardiology"},
        headers=admin_headers,
    )

    assert response.status_code == 409
    assert response.json()["detail"] == (
        "Specialization already exists"
    )


def test_create_case_insensitive_duplicate(
    client,
    admin_headers,
    create_specialization,
):
    create_specialization("Cardiology")

    response = client.post(
        ADMIN_URL,
        json={"name": "CARDIOLOGY"},
        headers=admin_headers,
    )

    assert response.status_code == 409


def test_specialization_name_is_trimmed(
    client,
    admin_headers,
):
    response = client.post(
        ADMIN_URL,
        json={"name": "  Dermatology  "},
        headers=admin_headers,
    )

    assert response.status_code == 201
    assert response.json()["name"] == "Dermatology"


# -----------------------------------------
# REQUEST VALIDATION
# -----------------------------------------

@pytest.mark.parametrize(
    "payload",
    [
        {},
        {"name": ""},
        {"name": " "},
        {"name": "A"},
        {"name": "A" * 101},
        {
            "name": "Cardiology",
            "description": "A" * 501,
        },
        {
            "name": "Cardiology",
            "unexpected_field": "value",
        },
    ],
)
def test_create_invalid_specialization(
    client,
    admin_headers,
    payload,
):
    response = client.post(
        ADMIN_URL,
        json=payload,
        headers=admin_headers,
    )

    assert response.status_code == 422


# -----------------------------------------
# GET SPECIALIZATIONS
# -----------------------------------------

def test_get_empty_specialization_list(client):
    response = client.get(BASE_URL)

    assert response.status_code == 200
    assert response.json() == []


def test_get_all_specializations(
    client,
    create_specialization,
):
    create_specialization("Cardiology")
    create_specialization("Dermatology")
    create_specialization("Neurology")

    response = client.get(BASE_URL)

    assert response.status_code == 200
    assert len(response.json()) == 3


def test_specializations_are_sorted_alphabetically(
    client,
    create_specialization,
):
    create_specialization("Neurology")
    create_specialization("dermatology")
    create_specialization("Cardiology")

    response = client.get(BASE_URL)

    assert response.status_code == 200

    names = [
        item["name"]
        for item in response.json()
    ]

    assert names == [
        "Cardiology",
        "dermatology",
        "Neurology",
    ]


def test_get_specialization_by_id(
    client,
    create_specialization,
):
    specialization = create_specialization(
        name="Cardiology",
        description="Heart conditions",
    )

    response = client.get(
        f"{BASE_URL}/{specialization.id}"
    )

    assert response.status_code == 200

    assert response.json() == {
        "id": specialization.id,
        "name": "Cardiology",
        "description": "Heart conditions",
    }


def test_get_nonexistent_specialization(client):
    response = client.get(
        f"{BASE_URL}/999999"
    )

    assert response.status_code == 404
    assert response.json()["detail"] == (
        "Specialization not found"
    )


# -----------------------------------------
# UPDATE SPECIALIZATION
# -----------------------------------------

def test_update_specialization(
    client,
    admin_headers,
    create_specialization,
    db_session,
):
    specialization = create_specialization(
        "Cardiology"
    )

    response = client.put(
        f"{ADMIN_URL}/{specialization.id}",
        json={
            "name": "Cardiovascular Medicine",
            "description": "Updated description",
        },
        headers=admin_headers,
    )

    assert response.status_code == 200

    data = response.json()

    assert data["id"] == specialization.id
    assert data["name"] == "Cardiovascular Medicine"
    assert data["description"] == "Updated description"

    db_session.refresh(specialization)

    assert specialization.name == (
        "Cardiovascular Medicine"
    )


def test_update_specialization_with_same_name(
    client,
    admin_headers,
    create_specialization,
):
    specialization = create_specialization(
        "Cardiology"
    )

    response = client.put(
        f"{ADMIN_URL}/{specialization.id}",
        json={
            "name": "Cardiology",
            "description": "New description",
        },
        headers=admin_headers,
    )

    assert response.status_code == 200
    assert response.json()["description"] == (
        "New description"
    )


def test_update_nonexistent_specialization(
    client,
    admin_headers,
):
    response = client.put(
        f"{ADMIN_URL}/999999",
        json={"name": "Cardiology"},
        headers=admin_headers,
    )

    assert response.status_code == 404


def test_update_specialization_with_duplicate_name(
    client,
    admin_headers,
    create_specialization,
):
    create_specialization("Cardiology")

    dermatology = create_specialization(
        "Dermatology"
    )

    response = client.put(
        f"{ADMIN_URL}/{dermatology.id}",
        json={"name": "cardiology"},
        headers=admin_headers,
    )

    assert response.status_code == 409


def test_update_specialization_with_invalid_name(
    client,
    admin_headers,
    create_specialization,
):
    specialization = create_specialization()

    response = client.put(
        f"{ADMIN_URL}/{specialization.id}",
        json={"name": ""},
        headers=admin_headers,
    )

    assert response.status_code == 422


# -----------------------------------------
# ROLE-BASED ACCESS CONTROL
# -----------------------------------------

@pytest.mark.parametrize(
    "role",
    [
        UserRole.PATIENT,
        UserRole.DOCTOR,
    ],
)
def test_non_admin_cannot_create_specialization(
    client,
    create_user,
    role,
    db_session,
):
    user = create_user(role)

    token = create_access_token(
        subject=str(user.id)
    )

    response = client.post(
        ADMIN_URL,
        json={"name": "Cardiology"},
        headers={
            "Authorization": f"Bearer {token}"
        },
    )

    assert response.status_code == 403

    specialization = db_session.scalar(
        select(Specialization).where(
            Specialization.name == "Cardiology"
        )
    )

    assert specialization is None


@pytest.mark.parametrize(
    "role",
    [
        UserRole.PATIENT,
        UserRole.DOCTOR,
    ],
)
def test_non_admin_cannot_update_specialization(
    client,
    create_user,
    create_specialization,
    db_session,
    role,
):
    specialization = create_specialization(
        "Cardiology"
    )

    user = create_user(role)

    token = create_access_token(
        subject=str(user.id)
    )

    response = client.put(
        f"{ADMIN_URL}/{specialization.id}",
        json={"name": "Neurology"},
        headers={
            "Authorization": f"Bearer {token}"
        },
    )

    assert response.status_code == 403

    db_session.refresh(specialization)

    assert specialization.name == "Cardiology"


def test_guest_cannot_create_specialization(client):
    response = client.post(
        ADMIN_URL,
        json={"name": "Cardiology"},
    )

    assert response.status_code == 401


def test_guest_cannot_update_specialization(
    client,
    create_specialization,
):
    specialization = create_specialization()

    response = client.put(
        f"{ADMIN_URL}/{specialization.id}",
        json={"name": "Neurology"},
    )

    assert response.status_code == 401
