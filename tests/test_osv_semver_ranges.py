import importlib
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

dependency_guard = importlib.import_module("dependency_guard")
osv_event_schema = importlib.import_module("osv_event_schema")


def semver_range(events):
    return {"type": "SEMVER", "events": events}


def test_sem_001_valid_exclusive_fixed_interval():
    result = osv_event_schema.validate_range(
        semver_range([{"introduced": "1.0.0"}, {"fixed": "2.0.0"}])
    )
    assert result == []


def test_sem_002_reversed_boundaries_are_rejected():
    assert osv_event_schema.validate_range(semver_range([{"introduced": "2.0.0"}, {"fixed": "1.0.0"}]))


def test_sem_003_last_affected_is_an_inclusive_valid_boundary():
    assert osv_event_schema.validate_range(semver_range([{"introduced": "1.0.0"}, {"last_affected": "1.5.0"}])) == []


def test_sem_004_equal_introduced_and_fixed_is_an_empty_invalid_interval():
    assert osv_event_schema.validate_range(semver_range([{"introduced": "1.0.0"}, {"fixed": "1.0.0"}]))


def test_sem_005_disjoint_intervals_are_valid():
    events = [
        {"introduced": "1.0.0"},
        {"fixed": "2.0.0"},
        {"introduced": "3.0.0"},
        {"fixed": "4.0.0"},
    ]
    assert osv_event_schema.validate_range(semver_range(events)) == []


def test_sem_006_overlapping_intervals_are_rejected():
    events = [
        {"introduced": "1.0.0"},
        {"fixed": "3.0.0"},
        {"introduced": "2.0.0"},
        {"fixed": "4.0.0"},
    ]
    assert osv_event_schema.validate_range(semver_range(events))


def test_sem_007_adjacent_exclusive_intervals_are_valid():
    events = [
        {"introduced": "1.0.0"},
        {"fixed": "2.0.0"},
        {"introduced": "2.0.0"},
        {"fixed": "3.0.0"},
    ]
    assert osv_event_schema.validate_range(semver_range(events)) == []


def test_sem_008_wildcard_version_is_rejected():
    assert osv_event_schema.validate_range(semver_range([{"introduced": "1.x.0"}, {"fixed": "2.0.0"}]))


def test_sem_009_v_prefix_is_rejected():
    assert osv_event_schema.validate_range(semver_range([{"introduced": "v1.0.0"}, {"fixed": "2.0.0"}]))


def test_sem_010_fixed_and_last_affected_cannot_be_mixed():
    events = [{"introduced": "1.0.0"}, {"fixed": "2.0.0"}, {"last_affected": "3.0.0"}]
    assert osv_event_schema.validate_range(semver_range(events))


def test_sem_011_prerelease_precedence_is_lower_than_final_release():
    assert dependency_guard.version_cmp("1.0.0-rc.1", "1.0.0") == -1
    assert dependency_guard.version_cmp("1.0.0-alpha.2", "1.0.0-alpha.10") == -1


def test_sem_012_build_metadata_does_not_change_precedence():
    assert dependency_guard.version_cmp("1.0.0+build.1", "1.0.0+build.2") == 0


def test_sem_013_introduced_zero_sentinel_is_valid():
    assert osv_event_schema.validate_range(semver_range([{"introduced": "0"}, {"fixed": "2.0.0"}])) == []


def test_sem_014_fixed_boundary_is_exclusive():
    events = [{"introduced": "1.0.0"}, {"fixed": "2.0.0"}]
    assert dependency_guard.event_range_match("1.9.9", events) == (True, "range")
    assert dependency_guard.event_range_match("2.0.0", events) == (False, "range")
