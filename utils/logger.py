import logging


def get_logger(name: str) -> logging.Logger:
    """Module-level logger. Output format/level is configured in pytest.ini (log_cli_*)."""
    return logging.getLogger(name)
