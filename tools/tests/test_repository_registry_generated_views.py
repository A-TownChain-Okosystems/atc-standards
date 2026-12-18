"""Regression tests for deterministic repository registry projections and profile gates."""

import importlib.util
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[2]


def load_module(name, path):
    spec = importlib.util.spec_from_file_location(name, ROOT / path)
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(module)
    return module


GENERATOR = load_module(
    "generate_repository_views",
    "tools/gen_views/generate_repository_views.py",
)
CROSSCHECK = load_module(
    "repository_registry_crosscheck",
    "tools/consistency/repository_registry_crosscheck.py",
)


def sample_registry():
    return {
        "schema_version": "1.0.0",
        "organization": "A-TownChain-Okosystems",
        "count": 2,
        "capabilities": {
            "kernel_contracts": {
                "canonical_repo": "atc-shivacore",
                "role": "contracts",
                "canonical_path": "docs/specs/SHIVA-KERNEL-REUSE-001.md",
            },
            "kernel_runtime": {
                "canonical_repo": "globus-os",
                "role": "runtime",
                "canonical_path": "modules/atc-shivacore/kernel",
            },
        },
        "repositories": [
            {
                "name": "globus-os",
                "id": "ATC-REPO-OS-001",
                "tier": "T1",
                "profile": "globus-os",
                "domain": "operating_system",
                "layer": "L4",
                "criticality": "C1",
                "security_class": "S4",
                "maturity_class": "C",
                "canonical": True,
                "evidence": ".atc/evidence/evidence.yaml",
                "exempt": False,
            },
            {
                "name": "atc-shivacore",
                "id": "ATC-REPO-KERN-001",
                "tier": "T1",
                "profile": "atc-shivacore",
                "domain": "kernel",
                "layer": "L1",
                "criticality": "C1",
                "security_class": "S4",
                "maturity_class": "A",
                "canonical": True,
                "evidence": ".atc/evidence/evidence.yaml",
                "exempt": False,
            },
        ],
    }


def source_evidence():
    return {
        "path": "registry/repositories.yaml",
        "source_commit_sha": "a" * 40,
        "git_blob_sha1": "b" * 40,
        "content_sha256": "c" * 64,
    }


def write_profile(path: Path, **overrides):
    profile = {
        "repo": "globus-os",
        "profile": "globus-os",
        "registry_id": "ATC-REPO-OS-001",
        "domain": "operating_system",
        "layer": "L4",
        "criticality": "C1",
        "security_class": "S4",
        "maturity_class": "C",
    }
    profile.update(overrides)
    path.write_text(
        "\n".join(f"{key}: {value}" for key, value in profile.items()) + "\n",
        encoding="utf-8",
    )


def profile_registry():
    return {
        "repositories": [
            {
                "name": "globus-os",
                "id": "ATC-REPO-OS-001",
                "profile": "globus-os",
                "domain": "operating_system",
                "layer": "L4",
                "criticality": "C1",
                "security_class": "S4",
                "maturity_class": "C",
            }
        ]
    }


class RepositoryRegistryGeneratedViewTests(unittest.TestCase):
    def test_projection_is_deterministic_and_sorted(self):
        view = GENERATOR.project_registry(sample_registry(), source_evidence())
        rendered = GENERATOR.render_view(view)

        self.assertEqual(rendered, GENERATOR.render_view(view))
        self.assertEqual(
            [item["key"] for item in view["capabilities"]],
            ["kernel_contracts", "kernel_runtime"],
        )
        self.assertEqual(
            [item["name"] for item in view["repositories"]],
            ["atc-shivacore", "globus-os"],
        )
        self.assertEqual(view["source"]["git_blob_sha1"], "b" * 40)
        self.assertEqual(len(view["source"]["content_sha256"]), 64)

    def test_projection_rejects_inventory_count_drift(self):
        registry = sample_registry()
        registry["count"] = 3
        with self.assertRaisesRegex(ValueError, "declared repository count"):
            GENERATOR.project_registry(registry, source_evidence())

    def test_projection_rejects_duplicate_repository_ids(self):
        registry = sample_registry()
        registry["repositories"][1]["id"] = registry["repositories"][0]["id"]
        with self.assertRaisesRegex(ValueError, "duplicate repository id"):
            GENERATOR.project_registry(registry, source_evidence())

    def test_source_evidence_rejects_dirty_registry(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            path = root / "repositories.yaml"
            path.write_text("test: value\n", encoding="utf-8")
            with (
                patch.object(GENERATOR, "ROOT", root),
                patch.object(GENERATOR, "git", side_effect=["false", "a" * 40, "b" * 40]),
            ):
                with self.assertRaisesRegex(ValueError, "differs from HEAD"):
                    GENERATOR.source_evidence(path)

    def test_source_evidence_binds_commit_and_blob(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            path = root / "repositories.yaml"
            path.write_text("test: value\n", encoding="utf-8")
            with (
                patch.object(GENERATOR, "ROOT", root),
                patch.object(
                    GENERATOR,
                    "git",
                    side_effect=["false", "b" * 40, "b" * 40, "a" * 40, "b" * 40],
                ),
            ):
                evidence = GENERATOR.source_evidence(path)
            self.assertEqual(evidence["source_commit_sha"], "a" * 40)
            self.assertEqual(evidence["git_blob_sha1"], "b" * 40)
            self.assertEqual(len(evidence["content_sha256"]), 64)

    def test_source_evidence_rejects_shallow_checkout(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            with (
                patch.object(GENERATOR, "ROOT", root),
                patch.object(GENERATOR, "git", return_value="true"),
            ):
                with self.assertRaisesRegex(ValueError, "full Git history is required"):
                    GENERATOR.source_evidence(root / "repositories.yaml")

    def test_profile_crosscheck_passes_matching_profile(self):
        with tempfile.TemporaryDirectory() as directory:
            profiles = Path(directory)
            write_profile(profiles / "globus-os.yaml")
            self.assertEqual(CROSSCHECK.validate_profiles(profile_registry(), profiles), [])

    def test_profile_crosscheck_rejects_field_drift(self):
        with tempfile.TemporaryDirectory() as directory:
            profiles = Path(directory)
            write_profile(profiles / "globus-os.yaml", layer="L3")
            errors = CROSSCHECK.validate_profiles(profile_registry(), profiles)
            self.assertTrue(any("layer='L3'" in error for error in errors))

    def test_profile_crosscheck_rejects_missing_profile(self):
        with tempfile.TemporaryDirectory() as directory:
            errors = CROSSCHECK.validate_profiles(profile_registry(), Path(directory))
            self.assertTrue(any("missing profile" in error for error in errors))

    def test_profile_crosscheck_rejects_orphan_profile(self):
        with tempfile.TemporaryDirectory() as directory:
            profiles = Path(directory)
            write_profile(profiles / "globus-os.yaml")
            (profiles / "orphan.yaml").write_text("repo: orphan\n", encoding="utf-8")
            errors = CROSSCHECK.validate_profiles(profile_registry(), profiles)
            self.assertTrue(any("orphan profile" in error for error in errors))


if __name__ == "__main__":
    unittest.main()
