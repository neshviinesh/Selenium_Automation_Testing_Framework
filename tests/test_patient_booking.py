from datetime import timedelta

import pytest

from config import Config
from pages.calendar_page import CalendarPage
from pages.doctor_profile_page import DoctorProfilePage
from pages.doctors_list_page import DoctorsListPage
from pages.patient_appointments_page import PatientAppointmentsPage
from pages.patient_dashboard_page import PatientDashboardPage
from utils.assertions import assert_not_error_toast
from utils.dates import month_abbr, next_weekday

pytestmark = pytest.mark.regression

MONDAY = 0  # the doctor schedule test enables Monday 09:00-17:00 in 30 min slots
WEEKS_TO_TRY = 4


def test_patient_booking_flow(patient_session):
    """Patient books the first free Monday slot, and the appointment then appears in
    'My Appointments'.

    Depends on the doctor having Monday availability (see test_doctor_schedule) and on the doctor's
    display name in Config.DOCTOR_DISPLAY_NAME. Picks the first *free* slot (not a fixed time), so it
    can be re-run: slots booked by earlier runs are skipped.
    """
    dashboard = PatientDashboardPage(patient_session)
    assert dashboard.is_dashboard_loaded(), "Patient dashboard did not load"
    dashboard.go_to_booking()

    doctors = DoctorsListPage(patient_session)
    assert doctors.is_page_loaded(), "Doctors list page did not load"
    doctors.click_book_doctor(Config.DOCTOR_DISPLAY_NAME)

    profile = DoctorProfilePage(patient_session)
    assert profile.is_page_loaded(), "Doctor profile page did not load"
    profile.click_book_appointment()

    calendar = CalendarPage(patient_session)
    assert calendar.is_page_loaded(), "Calendar page did not load"

    # Find the first upcoming Monday that still has a free slot (always a future date)
    booked_date = booked_slot = None
    for week in range(WEEKS_TO_TRY):
        candidate = next_weekday(MONDAY) + timedelta(weeks=week)
        calendar.enter_date(candidate.isoformat())
        slots = calendar.available_slots(timeout=10 if week == 0 else 5)
        if slots:
            booked_date, booked_slot = candidate, slots[0]
            break
    assert booked_slot, f"No free Monday slot found in the next {WEEKS_TO_TRY} weeks"

    calendar.select_time_slot(booked_slot)
    toast = calendar.confirm_booking()
    assert_not_error_toast(toast, "booking")

    # Real proof: the new appointment is listed under My Appointments
    appointments = PatientAppointmentsPage(patient_session)
    appointments.open()
    month, day = month_abbr(booked_date), booked_date.day
    assert appointments.has_appointment(month, day, booked_slot), (
        f"Booked {month} {day} {booked_slot} but it is not listed. Rows: {appointments.row_texts()}"
    )
