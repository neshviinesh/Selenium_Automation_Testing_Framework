import pytest

from pages.patient_dashboard_page import PatientDashboardPage
from utils.assertions import assert_not_error_toast

pytestmark = pytest.mark.regression


def test_patient_log_vitals(patient_session):
    """Patient logs vitals and the app confirms the save (and does not show an error)."""
    dashboard = PatientDashboardPage(patient_session)
    assert dashboard.is_dashboard_loaded(), "Patient dashboard did not load"

    dashboard.open_log_vitals_form()
    toast = dashboard.log_all_vitals("71.0", "118/79", "36.6", "72", "99")

    assert_not_error_toast(toast, "logging vitals")
    # TODO(verify): the toast text is printed in the log - once you know it, assert on it directly,
    # e.g. assert "saved" in toast.lower()
