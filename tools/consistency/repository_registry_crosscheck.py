#!/usr/bin/env python3
"""Fail-closed cross-check between the repository SSOT and standards profiles."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path
from typing import Any

import yaml

ROOT = Path(__file__).resolve().parents[2]
DEFAULT_REGISTRY = ROOT / "registry" / "repositories.yaml"
DEFAULT_PROFILES = ROOT / "profiles"
PROFILE_FIELDS = {
    "repo": "name",
    "profile": "profile",
    "registry_id": "id",
    "domain": "domain",
    "layer": "layer",
    "criticality": "criticality",
    "security_class": "security_class",
    "maturity_class": "maturity_class",
}


def validate_profiles(registry: Any, profiles_dir: Path) -> list[str]:
    errors: list[str] = []
    if not isinstance(registry, dict) or not isinstance(registry.get("repositories"), list):
        return ["registry.repositories must be a list"]

    expected_files: set[str] = set()
    seen_names: set[str] = set()
    seen_ids: set[str] = set()

    for index, row in enumerate(registry["repositories"]):
        prefix = f"repositories[{index}]"
        if not isinstance(row, dict):
            errors.append(f"{prefix}: expected mapping")
            continue
        name = row.get("name")
        repo_id = row.get("id")
        profile_name = row.get("profile")
        if not isinstance(name, str) or not name.strip():
            errors.append(f"{prefix}.name: invalid")
            continue
        if not isinstance(repo_id, str) or not repo_id.strip():
            errors.append(f"{prefix}.id: invalid")
            continue
        if name in seen_names:
            errors.append(f"{prefix}.name: duplicate {name!r}")
        if repo_id in seen_ids:
            errors.append(f"{prefix}.id: duplicate {repo_id!r}")
        seen_names.add(name)
        seen_ids.add(repo_id)

        if not isinstance(profile_name, str) or not profile_name.strip():
            errors.append(f"{prefix}.profile: missing or invalid")
            continue
        if "/" in profile_name or "\\" in profile_name or profile_name in {".", ".."}:
            errors.append(f"{prefix}.profile: unsafe profile name {profile_name!r}")
            continue

        filename = f"{profile_name}.yaml"
        expected_files.add(filename)
        profile_path = profiles_dir / filename
        if not profile_path.is_file():
            errors.append(f"{prefix}: missing profile {profile_path}")
            continue
        try:
            profile = yaml.safe_load(profile_path.read_text(encoding="utf-8"))
        except (OSError, yaml.YAMLError) as exc:
            errors.append(f"{profile_path}: cannot load profile: {exc}")
            continue
        if not isinstance(profile, dict):
            errors.append(f"{profile_path}: profile root must be a mapping")
            continue

        for profile_field, registry_field in PROFILE_FIELDS.items():
            expected = row.get(registry_field)
            actual = profile.get(profile_field)
            if actual != expected:
                errors.append(
                    f"{profile_path}:{profile_field}={actual!r} "
                    f"!= registry {registry_field}={expected!r}"
                )

    actual_files = {
        item.name for item in profiles_dir.glob("*.yaml") if item.is_file()
    }
    for orphan in sorted(actual_files - expected_files):
        errors.append(f"orphan profile not referenced by registry: {orphan}")
    for missing in sorted(expected_files - actual_files):
        errors.append(f"registry profile missing from profile directory: {missing}")
    return errors


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--registry", type=Path, default=DEFAULT_REGISTRY)
    parser.add_argument("--profiles", type=Path, default=DEFAULT_PROFILES)
    args = parser.parse_args(argv)
    try:
        registry = yaml.safe_load(args.registry.read_text(encoding="utf-8"))
    except (OSError, yaml.YAMLError) as exc:
        print(f"REPOSITORY-PROFILE-CROSSCHECK FAIL: cannot load registry: {exc}")
        return 1

    errors = validate_profiles(registry, args.profiles)
    if errors:
        for error in errors:
            print(f"FAIL: {error}")
        print(f"REPOSITORY-PROFILE-CROSSCHECK FAIL: {len(errors)} finding(s)")
        return 1
    print(
        f"REPOSITORY-PROFILE-CROSSCHECK PASS: "
        f"{len(registry['repositories'])} repository profiles match the registry"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
