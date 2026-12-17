"""Regression tests for the central repository registry validator."""

import importlib.util
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
SPEC = importlib.util.spec_from_file_location(
    "repository_registry_validator", ROOT / "tools" / "repository_registry_validator.py"
)
MODULE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)


def valid_registry():
    return {
        "schema_version": "1.0.0",
        "organization": "A-TownChain-Okosystems",
        "count": 2,
        "capabilities": {
            "kernel_runtime": {
                "canonical_repo": "globus-os",
                "role": "runtime",
                "canonical_path": "modules/atc-shivacore/kernel",
            },
            "kernel_contracts": {
                "canonical_repo": "atc-shivacore",
                "role": "contracts",
                "canonical_path": "docs/specs/SHIVA-KERNEL-REUSE-001.md",
            },
        },
        "repositories": [
            {
                "name": "globus-os",
                "id": "ATC-REPO-OS-001",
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


def test_valid_split_ownership_passes():
    schema = yaml.safe_load(
        (ROOT / "schemas" / "repository-registry.schema.yaml").read_text(encoding="utf-8")
    )
    assert MODULE.validate_registry(valid_registry(), schema) == []


def test_unknown_capability_owner_fails_closed():
    data = valid_registry()
    data["capabilities"]["kernel_runtime"]["canonical_repo"] = "missing-repo"
    assert any("absent from repository inventory" in e for e in MODULE.validate_registry(data))


def test_noncanonical_runtime_owner_fails_closed():
    data = valid_registry()
    data["repositories"][0]["canonical"] = False
    data["repositories"][0]["status"] = "frozen"
    data["repositories"][0]["migrated_to"] = "other/path"
    assert any("not an active canonical repository" in e for e in MODULE.validate_registry(data))


def test_ambiguous_kernel_capability_fails_closed():
    data = valid_registry()
    data["capabilities"]["kernel"] = {"canonical_repo": "atc-shivacore", "role": "canonical"}
    assert any("ambiguous legacy capability key" in e for e in MODULE.validate_registry(data))


def test_duplicate_ids_and_count_drift_fail():
    data = valid_registry()
    data["repositories"][1]["id"] = data["repositories"][0]["id"]
    data["count"] = 9
    errors = MODULE.validate_registry(data)
    assert any("duplicate repository ID" in e for e in errors)
    assert any("declared 9 != actual 2" in e for e in errors)


def test_path_traversal_fails_closed():
    data = valid_registry()
    data["capabilities"]["kernel_runtime"]["canonical_path"] = "../kernel"
    assert any("traversal" in e for e in MODULE.validate_registry(data))


def test_noncanonical_inventory_requires_migration_target():
    data = valid_registry()
    data["repositories"][1]["canonical"] = False
    errors = MODULE.validate_registry(data)
    assert any("requires frozen/archived/deprecated status" in e for e in errors)
    assert any("requires migrated_to" in e for e in errors)


def test_noncanonical_specification_owner_fails_closed():
    data = valid_registry()
    data["repositories"][1]["canonical"] = False
    data["repositories"][1]["status"] = "frozen"
    data["repositories"][1]["migrated_to"] = "globus-os/modules/atc-shivacore/kernel"
    data["capabilities"]["vm_specification"] = {
        "canonical_repo": "atc-shivacore",
        "role": "specification",
    }
    errors = MODULE.validate_registry(data)
    assert any("canonical_repo 'atc-shivacore' is marked non-canonical" in e for e in errors)
    assert any("not an active normative-source candidate" in e for e in errors)


def test_schema_file_is_valid_yaml_and_declares_contract():
    import jsonschema
    import yaml

    schema = yaml.safe_load(
        (ROOT / "schemas" / "repository-registry.schema.yaml").read_text(encoding="utf-8")
    )
    jsonschema.Draft202012Validator.check_schema(schema)
    assert schema["$schema"] == "https://json-schema.org/draft/2020-12/schema"
    assert schema["type"] == "object"
    assert {"schema_version", "organization", "count", "capabilities", "repositories"} <= set(
        schema["required"]
    )


def test_live_registry_reports_known_ownership_conflicts():
    import yaml

    registry = yaml.safe_load((ROOT / "registry" / "repositories.yaml").read_text(encoding="utf-8"))
    schema = yaml.safe_load(
        (ROOT / "schemas" / "repository-registry.schema.yaml").read_text(encoding="utf-8")
    )
    errors = MODULE.validate_registry(registry, schema)
    assert any("ambiguous legacy capability key" in error for error in errors)
    assert any("vm_specification" in error and "non-canonical" in error for error in errors)
    assert any("consensus_algorithm" in error and "non-canonical" in error for error in errors)
    assert any("zero_knowledge_proofs" in error and "non-canonical" in error for error in errors)
    assert len(errors) == 4


def test_schema_rejects_undefined_repository_fields():
    import jsonschema

    schema = yaml.safe_load(
        (ROOT / "schemas" / "repository-registry.schema.yaml").read_text(encoding="utf-8")
    )
    data = valid_registry()
    data["repositories"][0]["unexpected"] = "must be rejected"
    errors = list(jsonschema.Draft202012Validator(schema).iter_errors(data))
    assert any("Additional properties are not allowed" in error.message for error in errors)


def test_schema_rejects_invalid_generated_date():
    import jsonschema

    schema = yaml.safe_load(
        (ROOT / "schemas" / "repository-registry.schema.yaml").read_text(encoding="utf-8")
    )
    data = valid_registry()
    data["generated"] = "2026-99-99"
    errors = list(
        jsonschema.Draft202012Validator(
            schema, format_checker=jsonschema.FormatChecker()
        ).iter_errors(data)
    )
    assert any("is not a 'date'" in error.message for error in errors)


def test_malformed_layer_fails_without_exception():
    data = valid_registry()
    data["repositories"][0]["layer"] = ["L4"]
    errors = MODULE.validate_registry(data)
    assert any("invalid layer" in error for error in errors)


def test_malformed_repository_id_fails_without_exception():
    data = valid_registry()
    data["repositories"][0]["id"] = ["ATC-REPO-OS-001"]
    errors = MODULE.validate_registry(data)
    assert any("invalid repository ID" in error for error in errors)


def test_malformed_capability_role_fails_without_exception():
    data = valid_registry()
    data["capabilities"]["kernel_runtime"]["role"] = ["runtime"]
    errors = MODULE.validate_registry(data)
    assert any("missing or invalid role" in error for error in errors)


def test_runtime_role_fails_for_noncanonical_owner_independent_of_key_name():
    data = valid_registry()
    data["repositories"][0]["canonical"] = False
    data["repositories"][0]["status"] = "frozen"
    data["repositories"][0]["migrated_to"] = "other/path"
    data["capabilities"]["kernel_runtime"] = {
        "canonical_repo": "globus-os",
        "role": "runtime",
        "canonical_path": "modules/atc-shivacore/kernel",
    }
    data["capabilities"]["kernel"] = {
        "canonical_repo": "globus-os",
        "role": "runtime",
        "canonical_path": "modules/atc-shivacore/kernel",
    }
    errors = MODULE.validate_registry(data)
    assert any(
        "runtime owner 'globus-os' is not an active canonical repository" in error
        for error in errors
    )


def test_schema_requires_canonical_path_for_runtime_spec_and_contract_roles():
    import jsonschema

    schema = yaml.safe_load(
        (ROOT / "schemas" / "repository-registry.schema.yaml").read_text(encoding="utf-8")
    )
    data = valid_registry()
    del data["capabilities"]["kernel_runtime"]["canonical_path"]
    errors = list(jsonschema.Draft202012Validator(schema).iter_errors(data))
    assert any("canonical_path" in error.message for error in errors)


def test_exempt_noncanonical_inventory_entry_does_not_require_migration():
    data = valid_registry()
    data["repositories"][1]["canonical"] = False
    data["repositories"][1]["exempt"] = True
    del data["capabilities"]["kernel_contracts"]
    assert MODULE.validate_registry(data) == []
