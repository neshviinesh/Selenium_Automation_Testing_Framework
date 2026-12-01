import pytest

from config import Config
from pages.doctors_list_page import DoctorsListPage
from pages.patient_dashboard_page import PatientDashboardPage

pytestmark = pytest.mark.regression


def test_doctors_list_shows_doctor_with_book_button(patient_session):
    """The doctors page lists the expected doctor, and every listed doctor can be booked."""
    dashboard = PatientDashboardPage(patient_session)
    assert dashboard.is_dashboard_loaded(), "Patient dashboard did not load"
    dashboard.go_to_booking()

    doctors = DoctorsListPage(patient_session)
    assert doctors.is_page_loaded(), "Doctors list page did not load"

    names = doctors.get_doctor_names()
    assert Config.DOCTOR_DISPLAY_NAME in names, (
        f"{Config.DOCTOR_DISPLAY_NAME!r} not listed: {names}"
    )
    assert all(names), f"A doctor card has an empty name: {names}"
    assert doctors.count_book_buttons() == len(names), "Not every doctor card has a Book button"
