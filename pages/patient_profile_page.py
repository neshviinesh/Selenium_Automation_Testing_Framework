from selenium.common.exceptions import TimeoutException
from selenium.webdriver.common.by import By

from pages.base_page import BasePage
from utils.logger import get_logger

log = get_logger(__name__)


class PatientProfilePage(BasePage):
    def __init__(self, driver):
        super().__init__(driver)

        self.name_input = (By.XPATH, "//input[@placeholder='Ahmad bin Abdullah']")
        self.age_input = (By.XPATH, "//input[@placeholder='e.g. 32']")
        self.save_btn = (
            By.XPATH,
            "//button[contains(@class, 'pd-btn-save') and contains(., 'Save Profile')]",
        )

    def is_page_loaded(self):
        try:
            self.wait_for_element(self.name_input, timeout=10)
            return True
        except TimeoutException:
            return False

    def update_profile(self, new_name, new_age):
        """Fills the fields, clicks save and waits until the save request has really finished.

        The age is set as a whole value because typing it key by key is blocked by BUG-001
        (see docs/defects/BUG-001.md)."""
        self.clear_and_type(self.name_input, new_name)
        self.set_react_value(self.age_input, new_age)
        shown = self.get_value(self.age_input)
        assert shown == str(new_age), f"Age field shows {shown!r} after setting {new_age!r}"

        self.start_request_tracking()
        self.js_click(self.save_btn)
        self.wait_for_requests_done()
        self.wait_for_element(self.name_input)

    def type_age_with_keyboard(self, age):
        """Types the age like a real user and returns what the field shows afterwards."""
        self.select_all_and_type(self.age_input, str(age))
        return self.get_value(self.age_input)

    def get_saved_values(self):
        return {
            "name": self.get_value(self.name_input),
            "age": self.get_value(self.age_input),
        }
