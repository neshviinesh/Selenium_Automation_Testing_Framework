import pytest

from pages.availability_page import DAYS, AvailabilityPage
from pages.doctor_dashboard_page import DoctorDashboardPage
from utils.assertions import assert_not_error_toast
from utils.data import next_in_range

pytestmark = pytest.mark.regression

START = "0900A"  # Chrome time inputs take keystrokes as hhmm + A/P
# Monday must stay bookable for the patient booking test, so it is never switched off below.
DAYS_THAT_CAN_BE_OFF = [d for d in DAYS if d != "Monday"]


def _open_availability(doctor_session):
    dashboard = DoctorDashboardPage(doctor_session)
    assert dashboard.is_dashboard_loaded(), "Dashboard did not load"
    dashboard.go_to_availability()

    availability = AvailabilityPage(doctor_session)
    assert availability.is_page_loaded(), "Availability page did not load"
    return availability


@pytest.mark.parametrize("day", DAYS)
def test_doctor_sets_working_hours(doctor_session, day):
    """Doctor switches a weekday ON and sets its hours; the schedule persists after a reload.

    The end hour changes on every run (15:00-18:00), so the final check can only pass if the
    save really reached the backend.
    """
    availability = _open_availability(doctor_session)
    availability.enable_day(day)

    current_hour = availability.get_saved(day)["end"].split(":")[0]
    new_hour = int(next_in_range(current_hour, low=15, high=18))
    end_typed = f"{new_hour - 12:02d}00P"

    availability.update_times(day, START, end_typed, "30 min")
    assert_not_error_toast(availability.save_schedule(), f"saving {day} hours")

    availability.reload()
    assert availability.is_page_loaded()
    availability.enable_day(day)  # no-op if the day is still ON
    assert availability.get_saved(day) == {
        "start": "09:00",  # <input type=time> values are always 24h
        "end": f"{new_hour:02d}:00",
        "duration": "30 min",
    }


@pytest.mark.parametrize("day", DAYS_THAT_CAN_BE_OFF)
def test_doctor_switches_day_off(doctor_session, day):
    """Doctor switches a weekday OFF; it stays OFF after a reload."""
    availability = _open_availability(doctor_session)
    availability.enable_day(day)  # make sure it starts ON, so the test really changes something
    availability.disable_day(day)
    assert_not_error_toast(availability.save_schedule(), f"saving {day} as off")

    availability.reload()
    assert availability.is_page_loaded()
    assert not availability.is_day_enabled(day), f"{day} came back ON after reload - not saved"
