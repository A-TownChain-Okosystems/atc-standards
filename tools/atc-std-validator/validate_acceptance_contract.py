#!/usr/bin/env python3
"""Validate KAI-AC-2027 contract, schema and example evidence record.

Runs in the existing ATC Standards CI. Uses the repository's pinned jsonschema
dependency and fails closed on malformed or incomplete contract artifacts.
"""
from __future__ import annotations

import json
import re
from pathlib import Path

import yaml
from jsonschema import Draft202012Validator, FormatChecker

ROOT = Path(__file__).resolve().parents[2]
SCHEMA_PATH = ROOT / "schemas/kai-os-acceptance-2027.schema.json"
EXAMPLE_PATH = ROOT / "contracts/system/KAI-OS-ACCEPTANCE-2027.example.json"
CONTRACT_PATH = ROOT / "contracts/system/KAI-OS-ACCEPTANCE-2027.md"

def load_json(path: Path):
    with path.open(encoding="utf-8") as handle:
        return json.load(handle)

def main() -> int:
    schema = load_json(SCHEMA_PATH)
    example = load_json(EXAMPLE_PATH)
    Draft202012Validator.check_schema(schema)
    validator = Draft202012Validator(schema, format_checker=FormatChecker())
    errors = sorted(\n        validator.iter_errors(example), key=lambda error: list(map(str, error.absolute_path))\n    )
    if errors:
        for error in errors:
            location = ".".join(map(str, error.absolute_path)) or "<root>"
            print(f"FAIL {EXAMPLE_PATH.relative_to(ROOT)}:{location}: {error.message}")
        return 1

    contract_text = CONTRACT_PATH.read_text(encoding="utf-8")
    match = re.match(r"^---\n(.*?)\n---\n", contract_text, re.S)
    if not match:
        print("FAIL KAI-AC-2027: missing YAML front matter")
        return 1
    metadata = yaml.safe_load(match.group(1))
    expected = {
        "document_id": "KAI-AC-2027",
        "status": "draft",
        "normative": False,
        "allocation_status": "NOT_ASSIGNED",
    }
    for key, value in expected.items():
        if metadata.get(key) != value:
            print(f"FAIL KAI-AC-2027: front matter {key!r} must equal {value!r}")
            return 1

    contract_ids = set(re.findall(r"\|\s*(AC-[A-Z]+-\d{3})\s*\|", contract_text))
    schema_ids = set(schema["properties"]["metric_id"]["enum"])
    if contract_ids != schema_ids:
        print(\n            f"FAIL metric ID drift: contract-only={sorted(contract_ids - schema_ids)}, schema-only={sorted(schema_ids - contract_ids)}"\n        )
        return 1

    if example.get("status") == "BLOCKED" and not example.get("limitations"):
        print("FAIL BLOCKED example must explain its limitation")
        return 1

    print(\n        "PASS KAI-AC-2027: Draft 2020-12 schema valid; example valid; front matter and metric catalog consistent"\n    )
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
