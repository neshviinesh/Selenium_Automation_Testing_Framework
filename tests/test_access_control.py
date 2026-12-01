import pytest
from selenium.common.exceptions import TimeoutException
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

from config import Config
from pages.availability_page import AvailabilityPage
from pages.login_page import LoginPage

PROTECTED_PAGES = [
    "/doctor/availability",
    "/profile/doctor",
    "/profile/patient",
    "/appointments/patient",
]


@pytest.mark.smoke
@pytest.mark.regression
@pytest.mark.parametrize("path", PROTECTED_PAGES)
def test_logged_out_user_is_redirected_to_login(driver, path):
    """Security: private pages are not reachable without logging in."""
    driver.get(f"{Config.BASE_URL}{path}")
    try:
        WebDriverWait(driver, 10).until(EC.url_contains("/login"))
    except TimeoutException:
        raise AssertionError(
            f"Logged-out visit to {path} was not redirected to /login. URL={driver.current_url}"
        ) from None


@pytest.mark.regression
def test_patient_cannot_use_doctor_availability_page(patient_session):
    """Security (role isolation): a patient who opens a doctor-only URL does not get the page."""
    patient_session.get(f"{Config.BASE_URL}/doctor/availability")
    LoginPage(patient_session).accept_consent_popup(timeout=3)

    availability = AvailabilityPage(patient_session)
    assert not availability.is_save_button_visible(timeout=5), (
        f"Patient can see the doctor's availability editor. URL={patient_session.current_url}"
    )
