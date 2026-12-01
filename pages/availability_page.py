from selenium.common.exceptions import TimeoutException
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

from pages.base_page import BasePage
from utils.logger import get_logger

log = get_logger(__name__)

DAYS = ("Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday")


class AvailabilityPage(BasePage):
    def __init__(self, driver):
        super().__init__(driver)

        self.page_subtitle = (By.CSS_SELECTOR, "p.pd-page-sub")
        self.save_button = (By.CSS_SELECTOR, "button.pd-save-btn")

    # ---- locators for one weekday row ------------------------------------------------
    @staticmethod
    def _row(day):
        return (
            f"//*[contains(text(), '{day}')]/ancestor::*[contains(@class, 'flex') or "
            "contains(@class, 'row') or contains(@class, 'grid') or contains(@class, 'container')][1]"
        )

    def _label(self, day):
        return (By.XPATH, f"//*[contains(text(), '{day}')]")

    def _toggle(self, day):
        return (By.XPATH, f"{self._row(day)}//span[@class='pd-toggle-slider']")

    def _start(self, day):
        return (By.XPATH, f"({self._row(day)}//input[@type='time'])[1]")

    def _end(self, day):
        return (By.XPATH, f"({self._row(day)}//input[@type='time'])[2]")

    def _duration(self, day):
        return (By.XPATH, f"{self._row(day)}//select[contains(@class, 'pd-ctrl-select')]")

    # ---- actions ---------------------------------------------------------------------
    def is_page_loaded(self):
        return self.is_element_displayed(self.page_subtitle)

    def is_day_enabled(self, day, timeout=2):
        """A day is ON when its time inputs are shown. Waits for the row to render first."""
        self.wait_for_element(self._label(day))
        return self.is_element_displayed(self._start(day), timeout=timeout)

    def enable_day(self, day):
        """Turns the day ON if it is off."""
        if self.is_day_enabled(day):
            return
        self.click_element(self._toggle(day))
        self.wait_for_element(self._start(day))
        log.info("%s switched ON", day)

    def disable_day(self, day):
        """Turns the day OFF if it is on."""
        if not self.is_day_enabled(day):
            return
        self.click_element(self._toggle(day))
        try:
            WebDriverWait(self.driver, 5).until(
                EC.invisibility_of_element_located(self._start(day))
            )
        except TimeoutException:
            raise AssertionError(
                f"{day} still shows its time inputs after switching it off"
            ) from None
        log.info("%s switched OFF", day)

    def update_times(self, day, start_time, end_time, duration_text):
        self.enter_text(self._start(day), start_time)
        self.enter_text(self._end(day), end_time)
        self.select_html_dropdown(self._duration(day), duration_text)

    def save_schedule(self):
        """Clicks save and returns the toast text shown by the app."""
        self.click_element(self.save_button)
        return self.wait_for_toast()

    def get_saved(self, day):
        """Values shown for a day (HTML time inputs report 24h 'HH:MM'). Day must be ON."""
        return {
            "start": self.get_value(self._start(day)),
            "end": self.get_value(self._end(day)),
            "duration": self.get_selected_option_text(self._duration(day)),
        }

    def is_save_button_visible(self, timeout=5):
        return self.is_element_displayed(self.save_button, timeout=timeout)
