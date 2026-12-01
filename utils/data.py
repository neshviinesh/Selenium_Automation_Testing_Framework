def next_in_range(current, low: int, high: int) -> str:
    """Return `current + 1`, wrapped into [low, high] - always a *different* valid value.

    Used so an "update" test genuinely changes the stored value on every run. If the new value
    equalled the old one, the test would pass even when the save silently failed.
    """
    try:
        value = int(current)
    except (TypeError, ValueError):
        return str(low)
    span = high - low + 1
    return str(low + (value + 1 - low) % span)
