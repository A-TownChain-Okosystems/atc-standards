#!/usr/bin/env python3
"""Generate and verify a deterministic projection of registry/repositories.yaml.

The central YAML registry remains the sole source of truth. This file is a
reviewable projection pinned to the exact Git blob and source commit.
"""

from __future__ import annotations

import argparse
import difflib
import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path
from typing import Any

import yaml

ROOT = Path(__file__).resolve().parents[2]
DEFAULT_REGISTRY = ROOT / "registry" / "repositories.yaml"
DEFAULT_OUTPUT = ROOT / "registry" / "repository-registry.generated.json"
SHA1_RE = re.compile(r"^[0-9a-f]{40}$")


def git(*args: str) -> str:
    return subprocess.check_output(
        ["git", *args], cwd=ROOT, text=True, stderr=subprocess.PIPE
    ).strip()


def source_evidence(registry_path: Path) -> dict[str, str]:
    """Bind the projection to the committed registry blob, not a dirty worktree."""
    try:
        relative_path = registry_path.resolve().relative_to(ROOT).as_posix()
    except ValueError as exc:
        raise ValueError("registry path must be inside the repository root") from exc

    shallow_state = git("rev-parse", "--is-shallow-repository")
    if shallow_state == "true":
        raise ValueError("full Git history is required to bind the registry source commit")
    if shallow_state != "false":
        raise ValueError("Git returned an invalid shallow-repository state")

    committed_blob = git("rev-parse", f"HEAD:{relative_path}")
    working_blob = git("hash-object", str(registry_path))
    if not SHA1_RE.fullmatch(committed_blob) or not SHA1_RE.fullmatch(working_blob):
        raise ValueError("Git returned an invalid blob object ID")
    if committed_blob != working_blob:
        raise ValueError(
            f"{relative_path} differs from HEAD; commit the registry before generating its view"
        )

    source_commit = git("log", "-1", "--format=%H", "--", relative_path)
    if not SHA1_RE.fullmatch(source_commit):
        raise ValueError("Git returned an invalid source commit SHA")
    commit_blob = git("rev-parse", f"{source_commit}:{relative_path}")
    if commit_blob != committed_blob:
        raise ValueError("last registry-changing commit does not contain the current registry blob")

    return {
        "path": relative_path,
        "source_commit_sha": source_commit,
        "git_blob_sha1": committed_blob,
        "content_sha256": hashlib.sha256(registry_path.read_bytes()).hexdigest(),
    }


def project_registry(registry: Any, evidence: dict[str, str]) -> dict[str, Any]:
    if not isinstance(registry, dict):
        raise ValueError("registry root must be a mapping")
    required = {"schema_version", "organization", "count", "capabilities", "repositories"}
    missing = required - registry.keys()
    if missing:
        raise ValueError(f"registry missing required fields: {', '.join(sorted(missing))}")

    capabilities = registry["capabilities"]
    repositories = registry["repositories"]
    if not isinstance(capabilities, dict) or not isinstance(repositories, list):
        raise ValueError("capabilities must be a mapping and repositories must be a list")
    if registry["count"] != len(repositories):
        raise ValueError(
            f"declared repository count {registry['count']} != inventory count {len(repositories)}"
        )

    capability_view: list[dict[str, Any]] = []
    for key, raw in sorted(capabilities.items()):
        if not isinstance(raw, dict):
            raise ValueError(f"capability {key!r} must be a mapping")
        owner = raw.get("canonical_repo")
        role = raw.get("role")
        if not isinstance(owner, str) or not owner.strip():
            raise ValueError(f"capability {key!r} has no canonical_repo")
        if not isinstance(role, str) or not role.strip():
            raise ValueError(f"capability {key!r} has no role")
        item: dict[str, Any] = {
            "key": key,
            "canonical_repo": owner,
            "role": role,
        }
        if "canonical_path" in raw:
            item["canonical_path"] = raw["canonical_path"]
        capability_view.append(item)

    repository_view: list[dict[str, Any]] = []
    seen_names: set[str] = set()
    seen_ids: set[str] = set()
    fields = (
        "name",
        "id",
        "tier",
        "profile",
        "domain",
        "layer",
        "criticality",
        "security_class",
        "maturity_class",
        "canonical",
        "status",
        "migrated_to",
        "evidence",
        "exempt",
    )
    for raw in repositories:
        if not isinstance(raw, dict):
            raise ValueError("repository inventory item must be a mapping")
        name = raw.get("name")
        repo_id = raw.get("id")
        if not isinstance(name, str) or not name.strip():
            raise ValueError("repository inventory item has invalid name")
        if not isinstance(repo_id, str) or not repo_id.strip():
            raise ValueError(f"repository {name!r} has invalid id")
        if name in seen_names:
            raise ValueError(f"duplicate repository name: {name}")
        if repo_id in seen_ids:
            raise ValueError(f"duplicate repository id: {repo_id}")
        seen_names.add(name)
        seen_ids.add(repo_id)
        repository_view.append({field: raw[field] for field in fields if field in raw})

    repository_view.sort(key=lambda item: item["name"])
    return {
        "view_kind": "ATC-REPOSITORY-REGISTRY-VIEW",
        "view_version": "1.0.0",
        "source": evidence,
        "schema_version": registry["schema_version"],
        "organization": registry["organization"],
        "declared_repository_count": registry["count"],
        "repository_count": len(repository_view),
        "capability_count": len(capability_view),
        "capabilities": capability_view,
        "repositories": repository_view,
    }


def render_view(view: dict[str, Any]) -> str:
    return json.dumps(view, ensure_ascii=False, indent=2, sort_keys=True) + "\n"


def generate(registry_path: Path, output_path: Path, check: bool) -> int:
    try:
        raw = yaml.safe_load(registry_path.read_text(encoding="utf-8"))
        evidence = source_evidence(registry_path)
        expected = render_view(project_registry(raw, evidence))
    except (OSError, yaml.YAMLError, ValueError, subprocess.CalledProcessError) as exc:
        print(f"REPOSITORY-REGISTRY-VIEW FAIL: {exc}")
        return 1

    if check:
        if not output_path.is_file():
            print(f"REPOSITORY-REGISTRY-VIEW FAIL: missing generated view {output_path}")
            return 1
        actual = output_path.read_text(encoding="utf-8")
        if actual != expected:
            print(
                "REPOSITORY-REGISTRY-VIEW FAIL: generated projection is stale; "
                "run tools/gen_views/generate_repository_views.py"
            )
            diff = difflib.unified_diff(
                actual.splitlines(keepends=True),
                expected.splitlines(keepends=True),
                fromfile=str(output_path),
                tofile="expected-generated-view",
            )
            sys.stdout.writelines(diff)
            return 1
        print(
            "REPOSITORY-REGISTRY-VIEW PASS: "
            f"{raw['count']} repositories / {len(raw['capabilities'])} capabilities; "
            f"Git blob SHA-1 {evidence['git_blob_sha1']}; "
            f"source commit {evidence['source_commit_sha']}"
        )
        return 0

    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(expected, encoding="utf-8")
    print(f"REPOSITORY-REGISTRY-VIEW GENERATED: {output_path}")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--registry", type=Path, default=DEFAULT_REGISTRY)
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--check", action="store_true", help="fail if the committed view is stale")
    mode.add_argument("--write", action="store_true", help="write the deterministic generated view")
    args = parser.parse_args(argv)
    return generate(args.registry, args.output, args.check)


if __name__ == "__main__":
    sys.exit(main())
