import importlib
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

dependency_guard = importlib.import_module("dependency_guard")


def advisory(advisory_id, package="fixture", version="1.5.0", severity="high"):
    return {
        "id": advisory_id,
        "severity": severity,
        "affected": [
            {
                "ecosystem": "npm",
                "package": package,
                "versions": [],
                "ranges": [
                    {
                        "type": "SEMVER",
                        "events": [{"introduced": "1.0.0"}, {"fixed": "2.0.0"}],
                    }
                ],
            }
        ],
    }


def payload(advisories):
    return {
        "schema": "ATC-DEP-ADVISORY-1",
        "source": {"format": "OSV", "input_sha256": "a" * 64},
        "advisories": advisories,
    }


def test_sec_001_missing_affected_is_blocked():
    item = advisory("GHSA-MISSING")
    del item["affected"]
    assert dependency_guard.validate_advisory_payload(payload([item]))


def test_sec_002_missing_package_identity_is_blocked():
    item = advisory("GHSA-PACKAGE")
    del item["affected"][0]["package"]
    assert dependency_guard.validate_advisory_payload(payload([item]))


def test_sec_003_unknown_severity_policy_is_blocked():
    policy = {
        "schema": "ATC-DEP-POLICY-1",
        "block_severities": ["critical", "urgent"],
        "deny_unpinned": True,
    }
    assert dependency_guard.validate_policy(policy)


def test_sec_004_invalid_snapshot_provenance_is_blocked():
    data = payload([advisory("GHSA-PROVENANCE")])
    data["source"]["format"] = "UNKNOWN"
    assert dependency_guard.validate_advisory_payload(data)


def test_sec_005_tampered_raw_response_hash_is_blocked():
    data = payload([advisory("GHSA-HASH")])
    data["source"]["raw_response_sha256"] = "not-a-sha256"
    assert dependency_guard.validate_advisory_payload(data)


def test_sec_006_unknown_ecosystem_is_blocked():
    item = advisory("GHSA-ECO")
    item["affected"][0]["ecosystem"] = "unknown-ecosystem"
    assert dependency_guard.validate_advisory_payload(payload([item]))


def test_sec_007_empty_payload_is_blocked_but_valid_zero_advisory_snapshot_is_allowed():
    assert dependency_guard.validate_advisory_payload({})
    assert dependency_guard.validate_advisory_payload(payload([])) == []


def test_sec_008_multiple_valid_ranges_are_accepted():
    item = advisory("GHSA-MULTI")
    item["affected"][0]["ranges"].append(
        {"type": "SEMVER", "events": [{"introduced": "3.0.0"}, {"fixed": "4.0.0"}]}
    )
    assert dependency_guard.validate_advisory_payload(payload([item])) == []


def test_sec_009_valid_advisory_is_still_evaluated_when_another_is_invalid():
    invalid = advisory("GHSA-INVALID")
    invalid["affected"][0]["ecosystem"] = "unknown-ecosystem"
    valid = advisory("GHSA-VALID")
    data = payload([invalid, valid])
    assert dependency_guard.validate_advisory_payload(data)
    node = {"ecosystem": "npm", "name": "fixture", "version": "1.5.0"}
    assert dependency_guard.advisory_matches(node, valid) == (True, "range")


def test_sec_010_unknown_range_type_fails_closed():
    item = advisory("GHSA-RANGE")
    item["affected"][0]["ranges"][0]["type"] = "SEMVER_V2"
    assert dependency_guard.validate_advisory_payload(payload([item]))
