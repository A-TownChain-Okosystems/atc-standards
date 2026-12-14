"""Strict structural validation for OSV range objects and event sequences."""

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
    """Validate event values and the ordered interval structure."""
    if not isinstance(events, list) or not events:
        return ["events must be a non-empty list"]

    errors = []
    for index, event in enumerate(events):
        error = validate_event(event)
        if error:
            errors.append(f"events[{index}] invalid event: {error}")
    if errors:
        return errors

    keys = [next(iter(event)) for event in events]
    if "introduced" not in keys:
        errors.append("events must contain at least one introduced event")
    if "fixed" in keys and "last_affected" in keys:
        errors.append("events cannot combine fixed and last_affected")

    # OSV intervals open with introduced and may close with fixed,
    # last_affected, or limit. A final introduced denotes an open interval.
    interval_open = False
    for index, key in enumerate(keys):
        if key == "introduced":
            if interval_open:
                errors.append(f"events[{index}] introduced before prior interval closed")
            interval_open = True
        else:
            if not interval_open:
                errors.append(f"events[{index}] {key} without preceding introduced")
            interval_open = False
    return errors


def valid_range_type(value):
    return isinstance(value, str) and value in RANGE_TYPES


def validate_range(range_object):
    """Validate a normalized OSV range, including required GIT repository metadata."""
    if not isinstance(range_object, dict):
        return ["range must be an object"]
    errors = []
    range_type = range_object.get("type")
    if not valid_range_type(range_type):
        errors.append("invalid range type")
    errors.extend(validate_events(range_object.get("events")))
    if range_type == "GIT":
        repo = range_object.get("repo")
        if not isinstance(repo, str) or not repo.strip():
            errors.append("GIT range requires a non-empty repo")
    return errors
