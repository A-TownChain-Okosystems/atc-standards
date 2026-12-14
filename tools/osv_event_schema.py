"""Strict validation primitives for OSV range event payloads."""

EVENT_KEYS = frozenset({"introduced", "fixed", "last_affected", "limit"})
RANGE_TYPES = frozenset({"SEMVER", "ECOSYSTEM", "GIT"})


def validate_event(event):
    """Return an error string for a malformed OSV event, otherwise None."""
    if not isinstance(event, dict):
        return "event must be an object"
    keys = set(event)
    if len(keys) != 1 or not keys.issubset(EVENT_KEYS):
        return "event must contain exactly one recognized key"
    key = next(iter(keys))
    value = event[key]
    if not isinstance(value, str) or not value:
        return "event boundary must be a non-empty string"
    if key == "introduced" and value == "0":
        return None
    if key != "introduced" and value == "0":
        return "only introduced may use the OSV zero sentinel"
    return None


def validate_events(events):
    """Return indexed validation errors for an OSV events array."""
    if not isinstance(events, list) or not events:
        return ["events must be a non-empty list"]
    errors = []
    for index, event in enumerate(events):
        error = validate_event(event)
        if error:
            errors.append(f"events[{index}] invalid event: {error}")
    return errors


def valid_range_type(value):
    return isinstance(value, str) and value in RANGE_TYPES
