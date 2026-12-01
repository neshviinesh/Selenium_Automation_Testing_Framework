ERROR_WORDS = ("error", "fail", "invalid", "unable", "could not", "cannot", "denied")


def assert_not_error_toast(text: str, action: str) -> None:
    """The app must show *some* feedback, and that feedback must not be an error message."""
    assert text and text.strip(), f"App gave no confirmation after {action}"
    lowered = text.lower()
    bad = [w for w in ERROR_WORDS if w in lowered]
    assert not bad, f"{action} showed an error message: {text!r}"
