import re

from selenium.common.exceptions import TimeoutException
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

from pages.base_page import BasePage
from utils.logger import get_logger

log = get_logger(__name__)


class CalendarPage(BasePage):
    def __init__(self, driver):
        super().__init__(driver)

        # LOCATORS
        self.date_input = (By.CSS_SELECTOR, "input[type='date'].pd-input")
        self.any_slot = (By.CSS_SELECTOR, "button.pd-slot")
        self.confirm_btn = (
            By.XPATH,
            "//button[contains(@class, 'pd-btn-primary') and contains(normalize-space(.), 'Confirm Booking')]",
        )

    def is_page_loaded(self):
        try:
            self.wait_for_element(self.date_input, timeout=10)
            return True
        except TimeoutException:
            return False

    def enter_date(self, date_string):
        """
        React State Injection: Bypasses the native Chrome popup entirely.
        """
        element = self.wait_for_element(self.date_input)

        react_injection = """
            let input = arguments[0];
            let value = arguments[1];
            let nativeSetter = Object.getOwnPropertyDescriptor(window.HTMLInputElement.prototype, 'value').set;
            nativeSetter.call(input, value);
            input.dispatchEvent(new Event('input', { bubbles: true }));
            input.dispatchEvent(new Event('change', { bubbles: true }));
        """

        self.driver.execute_script(react_injection, element, date_string)
        log.info("Date entered: %s", date_string)

    def available_slots(self, timeout=10):
        """Texts of the bookable (enabled) time slots for the chosen date; [] if none appear."""
        try:
            self.wait_for_element(self.any_slot, timeout=timeout)
        except TimeoutException:
            return []
        slots = []
        for button in self.driver.find_elements(*self.any_slot):
            if not button.is_enabled():
                continue
            text = " ".join(button.text.split())  # collapse newlines/extra spaces
            match = re.search(r"\d{1,2}:\d{2}\s?[AP]M", text, re.IGNORECASE)
            if match:
                slots.append(match.group(0))
            elif text:
                slots.append(text)
        return slots

    def select_time_slot(self, time_text):
        slot_xpath = (
            By.XPATH,
            f"//button[contains(@class, 'pd-slot') and contains(normalize-space(.), '{time_text}')]",
        )
        element = self.wait.until(EC.element_to_be_clickable(slot_xpath))
        self.driver.execute_script("arguments[0].click();", element)
        log.info("Time slot selected: %s", time_text)

    def confirm_booking(self):
        """Clicks Confirm Booking and returns the app's confirmation (toast text, or the new URL
        if the app redirects instead)."""
        try:
            btn = self.wait.until(EC.presence_of_element_located(self.confirm_btn))
        except TimeoutException:
            buttons = [
                b.text for b in self.driver.find_elements(By.TAG_NAME, "button") if b.text.strip()
            ]
            raise AssertionError(f"Confirm button not found. Buttons on page: {buttons}") from None

        self.driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", btn)
        if not btn.is_enabled():
            raise AssertionError(
                "Confirm button is disabled - the time slot was probably not registered"
            )

        old_url = self.driver.current_url
        self.driver.execute_script("arguments[0].click();", btn)

        try:
            return self.wait_for_toast(timeout=5)
        except TimeoutException:
            # no toast: the app may redirect after a successful booking instead
            try:
                WebDriverWait(self.driver, 5).until(lambda d: d.current_url != old_url)
                return f"redirected to {self.driver.current_url}"
            except TimeoutException:
                raise AssertionError(
                    f"Clicked Confirm Booking but nothing happened (no toast, no redirect). "
                    f"URL={self.driver.current_url}"
                ) from None
