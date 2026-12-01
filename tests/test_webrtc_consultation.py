import pytest
from selenium.common.exceptions import TimeoutException
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

from config import Config
from pages.login_page import LoginPage
from utils.logger import get_logger

pytestmark = [pytest.mark.regression, pytest.mark.webrtc]

log = get_logger(__name__)


def _click_when_ready(driver, xpath, timeout=10):
    """Wait until clickable, then JS-click (React overlays often intercept native clicks)."""
    element = WebDriverWait(driver, timeout).until(EC.element_to_be_clickable((By.XPATH, xpath)))
    driver.execute_script("arguments[0].click();", element)


def _go_to_appointments(driver):
    """Click 'My Appointments' and confirm navigation happened; retry if the click was swallowed
    by a React re-render."""
    nav = (By.CSS_SELECTOR, "a.pd-nav-item[href*='/appointments']")
    for _ in range(3):
        link = WebDriverWait(driver, 10).until(EC.element_to_be_clickable(nav))
        driver.execute_script("arguments[0].click();", link)
        try:
            WebDriverWait(driver, 5).until(EC.url_contains("/appointments"))
            return
        except TimeoutException:
            continue
    raise AssertionError(f"Could not open Appointments page. URL={driver.current_url}") from None


def _remote_video_playing(driver):
    """True when any <video> has data for the current frame (readyState 4 = HAVE_ENOUGH_DATA)."""
    return any(
        driver.execute_script("return arguments[0].readyState;", v) == 4
        for v in driver.find_elements(By.TAG_NAME, "video")
    )


def test_webrtc_video_consultation_flow(dual_driver):
    """Doctor starts a consultation, patient joins, and the patient receives the doctor's video.

    Needs a pre-seeded Online appointment (see APPT_* in .env).
    """
    doctor, patient = dual_driver["doctor"], dual_driver["patient"]
    month, day, time_text = Config.APPT_MONTH, Config.APPT_DAY, Config.APPT_TIME

    log.info("Phase 1: doctor starts the call (appointment %s %s %s)", month, day, time_text)
    doc_login = LoginPage(doctor)
    doc_login.load()
    doc_login.login(Config.DOCTOR_EMAIL, Config.DOCTOR_PASSWORD)
    doc_login.accept_consent_popup()

    _go_to_appointments(doctor)
    _click_when_ready(
        doctor,
        f"//div[contains(@class, 'pd-appt-meta') and contains(., '{month} {day}') "
        f"and contains(., '{time_text}') and contains(., 'Online')]",
    )
    _click_when_ready(doctor, "//a[contains(@class, 'tele-btn') and contains(., 'Enter Lobby')]")
    _click_when_ready(
        doctor, "//a[contains(@class, 'tele-btn-alt') and contains(., 'Enter Call Room')]"
    )
    _click_when_ready(
        doctor, "//button[contains(@class, 'pd-btn-success') and contains(., 'Start Call')]"
    )

    # Doctor's own (fake) camera feed must be rendering before the patient joins
    WebDriverWait(doctor, 10).until(EC.presence_of_element_located((By.TAG_NAME, "video")))

    log.info("Phase 2: patient joins")
    pat_login = LoginPage(patient)
    pat_login.load()
    pat_login.login(Config.PATIENT_EMAIL, Config.PATIENT_PASSWORD)
    pat_login.accept_consent_popup()

    _go_to_appointments(patient)
    patient_row_xpath = (
        f"//button[contains(@class, 'pd-appt-row') and contains(., '{day}') "
        f"and contains(., '{month}') and contains(., '{time_text}') and contains(., 'Online')]"
    )
    try:
        _click_when_ready(patient, patient_row_xpath)
    except TimeoutException:
        rows = [
            r.text.replace("\n", " | ")
            for r in patient.find_elements(By.CSS_SELECTOR, "button.pd-appt-row")
        ]
        raise AssertionError(
            f"Patient cannot see the appointment. URL={patient.current_url}. Rows shown: {rows}"
        ) from None

    _click_when_ready(
        patient, "//a[contains(@class, 'tele-btn') and contains(., 'Enter Waiting Room')]"
    )
    _click_when_ready(
        patient, "//a[contains(@class, 'tele-btn-alt') and contains(., 'Enter Call Room')]"
    )
    _click_when_ready(
        patient, "//button[contains(@class, 'pd-btn-success') and contains(., 'Join Call')]"
    )

    # Phase 3: wait (up to 20s) for the peer connection to deliver video - no fixed sleep
    log.info("Phase 3: waiting for remote video")
    try:
        WebDriverWait(patient, 20).until(_remote_video_playing)
    except TimeoutException:
        raise AssertionError(
            "WebRTC signaling failed or remote video frames are not rendering"
        ) from None

    log.info("Remote video is playing - doctor leaves the call")
    # Phase 4: teardown - doctor leaves the call
    _click_when_ready(
        doctor, "//button[contains(@class, 'pd-btn-danger-ghost') and contains(., 'Leave Call')]"
    )
