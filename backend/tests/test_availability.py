
import pytest

from datetime import date, datetime, time, timedelta

from app.core.security import hash_password

from app.models.user import User
from app.models.patient import Patient
from app.models.doctor import Doctor
from app.models.specialization import Specialization
from app.models.doctor_schedule import DoctorSchedule
from app.models.appointment import Appointment

from app.models.enums import (
    UserRole,
    AppointmentStatus,
)

from app.utils.datetime_utils import CLINIC_TZ

from app.services import availability_service


TEST_DATE = date(2030, 1, 7)

FIXED_NOW = datetime(
    2030, 1, 6, 12, 0,
    tzinfo=CLINIC_TZ,
)

TEST_PASSWORD = "SmartClinic123!"


@pytest.fixture(autouse=True)
def freeze_current_time(monkeypatch):
    monkeypatch.setattr(
        availability_service,
        "get_clinic_now",
        lambda: FIXED_NOW,
    )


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
def create_doctor(db_session, specialization):

    def _create_doctor(
        email="doctor@example.com",
        is_active=True,
        is_available=True,
    ):
        user = User(
            email=email,
            hashed_password=hash_password(TEST_PASSWORD),
            role=UserRole.DOCTOR,
            is_active=is_active,
        )

        db_session.add(user)
        db_session.flush()

        doctor = Doctor(
            user_id=user.id,
            specialization_id=specialization.id,
            first_name="James",
            last_name="Wilson",
            is_available=is_available,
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
def patient(db_session):
    user = User(
        email="patient@example.com",
        hashed_password=hash_password(TEST_PASSWORD),
        role=UserRole.PATIENT,
        is_active=True,
    )

    db_session.add(user)
    db_session.flush()

    patient = Patient(
        user_id=user.id,
        first_name="John",
        last_name="Smith",
    )

    db_session.add(patient)
    db_session.commit()
    db_session.refresh(patient)

    return patient


@pytest.fixture
def create_schedule(db_session):

    def _create_schedule(
        doctor,
        day_of_week=TEST_DATE.weekday(),
        start_time=time(9, 0),
        end_time=time(12, 0),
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


@pytest.fixture
def create_appointment(db_session, patient):

    def _create_appointment(
        doctor,
        start_time,
        end_time,
        status=AppointmentStatus.CONFIRMED,
        appointment_date=TEST_DATE,
    ):
        appointment = Appointment(
            doctor_id=doctor.id,
            patient_id=patient.id,
            start_time=datetime.combine(
                appointment_date,
                start_time,
                tzinfo=CLINIC_TZ,
            ),
            end_time=datetime.combine(
                appointment_date,
                end_time,
                tzinfo=CLINIC_TZ,
            ),
            status=status,
            reason="Test appointment",
        )

        db_session.add(appointment)
        db_session.commit()
        db_session.refresh(appointment)

        return appointment

    return _create_appointment


def availability_url(
    doctor_id,
    appointment_date=TEST_DATE,
):
    return (
        f"/doctors/{doctor_id}/availability"
        f"?date={appointment_date.isoformat()}"
    )


def get_slot_times(response):
    return [
        datetime.fromisoformat(
            slot["start_time"]
        ).strftime("%H:%M")
        for slot in response.json()["slots"]
    ]


# -----------------------------------------
# SLOT GENERATION
# -----------------------------------------

def test_generate_available_slots(
    client,
    doctor,
    schedule,
):
    response = client.get(
        availability_url(doctor.id)
    )

    assert response.status_code == 200

    data = response.json()

    assert data["doctor_id"] == doctor.id
    assert data["date"] == TEST_DATE.isoformat()
    assert data["is_available"] is True
    assert data["total_slots"] == 6
    assert data["available_slots"] == 6
    assert len(data["slots"]) == 6


def test_generated_slot_start_times(
    client,
    doctor,
    schedule,
):
    response = client.get(
        availability_url(doctor.id)
    )

    assert response.status_code == 200

    assert get_slot_times(response) == [
        "09:00",
        "09:30",
        "10:00",
        "10:30",
        "11:00",
        "11:30",
    ]


@pytest.mark.parametrize(
    "duration,expected_slots",
    [
        (15, 12),
        (30, 6),
        (45, 4),
        (60, 3),
        (90, 2),
        (120, 1),
    ],
)
def test_configurable_slot_duration(
    client,
    doctor,
    create_schedule,
    duration,
    expected_slots,
):
    create_schedule(
        doctor,
        slot_duration_minutes=duration,
    )

    response = client.get(
        availability_url(doctor.id)
    )

    assert response.status_code == 200

    data = response.json()

    assert data["slot_duration_minutes"] == duration
    assert data["total_slots"] == expected_slots
    assert data["available_slots"] == expected_slots

    for slot in data["slots"]:
        start = datetime.fromisoformat(
            slot["start_time"]
        )

        end = datetime.fromisoformat(
            slot["end_time"]
        )

        assert end - start == timedelta(
            minutes=duration
        )


def test_incomplete_final_slot_is_excluded(
    client,
    doctor,
    create_schedule,
):
    create_schedule(
        doctor,
        start_time=time(9, 0),
        end_time=time(10, 15),
        slot_duration_minutes=30,
    )

    response = client.get(
        availability_url(doctor.id)
    )

    assert response.status_code == 200
    assert response.json()["total_slots"] == 2

    assert get_slot_times(response) == [
        "09:00",
        "09:30",
    ]


def test_slots_are_returned_chronologically(
    client,
    doctor,
    schedule,
):
    response = client.get(
        availability_url(doctor.id)
    )

    assert response.status_code == 200

    slots = get_slot_times(response)

    assert slots == sorted(slots)


# -----------------------------------------
# APPOINTMENT OVERLAP
# -----------------------------------------

def test_booked_slot_is_excluded(
    client,
    doctor,
    schedule,
    create_appointment,
):
    create_appointment(
        doctor,
        start_time=time(10, 0),
        end_time=time(10, 30),
    )

    response = client.get(
        availability_url(doctor.id)
    )

    assert response.status_code == 200
    assert response.json()["total_slots"] == 6
    assert response.json()["available_slots"] == 5

    assert "10:00" not in get_slot_times(response)


def test_partial_overlap_blocks_multiple_slots(
    client,
    doctor,
    schedule,
    create_appointment,
):
    create_appointment(
        doctor,
        start_time=time(10, 15),
        end_time=time(11, 15),
    )

    response = client.get(
        availability_url(doctor.id)
    )

    assert response.status_code == 200

    assert get_slot_times(response) == [
        "09:00",
        "09:30",
        "11:30",
    ]


def test_appointment_covering_all_working_hours(
    client,
    doctor,
    schedule,
    create_appointment,
):
    create_appointment(
        doctor,
        start_time=time(9, 0),
        end_time=time(12, 0),
    )

    response = client.get(
        availability_url(doctor.id)
    )

    assert response.status_code == 200

    data = response.json()

    assert data["total_slots"] == 6
    assert data["available_slots"] == 0
    assert data["is_available"] is False
    assert data["slots"] == []


def test_adjacent_slots_remain_available(
    client,
    doctor,
    schedule,
    create_appointment,
):
    create_appointment(
        doctor,
        start_time=time(10, 0),
        end_time=time(10, 30),
    )

    response = client.get(
        availability_url(doctor.id)
    )

    assert response.status_code == 200

    slots = get_slot_times(response)

    assert "09:30" in slots
    assert "10:30" in slots
    assert "10:00" not in slots


def test_multiple_existing_appointments(
    client,
    doctor,
    schedule,
    create_appointment,
):
    create_appointment(
        doctor,
        start_time=time(9, 0),
        end_time=time(9, 30),
    )

    create_appointment(
        doctor,
        start_time=time(11, 0),
        end_time=time(11, 30),
    )

    response = client.get(
        availability_url(doctor.id)
    )

    assert response.status_code == 200

    assert get_slot_times(response) == [
        "09:30",
        "10:00",
        "10:30",
        "11:30",
    ]


def test_appointment_starts_before_working_hours(
    client,
    doctor,
    schedule,
    create_appointment,
):
    create_appointment(
        doctor,
        start_time=time(8, 30),
        end_time=time(9, 15),
    )

    response = client.get(
        availability_url(doctor.id)
    )

    assert response.status_code == 200
    assert "09:00" not in get_slot_times(response)
    assert response.json()["available_slots"] == 5


def test_appointment_ends_after_working_hours(
    client,
    doctor,
    schedule,
    create_appointment,
):
    create_appointment(
        doctor,
        start_time=time(11, 45),
        end_time=time(12, 30),
    )

    response = client.get(
        availability_url(doctor.id)
    )

    assert response.status_code == 200
    assert "11:30" not in get_slot_times(response)
    assert response.json()["available_slots"] == 5


def test_appointment_outside_working_hours(
    client,
    doctor,
    schedule,
    create_appointment,
):
    create_appointment(
        doctor,
        start_time=time(13, 0),
        end_time=time(14, 0),
    )

    response = client.get(
        availability_url(doctor.id)
    )

    assert response.status_code == 200
    assert response.json()["available_slots"] == 6


def test_other_doctor_appointment_does_not_block(
    client,
    doctor,
    schedule,
    create_doctor,
    create_appointment,
):
    other_doctor = create_doctor(
        email="other.doctor@example.com"
    )

    create_appointment(
        other_doctor,
        start_time=time(10, 0),
        end_time=time(10, 30),
    )

    response = client.get(
        availability_url(doctor.id)
    )

    assert response.status_code == 200
    assert response.json()["available_slots"] == 6


def test_appointment_on_different_date(
    client,
    doctor,
    schedule,
    create_appointment,
):
    create_appointment(
        doctor,
        start_time=time(10, 0),
        end_time=time(10, 30),
        appointment_date=TEST_DATE + timedelta(days=1),
    )

    response = client.get(
        availability_url(doctor.id)
    )

    assert response.status_code == 200
    assert response.json()["available_slots"] == 6


# -----------------------------------------
# APPOINTMENT STATUS
# -----------------------------------------

@pytest.mark.parametrize(
    "appointment_status,expected_available",
    [
        (AppointmentStatus.PENDING, 5),
        (AppointmentStatus.CONFIRMED, 5),
        (AppointmentStatus.COMPLETED, 5),
        (AppointmentStatus.CANCELLED, 6),
        (AppointmentStatus.NO_SHOW, 5),
    ],
)
def test_appointment_status_affects_availability(
    client,
    doctor,
    schedule,
    create_appointment,
    appointment_status,
    expected_available,
):
    create_appointment(
        doctor,
        start_time=time(10, 0),
        end_time=time(10, 30),
        status=appointment_status,
    )

    response = client.get(
        availability_url(doctor.id)
    )

    assert response.status_code == 200

    assert response.json()["available_slots"] == (
        expected_available
    )


def test_cancelled_appointment_releases_slot(
    client,
    doctor,
    schedule,
    create_appointment,
    db_session,
):
    appointment = create_appointment(
        doctor,
        start_time=time(10, 0),
        end_time=time(10, 30),
    )

    before = client.get(
        availability_url(doctor.id)
    )

    assert before.status_code == 200
    assert "10:00" not in get_slot_times(before)

    appointment.status = AppointmentStatus.CANCELLED

    db_session.commit()

    after = client.get(
        availability_url(doctor.id)
    )

    assert after.status_code == 200
    assert "10:00" in get_slot_times(after)
    assert after.json()["available_slots"] == 6


# -----------------------------------------
# DOCTOR AND SCHEDULE AVAILABILITY
# -----------------------------------------

def test_doctor_without_schedule(
    client,
    doctor,
):
    response = client.get(
        availability_url(doctor.id)
    )

    assert response.status_code == 200
    assert response.json()["is_available"] is False
    assert response.json()["slots"] == []


def test_doctor_not_working_on_selected_day(
    client,
    doctor,
    create_schedule,
):
    create_schedule(
        doctor,
        day_of_week=(TEST_DATE.weekday() + 1) % 7,
    )

    response = client.get(
        availability_url(doctor.id)
    )

    assert response.status_code == 200
    assert response.json()["available_slots"] == 0


def test_inactive_schedule_returns_no_slots(
    client,
    doctor,
    create_schedule,
):
    create_schedule(
        doctor,
        is_active=False,
    )

    response = client.get(
        availability_url(doctor.id)
    )

    assert response.status_code == 200
    assert response.json()["is_available"] is False
    assert response.json()["slots"] == []


def test_unavailable_doctor_returns_no_slots(
    client,
    create_doctor,
    create_schedule,
):
    doctor = create_doctor(
        is_available=False
    )

    create_schedule(doctor)

    response = client.get(
        availability_url(doctor.id)
    )

    assert response.status_code == 200
    assert response.json()["is_available"] is False
    assert response.json()["available_slots"] == 0


def test_inactive_doctor_returns_not_found(
    client,
    create_doctor,
):
    doctor = create_doctor(
        is_active=False
    )

    response = client.get(
        availability_url(doctor.id)
    )

    assert response.status_code == 404


def test_nonexistent_doctor(
    client,
):
    response = client.get(
        availability_url(999999)
    )

    assert response.status_code == 404


# -----------------------------------------
# TIMEZONE HANDLING
# -----------------------------------------

@pytest.mark.parametrize(
    "selected_date,expected_offset",
    [
        (date(2030, 1, 7), 1),
        (date(2030, 7, 1), 2),
    ],
)
def test_timezone_offset(
    client,
    doctor,
    create_schedule,
    selected_date,
    expected_offset,
):
    create_schedule(
        doctor,
        day_of_week=selected_date.weekday(),
    )

    response = client.get(
        availability_url(
            doctor.id,
            selected_date,
        )
    )

    assert response.status_code == 200

    data = response.json()

    assert data["timezone"] == "Europe/Belgrade"

    first_slot = datetime.fromisoformat(
        data["slots"][0]["start_time"]
    )

    assert first_slot.hour == 9

    assert first_slot.utcoffset() == timedelta(
        hours=expected_offset
    )


def test_all_slots_are_timezone_aware(
    client,
    doctor,
    schedule,
):
    response = client.get(
        availability_url(doctor.id)
    )

    assert response.status_code == 200

    for slot in response.json()["slots"]:
        start = datetime.fromisoformat(
            slot["start_time"]
        )

        end = datetime.fromisoformat(
            slot["end_time"]
        )

        assert start.utcoffset() is not None
        assert end.utcoffset() is not None
        assert end > start
