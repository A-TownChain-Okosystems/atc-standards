# ATC-EVIDENCE-CONTRACT-001 — Canonical Technical Evidence Contract

**Document class:** Standards draft  
**Status:** 0.1.0-DRAFT — not approved  
**Normative authority:** `atc-standards`  
**Control-plane consumer:** `a-townchain-ecosystem`  
**Contract version:** 1.0.0  
**Related standard:** `ATC-EVIDENCE-RUN-LEDGER-001`

## 1. Purpose and scope

This contract standardizes technical measurements and evidence artifacts used to evaluate KAI 2027 acceptance requirements for test stability, fuzzing/property testing, QEMU boot validation, and physical hardware acceptance.

It extends the existing Run-/Evidence-Lifecycle Registry. It does not replace that ledger, create a second workflow-run identity, or make the ecosystem repository a producer of component test results.

The contract separates Requirement, Measurement, Evidence Artifact, Validation, and Verification. These are distinct concepts and MUST NOT be collapsed into a single CI status.

## 2. Authority and ownership

- Canonical component repositories produce their own test and hardware measurements.
- GitHub Actions records execution facts. The GitHub-native run identity remains authoritative.
- The evidence artifact contains measurements, logs, manifests, seeds, and reproducibility data.
- `atc-standards` owns this contract and its normative lifecycle.
- `a-townchain-ecosystem` validates and aggregates references; it does not fabricate measurements or silently upgrade statuses.
- A component's evidence MUST identify the canonical repository and component owner.

## 3. Run identity — reuse the existing ledger

The primary identity of an execution attempt is exactly:

`(repository, workflow, run_id, run_attempt)`

This is inherited from `ATC-EVIDENCE-RUN-LEDGER-001`. Do not introduce `evidence_id`, `run_number`, or another globally competing run identifier as a primary identity.

A measurement is identified within its run by its domain and local target key, such as `test_id`, `target_id`, `profile_id`, or `platform_id`. These local keys do not replace the run identity.

Required run facts include repository, workflow name, `workflow_id`, `workflow_path`, `run_id`, `run_attempt`, `ref`, `event`, `tested_sha`, and GitHub conclusion. `workflow_id` and workflow path are mandatory provenance, not optional decoration. `run_number` MUST NOT be used as identity.

## 4. Source and artifact binding

Each evidence record MUST bind:
- `source.commit_sha`: exact 40-hex source commit tested.
- `source.tree_sha`: exact source tree.
- `run.tested_sha`: commit actually tested by the workflow.
- `artifacts[].artifact_id`: GitHub artifact identity.
- `artifacts[].sha256`: SHA-256 of the downloaded artifact ZIP bytes.
- `artifacts[].binding_manifest_path`: path inside the ZIP to the JSON binding manifest. The manifest MUST bind repository, workflow ID/path, run ID/attempt, tested SHA, source commit SHA, and source tree SHA; PR evidence additionally binds head, base, and merge SHAs.
- `produced_at`: RFC 3339 timestamp.

`source.commit_sha` MUST equal `run.tested_sha`, and `source.tree_sha` MUST equal the tree SHA returned by GitHub for that exact commit. For `pull_request` runs, `source.head_sha` and `source.base_sha` are mandatory and MUST remain distinct from `run.tested_sha`. The GitHub workflow-run `head_sha` MUST equal `source.head_sha`. If the tested SHA is a synthetic merge commit rather than the PR head, `source.merge_commit_sha` MUST equal `run.tested_sha`; the GitHub commit object MUST have exactly the recorded base and head SHAs as its two parents. The PR ref MUST resolve to `refs/pull/<number>/merge`. For non-PR runs, `run.tested_sha` MUST equal the GitHub workflow-run `head_sha`. A PR merge SHA MUST NOT be mislabeled as the PR head SHA.

Artifact existence and digest verification require an API-backed verifier that resolves the artifact, compares GitHub's API digest, hashes the downloaded ZIP bytes, and validates the attempt-binding manifest inside the ZIP. This manifest is required because GitHub's artifact metadata binds to a workflow run ID but does not independently distinguish a rerun attempt. JSON Schema validation alone is not proof of artifact integrity. If API verification is unavailable, the evidence remains unverified and cannot support `VERIFIED`.

The binding manifest uses these exact JSON keys:

```json
{
  "manifest_version": "1.0.0",
  "repository": "A-TownChain-Okosystems/<repo>",
  "workflow_id": 123456,
  "workflow_path": ".github/workflows/ci.yml",
  "run_id": 987654,
  "run_attempt": 1,
  "tested_sha": "<40-hex>",
  "source_commit_sha": "<40-hex>",
  "source_tree_sha": "<40-hex>"
}
```

For `pull_request` events it MUST additionally contain `source_head_sha`,
`source_base_sha`, and `source_merge_commit_sha` (use JSON `null` when the
tested commit is the PR head rather than a synthetic merge commit). These fields
are checked against the registry record and, for synthetic merges, the GitHub
commit object's exact two-parent relationship.

Corrections are append-only. A new measurement creates a new run attempt or a new run; a corrected record references the superseded run. Existing records are never silently overwritten.

## 5. Evidence domains and minimum acceptance

### 5.1 Test stability

For concurrency-sensitive suites, at least 20 consecutive executions are required under a pinned, identical environment and reproducible seed manifest. All 20 outcomes MUST be PASS.

The observed flaky rate is calculated from the outcome sequence:

`flaky_rate_pct = (N - modal_outcome_count) / N * 100`

A deterministic failure may have a zero flaky rate but still fails acceptance. Timeouts and crashes are non-PASS outcomes.

Quarantine is not a PASS. A quarantine record requires owner, issue URL, reason, compensating coverage, creation time, and expiry. Expired quarantine records are rejected. Expired or incomplete quarantine records fail validation.

### 5.2 Fuzzing and property testing

For each changed fuzz target:
- PR run: at least 1,800 seconds (30 minutes).
- Nightly run: at least 14,400 seconds (4 hours).
- Each changed invariant: at least 10,000 generated property cases, recorded as an explicit `invariant_id` to `generated_cases` mapping. The manifest also binds the version and SHA-256 digest of the target catalog.
- Seeds, seed manifest, corpus version, corpus digest, coverage summary, and source SHA are retained.
- Every crash, hang, sanitizer finding, or invariant violation is retained with a reproducer and minimized input when reproducible.

A finding is valid evidence of a defect, not a successful acceptance result. Any unresolved crash, hang, sanitizer finding, or invariant violation blocks the affected gate.

### 5.3 QEMU evidence

QEMU evidence MUST identify architecture, CPU profile, machine type, firmware mode (BIOS/UEFI), QEMU version, device topology digest, boot attempts, successful boots, panic/reset counts, and logs.

BIOS and UEFI are separate profiles. QEMU evidence proves only the tested emulator configuration. It MUST NOT be represented as physical hardware or HCL verification.

### 5.4 Physical hardware evidence

A hardware-support acceptance claim requires two distinct physical platform fingerprints. Each platform requires:
- at least 100 cold-start attempts, all successful;
- at least 86,400 seconds (24 hours) continuous stress;
- zero unexplained kernel panics;
- zero data-integrity errors;
- exact kernel source SHA and retained logs/protocols.

Two records for the same hardware fingerprint count as one platform. QEMU, mocks, and fixtures do not satisfy this requirement.

Hardware acceptance does not imply Secure Boot, TPM, IOMMU/DMA isolation, or other features unless those are separately measured.

## 6. Verification levels and status semantics

Delivery status and verification level are separate dimensions. Existing delivery status values remain unchanged. The verification level is one of `PLANNED`, `IMPLEMENTED`, `TESTED`, `CI_VERIFIED`, `E2E_VERIFIED`, `VERIFIED`.

A green CI run is not `VERIFIED`. A `VERIFIED` delivery record requires:
- `verification_level = VERIFIED`;
- resolved references to exact run identities;
- successful measurements for all required evidence domains;
- no unresolved blocking findings;
- API-backed confirmation of run identity and artifact SHA-256 digests;
- a trusted verification attestation identifying the verifier workflow run and timestamp.

Missing, stale, malformed, irreproducible, or API-unverified evidence MUST NOT support `VERIFIED`. Missing evidence maps to `RESIDUAL`; a failed required gate maps to `BLOCKED`.

The registry validator MUST NOT promote statuses. It validates declared facts and rejects unsupported `VERIFIED` claims.

## 7. Registry integration

The existing `DELIVERY_REGISTRY` remains the only delivery/status SSOT. Schema 1.1.0 adds:
- `evidence_contract`: contract and policy identity;
- `evidence_records`: append-only measurement records;
- `verification_level`: separate quality dimension on delivery records;
- `evidence_run_refs`: references using the existing composite run identity;
- `required_evidence_kinds`: per-delivery acceptance scope;
- `verification_attestation`: trusted API/digest verification receipt.

Existing URL-oriented `evidence_refs` remain intact. No second registry is introduced.

## 8. Validator requirements

The validator MUST fail closed on malformed SHA values, source/tested SHA mismatch, run repository/owner mismatch, duplicate run/domain/measurement identity, unresolved run references, malformed measurements, unsupported verification levels, and `VERIFIED` without resolved passing evidence and trusted API/digest attestation.

The validator's local structural result is not itself a GitHub API verification. External API and artifact-byte checks are a separate trusted verifier responsibility.

## 9. Migration and compatibility

Schema 1.1.0 is additive. Existing evidence URLs and delivery records remain readable. Existing records are not backfilled with invented measurements or verification levels. No record is upgraded to `VERIFIED` during migration.

The first implementation stage may register an empty `evidence_records` collection. Producers are onboarded only after schema and validator checks pass. Release gates are enforced only after the trusted API verifier is available and its evidence is independently tested.

## 10. Approval status

This document is a draft. It becomes normative only through the established `atc-standards` review and approval process. Implementation in `a-townchain-ecosystem` does not itself approve this standard.
