#!/usr/bin/env python3
"""Fail-closed structural and semantic validation for registry/repositories.yaml.

This validator deliberately does not rewrite or repair registry data. It reports
legacy ownership conflicts so that governance-approved changes can resolve them.
"""

from __future__ import annotations

import argparse
import re
import sys
from datetime import date
from pathlib import Path

import jsonschema
import yaml

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_REGISTRY = ROOT / "registry" / "repositories.yaml"
REQUIRED_REPOSITORY_FIELDS = {
    "name",
    "id",
    "domain",
    "layer",
    "criticality",
    "security_class",
    "maturity_class",
    "canonical",
    "evidence",
    "exempt",
}
ALLOWED_LAYERS = {f"L{i}" for i in range(8)}
ALLOWED_STATUSES = {"active", "frozen", "archived", "deprecated"}
AMBIGUOUS_LEGACY_CAPABILITIES = {"kernel"}


def validate_registry(registry: object, schema: object | None = None) -> list[str]:
    errors: list[str] = []
    if schema is not None:
        try:
            jsonschema.Draft202012Validator.check_schema(schema)
            schema_input = dict(registry) if isinstance(registry, dict) else registry
            if isinstance(schema_input, dict) and isinstance(schema_input.get("generated"), date):
                schema_input["generated"] = schema_input["generated"].isoformat()
            schema_errors = [
                "schema: " + error.message
                for error in sorted(
                    jsonschema.Draft202012Validator(
                        schema, format_checker=jsonschema.FormatChecker()
                    ).iter_errors(schema_input),
                    key=lambda item: list(item.absolute_path),
                )
            ]
            if schema_errors:
                return schema_errors
        except jsonschema.SchemaError as exc:
            return [f"schema definition invalid: {exc.message}"]
    if not isinstance(registry, dict):
        return ["root: expected mapping"]
    for field in ("schema_version", "organization", "count", "capabilities", "repositories"):
        if field not in registry:
            errors.append(f"root: missing required field '{field}'")
    if errors:
        return errors
    if registry["schema_version"] != "1.0.0":
        errors.append("schema_version: expected '1.0.0'")
    if not isinstance(registry["organization"], str) or not registry["organization"].strip():
        errors.append("organization: expected non-empty string")

    repositories = registry["repositories"]
    if not isinstance(repositories, list):
        return errors + ["repositories: expected list"]
    if not isinstance(registry["count"], int) or isinstance(registry["count"], bool):
        errors.append("count: expected integer")
    elif registry["count"] != len(repositories):
        errors.append(f"count: declared {registry['count']} != actual {len(repositories)}")

    names: set[str] = set()
    ids: set[str] = set()
    by_name: dict[str, dict] = {}
    for index, repo in enumerate(repositories):
        prefix = f"repositories[{index}]"
        if not isinstance(repo, dict):
            errors.append(f"{prefix}: expected mapping")
            continue
        missing = REQUIRED_REPOSITORY_FIELDS - repo.keys()
        if missing:
            errors.append(f"{prefix}: missing fields {', '.join(sorted(missing))}")
            continue
        name, repo_id = repo["name"], repo["id"]
        if not isinstance(name, str) or not name.strip():
            errors.append(f"{prefix}.name: expected non-empty string")
            continue
        if name in names:
            errors.append(f"{prefix}.name: duplicate repository '{name}'")
        names.add(name)
        by_name[name] = repo
        if not isinstance(repo_id, str) or not re.fullmatch(r"ATC-REPO-[A-Z0-9-]+", repo_id):
            errors.append(f"{prefix}.id: invalid repository ID")
        else:
            if repo_id in ids:
                errors.append(f"{prefix}.id: duplicate repository ID '{repo_id}'")
            ids.add(repo_id)
        if repo["canonical"] is not True and repo["canonical"] is not False:
            errors.append(f"{prefix}.canonical: expected boolean")
        if not isinstance(repo["layer"], str) or repo["layer"] not in ALLOWED_LAYERS:
            errors.append(f"{prefix}.layer: invalid layer '{repo['layer']}'")
        if repo.get("status") is not None and (
            not isinstance(repo["status"], str) or repo["status"] not in ALLOWED_STATUSES
        ):
            errors.append(f"{prefix}.status: invalid lifecycle status")
        if (
            repo.get("canonical") is False
            and not repo.get("exempt")
            and (
                not isinstance(repo.get("status"), str)
                or repo.get("status") not in {"frozen", "archived", "deprecated"}
            )
        ):
            errors.append(
                f"{prefix}: non-canonical repository requires frozen/archived/deprecated status"
            )
        if (
            repo.get("canonical") is False
            and not repo.get("exempt")
            and not repo.get("migrated_to")
        ):
            errors.append(f"{prefix}: non-canonical repository requires migrated_to")

    capabilities = registry["capabilities"]
    if not isinstance(capabilities, dict) or not capabilities:
        errors.append("capabilities: expected non-empty mapping")
        return errors
    for key, capability in capabilities.items():
        prefix = f"capabilities.{key}"
        if not isinstance(key, str) or not re.fullmatch(r"[a-z][a-z0-9_]*", key):
            errors.append(f"{prefix}: invalid capability key")
            continue
        if not isinstance(capability, dict):
            errors.append(f"{prefix}: expected mapping")
            continue
        owner = capability.get("canonical_repo")
        if not isinstance(owner, str) or not owner.strip():
            errors.append(f"{prefix}.canonical_repo: expected non-empty repository name")
            continue
        repo = by_name.get(owner)
        if repo is None:
            errors.append(f"{prefix}: owner '{owner}' is absent from repository inventory")
            continue
        role = capability.get("role")
        if not isinstance(role, str) or role not in {
            "canonical",
            "runtime",
            "specification",
            "contracts",
            "support",
        }:
            errors.append(f"{prefix}.role: missing or invalid role")
        if repo.get("canonical") is not True:
            errors.append(
                f"{prefix}: canonical_repo '{owner}' is marked non-canonical in repository inventory"
            )
        status = repo.get("status")
        inactive = (
            status in {"frozen", "archived", "deprecated"}
            if isinstance(status, str)
            else status is not None
        )
        if role == "specification" and (repo.get("canonical") is not True or inactive):
            errors.append(
                f"{prefix}: specification owner '{owner}' is not an active normative-source candidate"
            )
        if key in AMBIGUOUS_LEGACY_CAPABILITIES:
            errors.append(
                f"{prefix}: ambiguous legacy capability key; split runtime/contracts ownership"
            )
        if role == "runtime" and (repo.get("canonical") is not True or inactive):
            errors.append(
                f"{prefix}: runtime owner '{owner}' is not an active canonical repository"
            )
        canonical_path = capability.get("canonical_path")
        if canonical_path is not None:
            if not isinstance(canonical_path, str) or not canonical_path.strip():
                errors.append(f"{prefix}.canonical_path: expected non-empty relative path")
            elif (
                canonical_path.startswith("/")
                or ".." in Path(canonical_path).parts
                or "\\" in canonical_path
            ):
                errors.append(
                    f"{prefix}.canonical_path: absolute paths, traversal and backslashes are forbidden"
                )
        if capability.get("note") is not None and not isinstance(capability["note"], str):
            errors.append(f"{prefix}.note: expected string")

    return errors


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--registry", type=Path, default=DEFAULT_REGISTRY)
    args = parser.parse_args()
    try:
        data = yaml.safe_load(args.registry.read_text(encoding="utf-8"))
    except (OSError, yaml.YAMLError) as exc:
        print(f"REPOSITORY-REGISTRY FAIL: cannot load {args.registry}: {exc}")
        return 1
    try:
        schema = yaml.safe_load(
            (ROOT / "schemas" / "repository-registry.schema.yaml").read_text(encoding="utf-8")
        )
    except (OSError, yaml.YAMLError) as exc:
        print(f"REPOSITORY-REGISTRY FAIL: cannot load schema: {exc}")
        return 1
    errors = validate_registry(data, schema)
    if errors:
        print("REPOSITORY-REGISTRY FAIL:")
        for error in errors:
            print(f" - {error}")
        return 1
    print(
        f"REPOSITORY-REGISTRY PASS: {len(data['repositories'])}/{data['count']} repositories; "
        f"{len(data['capabilities'])} capability owners structurally consistent"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
