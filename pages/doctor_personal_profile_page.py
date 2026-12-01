from selenium.common.exceptions import TimeoutException
from selenium.webdriver.common.by import By

from pages.base_page import BasePage


class DoctorPersonalProfilePage(BasePage):
    def __init__(self, driver):
        super().__init__(driver)

        self.name_input = (By.CSS_SELECTOR, "input.pd-input[type='text'][required]")
        self.yoe_input = (By.CSS_SELECTOR, "input.pd-input[type='number'][min='0']")
        self.lang_input = (By.CSS_SELECTOR, "input.pd-input[type='text']:not([required])")
        self.save_btn = (
            By.XPATH,
            "//button[contains(@class, 'pd-save-btn') and contains(., 'Save Changes')]",
        )

    def is_page_loaded(self):
        try:
            self.wait_for_element(self.name_input, timeout=10)
            return True
        except TimeoutException:
            return False

    def update_profile(self, name, yoe, languages):
        """Fills the fields, saves, and returns the toast text shown by the app."""
        self.clear_and_type(self.name_input, name)
        self.clear_and_type(self.yoe_input, str(yoe))
        self.clear_and_type(self.lang_input, languages)
        self.js_click(self.save_btn)
        return self.wait_for_toast()

    def get_saved_values(self):
        """Current values shown in the form (call after reload to verify persistence)."""
        return {
            "name": self.get_value(self.name_input),
            "yoe": self.get_value(self.yoe_input),
            "languages": self.get_value(self.lang_input),
        }
