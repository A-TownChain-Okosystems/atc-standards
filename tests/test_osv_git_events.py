import importlib
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

osv_event_schema = importlib.import_module("osv_event_schema")
dependency_guard = importlib.import_module("dependency_guard")

REPO = "https://github.com/example/project"


def git_range(events):
    return {"type": "GIT", "repo": REPO, "events": events}


def test_git_001_single_limit_is_structurally_valid():
    result = osv_event_schema.validate_range(
        git_range([{"introduced": "abc123"}, {"limit": "def456"}])
    )
    assert result == []


def test_git_002_multiple_limits_share_one_introduced_event():
    events = [{"introduced": "abc123"}, {"limit": "def456"}, {"limit": "789abc"}]
    assert osv_event_schema.validate_range(git_range(events)) == []


def test_git_003_multiple_limits_remain_unevaluated_without_commit_graph():
    events = [{"introduced": "abc123"}, {"limit": "def456"}, {"limit": "789abc"}]
    assert osv_event_schema.validate_range(git_range(events)) == []
    assert dependency_guard.event_range_match("1.0.0", events) == (False, "unsupported")


def test_git_004_limit_without_introduced_is_invalid():
    assert osv_event_schema.validate_range(git_range([{"limit": "def456"}]))


def test_git_005_empty_event_list_is_invalid():
    assert osv_event_schema.validate_range(git_range([]))


def test_git_006_combined_event_keys_are_invalid():
    assert osv_event_schema.validate_range(git_range([{"introduced": "abc123", "limit": "def456"}]))


def test_git_007_empty_commit_boundary_is_invalid():
    assert osv_event_schema.validate_range(git_range([{"introduced": "abc123"}, {"limit": ""}]))


def test_git_008_unknown_event_key_is_invalid():
    assert osv_event_schema.validate_range(git_range([{"introduced": "abc123"}, {"branch": "main"}]))


def test_git_009_zero_sentinel_is_not_a_valid_limit():
    assert osv_event_schema.validate_range(git_range([{"introduced": "abc123"}, {"limit": "0"}]))
