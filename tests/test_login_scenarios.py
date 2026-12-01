import pytest

from config import Config
from pages.login_page import LoginPage

pytestmark = [pytest.mark.regression, pytest.mark.smoke]  # read-only: safe on every push

INVALID_CREDENTIALS_MSG = "Invalid login credentials"


@pytest.mark.parametrize(
    "email, password",
    [
        pytest.param("fake@doctor.com", "Password123!", id="wrong-email"),
        pytest.param(Config.DOCTOR_EMAIL, "wrongpass", id="wrong-password"),
    ],
)
def test_wrong_credentials_rejected(driver, email, password):
    """Server-side rejection: the app shows its error and stays on /login."""
    login_page = LoginPage(driver)
    login_page.load()
    login_page.login(email, password)

    assert login_page.get_error_message() == INVALID_CREDENTIALS_MSG
    assert login_page.is_still_on_login()


@pytest.mark.parametrize(
    "email, password, empty_field",
    [
        pytest.param("", "Password123!", "email", id="empty-email"),
        pytest.param(Config.DOCTOR_EMAIL, "", "password", id="empty-password"),
    ],
)
def test_empty_field_blocked(driver, email, password, empty_field):
    """Client-side validation: an empty required field blocks submission.

    The app relies on the browser's native validation, which has no DOM element, so we read
    the field's `validationMessage` instead of matching error text.
    """
    login_page = LoginPage(driver)
    login_page.load()
    login_page.login(email, password)

    locator = login_page.email_input if empty_field == "email" else login_page.password_input
    feedback = login_page.get_field_feedback(locator) or login_page.get_error_message()

    assert feedback, f"No validation feedback shown for empty {empty_field}"
    assert login_page.is_still_on_login()


@pytest.mark.parametrize(
    "password",
    [
        pytest.param("' OR '1'='1", id="sql-injection-style"),
        pytest.param("<script>alert(1)</script>", id="script-tag"),
        pytest.param("pässwörd-密码-🔒", id="unicode"),
    ],
)
def test_hostile_password_is_rejected_safely(driver, password):
    """Unusual password input is rejected with the normal error - no crash, no login."""
    login_page = LoginPage(driver)
    login_page.load()
    login_page.login(Config.DOCTOR_EMAIL, password)

    assert login_page.get_error_message() == INVALID_CREDENTIALS_MSG
    assert login_page.is_still_on_login()


def test_malformed_email_blocked(driver):
    """Client-side validation: text that is not an email address cannot be submitted."""
    login_page = LoginPage(driver)
    login_page.load()
    login_page.login("not-an-email", "Password123!")

    assert login_page.get_field_feedback(login_page.email_input), (
        "No validation for malformed email"
    )
    assert login_page.is_still_on_login()
