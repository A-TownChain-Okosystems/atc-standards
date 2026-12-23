#!/usr/bin/env python3
"""KAI Acceptance 2027 draft validator: local structure and registry binding only."""

import argparse
import hashlib
import json
import re
import sys
from pathlib import Path

DOMAINS = {
    "architecture_ssot",
    "implementation_code",
    "build_supply_chain",
    "ci_test_quality",
    "security_privacy",
    "interfaces_contracts",
    "performance_resources",
    "platform_hardware",
    "blockchain_protocol",
    "ai_data_models",
    "operations_recovery",
    "governance_release_docs",
}
GATES = tuple("G%d" % index for index in range(10))
APPLICABILITY = {"MANDATORY", "CONDITIONAL", "REFERENCE", "NOT_APPLICABLE"}
DELIVERY = {
    "PROPOSED",
    "MAPPED",
    "IMPLEMENTED",
    "RESIDUAL",
    "BLOCKED",
    "UNRESOLVED",
    "EXCLUDED",
}
VERIFICATION = {"PLANNED", "TESTED", "CI_VERIFIED", "E2E_VERIFIED", "VERIFIED"}
GATE_STATES = {"PENDING", "PASS", "FAIL", "BLOCKED", "NOT_APPLICABLE"}
SHA40 = re.compile(r"^[a-f0-9]{40}$")
SHA64 = re.compile(r"^[a-f0-9]{64}$")


def _field(line: str, key: str):
    """Read one scalar from the repository registry's inline YAML records."""
    match = re.search(
        r"(?:^|[, {])" + re.escape(key) + r":\s*([^,}]+)",
        line,
    )
    if not match:
        return None

    value = match.group(1).strip().strip("'").strip('"')
    if value == "true":
        return True
    if value == "false":
        return False
    if value == "null":
        return None
    return value


def load_registry(path: Path):
    """Load repository identity fields from the authoritative YAML registry."""
    text = path.read_text(encoding="utf-8")
    if not re.search(r"^repositories:\s*$", text, re.M):
        raise ValueError("repositories section missing")

    result = {}
    active = False
    for line in text.splitlines():
        if re.match(r"^repositories:\s*$", line):
            active = True
            continue
        if active and line and not line.startswith(" "):
            break
        if active and re.match(r"^\s+- \{name:", line):
            name = _field(line, "name")
            if not name or name in result:
                raise ValueError("missing or duplicate repository name: " + str(name))
            result[name] = {
                "repository_id": _field(line, "id"),
                "tier": _field(line, "tier"),
                "profile": _field(line, "profile"),
                "domain": _field(line, "domain"),
                "layer": _field(line, "layer"),
                "criticality": _field(line, "criticality"),
                "security_class": _field(line, "security_class"),
                "maturity_class": _field(line, "maturity_class"),
                "canonical": _field(line, "canonical"),
                "registry_exempt": _field(line, "exempt"),
                "registry_status": _field(line, "status"),
                "migrated_to": _field(line, "migrated_to"),
            }

    if not result:
        raise ValueError("no repository rows parsed")
    declared_count = re.search(r"^count:\\s*(\\d+)\\s*$", text, re.M)
    if declared_count and int(declared_count.group(1)) != len(result):
        raise ValueError(
            "declared repository count %s does not match %d registry rows"
            % (declared_count.group(1), len(result))
        )
    return result


def validate_run_ref(reference, repository):
    """Validate the composite GitHub workflow-attempt identity from PR #149."""
    errors = []
    required = (
        "repository",
        "workflow",
        "workflow_id",
        "run_id",
        "run_attempt",
        "tested_sha",
        "source_commit_sha",
        "source_tree_sha",
    )
    for key in required:
        if key not in reference:
            errors.append("evidence reference missing " + key)

    expected_repository = "A-TownChain-Okosystems/" + repository
    if reference.get("repository") != expected_repository:
        errors.append("evidence repository mismatch")

    for key in ("workflow_id", "run_id", "run_attempt"):
        if key in reference and (
            not isinstance(reference[key], int) or reference[key] <= 0
        ):
            errors.append(key + " must be positive integer")

    for key in ("tested_sha", "source_commit_sha", "source_tree_sha"):
        value = reference.get(key)
        if key in reference and (
            not isinstance(value, str) or not SHA40.fullmatch(value)
        ):
            errors.append(key + " must be full 40-hex SHA")

    if (
        reference.get("tested_sha")
        and reference.get("source_commit_sha")
        and reference["tested_sha"] != reference["source_commit_sha"]
    ):
        errors.append("source_commit_sha must equal tested_sha (PR #149)")
    return errors


def validate_profile(
    profile,
    registry_entry,
    filename="<memory>",
    expected_registry_sha=None,
):
    """Validate one profile against its authoritative repository registry row."""
    errors = []
    required = (
        "profile_version",
        "profile_key",
        "repository",
        "source_registry",
        "registry_blob_sha",
        "registry_metadata",
        "applicability",
        "applicability_reason",
        "domain_profiles",
        "delivery_status",
        "verification_level",
        "gates",
        "acceptance_basis",
        "findings",
        "verification_attestation",
    )
    for key in required:
        if key not in profile:
            errors.append(filename + ": missing " + key)
    if errors:
        return errors

    name = profile["repository"]
    metadata = profile["registry_metadata"]
    if not isinstance(metadata, dict):
        return [filename + ": registry_metadata must be an object"]

    if profile["profile_key"] != name:
        errors.append(filename + ": profile_key mismatch")
    if profile["source_registry"] != "registry/repositories.yaml":
        errors.append(filename + ": invalid source_registry")
    registry_sha = profile["registry_blob_sha"]
    if not isinstance(registry_sha, str) or not SHA40.fullmatch(registry_sha):
        errors.append(filename + ": registry_blob_sha must be 40-hex")
    if expected_registry_sha and registry_sha != expected_registry_sha:
        errors.append(
            filename + ": registry_blob_sha does not bind the exact registry blob"
        )
    if profile["acceptance_basis"] != "SCR-0127 (PROPOSED; owner decision pending)":
        errors.append(filename + ": SCR-0127 pending state must be preserved")
    if profile["applicability"] not in APPLICABILITY:
        errors.append(filename + ": invalid applicability")
    if not isinstance(profile["applicability_reason"], str) or not profile[
        "applicability_reason"
    ].strip():
        errors.append(filename + ": applicability_reason required")
    if profile["delivery_status"] not in DELIVERY:
        errors.append(filename + ": invalid delivery_status")
    if profile["verification_level"] not in VERIFICATION:
        errors.append(filename + ": invalid verification_level")

    if (
        metadata.get("registry_exempt") or not metadata.get("canonical")
    ) and profile["applicability"] == "MANDATORY":
        errors.append(
            filename
            + ": non-canonical or exempt repository cannot be silently marked MANDATORY"
        )

    domains = profile["domain_profiles"]
    if (
        not isinstance(domains, list)
        or not domains
        or len(domains) != len(set(domains))
    ):
        errors.append(filename + ": domain_profiles must be non-empty and unique")
    elif any(domain not in DOMAINS for domain in domains):
        errors.append(filename + ": unknown domain profile")

    for key, expected in registry_entry.items():
        if metadata.get(key) != expected:
            errors.append(filename + ": registry metadata mismatch: " + key)

    gates = profile["gates"]
    if not isinstance(gates, dict) or set(gates) != set(GATES):
        errors.append(filename + ": gates must define exactly G0-G9")
        gates = {}

    for gate_id, gate in gates.items():
        if not isinstance(gate, dict) or gate.get("state") not in GATE_STATES:
            errors.append(filename + ": invalid gate state " + gate_id)
            continue

        references = gate.get("evidence_refs")
        if not isinstance(references, list):
            errors.append(filename + ": evidence_refs must be array " + gate_id)
            continue
        for reference in references:
            if not isinstance(reference, dict):
                errors.append(filename + ": evidence ref must be object " + gate_id)
            else:
                errors.extend(
                    filename + ": " + gate_id + ": " + message
                    for message in validate_run_ref(reference, name)
                )

        if gate["state"] == "PASS" and not references:
            errors.append(
                filename + ": " + gate_id + " PASS requires exact run evidence"
            )
        if gate["state"] == "NOT_APPLICABLE" and not (
            isinstance(gate.get("not_applicable_reason"), str)
            and gate["not_applicable_reason"].strip()
        ):
            errors.append(
                filename
                + ": "
                + gate_id
                + " NOT_APPLICABLE requires not_applicable_reason"
            )

    attestation = profile["verification_attestation"]
    if profile["verification_level"] == "VERIFIED":
        if not isinstance(attestation, dict):
            errors.append(filename + ": VERIFIED requires verification_attestation")
        else:
            if not attestation.get("attestation_ref"):
                errors.append(filename + ": attestation_ref required")
            digest = attestation.get("sha256")
            if not isinstance(digest, str) or not SHA64.fullmatch(digest):
                errors.append(filename + ": attestation SHA-256 invalid")
            verifier_run = attestation.get("verifier_run")
            if not isinstance(verifier_run, dict):
                errors.append(filename + ": verifier_run required")
            else:
                errors.extend(
                    filename + ": attestation: " + message
                    for message in validate_run_ref(verifier_run, name)
                )

        for gate_id, gate in gates.items():
            if isinstance(gate, dict) and gate.get("state") not in {
                "PASS",
                "NOT_APPLICABLE",
            }:
                errors.append(filename + ": VERIFIED requires all gates PASS or N/A")
    return errors


def validate_tree(root: Path):
    """Validate profile inventory, registry SHA binding and draft domain set."""
    registry_path = root / "registry" / "repositories.yaml"
    registry = load_registry(registry_path)
    registry_bytes = registry_path.read_bytes()
    blob_header = b"blob " + str(len(registry_bytes)).encode() + b"\x00"
    registry_sha = hashlib.sha1(blob_header + registry_bytes).hexdigest()

    profile_dir = root / "acceptance" / "2027" / "repository-profiles"
    domain_dir = root / "acceptance" / "2027" / "domains"
    errors = []
    files = sorted(profile_dir.glob("*.json"))
    seen = {}

    for path in files:
        try:
            profile = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as exc:
            errors.append(str(path) + ": invalid JSON: " + str(exc))
            continue

        name = profile.get("repository")
        if not isinstance(name, str):
            errors.append(str(path) + ": repository missing")
            continue
        if name in seen:
            errors.append("duplicate profile: " + name)
            continue
        seen[name] = path
        if path.stem != name:
            errors.append(str(path) + ": filename must match repository key")
        if name not in registry:
            errors.append("profile absent from registry: " + name)
            continue
        errors.extend(
            validate_profile(
                profile,
                registry[name],
                str(path.relative_to(root)),
                registry_sha,
            )
        )

    if set(registry) != set(seen):
        errors.append(
            "profile inventory mismatch; missing="
            + str(sorted(set(registry) - set(seen)))
            + " extra="
            + str(sorted(set(seen) - set(registry)))
        )

    domain_files = sorted(domain_dir.glob("*.json"))
    if {path.stem for path in domain_files} != DOMAINS:
        errors.append("domain profile set must contain exactly 12 declared domains")
    for path in domain_files:
        try:
            domain = json.loads(path.read_text(encoding="utf-8"))
            if (
                domain.get("domain_id") != path.stem
                or domain.get("status") != "DRAFT"
                or domain.get("normative") is not False
            ):
                errors.append(
                    str(path) + ": domain must remain explicitly DRAFT/non-normative"
                )
        except (OSError, json.JSONDecodeError) as exc:
            errors.append(str(path) + ": invalid domain JSON: " + str(exc))

    schema_path = root / "schemas" / "kai-acceptance-profile.schema.json"
    try:
        import jsonschema

        schema = json.loads(schema_path.read_text(encoding="utf-8"))
        if schema.get("$schema") != "https://json-schema.org/draft/2020-12/schema":
            errors.append("schema must declare JSON Schema 2020-12")
        jsonschema.Draft202012Validator.check_schema(schema)
        schema_validator = jsonschema.Draft202012Validator(schema)
        for path in files:
            try:
                profile = json.loads(path.read_text(encoding="utf-8"))
            except (OSError, json.JSONDecodeError):
                continue
            for error in schema_validator.iter_errors(profile):
                errors.append(
                    "%s: JSON Schema: %s"
                    % (path.relative_to(root), error.message)
                )
    except ImportError:
        errors.append(
            "jsonschema is required; install the pinned repository requirements"
        )
    except Exception as exc:
        errors.append("schema validation failed: " + str(exc))

    return errors, len(registry), len(files), len(domain_files)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--root",
        type=Path,
        default=Path(__file__).resolve().parents[2],
    )
    args = parser.parse_args()
    errors, expected, actual, domains = validate_tree(args.root)
    print(
        "KAI Acceptance 2027: %d/%d repository profiles; %d/12 domain profiles"
        % (actual, expected, domains)
    )
    print("Scope: local structure and registry binding only.")
    print("API/artifact verification is not performed.")
    for error in errors:
        print("FAIL: " + error)
    if errors:
        return 1
    print("PASS: profile inventory, registry binding, domain set and local invariants.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
