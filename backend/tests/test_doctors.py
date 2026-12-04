
import pytest

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError

from app.core.security import (
    hash_password,
    verify_password,
    create_access_token,
)

from app.models.user import User
from app.models.doctor import Doctor
from app.models.enums import UserRole
from app.models.specialization import Specialization


BASE_URL = "/doctors"
ADMIN_URL = "/admin/doctors"

TEST_PASSWORD = "Doctor123!"


@pytest.fixture
def create_user(db_session):

    def _create_user(
        role: UserRole,
        email: str | None = None,
    ):
        user = User(
            email=email or f"{role.value}@example.com",
            hashed_password=hash_password(TEST_PASSWORD),
            role=role,
            is_active=True,
        )

        db_session.add(user)
        db_session.commit()
        db_session.refresh(user)

        return user

    return _create_user


@pytest.fixture
def auth_headers():

    def _auth_headers(user):
        token = create_access_token(
            subject=str(user.id)
        )

        return {
            "Authorization": f"Bearer {token}"
        }

    return _auth_headers


@pytest.fixture
def admin_headers(create_user, auth_headers):
    admin = create_user(UserRole.ADMIN)

    return auth_headers(admin)


@pytest.fixture
def create_specialization(db_session):

    def _create_specialization(name="Cardiology"):
        specialization = Specialization(name=name)

        db_session.add(specialization)
        db_session.commit()
        db_session.refresh(specialization)

        return specialization

    return _create_specialization


@pytest.fixture
def specialization(create_specialization):
    return create_specialization()


@pytest.fixture
def doctor_data(specialization):
    return {
        "first_name": "James",
        "last_name": "Wilson",
        "email": "james.wilson@example.com",
        "password": TEST_PASSWORD,
        "specialization_id": specialization.id,
        "phone": "+38344111222",
        "bio": "Experienced cardiologist.",
        "is_available": True,
    }


@pytest.fixture
def create_doctor(db_session, create_user):

    def _create_doctor(
        specialization,
        email="doctor@example.com",
        first_name="James",
        last_name="Wilson",
        is_active=True,
        is_available=True,
    ):
        user = create_user(
            UserRole.DOCTOR,
            email=email,
        )

        user.is_active = is_active

        doctor = Doctor(
            user_id=user.id,
            specialization_id=specialization.id,
            first_name=first_name,
            last_name=last_name,
            is_available=is_available,
        )

        db_session.add(doctor)
        db_session.commit()
        db_session.refresh(doctor)

        return doctor

    return _create_doctor


@pytest.fixture
def doctor(create_doctor, specialization):
    return create_doctor(specialization)



# -----------------------------------------
# DOCTOR CREATION
# -----------------------------------------

def test_create_doctor(
    client,
    admin_headers,
    doctor_data,
):
    response = client.post(
        ADMIN_URL,
        json=doctor_data,
        headers=admin_headers,
    )

    assert response.status_code == 201

    data = response.json()

    assert data["id"] > 0
    assert data["user_id"] > 0
    assert data["first_name"] == doctor_data["first_name"]
    assert data["last_name"] == doctor_data["last_name"]
    assert data["email"] == doctor_data["email"]
    assert data["is_active"] is True
    assert data["is_available"] is True

    assert data["specialization"]["id"] == (
        doctor_data["specialization_id"]
    )


def test_create_doctor_creates_user_account(
    client,
    admin_headers,
    doctor_data,
    db_session,
):
    response = client.post(
        ADMIN_URL,
        json=doctor_data,
        headers=admin_headers,
    )

    assert response.status_code == 201

    user = db_session.get(
        User,
        response.json()["user_id"],
    )

    assert user is not None
    assert user.role == UserRole.DOCTOR
    assert user.email == doctor_data["email"]
    assert user.is_active is True


def test_doctor_password_is_hashed(
    client,
    admin_headers,
    doctor_data,
    db_session,
):
    response = client.post(
        ADMIN_URL,
        json=doctor_data,
        headers=admin_headers,
    )

    assert response.status_code == 201

    user = db_session.get(
        User,
        response.json()["user_id"],
    )

    assert user.hashed_password != TEST_PASSWORD

    assert verify_password(
        TEST_PASSWORD,
        user.hashed_password,
    )


def test_doctor_password_is_not_exposed(
    client,
    admin_headers,
    doctor_data,
):
    response = client.post(
        ADMIN_URL,
        json=doctor_data,
        headers=admin_headers,
    )

    assert response.status_code == 201
    assert "password" not in response.json()
    assert "hashed_password" not in response.json()
    assert TEST_PASSWORD not in response.text


def test_created_doctor_can_login(
    client,
    admin_headers,
    doctor_data,
):
    response = client.post(
        ADMIN_URL,
        json=doctor_data,
        headers=admin_headers,
    )

    assert response.status_code == 201

    login_response = client.post(
        "/auth/login",
        json={
            "email": doctor_data["email"],
            "password": TEST_PASSWORD,
        },
    )

    assert login_response.status_code == 200
    assert login_response.json()["access_token"]


def test_create_doctor_without_optional_fields(
    client,
    admin_headers,
    doctor_data,
):
    doctor_data.pop("phone")
    doctor_data.pop("bio")
    doctor_data.pop("is_available")

    response = client.post(
        ADMIN_URL,
        json=doctor_data,
        headers=admin_headers,
    )

    assert response.status_code == 201
    assert response.json()["phone"] is None
    assert response.json()["bio"] is None
    assert response.json()["is_available"] is True


def test_create_doctor_with_duplicate_email(
    client,
    admin_headers,
    doctor_data,
    create_user,
):
    create_user(
        UserRole.PATIENT,
        email=doctor_data["email"],
    )

    response = client.post(
        ADMIN_URL,
        json=doctor_data,
        headers=admin_headers,
    )

    assert response.status_code == 409

    assert response.json()["detail"] == (
        "Email address is already registered"
    )


def test_create_doctor_with_invalid_specialization(
    client,
    admin_headers,
    doctor_data,
    db_session,
):
    doctor_data["specialization_id"] = 999999

    response = client.post(
        ADMIN_URL,
        json=doctor_data,
        headers=admin_headers,
    )

    assert response.status_code == 404

    user = db_session.scalar(
        select(User).where(
            User.email == doctor_data["email"]
        )
    )

    assert user is None


def test_doctor_creation_rolls_back_on_failure(
    client,
    admin_headers,
    doctor_data,
    db_session,
    monkeypatch,
):
    original_add = db_session.add

    def failing_add(instance, *args, **kwargs):
        if isinstance(instance, Doctor):
            raise IntegrityError(
                "INSERT INTO doctors",
                {},
                Exception("Simulated database failure"),
            )

        return original_add(
            instance,
            *args,
            **kwargs,
        )

    monkeypatch.setattr(
        db_session,
        "add",
        failing_add,
    )

    response = client.post(
        ADMIN_URL,
        json=doctor_data,
        headers=admin_headers,
    )

    assert response.status_code == 500

    user = db_session.scalar(
        select(User).where(
            User.email == doctor_data["email"]
        )
    )

    assert user is None
    assert db_session.scalars(select(Doctor)).all() == []


# -----------------------------------------
# REQUEST VALIDATION
# -----------------------------------------

@pytest.mark.parametrize(
    "field,value",
    [
        ("first_name", ""),
        ("first_name", " "),
        ("first_name", "A" * 101),
        ("last_name", ""),
        ("email", "invalid-email"),
        ("password", "weak"),
        ("password", "doctor123!"),
        ("password", "DOCTOR123!"),
        ("password", "DoctorABC!"),
        ("password", "Doctor123"),
        ("specialization_id", 0),
        ("specialization_id", -1),
        ("phone", "1" * 31),
        ("bio", "A" * 1001),
        ("role", "admin"),
    ],
)
def test_create_doctor_with_invalid_data(
    client,
    admin_headers,
    doctor_data,
    field,
    value,
):
    doctor_data[field] = value

    response = client.post(
        ADMIN_URL,
        json=doctor_data,
        headers=admin_headers,
    )

    assert response.status_code == 422


def test_create_doctor_normalizes_email(
    client,
    admin_headers,
    doctor_data,
):
    doctor_data["email"] = "JAMES.WILSON@EXAMPLE.COM"

    response = client.post(
        ADMIN_URL,
        json=doctor_data,
        headers=admin_headers,
    )

    assert response.status_code == 201

    assert response.json()["email"] == (
        "james.wilson@example.com"
    )



# -----------------------------------------
# DOCTOR DIRECTORY
# -----------------------------------------

def test_get_empty_doctor_list(client):
    response = client.get(BASE_URL)

    assert response.status_code == 200
    assert response.json() == []


def test_get_public_doctors(client, doctor):
    response = client.get(BASE_URL)

    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["id"] == doctor.id


def test_get_doctor_by_id(client, doctor):
    response = client.get(
        f"{BASE_URL}/{doctor.id}"
    )

    assert response.status_code == 200
    assert response.json()["id"] == doctor.id


def test_get_nonexistent_doctor(client):
    response = client.get(
        f"{BASE_URL}/999999"
    )

    assert response.status_code == 404


def test_public_response_excludes_private_fields(
    client,
    doctor,
):
    response = client.get(
        f"{BASE_URL}/{doctor.id}"
    )

    assert response.status_code == 200

    data = response.json()

    private_fields = {
        "email",
        "phone",
        "user_id",
        "is_active",
        "password",
        "hashed_password",
    }

    assert private_fields.isdisjoint(data.keys())


def test_filter_doctors_by_specialization(
    client,
    create_specialization,
    create_doctor,
):
    cardiology = create_specialization("Cardiology")
    dermatology = create_specialization("Dermatology")

    doctor = create_doctor(
        cardiology,
        email="cardiologist@example.com",
    )

    create_doctor(
        dermatology,
        email="dermatologist@example.com",
    )

    response = client.get(
        BASE_URL,
        params={
            "specialization_id": cardiology.id
        },
    )

    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["id"] == doctor.id


def test_filter_available_doctors(
    client,
    create_doctor,
    specialization,
):
    available_doctor = create_doctor(
        specialization,
        email="available@example.com",
        is_available=True,
    )

    create_doctor(
        specialization,
        email="unavailable@example.com",
        is_available=False,
    )

    response = client.get(
        BASE_URL,
        params={"available_only": True},
    )

    assert response.status_code == 200
    assert len(response.json()) == 1

    assert response.json()[0]["id"] == (
        available_doctor.id
    )


def test_combined_doctor_filters(
    client,
    create_specialization,
    create_doctor,
):
    cardiology = create_specialization("Cardiology")
    neurology = create_specialization("Neurology")

    expected_doctor = create_doctor(
        cardiology,
        email="first@example.com",
    )

    create_doctor(
        cardiology,
        email="second@example.com",
        is_available=False,
    )

    create_doctor(
        neurology,
        email="third@example.com",
    )

    response = client.get(
        BASE_URL,
        params={
            "specialization_id": cardiology.id,
            "available_only": True,
        },
    )

    assert response.status_code == 200
    assert len(response.json()) == 1

    assert response.json()[0]["id"] == (
        expected_doctor.id
    )


def test_doctors_are_sorted_alphabetically(
    client,
    create_doctor,
    specialization,
):
    for name in ["Wilson", "Adams", "Brown"]:
        create_doctor(
            specialization,
            email=f"{name.lower()}@example.com",
            last_name=name,
        )

    response = client.get(BASE_URL)

    assert response.status_code == 200

    names = [
        item["last_name"]
        for item in response.json()
    ]

    assert names == [
        "Adams",
        "Brown",
        "Wilson",
    ]


def test_admin_can_retrieve_doctor_private_details(
    client,
    admin_headers,
    doctor,
):
    response = client.get(
        f"{ADMIN_URL}/{doctor.id}",
        headers=admin_headers,
    )

    assert response.status_code == 200

    data = response.json()

    assert data["email"] == doctor.user.email
    assert data["user_id"] == doctor.user_id
    assert data["is_active"] is True
    assert "password" not in data
    assert "hashed_password" not in data


# -----------------------------------------
# DOCTOR UPDATE
# -----------------------------------------

def test_update_doctor_profile(
    client,
    admin_headers,
    doctor,
    db_session,
):
    response = client.patch(
        f"{ADMIN_URL}/{doctor.id}",
        json={
            "first_name": "Michael",
            "phone": "+38344999888",
            "bio": "Updated professional biography.",
        },
        headers=admin_headers,
    )

    assert response.status_code == 200

    db_session.refresh(doctor)

    assert doctor.first_name == "Michael"
    assert doctor.last_name == "Wilson"
    assert doctor.phone == "+38344999888"
    assert doctor.bio == "Updated professional biography."


def test_update_doctor_email(
    client,
    admin_headers,
    doctor,
    db_session,
):
    response = client.patch(
        f"{ADMIN_URL}/{doctor.id}",
        json={
            "email": "updated@example.com"
        },
        headers=admin_headers,
    )

    assert response.status_code == 200

    db_session.refresh(doctor.user)

    assert doctor.user.email == "updated@example.com"


def test_update_doctor_specialization(
    client,
    admin_headers,
    doctor,
    create_specialization,
):
    new_specialization = create_specialization(
        "Neurology"
    )

    response = client.patch(
        f"{ADMIN_URL}/{doctor.id}",
        json={
            "specialization_id": new_specialization.id
        },
        headers=admin_headers,
    )

    assert response.status_code == 200

    assert response.json()["specialization"]["id"] == (
        new_specialization.id
    )


def test_update_doctor_with_duplicate_email(
    client,
    admin_headers,
    doctor,
    create_user,
):
    existing_user = create_user(
        UserRole.PATIENT
    )

    response = client.patch(
        f"{ADMIN_URL}/{doctor.id}",
        json={"email": existing_user.email},
        headers=admin_headers,
    )

    assert response.status_code == 409


def test_update_doctor_with_invalid_specialization(
    client,
    admin_headers,
    doctor,
):
    response = client.patch(
        f"{ADMIN_URL}/{doctor.id}",
        json={"specialization_id": 999999},
        headers=admin_headers,
    )

    assert response.status_code == 404


def test_update_nonexistent_doctor(
    client,
    admin_headers,
):
    response = client.patch(
        f"{ADMIN_URL}/999999",
        json={"first_name": "Michael"},
        headers=admin_headers,
    )

    assert response.status_code == 404


def test_clear_optional_doctor_fields(
    client,
    admin_headers,
    doctor,
    db_session,
):
    doctor.phone = "+38344111222"
    doctor.bio = "Existing biography"

    db_session.commit()

    response = client.patch(
        f"{ADMIN_URL}/{doctor.id}",
        json={
            "phone": None,
            "bio": None,
        },
        headers=admin_headers,
    )

    assert response.status_code == 200
    assert response.json()["phone"] is None
    assert response.json()["bio"] is None


@pytest.mark.parametrize(
    "payload",
    [
        {},
        {"first_name": None},
        {"last_name": None},
        {"email": None},
        {"specialization_id": None},
        {"is_available": None},
        {"first_name": ""},
        {"email": "invalid-email"},
        {"role": "admin"},
        {"password": "NewPassword123!"},
    ],
)
def test_update_doctor_with_invalid_data(
    client,
    admin_headers,
    doctor,
    payload,
):
    response = client.patch(
        f"{ADMIN_URL}/{doctor.id}",
        json=payload,
        headers=admin_headers,
    )

    assert response.status_code == 422


# -----------------------------------------
# ACTIVATION AND AVAILABILITY
# -----------------------------------------

def test_deactivate_doctor(
    client,
    admin_headers,
    doctor,
    db_session,
):
    response = client.patch(
        f"{ADMIN_URL}/{doctor.id}/status",
        json={"is_active": False},
        headers=admin_headers,
    )

    assert response.status_code == 200
    assert response.json()["is_active"] is False
    assert response.json()["is_available"] is False

    db_session.refresh(doctor)
    db_session.refresh(doctor.user)

    assert doctor.user.is_active is False
    assert doctor.is_available is False


def test_inactive_doctor_cannot_login(
    client,
    admin_headers,
    doctor,
):
    response = client.patch(
        f"{ADMIN_URL}/{doctor.id}/status",
        json={"is_active": False},
        headers=admin_headers,
    )

    assert response.status_code == 200

    login_response = client.post(
        "/auth/login",
        json={
            "email": doctor.user.email,
            "password": TEST_PASSWORD,
        },
    )

    assert login_response.status_code == 403


def test_deactivation_invalidates_existing_access(
    client,
    admin_headers,
    doctor,
    auth_headers,
):
    doctor_headers = auth_headers(doctor.user)

    before = client.get(
        "/auth/me",
        headers=doctor_headers,
    )

    assert before.status_code == 200

    response = client.patch(
        f"{ADMIN_URL}/{doctor.id}/status",
        json={"is_active": False},
        headers=admin_headers,
    )

    assert response.status_code == 200

    after = client.get(
        "/auth/me",
        headers=doctor_headers,
    )

    assert after.status_code == 403


def test_inactive_doctor_hidden_from_public_list(
    client,
    create_doctor,
    specialization,
):
    create_doctor(
        specialization,
        is_active=False,
        is_available=False,
    )

    response = client.get(BASE_URL)

    assert response.status_code == 200
    assert response.json() == []


def test_inactive_doctor_public_details_unavailable(
    client,
    create_doctor,
    specialization,
):
    doctor = create_doctor(
        specialization,
        is_active=False,
        is_available=False,
    )

    response = client.get(
        f"{BASE_URL}/{doctor.id}"
    )

    assert response.status_code == 404


def test_admin_can_view_inactive_doctor(
    client,
    admin_headers,
    create_doctor,
    specialization,
):
    doctor = create_doctor(
        specialization,
        is_active=False,
        is_available=False,
    )

    response = client.get(
        ADMIN_URL,
        headers=admin_headers,
    )

    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["id"] == doctor.id
    assert response.json()[0]["is_active"] is False


def test_inactive_doctor_cannot_become_available(
    client,
    admin_headers,
    create_doctor,
    specialization,
):
    doctor = create_doctor(
        specialization,
        is_active=False,
        is_available=False,
    )

    response = client.patch(
        f"{ADMIN_URL}/{doctor.id}",
        json={"is_available": True},
        headers=admin_headers,
    )

    assert response.status_code == 409


def test_reactivate_doctor(
    client,
    admin_headers,
    create_doctor,
    specialization,
):
    doctor = create_doctor(
        specialization,
        is_active=False,
        is_available=False,
    )

    response = client.patch(
        f"{ADMIN_URL}/{doctor.id}/status",
        json={"is_active": True},
        headers=admin_headers,
    )

    assert response.status_code == 200
    assert response.json()["is_active"] is True
    assert response.json()["is_available"] is False


def test_enable_availability_after_reactivation(
    client,
    admin_headers,
    create_doctor,
    specialization,
):
    doctor = create_doctor(
        specialization,
        is_active=False,
        is_available=False,
    )

    activate_response = client.patch(
        f"{ADMIN_URL}/{doctor.id}/status",
        json={"is_active": True},
        headers=admin_headers,
    )

    assert activate_response.status_code == 200

    response = client.patch(
        f"{ADMIN_URL}/{doctor.id}",
        json={"is_available": True},
        headers=admin_headers,
    )

    assert response.status_code == 200
    assert response.json()["is_active"] is True
    assert response.json()["is_available"] is True


def test_active_unavailable_doctor_can_login(
    client,
    create_doctor,
    specialization,
):
    doctor = create_doctor(
        specialization,
        is_active=True,
        is_available=False,
    )

    response = client.post(
        "/auth/login",
        json={
            "email": doctor.user.email,
            "password": TEST_PASSWORD,
        },
    )

    assert response.status_code == 200


# -----------------------------------------
# ROLE-BASED ACCESS CONTROL
# -----------------------------------------

@pytest.mark.parametrize(
    "role",
    [
        UserRole.PATIENT,
        UserRole.DOCTOR,
        None,
    ],
    ids=["patient", "doctor", "guest"],
)
@pytest.mark.parametrize(
    "action",
    [
        "create",
        "list",
        "details",
        "update",
        "status",
    ],
)
def test_unauthorized_doctor_management(
    client,
    create_user,
    auth_headers,
    doctor,
    doctor_data,
    role,
    action,
):
    headers = {}

    if role is not None:
        user = create_user(
            role,
            email=f"unauthorized.{role.value}@example.com",
        )

        headers = auth_headers(user)

    if action == "create":
        response = client.post(
            ADMIN_URL,
            json=doctor_data,
            headers=headers,
        )

    elif action == "list":
        response = client.get(
            ADMIN_URL,
            headers=headers,
        )

    elif action == "details":
        response = client.get(
            f"{ADMIN_URL}/{doctor.id}",
            headers=headers,
        )

    elif action == "update":
        response = client.patch(
            f"{ADMIN_URL}/{doctor.id}",
            json={"first_name": "Unauthorized"},
            headers=headers,
        )

    else:
        response = client.patch(
            f"{ADMIN_URL}/{doctor.id}/status",
            json={"is_active": False},
            headers=headers,
        )

    expected_status = 401 if role is None else 403

    assert response.status_code == expected_status
