
import pytest

from datetime import time

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError

from app.core.security import (
    hash_password,
    create_access_token,
)

from app.models.user import User
from app.models.enums import UserRole
from app.models.doctor import Doctor
from app.models.specialization import Specialization
from app.models.doctor_schedule import DoctorSchedule


DOCTOR_URL = "/doctor/schedules"
ADMIN_URL = "/admin/doctors"
PUBLIC_URL = "/doctors"

TEST_PASSWORD = "SmartClinic123!"


@pytest.fixture
def create_user(db_session):

    def _create_user(
        role,
        email,
        is_active=True,
    ):
        user = User(
            email=email,
            hashed_password=hash_password(TEST_PASSWORD),
            role=role,
            is_active=is_active,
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
    admin = create_user(
        UserRole.ADMIN,
        "admin@example.com",
    )

    return auth_headers(admin)


@pytest.fixture
def specialization(db_session):
    specialization = Specialization(
        name="Cardiology"
    )

    db_session.add(specialization)
    db_session.commit()
    db_session.refresh(specialization)

    return specialization


@pytest.fixture
def create_doctor(
    db_session,
    create_user,
    specialization,
):

    def _create_doctor(
        email="doctor@example.com",
        is_active=True,
    ):
        user = create_user(
            UserRole.DOCTOR,
            email,
            is_active=is_active,
        )

        doctor = Doctor(
            user_id=user.id,
            specialization_id=specialization.id,
            first_name="James",
            last_name="Wilson",
            is_available=is_active,
        )

        db_session.add(doctor)
        db_session.commit()
        db_session.refresh(doctor)

        return doctor

    return _create_doctor


@pytest.fixture
def doctor(create_doctor):
    return create_doctor()


@pytest.fixture
def doctor_headers(doctor, auth_headers):
    return auth_headers(doctor.user)


@pytest.fixture
def schedule_data():
    return {
        "day_of_week": 0,
        "start_time": "09:00",
        "end_time": "17:00",
        "slot_duration_minutes": 30,
        "is_active": True,
    }


@pytest.fixture
def create_schedule(db_session):

    def _create_schedule(
        doctor,
        day_of_week=0,
        start_time=time(9, 0),
        end_time=time(17, 0),
        slot_duration_minutes=30,
        is_active=True,
    ):
        schedule = DoctorSchedule(
            doctor_id=doctor.id,
            day_of_week=day_of_week,
            start_time=start_time,
            end_time=end_time,
            slot_duration_minutes=slot_duration_minutes,
            is_active=is_active,
        )

        db_session.add(schedule)
        db_session.commit()
        db_session.refresh(schedule)

        return schedule

    return _create_schedule


@pytest.fixture
def schedule(doctor, create_schedule):
    return create_schedule(doctor)


# -----------------------------------------
# SCHEDULE CREATION
# -----------------------------------------

def test_doctor_creates_own_schedule(
    client,
    doctor,
    doctor_headers,
    schedule_data,
):
    response = client.post(
        DOCTOR_URL,
        json=schedule_data,
        headers=doctor_headers,
    )

    assert response.status_code == 201

    data = response.json()

    assert data["id"] > 0
    assert data["doctor_id"] == doctor.id
    assert data["day_of_week"] == 0
    assert data["start_time"] == "09:00:00"
    assert data["end_time"] == "17:00:00"
    assert data["slot_duration_minutes"] == 30
    assert data["is_active"] is True


def test_admin_creates_doctor_schedule(
    client,
    doctor,
    admin_headers,
    schedule_data,
):
    response = client.post(
        f"{ADMIN_URL}/{doctor.id}/schedules",
        json=schedule_data,
        headers=admin_headers,
    )

    assert response.status_code == 201
    assert response.json()["doctor_id"] == doctor.id


def test_schedule_is_persisted_in_database(
    client,
    doctor,
    doctor_headers,
    schedule_data,
    db_session,
):
    response = client.post(
        DOCTOR_URL,
        json=schedule_data,
        headers=doctor_headers,
    )

    assert response.status_code == 201

    schedule = db_session.get(
        DoctorSchedule,
        response.json()["id"],
    )

    assert schedule is not None
    assert schedule.doctor_id == doctor.id
    assert schedule.start_time == time(9, 0)
    assert schedule.end_time == time(17, 0)


def test_duplicate_weekday_is_rejected(
    client,
    doctor_headers,
    schedule,
    schedule_data,
):
    response = client.post(
        DOCTOR_URL,
        json=schedule_data,
        headers=doctor_headers,
    )

    assert response.status_code == 409

    assert response.json()["detail"] == (
        "A schedule already exists for this day"
    )


def test_same_weekday_allowed_for_different_doctors(
    client,
    doctor,
    create_doctor,
    create_schedule,
    auth_headers,
    schedule_data,
):
    create_schedule(doctor)

    second_doctor = create_doctor(
        email="second.doctor@example.com"
    )

    response = client.post(
        DOCTOR_URL,
        json=schedule_data,
        headers=auth_headers(second_doctor.user),
    )

    assert response.status_code == 201
    assert response.json()["doctor_id"] == second_doctor.id


def test_create_schedule_for_nonexistent_doctor(
    client,
    admin_headers,
    schedule_data,
):
    response = client.post(
        f"{ADMIN_URL}/999999/schedules",
        json=schedule_data,
        headers=admin_headers,
    )

    assert response.status_code == 404


def test_default_schedule_values(
    client,
    doctor_headers,
    schedule_data,
):
    schedule_data.pop("slot_duration_minutes")
    schedule_data.pop("is_active")

    response = client.post(
        DOCTOR_URL,
        json=schedule_data,
        headers=doctor_headers,
    )

    assert response.status_code == 201
    assert response.json()["slot_duration_minutes"] == 30
    assert response.json()["is_active"] is True


def test_inactive_schedule_still_prevents_duplicate(
    client,
    doctor,
    doctor_headers,
    create_schedule,
    schedule_data,
):
    create_schedule(
        doctor,
        is_active=False,
    )

    response = client.post(
        DOCTOR_URL,
        json=schedule_data,
        headers=doctor_headers,
    )

    assert response.status_code == 409


# -----------------------------------------
# SCHEDULE RETRIEVAL
# -----------------------------------------

def test_doctor_retrieves_empty_schedule(
    client,
    doctor_headers,
):
    response = client.get(
        DOCTOR_URL,
        headers=doctor_headers,
    )

    assert response.status_code == 200
    assert response.json() == []


def test_doctor_retrieves_only_own_schedules(
    client,
    doctor,
    doctor_headers,
    create_doctor,
    create_schedule,
):
    own_schedule = create_schedule(doctor)

    other_doctor = create_doctor(
        email="other@example.com"
    )

    create_schedule(other_doctor)

    response = client.get(
        DOCTOR_URL,
        headers=doctor_headers,
    )

    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["id"] == own_schedule.id


def test_schedules_are_sorted_by_weekday(
    client,
    doctor,
    doctor_headers,
    create_schedule,
):
    for day in [4, 0, 2]:
        create_schedule(
            doctor,
            day_of_week=day,
        )

    response = client.get(
        DOCTOR_URL,
        headers=doctor_headers,
    )

    assert response.status_code == 200

    days = [
        item["day_of_week"]
        for item in response.json()
    ]

    assert days == [0, 2, 4]


def test_public_can_view_active_schedules(
    client,
    doctor,
    schedule,
):
    response = client.get(
        f"{PUBLIC_URL}/{doctor.id}/schedules"
    )

    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["id"] == schedule.id


def test_public_cannot_view_inactive_schedules(
    client,
    doctor,
    create_schedule,
):
    create_schedule(
        doctor,
        is_active=False,
    )

    response = client.get(
        f"{PUBLIC_URL}/{doctor.id}/schedules"
    )

    assert response.status_code == 200
    assert response.json() == []


def test_doctor_can_view_own_inactive_schedules(
    client,
    doctor,
    doctor_headers,
    create_schedule,
):
    create_schedule(
        doctor,
        is_active=False,
    )

    response = client.get(
        DOCTOR_URL,
        headers=doctor_headers,
    )

    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["is_active"] is False


def test_admin_can_view_inactive_schedules(
    client,
    doctor,
    admin_headers,
    create_schedule,
):
    create_schedule(
        doctor,
        is_active=False,
    )

    response = client.get(
        f"{ADMIN_URL}/{doctor.id}/schedules",
        headers=admin_headers,
    )

    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["is_active"] is False


def test_public_cannot_view_inactive_doctor_schedule(
    client,
    create_doctor,
    create_schedule,
):
    doctor = create_doctor(
        is_active=False,
    )

    create_schedule(doctor)

    response = client.get(
        f"{PUBLIC_URL}/{doctor.id}/schedules"
    )

    assert response.status_code == 404


def test_public_schedule_for_nonexistent_doctor(
    client,
):
    response = client.get(
        f"{PUBLIC_URL}/999999/schedules"
    )

    assert response.status_code == 404


# -----------------------------------------
# SCHEDULE UPDATE
# -----------------------------------------

def test_update_working_hours(
    client,
    doctor_headers,
    schedule,
    db_session,
):
    response = client.patch(
        f"{DOCTOR_URL}/{schedule.id}",
        json={
            "start_time": "08:00",
            "end_time": "16:00",
        },
        headers=doctor_headers,
    )

    assert response.status_code == 200

    db_session.refresh(schedule)

    assert schedule.start_time == time(8, 0)
    assert schedule.end_time == time(16, 0)
    assert schedule.day_of_week == 0


def test_update_slot_duration(
    client,
    doctor_headers,
    schedule,
):
    response = client.patch(
        f"{DOCTOR_URL}/{schedule.id}",
        json={"slot_duration_minutes": 45},
        headers=doctor_headers,
    )

    assert response.status_code == 200
    assert response.json()["slot_duration_minutes"] == 45


def test_update_schedule_weekday(
    client,
    doctor_headers,
    schedule,
):
    response = client.patch(
        f"{DOCTOR_URL}/{schedule.id}",
        json={"day_of_week": 3},
        headers=doctor_headers,
    )

    assert response.status_code == 200
    assert response.json()["day_of_week"] == 3


def test_move_schedule_to_existing_weekday(
    client,
    doctor,
    doctor_headers,
    schedule,
    create_schedule,
):
    create_schedule(
        doctor,
        day_of_week=2,
    )

    response = client.patch(
        f"{DOCTOR_URL}/{schedule.id}",
        json={"day_of_week": 2},
        headers=doctor_headers,
    )

    assert response.status_code == 409


@pytest.mark.parametrize(
    "payload",
    [
        {},
        {"day_of_week": None},
        {"start_time": None},
        {"end_time": None},
        {"slot_duration_minutes": None},
        {"is_active": None},
        {"day_of_week": 7},
        {"start_time": "18:00"},
        {"end_time": "08:00"},
        {"end_time": "09:15"},
        {"slot_duration_minutes": 10},
        {"doctor_id": 999999},
    ],
)
def test_invalid_schedule_update(
    client,
    doctor_headers,
    schedule,
    payload,
):
    response = client.patch(
        f"{DOCTOR_URL}/{schedule.id}",
        json=payload,
        headers=doctor_headers,
    )

    assert response.status_code == 422


def test_deactivate_schedule(
    client,
    doctor,
    doctor_headers,
    schedule,
):
    response = client.patch(
        f"{DOCTOR_URL}/{schedule.id}",
        json={"is_active": False},
        headers=doctor_headers,
    )

    assert response.status_code == 200
    assert response.json()["is_active"] is False

    public_response = client.get(
        f"{PUBLIC_URL}/{doctor.id}/schedules"
    )

    assert public_response.status_code == 200
    assert public_response.json() == []


def test_reactivate_schedule(
    client,
    doctor,
    doctor_headers,
    create_schedule,
):
    schedule = create_schedule(
        doctor,
        is_active=False,
    )

    response = client.patch(
        f"{DOCTOR_URL}/{schedule.id}",
        json={"is_active": True},
        headers=doctor_headers,
    )

    assert response.status_code == 200
    assert response.json()["is_active"] is True

    public_response = client.get(
        f"{PUBLIC_URL}/{doctor.id}/schedules"
    )

    assert public_response.status_code == 200
    assert len(public_response.json()) == 1


def test_admin_updates_doctor_schedule(
    client,
    doctor,
    admin_headers,
    schedule,
):
    response = client.patch(
        f"{ADMIN_URL}/{doctor.id}/schedules/{schedule.id}",
        json={"slot_duration_minutes": 60},
        headers=admin_headers,
    )

    assert response.status_code == 200
    assert response.json()["slot_duration_minutes"] == 60


def test_update_nonexistent_schedule(
    client,
    doctor_headers,
):
    response = client.patch(
        f"{DOCTOR_URL}/999999",
        json={"is_active": False},
        headers=doctor_headers,
    )

    assert response.status_code == 404


# -----------------------------------------
# SCHEDULE DELETION
# -----------------------------------------

def test_doctor_deletes_own_schedule(
    client,
    doctor_headers,
    schedule,
    db_session,
):
    schedule_id = schedule.id

    response = client.delete(
        f"{DOCTOR_URL}/{schedule_id}",
        headers=doctor_headers,
    )

    assert response.status_code == 204
    assert response.content == b""

    assert db_session.get(
        DoctorSchedule,
        schedule_id,
    ) is None


def test_admin_deletes_doctor_schedule(
    client,
    doctor,
    admin_headers,
    schedule,
):
    response = client.delete(
        f"{ADMIN_URL}/{doctor.id}/schedules/{schedule.id}",
        headers=admin_headers,
    )

    assert response.status_code == 204


def test_delete_nonexistent_schedule(
    client,
    doctor_headers,
):
    response = client.delete(
        f"{DOCTOR_URL}/999999",
        headers=doctor_headers,
    )

    assert response.status_code == 404


def test_deleted_schedule_can_be_recreated(
    client,
    doctor_headers,
    schedule,
    schedule_data,
):
    delete_response = client.delete(
        f"{DOCTOR_URL}/{schedule.id}",
        headers=doctor_headers,
    )

    assert delete_response.status_code == 204

    response = client.post(
        DOCTOR_URL,
        json=schedule_data,
        headers=doctor_headers,
    )

    assert response.status_code == 201
    assert response.json()["day_of_week"] == 0


# -----------------------------------------
# ROLE-BASED AUTHORIZATION
# -----------------------------------------

@pytest.mark.parametrize(
    "endpoint_group,role",
    [
        ("doctor", UserRole.ADMIN),
        ("doctor", UserRole.PATIENT),
        ("doctor", None),
        ("admin", UserRole.DOCTOR),
        ("admin", UserRole.PATIENT),
        ("admin", None),
    ],
)
@pytest.mark.parametrize(
    "action",
    ["list", "create", "update", "delete"],
)
def test_schedule_endpoint_permissions(
    client,
    doctor,
    schedule,
    schedule_data,
    create_user,
    auth_headers,
    endpoint_group,
    role,
    action,
):
    headers = {}

    if role is not None:
        user = create_user(
            role,
            f"unauthorized.{role.value}@example.com",
        )

        headers = auth_headers(user)

    if endpoint_group == "doctor":
        base_url = DOCTOR_URL

    else:
        base_url = (
            f"{ADMIN_URL}/{doctor.id}/schedules"
        )

    if action == "list":
        response = client.get(
            base_url,
            headers=headers,
        )

    elif action == "create":
        response = client.post(
            base_url,
            json=schedule_data,
            headers=headers,
        )

    elif action == "update":
        response = client.patch(
            f"{base_url}/{schedule.id}",
            json={"is_active": False},
            headers=headers,
        )

    else:
        response = client.delete(
            f"{base_url}/{schedule.id}",
            headers=headers,
        )

    expected_status = 401 if role is None else 403

    assert response.status_code == expected_status


# -----------------------------------------
# DATABASE CONSTRAINTS
# -----------------------------------------

@pytest.mark.parametrize(
    "overrides,expected_constraint",
    [
        (
            {"day_of_week": -1},
            "ck_schedule_day_of_week",
        ),
        (
            {"day_of_week": 7},
            "ck_schedule_day_of_week",
        ),
        (
            {"end_time": time(8, 0)},
            "ck_schedule_time_range",
        ),
        (
            {"end_time": time(9, 0)},
            "ck_schedule_time_range",
        ),
        (
            {"slot_duration_minutes": 14},
            "ck_schedule_slot_duration",
        ),
        (
            {"slot_duration_minutes": 121},
            "ck_schedule_slot_duration",
        ),
    ],
)
def test_database_rejects_invalid_schedule(
    db_session,
    doctor,
    overrides,
    expected_constraint,
):
    data = {
        "doctor_id": doctor.id,
        "day_of_week": 0,
        "start_time": time(9, 0),
        "end_time": time(17, 0),
        "slot_duration_minutes": 30,
        "is_active": True,
    }

    data.update(overrides)

    schedule = DoctorSchedule(**data)

    db_session.add(schedule)

    try:
        with pytest.raises(IntegrityError) as error:
            db_session.commit()

        assert (
            error.value.orig.diag.constraint_name
            == expected_constraint
        )

    finally:
        db_session.rollback()


def test_database_prevents_duplicate_weekday(
    db_session,
    doctor,
    schedule,
):
    duplicate = DoctorSchedule(
        doctor_id=doctor.id,
        day_of_week=schedule.day_of_week,
        start_time=time(10, 0),
        end_time=time(15, 0),
        slot_duration_minutes=30,
        is_active=True,
    )

    db_session.add(duplicate)

    try:
        with pytest.raises(IntegrityError) as error:
            db_session.commit()

        assert (
            error.value.orig.diag.constraint_name
            == "uq_doctor_schedule_day"
        )

    finally:
        db_session.rollback()
