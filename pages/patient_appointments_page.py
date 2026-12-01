from selenium.common.exceptions import TimeoutException
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait

from config import Config
from pages.base_page import BasePage
from pages.login_page import LoginPage
from utils.logger import get_logger

log = get_logger(__name__)


class PatientAppointmentsPage(BasePage):
    PATH = "/appointments/patient"

    def __init__(self, driver):
        super().__init__(driver)
        self.rows = (By.CSS_SELECTOR, "button.pd-appt-row")

    def open(self):
        """Opens the page directly. A fresh page load may show the consent popup again."""
        self.driver.get(f"{Config.BASE_URL}{self.PATH}")
        LoginPage(self.driver).accept_consent_popup(timeout=3)

    def row_texts(self):
        return [r.text.replace("\n", " | ") for r in self.driver.find_elements(*self.rows)]

    def has_appointment(self, month, day, time_text, timeout=10):
        """True if a row showing this month, day and time exists (waits for the list to load)."""
        row = (
            By.XPATH,
            f"//button[contains(@class, 'pd-appt-row') and contains(., '{month}') "
            f"and contains(., '{day}') and contains(., '{time_text}')]",
        )
        try:
            WebDriverWait(self.driver, timeout).until(lambda d: d.find_elements(*row))
            return True
        except TimeoutException:
            log.warning(
                "Appointment %s %s %s not found. Rows: %s", month, day, time_text, self.row_texts()
            )
            return False
