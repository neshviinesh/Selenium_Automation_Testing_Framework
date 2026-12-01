import os

from dotenv import load_dotenv

load_dotenv()


def _require(name: str) -> str:
    value = os.getenv(name)
    if not value:
        raise RuntimeError(
            f"Missing environment variable {name}. Copy .env.example to .env and fill it in."
        )
    return value


def _env(name: str, default: str) -> str:
    """Env var with a default. Empty counts as unset (CI passes unset variables as empty strings)."""
    return os.getenv(name) or default


def _flag(name: str) -> bool:
    return _env(name, "false").strip().lower() in ("1", "true", "yes")


class Config:
    BASE_URL = _env("BASE_URL", "https://www.myonlinehealthconnect.my").rstrip("/")

    # Credentials come from the environment only - never hard-code them.
    PATIENT_EMAIL = _require("PATIENT_EMAIL")
    PATIENT_PASSWORD = _require("PATIENT_PASSWORD")
    DOCTOR_EMAIL = _require("DOCTOR_EMAIL")
    DOCTOR_PASSWORD = _require("DOCTOR_PASSWORD")

    # Test data that depends on the app's seeded state
    DOCTOR_DISPLAY_NAME = _env("DOCTOR_DISPLAY_NAME", "Dr. Ali")
    APPT_MONTH = _env("APPT_MONTH", "Jun")
    APPT_DAY = _env("APPT_DAY", "16")
    APPT_TIME = _env("APPT_TIME", "12:00 PM")

    # Browser. HEADLESS=true is required on CI machines (no display).
    HEADLESS = _flag("HEADLESS")
    WINDOW_SIZE = _env("WINDOW_SIZE", "1920,1080")
    TIMEZONE = _env("TIMEZONE", "Asia/Kuala_Lumpur")
    # timeouts (seconds)
    # Implicit wait is OFF (0): mixing implicit and explicit waits makes timing unpredictable
    # (Selenium docs warn against it). Every wait in the framework is an explicit, named condition.
    IMPLICIT_WAIT = int(_env("IMPLICIT_WAIT", "0"))
    EXPLICIT_WAIT = int(_env("EXPLICIT_WAIT", "10"))
    PAGE_LOAD_TIMEOUT = int(_env("PAGE_LOAD_TIMEOUT", "30"))
