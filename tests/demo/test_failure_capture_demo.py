"""Intentional failure that proves the framework catches defects and attaches screenshots.

Excluded from the normal run. Execute explicitly with:
    pytest tests/demo -m demo
The failure is marked xfail(strict=True): it is *expected* to fail, and if it ever starts passing
the suite goes red - so this demo can never hide a real regression.
"""

import pytest

from pages.login_page import LoginPage


@pytest.mark.demo
@pytest.mark.xfail(reason="intentional: demonstrates failure + screenshot capture", strict=True)
def test_intentional_failure_is_captured(driver):
    login_page = LoginPage(driver)
    login_page.load()
    login_page.login("wronguser@example.com", "wrongpassword123")

    assert login_page.get_error_message() == "this text is deliberately wrong"
