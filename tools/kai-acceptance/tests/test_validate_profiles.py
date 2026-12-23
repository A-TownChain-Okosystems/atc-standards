import importlib.util
import json
import tempfile
import unittest
from pathlib import Path

import jsonschema

ROOT = Path(__file__).resolve().parents[3]
MODULE_PATH = ROOT / "tools" / "kai-acceptance" / "validate_profiles.py"
MODULE_SPEC = importlib.util.spec_from_file_location(
    "kai_acceptance_validator",
    MODULE_PATH,
)
if MODULE_SPEC is None or MODULE_SPEC.loader is None:
    raise RuntimeError("Unable to load KAI acceptance validator")
validator = importlib.util.module_from_spec(MODULE_SPEC)
MODULE_SPEC.loader.exec_module(validator)

REGISTRY_ENTRY = {
    "repository_id": "ATC-REPO-TEST-001",
    "tier": "T1",
    "profile": "test-repo",
    "domain": "blockchain",
    "layer": "L3",
    "criticality": "C1",
    "security_class": "S4",
    "maturity_class": "A",
    "canonical": True,
    "registry_exempt": False,
    "registry_status": None,
    "migrated_to": None,
}


def sample_profile():
    return {
        "profile_version": "0.1.0-DRAFT",
        "profile_key": "test-repo",
        "repository": "test-repo",
        "source_registry": "registry/repositories.yaml",
        "registry_blob_sha": "a" * 40,
        "registry_metadata": dict(REGISTRY_ENTRY),
        "applicability": "MANDATORY",
        "applicability_reason": "Test fixture.",
        "domain_profiles": ["blockchain_protocol"],
        "delivery_status": "UNRESOLVED",
        "verification_level": "PLANNED",
        "gates": {
            gate: {"state": "PENDING", "evidence_refs": []}
            for gate in validator.GATES
        },
        "acceptance_basis": "SCR-0127 (PROPOSED; owner decision pending)",
        "findings": [],
        "verification_attestation": None,
    }


class AcceptanceProfileTests(unittest.TestCase):
    def test_registry_declared_count_mismatch_rejected(self):
        registry_text = (
            "count: 2\n"
            "repositories:\n"
            "  - {name: test-repo, tier: T1, profile: test-repo}\\n"
        )
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "repositories.yaml"
            path.write_text(registry_text, encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "declared repository count"):
                validator.load_registry(path)

    def test_valid_unverified_profile(self):
        self.assertEqual(
            [],
            validator.validate_profile(sample_profile(), REGISTRY_ENTRY),
        )

    def test_sample_profile_matches_json_schema(self):
        schema_path = ROOT / "schemas" / "kai-acceptance-profile.schema.json"
        schema = json.loads(schema_path.read_text(encoding="utf-8"))
        jsonschema.Draft202012Validator(schema).validate(sample_profile())

    def test_unknown_domain_rejected(self):
        profile = sample_profile()
        profile["domain_profiles"] = ["parallel_domain"]
        self.assertTrue(
            any(
                "unknown domain" in error
                for error in validator.validate_profile(profile, REGISTRY_ENTRY)
            )
        )

    def test_pass_gate_requires_exact_run_reference(self):
        profile = sample_profile()
        profile["gates"]["G5"]["state"] = "PASS"
        self.assertTrue(
            any(
                "PASS requires" in error
                for error in validator.validate_profile(profile, REGISTRY_ENTRY)
            )
        )

    def test_verified_without_attestation_rejected(self):
        profile = sample_profile()
        profile["verification_level"] = "VERIFIED"
        for gate in profile["gates"].values():
            gate["state"] = "PASS"
            gate["evidence_refs"] = [
                {
                    "repository": "A-TownChain-Okosystems/test-repo",
                    "workflow": "ci.yml",
                    "workflow_id": 1,
                    "run_id": 2,
                    "run_attempt": 1,
                    "tested_sha": "b" * 40,
                    "source_commit_sha": "b" * 40,
                    "source_tree_sha": "c" * 40,
                }
            ]
        self.assertTrue(
            any(
                "verification_attestation" in error
                for error in validator.validate_profile(profile, REGISTRY_ENTRY)
            )
        )

    def test_registry_blob_sha_mismatch_rejected(self):
        profile = sample_profile()
        self.assertTrue(
            any(
                "exact registry blob" in error
                for error in validator.validate_profile(
                    profile,
                    REGISTRY_ENTRY,
                    expected_registry_sha="d" * 40,
                )
            )
        )

    def test_registry_metadata_mismatch_rejected(self):
        profile = sample_profile()
        profile["registry_metadata"]["canonical"] = False
        self.assertTrue(
            any(
                "metadata mismatch" in error
                for error in validator.validate_profile(profile, REGISTRY_ENTRY)
            )
        )

    def test_not_applicable_gate_requires_reason(self):
        profile = sample_profile()
        profile["gates"]["G5"]["state"] = "NOT_APPLICABLE"
        self.assertTrue(
            any(
                "not_applicable_reason" in error
                for error in validator.validate_profile(profile, REGISTRY_ENTRY)
            )
        )


if __name__ == "__main__":
    unittest.main()
