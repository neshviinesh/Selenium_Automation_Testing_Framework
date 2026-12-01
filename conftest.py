import re
from pathlib import Path

import pytest
from pytest_html import extras
from selenium import webdriver
from selenium.webdriver.chrome.options import Options

from config import Config
from pages.login_page import LoginPage
from utils.logger import get_logger

log = get_logger("conftest")

PROJECT_ROOT = Path(__file__).parent
REPORTS_DIR = PROJECT_ROOT / "reports"
SCREENSHOT_DIR = REPORTS_DIR / "screenshots"


@pytest.hookimpl(tryfirst=True)
def pytest_configure(config):
    """Always write reports next to the project, whatever directory pytest is started from
    (PyCharm often starts it inside tests/)."""
    if config.getoption("htmlpath", None):
        config.option.htmlpath = str(REPORTS_DIR / "report.html")
    if getattr(config.option, "xmlpath", None):
        config.option.xmlpath = str(REPORTS_DIR / "junit.xml")


# Browser setup


def _get_chrome_options():
    """Central place for all browser configuration."""
    options = Options()
    options.add_argument("--disable-notifications")
    options.add_argument(f"--window-size={Config.WINDOW_SIZE}")

    if Config.HEADLESS:
        options.add_argument("--headless=new")
        # needed in Linux containers / CI runners
        options.add_argument("--no-sandbox")
        options.add_argument("--disable-dev-shm-usage")
    else:
        options.add_argument("--start-maximized")

    # for WebRTC - bypasses camera/mic prompts by injecting fake stream
    options.add_argument("--use-fake-ui-for-media-stream")
    options.add_argument("--use-fake-device-for-media-stream")

    # lets us read browser console errors when a test fails
    options.set_capability("goog:loggingPrefs", {"browser": "ALL"})
    return options


def _build_driver():
    driver = webdriver.Chrome(options=_get_chrome_options())
    driver.execute_cdp_cmd("Emulation.setTimezoneOverride", {"timezoneId": Config.TIMEZONE})
    if Config.IMPLICIT_WAIT:
        driver.implicitly_wait(Config.IMPLICIT_WAIT)
    driver.set_page_load_timeout(Config.PAGE_LOAD_TIMEOUT)
    return driver


@pytest.fixture(scope="function")
def driver():
    """Standard fixture for single-browser tests."""
    log.info("Starting Chrome (headless=%s)", Config.HEADLESS)
    driver = _build_driver()
    try:
        yield driver
    finally:
        driver.quit()
        log.info("Chrome closed")


@pytest.fixture(scope="function")
def dual_driver():
    """Two independent Chrome instances (doctor + patient) for the WebRTC test.

    try/finally guarantees that if the second browser fails to start, the first is still closed.
    """
    drivers = {}
    try:
        log.info("Starting doctor browser")
        drivers["doctor"] = _build_driver()
        log.info("Starting patient browser")
        drivers["patient"] = _build_driver()
        yield drivers
    finally:
        for role, browser in drivers.items():
            try:
                browser.quit()
            except Exception as exc:  # a dead browser must not hide the real test result
                log.warning("Could not close %s browser: %s", role, exc)


def _login(driver, email, password):
    login_page = LoginPage(driver)
    login_page.load()
    login_page.login(email, password)
    login_page.accept_consent_popup()


@pytest.fixture
def patient_session(driver):
    """Browser already logged in as the patient (consent popup accepted)."""
    log.info("Logging in as patient")
    _login(driver, Config.PATIENT_EMAIL, Config.PATIENT_PASSWORD)
    return driver


@pytest.fixture
def doctor_session(driver):
    """Browser already logged in as the doctor (consent popup accepted)."""
    log.info("Logging in as doctor")
    _login(driver, Config.DOCTOR_EMAIL, Config.DOCTOR_PASSWORD)
    return driver


# Failure evidence: screenshot (embedded + saved as file), page URL and browser console log


def _safe_name(text: str) -> str:
    return re.sub(r"[^A-Za-z0-9_.-]+", "_", text)


def _collect_evidence(driver, label, item, phase):
    """Returns a list of pytest-html extras for one browser. Never raises."""
    collected = []
    try:
        collected.append(extras.url(driver.current_url, f"{label}: URL"))

        SCREENSHOT_DIR.mkdir(parents=True, exist_ok=True)
        file_name = f"{_safe_name(item.nodeid)}__{phase}__{_safe_name(label)}.png"
        driver.save_screenshot(str(SCREENSHOT_DIR / file_name))
        collected.append(extras.image(driver.get_screenshot_as_base64(), f"{label}: screenshot"))

        entries = driver.get_log("browser")
        if entries:
            text = "\n".join(f"[{e['level']}] {e['message']}" for e in entries[-50:])
            collected.append(extras.text(text, f"{label}: browser console"))
    except Exception as exc:  # the browser may already be gone; evidence is best-effort
        log.warning("Could not collect evidence for %s: %s", label, exc)
    return collected


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    """On failure (in setup OR in the test body) attach evidence to the HTML report."""
    outcome = yield
    report = outcome.get_result()

    failed = report.failed or hasattr(report, "wasxfail")  # wasxfail: the intentional demo
    if report.when not in ("setup", "call") or not failed:
        return

    evidence = list(getattr(report, "extras", []))

    driver = item.funcargs.get("driver")
    if driver:
        evidence += _collect_evidence(driver, "Browser", item, report.when)

    dual = item.funcargs.get("dual_driver")
    if dual:
        for role, browser in dual.items():
            evidence += _collect_evidence(browser, role.capitalize(), item, report.when)

    report.extras = evidence
