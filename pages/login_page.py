from selenium.common.exceptions import TimeoutException
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

from config import Config
from pages.base_page import BasePage
from utils.logger import get_logger

log = get_logger(__name__)


class LoginPage(BasePage):
    def __init__(self, driver):
        super().__init__(driver)  # no navigation here - call load() explicitly

        self.email_input = (By.CSS_SELECTOR, "input[type='email']")
        self.password_input = (By.CSS_SELECTOR, "input[type='password']")
        self.login_button = (By.CSS_SELECTOR, "button[type='submit']")
        self.error_message = (By.CSS_SELECTOR, "div.r-error")
        self.modal_overlay = (By.CSS_SELECTOR, "div.pd-modal-overlay")
        self.popup_ok_button = (By.CSS_SELECTOR, "div.pd-modal-overlay button.pd-btn-submit")

    def load(self):
        self.driver.get(f"{Config.BASE_URL}/login")

    def login(self, email, password):
        self.enter_text(self.email_input, email)
        self.enter_text(self.password_input, password)
        self.click_element(self.login_button)

    def accept_consent_popup(self, timeout=10):
        """Dismisses the 'Notice & Terms of Use' popup shown after login.

        `timeout` = how long to wait for the popup to appear (use a small value when the popup
        is only *possible*, e.g. after a page reload).
        """
        if not self.is_element_displayed(self.modal_overlay, timeout=timeout):
            log.info("No consent popup shown")
            return
        log.info("Consent popup shown - accepting")

        for _ in range(3):
            try:
                self.wait_for_element(self.popup_ok_button, timeout=5)
            except TimeoutException:
                break
            # JS click fires the button's own click handler directly
            self.js_click(self.popup_ok_button)
            try:
                WebDriverWait(self.driver, 5).until(
                    EC.invisibility_of_element_located(self.modal_overlay)
                )
                log.info("Consent popup closed")
                return
            except TimeoutException:
                continue

        info = self.driver.execute_script(
            """
            const o = document.querySelectorAll('.pd-modal-overlay');
            const b = o.length ? o[0].querySelector('button.pd-btn-submit') : null;
            return {overlays: o.length, buttonFound: !!b, buttonDisabled: b ? b.disabled : null,
                    url: location.href};
            """
        )
        raise AssertionError(f"Popup still blocking after 3 clicks. State: {info}")

    def get_error_message(self):
        if self.is_element_displayed(self.error_message, timeout=5):
            return self.get_element_text(self.error_message)
        return None

    def is_still_on_login(self):
        return "/login" in self.driver.current_url

    def get_field_feedback(self, locator):
        """Returns the browser's native validation message for a field (e.g. 'Please fill out
        this field.') - works for HTML5 `required` validation, which has no DOM element."""
        element = self.wait_for_element(locator)
        return self.driver.execute_script("return arguments[0].validationMessage;", element)
