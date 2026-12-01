from datetime import date, timedelta

MONTH_ABBR = ("Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec")


def next_weekday(weekday: int, from_date: date | None = None) -> date:
    """Return the next future date that falls on `weekday` (Mon=0 ... Sun=6).

    Replaces hard-coded dates that silently expire and make booking tests fail.
    """
    start = from_date or date.today()
    days_ahead = (weekday - start.weekday()) % 7 or 7
    return start + timedelta(days=days_ahead)


def month_abbr(d: date) -> str:
    """English month abbreviation as the app displays it ('Jun'), independent of OS locale."""
    return MONTH_ABBR[d.month - 1]
