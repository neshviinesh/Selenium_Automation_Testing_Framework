from selenium.common.exceptions import TimeoutException
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC

from pages.base_page import BasePage


class DoctorsListPage(BasePage):
    def __init__(self, driver):
        super().__init__(driver)
        self.page_header = (By.CSS_SELECTOR, "h1.pd-page-title")
        self.doctor_names = (By.CSS_SELECTOR, "h3.pd-doc-name")
        self.book_buttons = (By.CSS_SELECTOR, "a.pd-doc-btn-book")

    def is_page_loaded(self):
        # the dashboard uses the same h1 class, so also check we really navigated
        self.wait.until(EC.url_contains("/doctors"))
        return self.is_element_displayed(self.page_header)

    def click_book_doctor(self, doctor_name):
        book_btn = (
            By.XPATH,
            f"//h3[contains(@class, 'pd-doc-name') and normalize-space(.)='{doctor_name}']"
            f"/ancestor::div[contains(@class, 'pd-doc-card')]//a[contains(@class, 'pd-doc-btn-book')]",
        )
        try:
            self.js_click(book_btn)
        except TimeoutException:
            names = [e.text for e in self.driver.find_elements(*self.doctor_names)]
            raise AssertionError(
                f"Doctor {doctor_name!r} not found. URL={self.driver.current_url}. "
                f"Doctors listed: {names}"
            ) from None

    def get_doctor_names(self):
        """Names of all listed doctors (waits for the list to render)."""
        self.wait_for_element(self.doctor_names)
        return [e.text.strip() for e in self.driver.find_elements(*self.doctor_names)]

    def count_book_buttons(self):
        return len(self.driver.find_elements(*self.book_buttons))
