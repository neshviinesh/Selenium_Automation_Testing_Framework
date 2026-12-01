import sys

from selenium.common.exceptions import TimeoutException
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import Select, WebDriverWait

from config import Config
from utils.logger import get_logger

log = get_logger(__name__)

# Wraps fetch() so a test can wait until the app's save request has really finished (and see whether
# it failed). Reloading the page before the request completes would cancel the save.
REQUEST_TRACKER_JS = """
if (!window.__net) {
  window.__net = {started: 0, finished: 0, failed: [], log: []};
  const originalFetch = window.fetch;
  window.fetch = function (...args) {
    const method = ((args[1] && args[1].method) || 'GET').toUpperCase();
    const body = (args[1] && typeof args[1].body === 'string') ? args[1].body.slice(0, 200) : '';
    window.__net.started++;
    return originalFetch.apply(this, args).then((response) => {
      window.__net.finished++;
      const path = (() => { try { return new URL(response.url).pathname; } catch (e) { return ''; } })();
      if (method !== 'GET') {
        window.__net.log.push(method + ' ' + response.status + ' ' + path);
      }
      if (!response.ok && method !== 'GET') {
        window.__net.failed.push(method + ' ' + response.status + ' ' + path);
      }
      return response;
    }).catch((error) => {
      window.__net.finished++;
      window.__net.failed.push(method + ' network error');
      throw error;
    });
  };
}
window.__net.started = 0;
window.__net.finished = 0;
window.__net.failed = [];
window.__net.log = [];
"""

READ_TRACKER_JS = (
    "return window.__net ? {started: window.__net.started, finished: window.__net.finished, "
    "failed: window.__net.failed, log: window.__net.log} : null;"
)


class BasePage:
    # ASSUMPTION - verify in DevTools: the selector of the app's success/error toast.
    # This is the single place to change if the app uses a different toast component.
    TOAST = (
        By.CSS_SELECTOR,
        "[role='status'], [role='alert'], .toast, .Toastify__toast, [class*='toast']",
    )

    def __init__(self, driver):
        self.driver = driver
        self.wait = WebDriverWait(self.driver, Config.EXPLICIT_WAIT)

    def click_element(self, locator):
        """Waits for an element to be clickable, then clicks it."""
        self.wait.until(EC.element_to_be_clickable(locator)).click()

    def enter_text(self, locator, text):
        """Waits for an element to be visible, clears it, and types text."""
        element = self.wait.until(EC.visibility_of_element_located(locator))
        element.clear()
        element.send_keys(text)

    def get_element_text(self, locator):
        return self.wait.until(EC.visibility_of_element_located(locator)).text

    def get_value(self, locator):
        """Returns the current `value` of an input (what the user actually sees)."""
        return self.wait_for_element(locator).get_attribute("value")

    def is_element_displayed(self, locator, timeout=Config.EXPLICIT_WAIT):
        """True if the element becomes visible within `timeout`, else False."""
        try:
            WebDriverWait(self.driver, timeout).until(EC.visibility_of_element_located(locator))
            return True
        except TimeoutException:
            return False

    def select_react_dropdown(self, dropdown_locator, option_text):
        self.click_element(dropdown_locator)
        option_locator = (
            By.XPATH,
            f"//div[text()='{option_text}'] | //li[text()='{option_text}'] | //span[text()='{option_text}']",
        )
        self.click_element(option_locator)

    def select_html_dropdown(self, locator, visible_text):
        element = self.wait.until(EC.visibility_of_element_located(locator))
        Select(element).select_by_visible_text(visible_text)

    def get_selected_option_text(self, locator):
        element = self.wait_for_element(locator)
        return Select(element).first_selected_option.text

    def wait_for_element(self, locator, timeout=Config.EXPLICIT_WAIT):
        return WebDriverWait(self.driver, timeout).until(EC.visibility_of_element_located(locator))

    def js_click(self, locator):
        """JS click for React elements whose native click gets intercepted."""
        element = self.wait.until(EC.presence_of_element_located(locator))
        self.driver.execute_script("arguments[0].click();", element)

    def clear_and_type(self, locator, text):
        """Select-all + delete + type. Works for React controlled inputs where
        .clear() does not trigger state updates."""
        element = self.wait_for_element(locator)
        modifier = Keys.COMMAND if sys.platform == "darwin" else Keys.CONTROL
        element.send_keys(modifier + "a")
        element.send_keys(Keys.BACKSPACE)
        element.send_keys(text)

    def select_all_and_type(self, locator, text):
        """Select-all, then type over the selection (no empty step in between).

        Some React inputs reject an empty value, so Backspace-then-type does not work on them."""
        element = self.wait_for_element(locator)
        modifier = Keys.COMMAND if sys.platform == "darwin" else Keys.CONTROL
        element.send_keys(modifier + "a")
        element.send_keys(text)

    def wait_for_toast(self, timeout=Config.EXPLICIT_WAIT):
        """Waits for a toast/notification and returns its text.
        Raises TimeoutException (test fails) if none appears - i.e. the action gave no feedback."""
        text = self.wait_for_element(self.TOAST, timeout).text
        log.info("Toast shown: %r", text)
        return text

    def reload(self):
        self.driver.refresh()

    def click_and_wait_for_url(self, locator, url_part, attempts=3):
        """Click a navigation link and confirm the URL changed; retry if the click was swallowed
        by a React re-render."""
        for _ in range(attempts):
            element = self.wait.until(EC.element_to_be_clickable(locator))
            self.driver.execute_script("arguments[0].click();", element)
            try:
                WebDriverWait(self.driver, 5).until(EC.url_contains(url_part))
                log.info("Navigated to %s", url_part)
                return
            except TimeoutException:
                log.warning("Click on %s did not navigate to %r - retrying", locator[1], url_part)
                continue
        raise AssertionError(
            f"Navigation to '{url_part}' failed after {attempts} clicks. URL={self.driver.current_url}"
        )

    def start_request_tracking(self):
        """Call right before the action (e.g. clicking Save) whose network request you want to wait for."""
        self.driver.execute_script(REQUEST_TRACKER_JS)

    def wait_for_requests_done(self, timeout=Config.EXPLICIT_WAIT):
        """Waits until at least one request has started and all started requests have finished.

        Raises AssertionError if no request is made at all, or if a save request (POST/PATCH/PUT/DELETE)
        failed - the message says which. If the app reloads the page itself after saving, that counts
        as done.
        """
        last_seen = {"count": -1}

        def settled(driver):
            net = driver.execute_script(READ_TRACKER_JS)
            if net is None:  # the page reloaded itself: the tracker is gone, the save is over
                log.info("The page reloaded itself after the click")
                return {"failed": [], "log": []}
            if net["started"] > 0 and net["started"] == net["finished"]:
                if net["started"] == last_seen["count"]:  # unchanged since the last check = settled
                    return net
                last_seen["count"] = net["started"]
            else:
                last_seen["count"] = -1
            return False

        try:
            result = WebDriverWait(self.driver, timeout, poll_frequency=0.4).until(settled)
        except TimeoutException:
            raise AssertionError(
                "No finished network request after the click - the save request was never sent "
                "(or the app does not use fetch)."
            ) from None

        for entry in result.get("log", []):
            log.info("Request sent by the app: %s", entry)
        if result["failed"]:
            raise AssertionError(f"Save request failed: {result['failed']}")
        log.info("Network requests finished OK")

    def set_react_value(self, locator, value):
        """Sets an input's complete value at once and fires the events React listens for."""
        element = self.wait_for_element(locator)
        self.driver.execute_script(
            """
            const input = arguments[0];
            const setter = Object.getOwnPropertyDescriptor(window.HTMLInputElement.prototype, 'value').set;
            setter.call(input, arguments[1]);
            input.dispatchEvent(new Event('input', { bubbles: true }));
            input.dispatchEvent(new Event('change', { bubbles: true }));
            """,
            element,
            str(value),
        )
