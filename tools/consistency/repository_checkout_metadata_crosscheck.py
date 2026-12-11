#!/usr/bin/env python3
"""Read-only cross-check of repository-local metadata and evidence against the central registry.

The tool consumes an externally prepared checkout directory. It never clones,
rewrites, approves, or repairs repository metadata.
"""

from __future__ import annotations

import argparse
import re
import subprocess
import sys
from pathlib import Path
from typing import Any, Callable

import yaml

ROOT = Path(__file__).resolve().parents[2]
DEFAULT_REGISTRY = ROOT / "registry" / "repositories.yaml"
SHA_RE = re.compile(r"^[0-9a-f]{40}$")


def read_yaml(path: Path) -> dict[str, Any]:
    value = yaml.safe_load(path.read_text(encoding="utf-8"))
    if not isinstance(value, dict):
        raise ValueError(f"{path}: YAML root must be a mapping")
    return value


def git_head(repo_dir: Path) -> str:
    return subprocess.check_output(
        ["git", "-C", str(repo_dir), "rev-parse", "HEAD"],
        text=True,
        stderr=subprocess.PIPE,
    ).strip()


def finding(
    repo: str,
    rule: str,
    severity: str,
    path: str,
    message: str,
    head: str | None = None,
    expected: Any = None,
    actual: Any = None,
) -> dict[str, Any]:
    return {
        "repository": repo,
        "head_sha": head,
        "rule_id": rule,
        "severity": severity,
        "path": path,
        "expected": expected,
        "actual": actual,
        "message": message,
    }


def validate_checkouts(
    registry: Any,
    checkouts_root: Path,
    head_resolver: Callable[[Path], str] = git_head,
) -> list[dict[str, Any]]:
    findings: list[dict[str, Any]] = []
    if not isinstance(registry, dict) or not isinstance(
        registry.get("repositories"), list
    ):
        return [
            finding(
                "<registry>",
                "REGISTRY_INVALID",
                "P0",
                "registry/repositories.yaml",
                "registry.repositories must be a list",
            )
        ]

    for row in registry["repositories"]:
        if not isinstance(row, dict) or not isinstance(row.get("name"), str):
            findings.append(
                finding(
                    "<unknown>",
                    "REGISTRY_ROW_INVALID",
                    "P0",
                    "registry/repositories.yaml",
                    "repository row/name invalid",
                )
            )
            continue

        name = row["name"]
        repo_dir = checkouts_root / name
        if not repo_dir.is_dir():
            findings.append(
                finding(
                    name,
                    "CHECKOUT_MISSING",
                    "P1",
                    str(repo_dir),
                    "repository checkout is missing",
                )
            )
            continue

        try:
            head = head_resolver(repo_dir)
        except (OSError, subprocess.CalledProcessError) as exc:
            findings.append(
                finding(
                    name,
                    "HEAD_UNRESOLVED",
                    "P1",
                    ".git",
                    f"cannot resolve exact checkout HEAD: {exc}",
                )
            )
            continue

        if not SHA_RE.fullmatch(head):
            findings.append(
                finding(
                    name,
                    "HEAD_INVALID",
                    "P0",
                    ".git/HEAD",
                    "checkout HEAD is not a full 40-character SHA",
                    head,
                )
            )
            continue

        metadata_path = repo_dir / ".atc" / "repository.yaml"
        if not metadata_path.is_file():
            if not row.get("exempt", False):
                findings.append(
                    finding(
                        name,
                        "REPOSITORY_METADATA_MISSING",
                        "P1",
                        ".atc/repository.yaml",
                        "required repository metadata file is missing",
                        head,
                    )
                )
        else:
            try:
                metadata = read_yaml(metadata_path)
                identity = metadata.get("repository")
                actual_name = identity.get("name") if isinstance(identity, dict) else None
                if actual_name != name:
                    findings.append(
                        finding(
                            name,
                            "REPOSITORY_IDENTITY_MISMATCH",
                            "P0",
                            ".atc/repository.yaml",
                            "local repository identity differs",
                            head,
                            name,
                            actual_name,
                        )
                    )
            except (OSError, yaml.YAMLError, ValueError) as exc:
                findings.append(
                    finding(
                        name,
                        "REPOSITORY_METADATA_INVALID",
                        "P1",
                        ".atc/repository.yaml",
                        str(exc),
                        head,
                    )
                )

        ownership_path = repo_dir / ".atc" / "ownership.yaml"
        if not ownership_path.is_file():
            findings.append(
                finding(
                    name,
                    "OWNERSHIP_METADATA_MISSING",
                    "P1",
                    ".atc/ownership.yaml",
                    "ownership metadata file is missing",
                    head,
                )
            )
        else:
            try:
                ownership = read_yaml(ownership_path)
                maintainers = ownership.get("maintainers")
                if (
                    ownership.get("repository") != name
                    or not isinstance(maintainers, list)
                    or not maintainers
                ):
                    findings.append(
                        finding(
                            name,
                            "OWNERSHIP_METADATA_INVALID",
                            "P1",
                            ".atc/ownership.yaml",
                            "repository identity and non-empty maintainers list are required",
                            head,
                            name,
                            ownership.get("repository"),
                        )
                    )
            except (OSError, yaml.YAMLError, ValueError) as exc:
                findings.append(
                    finding(
                        name,
                        "OWNERSHIP_METADATA_INVALID",
                        "P1",
                        ".atc/ownership.yaml",
                        str(exc),
                        head,
                    )
                )

        evidence_rel = row.get("evidence")
        if (
            not isinstance(evidence_rel, str)
            or not evidence_rel
            or Path(evidence_rel).is_absolute()
            or ".." in Path(evidence_rel).parts
            or "\\" in evidence_rel
        ):
            findings.append(
                finding(
                    name,
                    "EVIDENCE_PATH_INVALID",
                    "P0",
                    "registry/repositories.yaml",
                    "registry evidence path is missing or unsafe",
                    head,
                )
            )
            continue

        evidence_path = repo_dir / evidence_rel
        if not evidence_path.is_file():
            if not row.get("exempt", False):
                findings.append(
                    finding(
                        name,
                        "EVIDENCE_MISSING",
                        "P1",
                        evidence_rel,
                        "registry-declared evidence file is missing",
                        head,
                    )
                )
            continue

        try:
            evidence = read_yaml(evidence_path)
            if evidence.get("repository") != name:
                findings.append(
                    finding(
                        name,
                        "EVIDENCE_IDENTITY_MISMATCH",
                        "P0",
                        evidence_rel,
                        "evidence repository identity differs",
                        head,
                        name,
                        evidence.get("repository"),
                    )
                )

            bound = evidence.get("bound_commit")
            if bound != head:
                findings.append(
                    finding(
                        name,
                        "EVIDENCE_HEAD_STALE",
                        "P1",
                        evidence_rel,
                        "evidence is not bound to the exact checkout HEAD",
                        head,
                        head,
                        bound,
                    )
                )

            canonical_role = evidence.get("canonical_role")
            if isinstance(canonical_role, dict) and isinstance(
                canonical_role.get("canonical"), bool
            ):
                if canonical_role["canonical"] != row.get("canonical"):
                    findings.append(
                        finding(
                            name,
                            "CANONICAL_ROLE_MISMATCH",
                            "P0",
                            evidence_rel,
                            "evidence canonical role conflicts with central registry",
                            head,
                            row.get("canonical"),
                            canonical_role["canonical"],
                        )
                    )
        except (OSError, yaml.YAMLError, ValueError) as exc:
            findings.append(
                finding(name, "EVIDENCE_INVALID", "P1", evidence_rel, str(exc), head)
            )

    return findings


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--registry", type=Path, default=DEFAULT_REGISTRY)
    parser.add_argument(
        "--checkouts-root",
        type=Path,
        required=True,
        help="directory containing one exact Git checkout per registry repository",
    )
    args = parser.parse_args()

    try:
        registry = read_yaml(args.registry)
        findings = validate_checkouts(registry, args.checkouts_root)
    except (OSError, yaml.YAMLError, ValueError) as exc:
        print(f"REPOSITORY-CHECKOUT-METADATA FAIL: {exc}")
        return 1

    for item in findings:
        print(yaml.safe_dump(item, sort_keys=True).strip())

    if findings:
        print(f"REPOSITORY-CHECKOUT-METADATA FAIL: {len(findings)} finding(s)")
        return 1

    print(
        f"REPOSITORY-CHECKOUT-METADATA PASS: "
        f"{len(registry['repositories'])} exact-HEAD checkouts"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
