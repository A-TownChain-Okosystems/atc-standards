#!/usr/bin/env python3
"""Validate the SCR-0145 draft schemas and six-target contract.

This is proposal validation, not a normative release verifier.
"""

from __future__ import annotations

import copy
import json
import re
from pathlib import Path

from jsonschema import Draft202012Validator

ROOT = Path(__file__).resolve().parents[1]
SCHEMAS = ROOT / "schemas" / "kai-os-unified-build"
TARGETS = {
    "native-x86_64",
    "native-aarch64",
    "linux-x86_64",
    "linux-aarch64",
    "windows-x86_64",
    "windows-aarch64",
}
SEMVER = re.compile(
    r"^(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)(?:-[0-9A-Za-z.-]+)?(?:\+[0-9A-Za-z.-]+)?$"
)
SHA = "a" * 64
COMMIT = "b" * 40


def load_schema(name: str) -> dict:
    path = SCHEMAS / name
    schema = json.loads(path.read_text(encoding="utf-8"))
    Draft202012Validator.check_schema(schema)
    print(f"PASS Draft 2020-12 schema: {path.relative_to(ROOT)}")
    return schema


def validate_release_identity(manifest: dict, version: str) -> None:
    expected_build_version = f"KAI-OS-{version}-20261125"
    if manifest["build_version"] != expected_build_version:
        raise AssertionError("build version does not bind product version/date")
    release_version = manifest["release_tag"].lstrip("v").split("-", 1)[0]
    if release_version != version:
        raise AssertionError("release tag does not bind product version")


def validate_unified_release_bindings(manifest: dict, version: str) -> None:
    validate_release_identity(manifest, version)
    source_digest = manifest["source_set_sha256"]
    if any(item["source_set_sha256"] != source_digest for item in manifest["target_manifests"]):
        raise AssertionError("release target source-set digest mismatch")


def main() -> int:
    source_schema = load_schema("unified-source-set.schema.json")
    target_schema = load_schema("target-build-manifest.schema.json")
    matrix_schema = load_schema("feature-capability-matrix.schema.json")
    release_schema = load_schema("unified-release-manifest.schema.json")
    update_plan_schema = load_schema("update-plan.schema.json")

    source_targets = set(target_schema["properties"]["build_target"]["enum"])
    matrix_targets = set(matrix_schema["properties"]["targets"]["items"]["enum"])
    capability_targets = set(
        matrix_schema["properties"]["features"]["items"]["properties"]["capabilities"]["items"][
            "properties"
        ]["target"]["enum"]
    )
    for name, actual in (
        ("target manifest", source_targets),
        ("matrix targets", matrix_targets),
        ("per-feature capabilities", capability_targets),
    ):
        if actual != TARGETS:
            raise AssertionError(f"{name}: expected {sorted(TARGETS)}, got {sorted(actual)}")

    version = "1.2.3"
    if not SEMVER.fullmatch(version):
        raise AssertionError("internal SemVer fixture invalid")

    source_instance = {
        "schema_version": "0.1.0",
        "product": "KAI-OS",
        "product_version": version,
        "source_set_id": "KAI-OS-SOURCE-1.2.3",
        "captured_at_utc": "2026-11-25T00:00:00Z",
        "repositories": [
            {
                "repository_full_name": "A-TownChain-Okosystems/globus-os",
                "commit_sha": COMMIT,
                "components": ["GlobusOS", "ShivaCore"],
            }
        ],
        "source_set_sha256": SHA,
    }
    Draft202012Validator(source_schema).validate(source_instance)
    print("PASS Unified Source Set fixture")

    for target in sorted(TARGETS):
        architecture = "aarch64" if target.endswith("aarch64") else "x86_64"
        manifest = {
            "schema_version": "0.3.0",
            "product": "KAI-OS",
            "product_version": version,
            "release_id": "KAI-OS-1.2.3",
            "build_version": "KAI-OS-1.2.3-20261125",
            "release_channel": "rc",
            "build_date_utc": "2026-11-25T00:00:00Z",
            "daily_build_counter": 1,
            "release_tag": "v1.2.3-rc.1",
            "source_set_id": "KAI-OS-SOURCE-1.2.3",
            "source_set_sha256": SHA,
            "build_id": f"fixture-{target}",
            "build_target": target,
            "architecture": architecture,
            "toolchain": {
                "builder_id": "fixture-builder",
                "compiler": "fixture-compiler",
                "linker": "fixture-linker",
                "runner_os": "fixture-runner",
            },
            "dependency_lock_sha256": SHA,
            "tests": [
                {
                    "test_level": "unit",
                    "status": "PASS",
                    "source_commit": COMMIT,
                    "evidence_uri": "https://example.invalid/evidence",
                }
            ],
            "artifact": {
                "filename": f"{target}.bin",
                "size_bytes": 1,
                "sha256": SHA,
                "media_type": "application/octet-stream",
                "signature_ref": "fixture-signature",
                "signature_verification": {
                    "verifier_id": "fixture-verifier",
                    "result": "VERIFIED",
                    "evidence_uri": "https://example.invalid/signature-verification",
                    "verified_payload_sha256": SHA,
                },
                "sbom_sha256": SHA,
            },
            "provenance": {
                "attestation_ref": "fixture-attestation",
                "attestation_sha256": SHA,
                "verification_evidence": {
                    "verifier_id": "fixture-verifier",
                    "result": "VERIFIED",
                    "evidence_uri": "https://example.invalid/provenance-verification",
                    "verified_attestation_sha256": SHA,
                },
            },
        }
        Draft202012Validator(target_schema).validate(manifest)
        validate_release_identity(manifest, version)
        if manifest["daily_build_counter"] < 1:
            raise AssertionError(f"{target}: daily build counter must be positive")
        wrong_build_version = dict(manifest)
        wrong_build_version["build_version"] = "KAI-OS-9.9.9-20261125"
        try:
            validate_release_identity(wrong_build_version, version)
        except AssertionError:
            pass
        else:
            raise AssertionError(f"{target}: mismatched build version was accepted")
        wrong_release_tag = dict(manifest)
        wrong_release_tag["release_tag"] = "v9.9.9-rc.1"
        try:
            validate_release_identity(wrong_release_tag, version)
        except AssertionError:
            pass
        else:
            raise AssertionError(f"{target}: mismatched release tag was accepted")
        wrong = dict(manifest)
        wrong["architecture"] = "x86_64" if architecture == "aarch64" else "aarch64"
        legacy_claim = copy.deepcopy(manifest)
        legacy_claim["artifact"]["signature_verified"] = True
        legacy_errors = list(Draft202012Validator(target_schema).iter_errors(legacy_claim))
        if not legacy_errors:
            raise AssertionError(
                f"{target}: producer-asserted signature_verified boolean was accepted"
            )
        errors = list(Draft202012Validator(target_schema).iter_errors(wrong))
        if not errors:
            raise AssertionError(f"{target}: architecture mismatch was accepted")
    print("PASS six target manifests and architecture binding")

    capabilities = [
        {"target": target, "status": "NOT_TESTED", "evidence": []} for target in sorted(TARGETS)
    ]
    matrix_instance = {
        "schema_version": "0.1.1",
        "product_version": version,
        "targets": sorted(TARGETS),
        "features": [
            {
                "feature_id": "KAI-TEST-001",
                "description": "Schema conformance fixture",
                "capabilities": capabilities,
            }
        ],
    }
    Draft202012Validator(matrix_schema).validate(matrix_instance)
    observed = [item["target"] for item in capabilities]
    if len(observed) != 6 or set(observed) != TARGETS:
        raise AssertionError("each feature must define exactly one capability per target")
    duplicate_matrix = {
        **matrix_instance,
        "features": [
            {
                **matrix_instance["features"][0],
                "capabilities": [capabilities[1], *capabilities[1:]],
            }
        ],
    }
    duplicate_errors = list(Draft202012Validator(matrix_schema).iter_errors(duplicate_matrix))
    if not duplicate_errors:
        raise AssertionError("duplicate/missing capability target was accepted")

    supported_matrix = copy.deepcopy(matrix_instance)
    supported_capability = supported_matrix["features"][0]["capabilities"][0]
    supported_capability["status"] = "NATIVE"
    supported_capability["implementation_ref"] = "src/native/feature.rs"
    supported_capability["evidence"] = ["https://example.invalid/native-evidence"]
    Draft202012Validator(matrix_schema).validate(supported_matrix)
    supported_capability.pop("implementation_ref")
    unsupported_claim_errors = list(
        Draft202012Validator(matrix_schema).iter_errors(supported_matrix)
    )
    if not unsupported_claim_errors:
        raise AssertionError("NATIVE capability without implementation/evidence was accepted")
    print("PASS feature capability matrix: six targets and evidence-bound support claims")

    release_manifest = {
        "schema_version": "0.1.0",
        "product": "KAI-OS",
        "product_version": version,
        "build_version": "KAI-OS-1.2.3-20261125",
        "release_channel": "rc",
        "build_date_utc": "2026-11-25T00:00:00Z",
        "daily_build_counter": 1,
        "release_id": "KAI-OS-1.2.3",
        "release_tag": "v1.2.3-rc.1",
        "source_set_id": "KAI-OS-SOURCE-1.2.3",
        "source_set_sha256": SHA,
        "target_manifests": [
            {
                "target_id": target,
                "manifest_uri": f"https://example.invalid/manifests/{target}.json",
                "manifest_sha256": SHA,
                "build_id": f"fixture-{target}",
                "source_set_sha256": SHA,
                "artifact_sha256": SHA,
                "sbom_sha256": SHA,
            }
            for target in sorted(TARGETS)
        ],
        "component_bindings": [
            {
                "component_id": component,
                "repository_full_name": "A-TownChain-Okosystems/globus-os",
                "canonical_path": f"components/{component.lower().replace(' ', '-')}",
                "commit_sha": COMMIT,
            }
            for component in (
                "ShivaCore",
                "GlobusOS",
                "A-TownChain",
                "ATC-VM",
                "ATCLang",
                "Aurora-AI",
                "Genesis Engine",
            )
        ],
        "signature": {
            "signature_uri": "https://example.invalid/release.sig",
            "signature_sha256": SHA,
            "key_id": "fixture-key",
            "algorithm": "fixture-algorithm",
            "signed_payload_sha256": SHA,
        },
    }
    Draft202012Validator(release_schema).validate(release_manifest)
    validate_unified_release_bindings(release_manifest, version)
    mismatched_source_digest = copy.deepcopy(release_manifest)
    mismatched_source_digest["target_manifests"][0]["source_set_sha256"] = "c" * 64
    try:
        validate_unified_release_bindings(mismatched_source_digest, version)
    except AssertionError:
        pass
    else:
        raise AssertionError("release accepted target/source-set digest mismatch")
    duplicate_release_target = copy.deepcopy(release_manifest)
    duplicate_release_target["target_manifests"][0] = duplicate_release_target["target_manifests"][
        1
    ]
    if not list(Draft202012Validator(release_schema).iter_errors(duplicate_release_target)):
        raise AssertionError("duplicate/missing release target was accepted")
    duplicate_component = copy.deepcopy(release_manifest)
    duplicate_component["component_bindings"][0] = duplicate_component["component_bindings"][1]
    if not list(Draft202012Validator(release_schema).iter_errors(duplicate_component)):
        raise AssertionError("duplicate/missing canonical component binding was accepted")
    mismatched_release = copy.deepcopy(release_manifest)
    mismatched_release["build_version"] = "KAI-OS-9.9.9-20261125"
    try:
        validate_release_identity(mismatched_release, version)
    except AssertionError:
        pass
    else:
        raise AssertionError("unified release manifest accepted mismatched product/build version")
    print(
        "PASS unified release manifest: six unique targets, seven unique component bindings, signature metadata"
    )

    update_plan = {
        "schema_version": "0.1.0",
        "plan_id": "KAI-UPDATE-FIXTURE-001",
        "release_id": "KAI-OS-1.2.3",
        "release_manifest_sha256": SHA,
        "target_id": "linux-x86_64",
        "source_version": "1.2.2",
        "target_version": "1.2.3",
        "update_strategy": "staged",
        "compatibility": {
            "decision": "requires_migration",
            "source_abi": "fixture-abi-1",
            "target_abi": "fixture-abi-2",
            "decision_evidence_uri": "https://example.invalid/compatibility",
        },
        "preflight": [
            {
                "check_id": "artifact_signature",
                "required": True,
                "expected_result": "signature verified by independent verifier",
                "evidence_uri": "https://example.invalid/preflight/signature",
            }
        ],
        "backup": {
            "required": True,
            "backup_type": "filesystem_snapshot",
            "scope": ["system", "application-state"],
            "restore_point_id": "fixture-restore-point",
            "verification_evidence_uri": "https://example.invalid/backup",
        },
        "migration": [
            {
                "step_id": "step-001",
                "sequence": 1,
                "operation_id": "quiesce_services",
                "preconditions": ["preflight passed"],
                "expected_postcondition": "services quiesced",
                "evidence_uri": "https://example.invalid/migration/1",
            }
        ],
        "post_update": [
            {
                "check_id": "boot_success",
                "required": True,
                "expected_result": "target release boots to verified login",
                "evidence_uri": "https://example.invalid/post-update/boot",
            }
        ],
        "recovery": {
            "rollback_supported": True,
            "rollback_method": "previous_slot",
            "rollback_trigger": ["boot verification failed"],
            "rollback_evidence_uri": "https://example.invalid/rollback",
            "rollforward_method": "repair staged target and retry under a new approved plan",
            "recovery_owner": "release-engineering",
        },
        "execution_policy": {
            "mode": "declarative_only",
            "approval_required": True,
            "stop_on_failed_gate": True,
            "manual_override_allowed": False,
        },
    }
    Draft202012Validator(update_plan_schema).validate(update_plan)
    invalid_backup = copy.deepcopy(update_plan)
    invalid_backup["backup"]["required"] = False
    if not list(Draft202012Validator(update_plan_schema).iter_errors(invalid_backup)):
        raise AssertionError("update plan without mandatory backup was accepted")
    invalid_override = copy.deepcopy(update_plan)
    invalid_override["execution_policy"]["manual_override_allowed"] = True
    if not list(Draft202012Validator(update_plan_schema).iter_errors(invalid_override)):
        raise AssertionError("update plan with manual gate override was accepted")
    invalid_rollback = copy.deepcopy(update_plan)
    invalid_rollback["recovery"]["rollback_method"] = "not_supported"
    if not list(Draft202012Validator(update_plan_schema).iter_errors(invalid_rollback)):
        raise AssertionError("rollback-enabled plan with unsupported rollback was accepted")
    print(
        "PASS update plan: preflight, mandatory backup, migration, post-update, recovery and fail-closed policy"
    )
    print("RESULT: SCR-0145 draft schema checks PASS")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
