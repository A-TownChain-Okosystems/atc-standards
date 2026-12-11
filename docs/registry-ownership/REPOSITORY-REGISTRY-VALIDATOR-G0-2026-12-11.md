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
11. Repository inventory items reject undeclared fields (`additionalProperties: false`).
12. JSON Schema date formats are asserted using `FormatChecker`.
13. Malformed YAML types (including list-valued IDs, layers, roles and lifecycle states) fail closed without raising an uncaught exception.
14. Schema validation errors stop semantic traversal, preventing malformed structures from reaching unsafe type-dependent checks.
15. Capability semantics are role-driven, not inferred from the capability key's spelling: `runtime` requires an active canonical owner; `specification` requires an active canonical candidate.
16. Roles `runtime`, `specification` and `contracts` require an explicit `canonical_path` in the schema.
17. Explicitly exempt inventory entries are not forced to declare a migration target; exemption does not permit them to own canonical capabilities.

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

- Exact PR head: `9535170d1f9aba2b2e2409c786312f52c50003cc`.
- Historical GitHub Actions result: 21/21 checks completed successfully on implementation head `9535170d1f9aba2b2e2409c786312f52c50003cc`; zero failed and zero pending on that head.
- Subsequent hardening commits added strict schema closure, role-driven path requirements, malformed-input handling and exemption semantics. The historical green run does not verify those later commits; the current PR head must pass its own complete CI run before acceptance.
- Focused tests cover valid runtime/contracts split, unknown owner, non-canonical runtime owner independent of key spelling, ambiguous legacy key, duplicate IDs/count drift, path traversal, non-canonical inventory migration requirements, exempt non-canonical inventory entries, non-canonical specification owner, required canonical paths for runtime/specification/contracts roles, JSON Schema validity, exact live-registry baseline conflict count (four findings), undeclared repository fields, invalid date formats and malformed YAML types.
- The live production registry is not rewritten or normalized by the validator. The test suite asserts that known conflicts remain visible.
- The validator CLI is not a mandatory main-branch gate yet. The gate rollout remains a separate owner-approved decision after normative registry reconciliation and generated-view integration.

## Acceptance

- Schema parses as YAML and declares JSON Schema 2020-12.
- Positive and negative regression cases pass.
- Existing registry and approved standards sources remain byte-for-byte unchanged.
- Strict schema rejects undeclared repository item fields and malformed date/type values.
- Role semantics enforce runtime/specification ownership independently of capability-key naming; runtime/specification/contracts roles require explicit canonical paths.
- CI is green on the recorded exact PR head.
- The validator's known baseline findings remain visible and are not suppressed.
