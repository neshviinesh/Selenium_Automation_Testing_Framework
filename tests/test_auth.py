import pytest

from config import Config
from pages.doctor_dashboard_page import DoctorDashboardPage
from pages.login_page import LoginPage

pytestmark = pytest.mark.regression

INVALID_CREDENTIALS_MSG = "Invalid login credentials"


@pytest.mark.smoke
def test_invalid_login_shows_error(driver):
    """Negative: wrong credentials show the app's error message and do not authenticate."""
    login_page = LoginPage(driver)
    login_page.load()
    login_page.login("wronguser@example.com", "wrongpassword123")

    assert login_page.get_error_message() == INVALID_CREDENTIALS_MSG
    assert login_page.is_still_on_login()


@pytest.mark.smoke
def test_valid_doctor_login_loads_dashboard(driver):
    """Positive: valid doctor credentials land on the doctor dashboard."""
    login_page = LoginPage(driver)
    login_page.load()
    login_page.login(Config.DOCTOR_EMAIL, Config.DOCTOR_PASSWORD)
    login_page.accept_consent_popup()

    assert DoctorDashboardPage(driver).is_dashboard_loaded(), "Dashboard failed to load after login"
    assert not login_page.is_still_on_login()
