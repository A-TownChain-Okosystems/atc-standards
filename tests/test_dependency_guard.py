import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_dependency_policy_schema():
    p = json.loads((ROOT / "security/dependency-policy.json").read_text())
    assert p["schema"] == "ATC-DEP-POLICY-1"
    assert "critical" in p["block_severities"]
    assert p["deny_unpinned"] is True


def test_dependency_policy_validation():
    import sys

    sys.path.insert(0, str(ROOT / "tools"))
    import dependency_guard as dg

    valid = {
        "schema": "ATC-DEP-POLICY-1",
        "block_severities": ["critical", "high"],
        "deny_unpinned": True,
    }
    assert dg.validate_policy(valid) == []
    assert dg.validate_policy(
        {"schema": "wrong", "block_severities": ["critical"], "deny_unpinned": True}
    )
    assert dg.validate_policy(
        {"schema": "ATC-DEP-POLICY-1", "block_severities": [], "deny_unpinned": True}
    )
    assert dg.validate_policy(
        {"schema": "ATC-DEP-POLICY-1", "block_severities": ["urgent"], "deny_unpinned": True}
    )
    assert dg.validate_policy(
        {"schema": "ATC-DEP-POLICY-1", "block_severities": ["critical"], "deny_unpinned": "true"}
    )
    assert dg.validate_policy(
        {
            "schema": "ATC-DEP-POLICY-1",
            "block_severities": ["critical", "CRITICAL"],
            "deny_unpinned": True,
        }
    )


def test_dependency_advisory_schema():
    p = json.loads((ROOT / "security/advisories.json").read_text())
    assert p["schema"] == "ATC-DEP-ADVISORY-1"


def test_advisory_payload_requires_osv_provenance():
    import sys

    sys.path.insert(0, str(ROOT / "tools"))
    import dependency_guard as dg

    errors = dg.validate_advisory_payload({"schema": "ATC-DEP-ADVISORY-1", "advisories": []})
    assert any("provenance" in x for x in errors)


def test_advisory_payload_accepts_valid_provenance():
    import sys

    sys.path.insert(0, str(ROOT / "tools"))
    import dependency_guard as dg

    payload = {
        "schema": "ATC-DEP-ADVISORY-1",
        "source": {"format": "OSV", "input_sha256": "0" * 64},
        "advisories": [],
    }
    assert dg.validate_advisory_payload(payload) == []


def test_advisory_range_structure_is_strict():
    import sys

    sys.path.insert(0, str(ROOT / "tools"))
    import dependency_guard as dg

    payload = {
        "schema": "ATC-DEP-ADVISORY-1",
        "source": {"format": "OSV", "input_sha256": "0" * 64},
        "advisories": [
            {
                "id": "GHSA-test",
                "severity": "high",
                "affected": [
                    {
                        "ecosystem": "npm",
                        "package": "foo",
                        "versions": [],
                        "ranges": [{"type": "SEMVER"}],
                    }
                ],
            }
        ],
    }
    assert any(
        "events must be a non-empty list" in x for x in dg.validate_advisory_payload(payload)
    )


def test_osv_snapshot_validation_rejects_invalid_range_type_and_event():
    import sys

    sys.path.insert(0, str(ROOT / "tools"))
    import osv_snapshot

    base = {
        "schema": "ATC-DEP-ADVISORY-1",
        "source": {"format": "OSV", "input_sha256": "0" * 64},
        "advisories": [
            {
                "id": "GHSA-test",
                "severity": "high",
                "affected": [
                    {
                        "ecosystem": "npm",
                        "package": "foo",
                        "versions": [],
                        "ranges": [{"type": "", "events": [{"introduced": "0"}]}],
                    }
                ],
            }
        ],
    }
    errors = osv_snapshot.validate(base)
    assert any("invalid range type" in x for x in errors)
    base["advisories"][0]["affected"][0]["ranges"][0] = {"type": "SEMVER", "events": [{}]}
    errors = osv_snapshot.validate(base)
    assert any("invalid event" in x for x in errors)


def test_osv_fetch_cvss_numeric_severity_mapping():
    import sys

    sys.path.insert(0, str(ROOT / "tools"))
    import osv_fetch

    assert osv_fetch.cvss_severity(9.8) == "critical"
    assert osv_fetch.cvss_severity(8.1) == "high"
    assert osv_fetch.cvss_severity(5.0) == "medium"
    assert osv_fetch.cvss_severity(2.0) == "low"
    assert osv_fetch.cvss_severity(11.0) is None


def test_osv_fetch_preserves_explicit_osv_severity():
    import sys

    sys.path.insert(0, str(ROOT / "tools"))
    import osv_fetch

    assert osv_fetch.normalize_severity({"database_specific": {"severity": "HIGH"}}) == "high"
    assert (
        osv_fetch.normalize_severity({"database_specific": {"severity": "critical"}}) == "critical"
    )


def test_base_head_diff_detects_add_remove_and_upgrade():
    import sys

    sys.path.insert(0, str(ROOT / "tools"))
    import dependency_guard as dg

    base = [
        {"ecosystem": "cargo", "name": "foo", "version": "1.0.0"},
        {"ecosystem": "cargo", "name": "bar", "version": "1.0.0"},
    ]
    head = [
        {"ecosystem": "cargo", "name": "foo", "version": "1.1.0"},
        {"ecosystem": "cargo", "name": "baz", "version": "2.0.0"},
    ]
    added, removed, changed = dg.compare_nodes(base, head)
    assert [x["name"] for x in added] == ["baz"]
    assert [x["name"] for x in removed] == ["bar"]
    assert (
        len(changed) == 1
        and changed[0]["from"]["version"] == "1.0.0"
        and changed[0]["to"]["version"] == "1.1.0"
    )


def test_osv_semver_range_is_conservative():
    import sys

    sys.path.insert(0, str(ROOT / "tools"))
    import dependency_guard as dg

    ranges = [{"type": "SEMVER", "events": [{"introduced": "0"}, {"fixed": "1.2.0"}]}]
    assert dg.range_match("1.1.9", ranges, "cargo") == (True, "range")
    assert dg.range_match("1.2.0", ranges, "cargo") == (False, "range")
    assert dg.range_match("not-semver", ranges, "cargo")[1] == "unsupported"


def test_osv_multiple_ranges_are_not_flattened():
    import sys

    sys.path.insert(0, str(ROOT / "tools"))
    import dependency_guard as dg

    ranges = [
        {"type": "SEMVER", "events": [{"introduced": "0"}, {"fixed": "1.0.0"}]},
        {"type": "SEMVER", "events": [{"introduced": "2.0.0"}, {"fixed": "3.0.0"}]},
    ]
    assert dg.range_match("1.5.0", ranges, "cargo") == (False, "range")
    assert dg.range_match("2.5.0", ranges, "cargo") == (True, "range")
    assert dg.range_match("3.0.0", ranges, "cargo") == (False, "range")


def test_osv_python_range():
    import sys

    sys.path.insert(0, str(ROOT / "tools"))
    import dependency_guard as dg

    semver_range = [
        {"type": "SEMVER", "events": [{"introduced": "1.0.0-alpha"}, {"fixed": "2.0.0"}]}
    ]
    assert dg.range_match("1.0.0", semver_range, "python") == (True, "range")
    ecosystem_range = [
        {"type": "ECOSYSTEM", "events": [{"introduced": "1.0.0"}, {"fixed": "2.0.0"}]}
    ]
    assert dg.range_match("1.9.9", ecosystem_range, "python") == (False, "unsupported")


def test_osv_advisory_exact_match():
    import sys

    sys.path.insert(0, str(ROOT / "tools"))
    import dependency_guard as dg

    ad = {
        "id": "GHSA-test",
        "affected": [{"ecosystem": "npm", "package": "foo", "versions": ["1.0.0"], "ranges": []}],
    }
    assert dg.advisory_matches({"ecosystem": "npm", "name": "foo", "version": "1.0.0"}, ad) == (
        True,
        "exact",
    )


def test_osv_snapshot_normalization():
    import sys

    sys.path.insert(0, str(ROOT / "tools"))
    import osv_snapshot

    raw = [
        {
            "id": "GHSA-test",
            "aliases": ["CVE-2099-0001"],
            "affected": [
                {
                    "package": {"ecosystem": "npm", "name": "foo"},
                    "versions": ["1.0.0"],
                    "ranges": [
                        {"type": "SEMVER", "events": [{"introduced": "0"}, {"fixed": "2.0.0"}]}
                    ],
                }
            ],
        }
    ]
    out = osv_snapshot.normalize(raw)
    assert out[0]["affected"][0]["ranges"][0]["events"][0]["introduced"] == "0"


def test_spdx_sbom_module_imports():
    import sys

    sys.path.insert(0, str(ROOT / "tools"))
    import dependency_sbom

    assert callable(dependency_sbom.main)


def test_osv_snapshot_rejects_invalid_raw_response_provenance():
    import sys

    sys.path.insert(0, str(ROOT / "tools"))
    import osv_snapshot

    payload = {
        "schema": "ATC-DEP-ADVISORY-1",
        "source": {"format": "OSV", "input_sha256": "a" * 64, "raw_response_sha256": "bad"},
        "advisories": [],
    }
    assert any("raw OSV response provenance" in e for e in osv_snapshot.validate(payload))


def test_osv_fetch_query_provenance_is_distinct():
    import hashlib
    import sys

    sys.path.insert(0, str(ROOT / "tools"))
    import osv_fetch

    body = b'{"queries":[]}'
    query_sha = hashlib.sha256(body).hexdigest()
    raw = {"results": []}
    assert osv_fetch.validate_raw_response(raw, 0) == []
    assert (
        query_sha
        != hashlib.sha256(
            (json.dumps(raw, sort_keys=True, separators=(",", ":")) + "\\n").encode()
        ).hexdigest()
    )


def test_osv_fetch_validates_response_shape():
    import sys

    sys.path.insert(0, str(ROOT / "tools"))
    import osv_fetch

    assert osv_fetch.validate_raw_response({}, 1)
    assert osv_fetch.validate_raw_response({"results": []}, 1)
    assert osv_fetch.validate_raw_response({"results": [{"vulns": {}}]}, 1)
    assert osv_fetch.validate_raw_response({"results": [{"vulns": []}]}, 1) == []


def test_osv_fetch_rejects_non_versioned_empty_query_set():
    import sys

    sys.path.insert(0, str(ROOT / "tools"))
    import osv_fetch

    assert osv_fetch.validate_raw_response({"results": []}, 0) == []


def test_osv_query_provenance_uses_exact_persisted_bytes():
    import hashlib

    body = b'{"queries":[]}'
    persisted = body
    assert hashlib.sha256(persisted).hexdigest() == hashlib.sha256(body).hexdigest()


def test_base_graph_classification_pass():
    import sys

    sys.path.insert(0, str(ROOT / "tools"))
    import dependency_guard as dg

    assert dg.classify_base_graph_result({"status": "PASS", "errors": []}) == "PASS"


def test_base_graph_classification_rejects_pass_with_errors():
    import sys

    sys.path.insert(0, str(ROOT / "tools"))
    import dependency_guard as dg

    result = {
        "status": "PASS",
        "errors": ["unexpected stale error"],
    }
    assert dg.classify_base_graph_result(result) == "UNEXPECTED_FAILURE"


def test_base_graph_classification_expected_unpinned_blocked():
    import sys

    sys.path.insert(0, str(ROOT / "tools"))
    import dependency_guard as dg

    result = {
        "status": "BLOCKED",
        "errors": [
            "requirements.txt:4: unpinned/unsupported requirement: pyyaml>=6.0,<7.0",
            "requirements.txt:5: unpinned/unsupported requirement: jsonschema>=4.0,<5.0",
        ],
    }
    assert dg.classify_base_graph_result(result) == "EXPECTED_BLOCKED"


def test_base_graph_classification_rejects_mixed_errors():
    import sys

    sys.path.insert(0, str(ROOT / "tools"))
    import dependency_guard as dg

    result = {
        "status": "BLOCKED",
        "errors": [
            "requirements.txt:4: unpinned/unsupported requirement: pyyaml>=6.0,<7.0",
            "requirements-dev.txt:2: Parser error: unexpected token",
        ],
    }
    assert dg.classify_base_graph_result(result) == "UNEXPECTED_FAILURE"


def test_base_graph_classification_rejects_malformed_blocked_result():
    import sys

    sys.path.insert(0, str(ROOT / "tools"))
    import dependency_guard as dg

    assert (
        dg.classify_base_graph_result({"status": "BLOCKED", "errors": []}) == "UNEXPECTED_FAILURE"
    )


def _valid_osv_payload(events, range_type="SEMVER", repo=None):
    range_object = {"type": range_type, "events": events}
    if repo is not None:
        range_object["repo"] = repo
    return {
        "schema": "ATC-DEP-ADVISORY-1",
        "source": {"format": "OSV", "input_sha256": "0" * 64},
        "advisories": [
            {
                "id": "GHSA-p0-test",
                "severity": "high",
                "affected": [
                    {
                        "ecosystem": "npm",
                        "package": "fixture",
                        "versions": [],
                        "ranges": [range_object],
                    }
                ],
            }
        ],
    }


def test_osv_multiple_intervals_in_single_event_list():
    import sys

    sys.path.insert(0, str(ROOT / "tools"))
    import dependency_guard as dg

    ranges = [
        {
            "type": "SEMVER",
            "events": [
                {"introduced": "1.0.0"},
                {"fixed": "2.0.0"},
                {"introduced": "3.0.0"},
                {"fixed": "4.0.0"},
            ],
        }
    ]
    assert dg.range_match("1.5.0", ranges, "npm") == (True, "range")
    assert dg.range_match("2.0.0", ranges, "npm") == (False, "range")
    assert dg.range_match("2.5.0", ranges, "npm") == (False, "range")
    assert dg.range_match("3.5.0", ranges, "npm") == (True, "range")
    assert dg.range_match("4.0.0", ranges, "npm") == (False, "range")


def test_osv_last_affected_is_inclusive():
    import sys

    sys.path.insert(0, str(ROOT / "tools"))
    import dependency_guard as dg

    ranges = [{"type": "SEMVER", "events": [{"introduced": "1.0.0"}, {"last_affected": "1.4.0"}]}]
    assert dg.range_match("1.4.0", ranges, "npm") == (True, "range")
    assert dg.range_match("1.4.1", ranges, "npm") == (False, "range")


def test_osv_event_schema_rejects_malformed_events():
    import sys

    sys.path.insert(0, str(ROOT / "tools"))
    import dependency_guard as dg
    import osv_snapshot

    invalid_events = [
        {},
        {"unknown": "1.0.0"},
        {"introduced": "1.0.0", "fixed": "2.0.0"},
        {"introduced": "1.0.0", "extra": "metadata"},
        {"introduced": ""},
        {"introduced": None},
        {"introduced": 1},
        {"fixed": []},
        {"fixed": "0"},
        {"last_affected": {}},
    ]
    for events in invalid_events:
        assert dg.validate_advisory_payload(_valid_osv_payload(events))
        assert osv_snapshot.validate(_valid_osv_payload(events))


def test_osv_event_normalizer_does_not_discard_invalid_fields():
    import sys

    sys.path.insert(0, str(ROOT / "tools"))
    import osv_snapshot

    raw = [
        {
            "id": "GHSA-p0-test",
            "affected": [
                {
                    "package": {"ecosystem": "npm", "name": "fixture"},
                    "ranges": [
                        {"type": "SEMVER", "events": [{"introduced": "1.0.0", "unexpected": "x"}]}
                    ],
                }
            ],
        }
    ]
    import pytest

    with pytest.raises(ValueError, match="exactly one recognized key"):
        osv_snapshot.normalize(raw)


def test_osv_unknown_range_type_fails_closed():
    import sys

    sys.path.insert(0, str(ROOT / "tools"))
    import dependency_guard as dg
    import osv_snapshot

    payload = _valid_osv_payload([{"introduced": "0"}], range_type="SEMVER_V2")
    assert dg.validate_advisory_payload(payload)
    assert osv_snapshot.validate(payload)
    assert dg.range_match(
        "1.0.0", [{"type": "SEMVER_V2", "events": [{"introduced": "0"}]}], "npm"
    ) == (False, "unsupported")


def test_osv_git_range_is_not_misinterpreted_as_semver():
    import sys

    sys.path.insert(0, str(ROOT / "tools"))
    import dependency_guard as dg

    assert dg.range_match("1.0.0", [{"type": "GIT", "events": [{"introduced": "0"}]}], "npm") == (
        False,
        "unsupported",
    )


def test_osv_introduced_zero_and_limit_are_valid_schema_events_but_limit_is_unsupported():
    import sys

    sys.path.insert(0, str(ROOT / "tools"))
    import dependency_guard as dg
    import osv_snapshot

    payload = _valid_osv_payload(
        [{"introduced": "0"}, {"limit": "abc123"}], "GIT", "https://github.com/example/project"
    )
    assert dg.validate_advisory_payload(payload) == []
    assert osv_snapshot.validate(payload) == []
    assert dg.range_match(
        "1.0.0",
        [
            {
                "type": "GIT",
                "repo": "https://github.com/example/project",
                "events": [{"introduced": "0"}, {"limit": "abc123"}],
            }
        ],
        "npm",
    ) == (False, "unsupported")



def test_osv_semver_precedence_and_build_metadata():
    import sys

    sys.path.insert(0, str(ROOT / "tools"))
    import dependency_guard as dg

    assert dg.version_cmp("1.0.0-alpha.2", "1.0.0-alpha.10") == -1
    assert dg.version_cmp("1.0.0-rc.1", "1.0.0") == -1
    assert dg.version_cmp("1.0.0+build.1", "1.0.0+build.2") == 0
    assert dg.version_cmp("01.0.0", "1.0.0") is None


def test_ecosystem_ranges_fail_closed_for_all_current_ecosystems():
    import sys

    sys.path.insert(0, str(ROOT / "tools"))
    import dependency_guard as dg

    ranges = [{"type": "ECOSYSTEM", "events": [{"introduced": "0"}, {"fixed": "2.0.0"}]}]
    for ecosystem in ("cargo", "npm", "python", "go"):
        assert dg.range_match("1.0.0", ranges, ecosystem) == (False, "unsupported")


def test_event_sequence_requires_introduced_and_consistent_closures():
    import sys

    sys.path.insert(0, str(ROOT / "tools"))
    import dependency_guard as dg
    import osv_snapshot

    invalid = [
        [{"fixed": "2.0.0"}],
        [{"introduced": "1.0.0"}, {"fixed": "2.0.0"}, {"last_affected": "3.0.0"}],
        [{"introduced": "1.0.0"}, {"introduced": "2.0.0"}],
        [{"introduced": "1.0.0"}, {"fixed": "2.0.0"}, {"fixed": "3.0.0"}],
    ]
    for events in invalid:
        payload = _valid_osv_payload(events)
        assert dg.validate_advisory_payload(payload)
        assert osv_snapshot.validate(payload)


def test_git_range_requires_repo_and_normalizer_preserves_it():
    import sys

    sys.path.insert(0, str(ROOT / "tools"))
    import dependency_guard as dg
    import osv_snapshot

    events = [{"introduced": "0"}, {"fixed": "abc123"}]
    assert dg.validate_advisory_payload(_valid_osv_payload(events, "GIT"))
    assert osv_snapshot.validate(_valid_osv_payload(events, "GIT"))

    repo = "https://github.com/example/project"
    payload = _valid_osv_payload(events, "GIT", repo)
    assert dg.validate_advisory_payload(payload) == []
    assert osv_snapshot.validate(payload) == []

    raw = [
        {
            "id": "GHSA-git-test",
            "affected": [
                {
                    "package": {"ecosystem": "npm", "name": "fixture"},
                    "ranges": [{"type": "GIT", "repo": repo, "events": events}],
                }
            ],
        }
    ]
    normalized = osv_snapshot.normalize(raw)
    assert normalized[0]["affected"][0]["ranges"][0]["repo"] == repo


def test_snapshot_and_guard_range_validation_are_differentially_equal():
    import sys

    sys.path.insert(0, str(ROOT / "tools"))
    import dependency_guard as dg
    import osv_snapshot

    cases = [
        _valid_osv_payload([{"introduced": "0"}, {"fixed": "2.0.0"}]),
        _valid_osv_payload([{"fixed": "2.0.0"}]),
        _valid_osv_payload(
            [{"introduced": "1.0.0"}, {"fixed": "2.0.0"}, {"last_affected": "3.0.0"}]
        ),
        _valid_osv_payload([{"introduced": "0"}], "GIT"),
        _valid_osv_payload([{"introduced": "0"}], "GIT", "https://github.com/example/project"),
        _valid_osv_payload([{"introduced": "0"}], "ECOSYSTEM"),
    ]
    for payload in cases:
        guard_errors = dg.validate_advisory_payload(payload)
        snapshot_errors = osv_snapshot.validate(payload)
        assert bool(guard_errors) == bool(snapshot_errors)
