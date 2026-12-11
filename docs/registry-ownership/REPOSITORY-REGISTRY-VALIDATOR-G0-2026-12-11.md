# Central Repository Registry Schema and Validator — G0

**Status:** IMPLEMENTATION PROPOSAL — Draft PR; no normative registry changes.

## Scope

This change introduces:
- `schemas/repository-registry.schema.yaml`: JSON Schema 2020-12 contract for the central `registry/repositories.yaml` document.
- `tools/repository_registry_validator.py`: fail-closed structural and semantic validation.
- `tools/tests/test_repository_registry_validator.py`: regression tests for valid ownership splits and invalid states.
- `test-suite.yml`: executes the new regression suite on pull requests.

## Enforced invariants

1. Root document and required registry fields exist.
2. Declared repository count equals actual inventory size.
3. Repository names and IDs are unique.
4. Repository identity, layer, canonical flag and lifecycle metadata are structurally valid.
5. Every capability owner resolves to an inventory entry.
6. A capability's `canonical_repo` must be marked canonical in the repository inventory.
7. Runtime capability owners cannot be frozen, archived or deprecated.
8. Specification owners cannot be frozen, archived or deprecated.
9. Ambiguous legacy `kernel` capability is rejected; it must be decomposed into explicit runtime/contracts ownership.
10. Canonical paths reject absolute paths, traversal and backslashes.

## Deliberate non-goals

- No changes to `registry/repositories.yaml`.
- No reassignment of `vm_specification`, `kernel`, `consensus_algorithm` or any other capability.
- No automatic repository archive/deletion.
- No automatic SCR allocation.
- No claim that remote canonical paths exist: remote path verification and complete consumer discovery are separate follow-up gates and must use exact repository/ref/path evidence.
- No automatic conversion of implementation evidence into normative authority.

## Expected baseline findings

The current registry is expected to fail the new strict semantic validator because it contains known unresolved ownership states:
- `kernel` is an ambiguous legacy capability.
- `vm_specification` points to `atc-vm`, whose inventory state is non-canonical/frozen.
- `consensus_algorithm` and `zero_knowledge_proofs` also need reconciliation against the monorepo migration and current inventory ownership.

This is intentional. The validator must expose pre-existing governance debt rather than encode exceptions that silently bless it. The CLI has not yet been added as a required main-branch gate because the approved registry has not been reconciled; wiring a known-failing gate into all main PRs would be a separate owner-approved rollout decision.

## Verification

The PR CI runs the focused fixture-based regression suite. The live production registry is not rewritten or normalized by the validator. A separate exact-SHA audit must record its current failures before any owner-authorized registry correction.

## Acceptance

- Schema parses as YAML and declares JSON Schema 2020-12.
- Positive and negative regression cases pass.
- Existing registry and standards sources remain byte-for-byte unchanged.
- The validator's known baseline findings remain visible and are not suppressed.
