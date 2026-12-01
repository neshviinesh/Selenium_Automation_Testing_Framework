import pytest
from selenium.webdriver.common.by import By

from pages.base_page import BasePage
from pages.doctor_dashboard_page import DoctorDashboardPage
from pages.patient_dashboard_page import PatientDashboardPage

pytestmark = pytest.mark.regression

PATIENT_LINKS = [
    pytest.param((By.CSS_SELECTOR, "a[href='/doctors']"), "/doctors", id="find-a-doctor"),
    pytest.param(
        (By.CSS_SELECTOR, "a[href='/profile/patient']"), "/profile/patient", id="my-profile"
    ),
    pytest.param(
        (By.CSS_SELECTOR, "a.pd-nav-item[href*='/appointments']"),
        "/appointments",
        id="my-appointments",
    ),
]

DOCTOR_LINKS = [
    pytest.param(
        (By.CSS_SELECTOR, "a[href='/doctor/availability']"),
        "/doctor/availability",
        id="availability",
    ),
    pytest.param(
        (By.CSS_SELECTOR, "a[href='/profile/doctor']"), "/profile/doctor", id="my-profile"
    ),
    pytest.param(
        (By.CSS_SELECTOR, "a.pd-nav-item[href*='/appointments']"),
        "/appointments",
        id="appointments",
    ),
]


@pytest.mark.parametrize("locator, url_part", PATIENT_LINKS)
def test_patient_navigation_links(patient_session, locator, url_part):
    """Every main navigation link on the patient dashboard opens the right page."""
    assert PatientDashboardPage(patient_session).is_dashboard_loaded(), "Dashboard did not load"
    BasePage(patient_session).click_and_wait_for_url(locator, url_part)
    assert url_part in patient_session.current_url


@pytest.mark.parametrize("locator, url_part", DOCTOR_LINKS)
def test_doctor_navigation_links(doctor_session, locator, url_part):
    """Every main navigation link on the doctor dashboard opens the right page."""
    assert DoctorDashboardPage(doctor_session).is_dashboard_loaded(), "Dashboard did not load"
    BasePage(doctor_session).click_and_wait_for_url(locator, url_part)
    assert url_part in doctor_session.current_url
