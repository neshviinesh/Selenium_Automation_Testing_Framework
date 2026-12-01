import pytest

from pages.doctor_dashboard_page import DoctorDashboardPage
from pages.doctor_personal_profile_page import DoctorPersonalProfilePage
from utils.data import next_in_range

pytestmark = pytest.mark.regression

# The patient booking test looks the doctor up by Config.DOCTOR_DISPLAY_NAME, so the name stays "Ali".
NEW_NAME, NEW_LANGS = "Ali", "English, Malay"


def test_doctor_update_personal_profile(doctor_session):
    """Doctor updates professional details; the changes persist after a page reload."""
    dashboard = DoctorDashboardPage(doctor_session)
    assert dashboard.is_dashboard_loaded(), "Doctor dashboard did not load"
    dashboard.go_to_profile()

    profile = DoctorPersonalProfilePage(doctor_session)
    assert profile.is_page_loaded(), "Doctor profile page did not load"

    # Years of experience changes on every run, so the final check can only pass if the save worked
    new_yoe = next_in_range(profile.get_saved_values()["yoe"], low=1, high=40)
    profile.update_profile(NEW_NAME, new_yoe, NEW_LANGS)

    profile.reload()
    assert profile.is_page_loaded()
    assert profile.get_saved_values() == {
        "name": NEW_NAME,
        "yoe": new_yoe,
        "languages": NEW_LANGS,
    }
