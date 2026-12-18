"""Regression tests for exact-HEAD repository metadata cross-checks."""

import importlib.util
import tempfile
import unittest
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
SPEC = importlib.util.spec_from_file_location(
    "repository_checkout_metadata_crosscheck",
    ROOT / "tools/consistency/repository_checkout_metadata_crosscheck.py",
)
MODULE = importlib.util.module_from_spec(SPEC)
assert SPEC.loader is not None
SPEC.loader.exec_module(MODULE)
validate_checkouts = MODULE.validate_checkouts


class CheckoutMetadataCrosscheckTests(unittest.TestCase):
    def make_checkout(
        self,
        root: Path,
        *,
        bound: str = "a" * 40,
        canonical: bool = True,
        metadata: bool = True,
        ownership: bool = True,
    ) -> None:
        repo = root / "demo"
        atc = repo / ".atc"
        atc.mkdir(parents=True)
        if metadata:
            (atc / "repository.yaml").write_text(
                yaml.safe_dump({"repository": {"name": "demo"}}), encoding="utf-8"
            )
        if ownership:
            (atc / "ownership.yaml").write_text(
                yaml.safe_dump({"repository": "demo", "maintainers": ["team-a"]}),
                encoding="utf-8",
            )
        (atc / "evidence.yaml").write_text(
            yaml.safe_dump(
                {
                    "repository": "demo",
                    "bound_commit": bound,
                    "canonical_role": {"canonical": canonical},
                }
            ),
            encoding="utf-8",
        )

    def registry(self):
        return {
            "repositories": [
                {
                    "name": "demo",
                    "canonical": True,
                    "evidence": ".atc/evidence.yaml",
                    "exempt": False,
                }
            ]
        }

    def test_exact_head_metadata_passes(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.make_checkout(root)
            self.assertEqual(validate_checkouts(self.registry(), root, lambda _: "a" * 40), [])

    def test_stale_evidence_commit_is_reported(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.make_checkout(root, bound="b" * 40)
            findings = validate_checkouts(self.registry(), root, lambda _: "a" * 40)
            self.assertIn("EVIDENCE_HEAD_STALE", {item["rule_id"] for item in findings})

    def test_canonical_role_conflict_is_p0(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.make_checkout(root, canonical=False)
            findings = validate_checkouts(self.registry(), root, lambda _: "a" * 40)
            self.assertIn(
                ("CANONICAL_ROLE_MISMATCH", "P0"),
                {(item["rule_id"], item["severity"]) for item in findings},
            )

    def test_missing_repository_metadata_is_reported(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.make_checkout(root, metadata=False)
            findings = validate_checkouts(self.registry(), root, lambda _: "a" * 40)
            self.assertIn("REPOSITORY_METADATA_MISSING", {item["rule_id"] for item in findings})

    def test_missing_ownership_is_reported(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.make_checkout(root, ownership=False)
            findings = validate_checkouts(self.registry(), root, lambda _: "a" * 40)
            self.assertIn("OWNERSHIP_METADATA_MISSING", {item["rule_id"] for item in findings})


if __name__ == "__main__":
    unittest.main()
