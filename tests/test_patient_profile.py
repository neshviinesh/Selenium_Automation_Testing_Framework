import pytest

from pages.patient_dashboard_page import PatientDashboardPage
from pages.patient_profile_page import PatientProfilePage
from utils.data import next_in_range

pytestmark = pytest.mark.regression

NEW_NAME = "Naani"
BUG_001 = "BUG-001: age field cannot be changed by typing (see docs/defects/BUG-001.md)"


def _open_profile(patient_session):
    dashboard = PatientDashboardPage(patient_session)
    assert dashboard.is_dashboard_loaded(), "Patient dashboard did not load"
    dashboard.go_to_profile()

    profile = PatientProfilePage(patient_session)
    assert profile.is_page_loaded(), "Profile page did not load"
    return profile


def test_patient_update_profile(patient_session):
    """Patient updates personal details; the changes persist after a page reload."""
    profile = _open_profile(patient_session)

    # Age changes on every run, so the final check can only pass if the save worked
    new_age = next_in_range(profile.get_saved_values()["age"], low=18, high=90)
    profile.update_profile(NEW_NAME, new_age)

    profile.reload()
    assert profile.is_page_loaded()
    assert profile.get_saved_values() == {"name": NEW_NAME, "age": new_age}


@pytest.mark.xfail(reason=BUG_001, strict=True, raises=AssertionError)
def test_patient_can_type_age_with_keyboard(patient_session):
    """KNOWN DEFECT: typing a new age with the keyboard is rejected by the field."""
    profile = _open_profile(patient_session)
    target = next_in_range(profile.get_saved_values()["age"], low=18, high=90)

    shown = profile.type_age_with_keyboard(target)

    assert shown == target, f"Typed {target!r} but the age field shows {shown!r}"
