---
document_id: ATC-AUDIT-REPOSITORY-METADATA-2026-12-11
title: Repository Metadata and Evidence Cross-Registry Audit
version: 0.1.0-DRAFT
status: AUDIT EVIDENCE — NON-NORMATIVE
created: 2026-12-11
source_registry_commit: 6b814d8415d4a785016e100caa44a33b1c1509e3
source_registry_blob: 81cb6898001804d9a1c774e302cf39248d7860fc
---

# Repository Metadata and Evidence Cross-Registry Audit

**Scope:** Read-only audit of repository metadata and evidence against the central registry. No source metadata, registry, profiles, standards, lifecycle state, or evidence files were modified.

## 1. Inventory coverage

The live GitHub installation exposed 33 repositories matching the current registry inventory. Direct default-branch content retrieval found:

- `.atc/repository.yaml`: present in 31 of 33 repositories.
- Missing at retrieval time: `atc-engineering`, `atc-ide` (GitHub Contents API returned 404 for this path).
- The two 404 results mean the files are absent or not accessible at that path; they are not silently treated as valid metadata.
- This is a path-level API audit, not a local full-checkout scan. It does not inspect all branches, submodules, vendored code, workflows, scripts or external consumers.

## 2. Field-boundary findings

The central registry row and the repository-local metadata are not identical schemas and must not be compared by naive key equality.

| Central registry | `.atc/repository.yaml` | Profile | Evidence |
|---|---|---|---|
| `name` | `repository.name` | `repo` | `repository` |
| `domain` | `project.domain` | `domain` | not a canonical field |
| `maturity_class` (A/B/C) | `repository.maturity` (R-level) | `maturity_class` (A/B/C) | `maturity_class` (A/B/C) |
| `security_class` | not present in sampled local repository metadata | `security_class` | not authoritative here |
| `canonical` | not present in sampled local repository metadata | not present | `canonical_role.canonical` |

**Required mapping rule:** the profile remains the documented intermediate compliance contract for registry-owned fields. `.atc/repository.yaml` carries repository-local identity and operational metadata. The evidence document binds implementation/test claims to a commit and contains a canonical-role assertion. These must be checked using explicit field mappings and source precedence, not by treating every file as a duplicate registry.

## 3. Confirmed metadata inconsistencies

### 3.1 ShivaCore canonical-role conflict

Exact sources on the audited default branches:

- Registry: `registry/repositories.yaml`, Git blob `81cb6898001804d9a1c774e302cf39248d7860fc`, inventory row `atc-shivacore`: `canonical: true`, domain `kernel`.
- Profile: `profiles/atc-shivacore.yaml`, blob `8ddea2305311a87fac57296803c576c83e387ca7`: domain `kernel`, layer `L1`, security class `S4`, maturity class `A`.
- Local identity: `atc-shivacore/.atc/repository.yaml`, blob `34e7c6dee37fd00e6299ef9290fd0f9b5dd73175`: `project.domain: kernel-tooling`, classification `INFRA`, maturity `R3`.
- Evidence: `atc-shivacore/.atc/evidence/evidence.yaml`, blob `f28906fdaba2720507cf41626a5c5e1dd4514f77`: `canonical_role.capability: kernel-support`, `canonical_role.canonical: false`.

The evidence file explicitly scopes this repository as support/specification/tooling and names GlobusOS as the canonical kernel implementation. The central registry's `canonical: true` therefore overstates the repository's broad kernel ownership unless the registry capability is narrowed to the support/contracts role. This is a real semantic conflict, not a formatting difference. Do not repair either side without the required Owner/SCR decision.

### 3.2 Evidence commit bindings are stale on sampled repositories

The following current default-branch HEADs were resolved through the GitHub commit API. The evidence files' `bound_commit` values were compared against these exact heads:

| Repository | Evidence `bound_commit` | Current main HEAD | Commits behind |
|---|---|---|---:|
| `globus-os` | `c413af90ca4bf929e774473a3dbd8f14a1ff5527` | `4bb01acc4c953fa26d745a2ccb10f66348183c8d` | 12 |
| `atc-shivacore` | `dd5d4bc46f87c3b125b7472e276b6f99cc286a64` | `d817de2deccb348f7f3bc82eb13ec015992aa7b8` | 4 |
| `atclang` | `ab51f152b2abe3038269a3e1e7d04727bf8ecfa8` | `d27766782cf9bad6f34c900c86c5002eea9212f7` | 17 |
| `a-townchain` | `720c3271016700860afdaf8c009887dd7b9075a5` | `43815cc87abe0d5d8b09cec7416d7041093ae991` | 12,436 |
| `aurora-ai` | `0f23703fdf1163fe1e78307e1b60c1c4fe0fc358` | `e05b172b9fe65a5fd7b5e27f8c77558422e67cf6` | 310 |
| `genesis-engine` | `f95047d63c3ca7304b0e3a003998a15cc09f26ca` | `3c2be8c11c00bf5b6a1a4de87760004e9c5d35ef` | 1 |

A stale evidence binding does not prove that the historical tests failed. It proves that the evidence file does not establish test status for the current HEAD. Those repositories must not be promoted to current-head TESTED/CI_VERIFIED/VERIFIED based on these old bindings.

Additional sampled metadata:
- `a-townchain-os/.atc/evidence/evidence.yaml`: `bound_commit: pending`.
- `a-townchain-os-docs/.atc/evidence/evidence.yaml`: `bound_commit: pending`.
- `atclang/.atc/evidence/evidence.yaml` says tests are `not_verified`, despite retaining historical test records.
- `globus-os/.atc/evidence/evidence.yaml` explicitly says its bound run is TESTED, not CI_VERIFIED, and lists open security/conformance/boot residuals.

## 4. Ownership and responsibility metadata

The eight sampled core repositories (`a-townchain-os`, `atclang`, `a-townchain-os-docs`, `atc-shivacore`, `a-townchain`, `globus-os`, `aurora-ai`, `genesis-engine`) have identical `.atc/ownership.yaml` assignments: maintainers `ShivaCoreDev` and `aurora-superagent`; security, architecture and release teams all `ShivaCoreDev`.

This is a broad shared assignment, not proof that the same team has repository-specific accountable ownership or authority for every domain. It should be checked against repository CODEOWNERS, branch protection, team membership and the Owner/approval model. No owner assignment was changed.

## 5. Required cross-registry gate contract

The next implementation should be a read-only checkout validator with explicit source precedence:

1. Parse the central registry and validate its schema/semantic invariants.
2. Resolve each inventory repository to an exact repository HEAD SHA; fail closed if the repository is unavailable, inaccessible, or the branch SHA cannot be resolved.
3. Read the registry-selected profile and compare registry-owned fields: `name`, `id`, `domain`, `layer`, `criticality`, `security_class`, `maturity_class`.
4. Read `.atc/repository.yaml` and compare only explicitly mapped identity fields. Do not equate R-level maturity with A/B/C maturity class.
5. Read `.atc/ownership.yaml`; validate maintainers and responsibility groups against an approved owner/team source. Missing or unresolvable teams are findings, not auto-repaired.
6. Read the registry-declared evidence path (currently `.atc/evidence/evidence.yaml`); require repository identity, canonical-role compatibility, and `bound_commit == exact HEAD` for current-head evidence claims.
7. Validate every referenced SCR and approval record against the canonical governance location, its status, approval decision, applicable standard version, and exact source commit. A file reference alone is not approval evidence.
8. Emit machine-readable findings with repository, exact HEAD SHA, file path, file blob SHA, rule ID, expected/actual values, severity and status.
9. Keep findings separate from automatic remediation. The tool must never rewrite metadata, allocate SCR IDs, approve changes, or infer Owner intent.

Suggested initial severity:
- P0: registry/evidence canonical-role contradiction; false current-head verification claim; missing approval evidence for a normative ownership change.
- P1: stale evidence binding; missing required repository metadata; unresolved accountable owner/team.
- P2: non-authoritative metadata drift or incomplete descriptive fields.

## 6. Current conclusion

**Metadata audit: PARTIAL, with confirmed actionable findings.**

- 31/33 repositories expose `.atc/repository.yaml` at the expected default-branch path; 2 returned 404.
- Sampled profile files match the registry on their declared fields; the earlier PR #146 profile gate covers all 33 profiles.
- ShivaCore has a confirmed registry-vs-evidence canonical-role contradiction.
- Six sampled repositories have stale evidence bindings, from 1 to 12,436 commits behind current main.
- Two sampled evidence files have `bound_commit: pending`.
- The eight sampled ownership files use identical broad team assignments.
- A full 33-repository checkout, full ownership/evidence file scan, CODEOWNERS/team validation, and SCR/approval-reference validation are still not complete.

No normative registry, profile, repository-local metadata, evidence file, lifecycle state, or standard was changed by this audit.
