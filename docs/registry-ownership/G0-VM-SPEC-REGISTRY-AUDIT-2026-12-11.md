---
document_id: ATC-DOC-G0-VM-SPEC-REGISTRY-AUDIT-001
title: G0 VM Spec Freeze and Capability Consumer Audit
version: 0.1.0-DRAFT
status: PROPOSAL — NON-NORMATIVE
created: 2026-12-11
owner: A-TownChain-Okosystems
---

# G0 — VM Spec Freeze and Capability Consumer Audit

**Disposition: BLOCKED for spec freeze; PARTIAL for consumer discovery.** This report records a read-only source audit. It does not create normative VM requirements, approve ATC-VM-001, change the repository registry, or authorize kernel capability migration.

## 1. Governance alignment: ATC-STD-202 vs. SCR-0131

### Evidence

- `registry/repositories.yaml` blob `81cb6898001804d9a1c774e302cf39248d7860fc`: `vm_runtime -> a-townchain` with canonical path `components/vm`; inventory row `atc-vm` is frozen/non-canonical and migrated to `a-townchain/components/vm`; `vm_specification -> atc-vm`.
- `change-requests/SCR-0131.md` main blob `cdf2ffb297357e1d3e14f733ccba82c779154020`: remains PROPOSED and requires ownership distinction and consumer/compatibility analysis.
- `standards/repository/ATC-STD-202.md` blob `3e3cdd80109d9508cf7a8791f813965454c74972`: approved v1.2.0 §3a still says `atc-vm` is the standalone VM runtime and that `atc-node` builds on `atc-vm`. This is a normative conflict with the later SCR-0127 migration and current registry.
- `change-requests/SCR-0143.md` blob `fe6c08f983c284b2ed0d07e0095c2820eab3b69f` and `approval/APPROVAL-DECISION-2026-11-17-000-v1.3.1.md` blob `fd43024fe12df291d21ad9c0b83a5cd1f8e0fe2f`: establish the §9/§18 clarification. §9 is standard structure; §18 is approval. The Owner decision and review mandate are recorded under §14.1; SCR decision is governed by §20.

### Required governance sequence

1. Keep SCR-0131 PROPOSED. Its current branch has been amended to cite §§14–18 and §20 and explicitly record the approved ATC-STD-202 conflict.
2. Create/approve a dedicated SCR for ATC-STD-202 v1.2.0 §3a. Do not rewrite the approved historical version; issue a new version with runtime/specification roles separated.
3. Do not assign `vm_specification -> atclang` until ATC-VM-001 is complete, frozen and approved.
4. Only after both standards decisions, prepare the registry change and consumer migration.

PR #117 carries the SCR-0131 documentation correction; its current head must be validated and synchronized against current main before merge. The separate G0 proposal is PR #144.

## 2. ATC-VM-001 — spec-freeze gap assessment

### Current normative candidate

`atclang/specs/vm/SPEC.md` blob `1eea02ac3bdf1220bd761e3d50033619cd28577d` is `ATC-VM-001 v0.1.0-DRAFT`, status `SPEC-DRAFT`. It explicitly says data models are deferred until freeze and lists only four high-level requirements. Its own gate checklist is entirely unchecked.

`atc-vm/docs/specs/SPEC-OVERVIEW.md` blob `6a0714dbaf875192c7b8eb2a89346efd0e03b4e1` is also `0.1.0-DRAFT`; it identifies ATC-VM-001 in ATCLang as the intended normative source and says gas, error-code and conformance gaps remain.

### Runtime facts that the specification must cover

Current canonical source paths and blobs:

| Runtime source | Blob | Normative detail visible in implementation |
|---|---|---|
| `a-townchain/components/vm/src/vm.rs` | `54904bfda28eb8d0b81910ef1f9de0c4cc306e84` | Opcode model; u64 stack words; checked arithmetic; gas table `GAS_TABLE_V1`; 65,536-op, 4,096-stack and 65,536-storage limits; V1/V2 generation behavior; verifier and execution gate. |
| `a-townchain/components/vm/src/artifact.rs` | `122bf399f3c36db4a668d8f19187e6291bb11ac3` | ATCB container: magic, format, generation, LE op count, opcode stream, SHA-256 tail; error codes E-001..E-012 and byte offsets. |
| `a-townchain/components/vm/src/envelope.rs` | `b253ffc3ad2b3b2e8bcc15bd2810119304d52f5d` | Separate ATCE/0x02 envelope and domain-separated artifact hash; outer and inner formats independently versioned. |
| `a-townchain/components/vm/src/ops.rs` | `43e1ab6869b083a23c130e927ee043b3f49170ba` | Text assembler parser, accepted mnemonic set, fail-closed unknown-op handling. |

These code facts are **implementation evidence only**, not normative authority. They expose the gap between the existing draft and the actual runtime surface. The draft does not define ATCB, ATCE, opcode encodings/operands, the full error taxonomy, gas values, generation compatibility or the execution-gate contract.

### Required content before freeze

ATC-VM-001 needs a reviewed, internally consistent normative definition of:

1. Execution model: machine state, stack, frames/call convention, program counter, storage model, caller/context, host boundary and state-transition atomicity.
2. Opcode catalogue: stable opcode IDs, operand widths, stack effects, preconditions, postconditions, errors, gas cost and version/generation availability.
3. Artifact formats: ATCB and ATCE headers, byte order, length/count rules, digest domain, validation order, canonical encoding and malformed-input behavior.
4. Determinism: integer widths, overflow/division behavior, ordering, host inputs, forbidden nondeterminism, and reproducibility conditions.
5. Resource limits: code size, stack, storage, memory, call depth, execution budget and operator/consensus-supplied gas limits.
6. Error model: stable error codes, offsets, error precedence, revert semantics and no-partial-state-effect guarantees.
7. Compatibility: VM version, bytecode generation, protocol version, forward/backward compatibility and hard-fork behavior.
8. Security model: verifier/executor boundary, untrusted bytecode, denial-of-service controls, host-call authorization and state isolation.
9. Conformance package: positive/negative vectors, malformed artifact matrix, differential oracle independent from runtime implementation, property/fuzz tests, versioned fixtures and exact CI evidence.
10. Requirement traceability: every MUST has an ID, implementation mapping, test mapping, security impact and evidence status.

Do not fill these semantics by copying current Rust behavior blindly. Resolve design decisions first; otherwise the implementation becomes its own specification and oracle, contrary to ATC-VM-001's stated intent.

### Freeze decision

**Do not freeze ATC-VM-001 in this pass.** The current draft is an outline, not a complete normative contract. A freeze now would create a false governance milestone and lock unspecified protocol behavior. The correct next artifact is a structured spec-completion work package with owner decisions for unresolved semantics, followed by independent technical/security review and formal §18 approval.

## 2.1 P0 — ATCB v1 format conflict across frozen specification and runtime

A deeper cross-repository source comparison found a more fundamental blocker than the incomplete ATC-VM-001 outline: the frozen ATC-BC-001 bytecode contract and the canonical monorepo VM runtime describe incompatible ATCB-v1 formats.

### Exact source evidence

| Source | Blob | Declared status | Format contract |
|---|---|---|---|
| `atclang/specs/bytecode/SPEC.md` | `a0ea6df1066ec850d203fd049308559c1cb976b3` | ATC-BC-001 v1.0.0, SPEC-FROZEN (2026-10-06) | ATCB magic; 2-byte u16 big-endian format version; 4-byte u32 big-endian instruction count; big-endian operands; no checksum in the container; opcode catalogue ConstI64/LoadLocal/StoreLocal/Add…Call/Return/Jump/JumpIfFalse/Pop. |
| `a-townchain/components/vm/src/artifact.rs` | `122bf399f3c36db4a668d8f19187e6291bb11ac3` | Runtime implementation | ATCB magic; 1-byte container version 0x01; 1-byte generation; u32 little-endian operation count; little-endian operands; SHA-256 tail; opcode catalogue Push/Add/Sub/Mul/Div/Dup/Swap/Eq/Lt/Load/Store/Caller/Jump/JumpIfZero/JumpIfNotZero/Halt/Assert/Revert/RevertIf. |
| `a-townchain/components/vm/src/vm.rs` | `54904bfda28eb8d0b81910ef1f9de0c4cc306e84` | Runtime implementation | Executes the latter opcode set; u64 unsigned stack words; ATCB-v2 candidate instructions Assert/Revert/RevertIf; GAS_TABLE_V1 with 19 operations. |
| `a-townchain/standards/atc/candidates/ATC-BC-002-CANDIDATE.md` | `faf7544d865ef1c9361802b8570b63cd4d9ec8e6` | CANDIDATE / non-normative | States ATC-BC-001 remains unchanged and ATCB-v2 is a new generation; contains owner decision material, but is not ratified as a normative standard. |
| `a-townchain/standards/atc/candidates/ATC-SMART-CONTRACT-EXECUTION-001-CANDIDATE.md` | `c7af358bd22d898efbd8d8aa4973976abcb9561e` | CANDIDATE / non-normative | Integration contract references frozen ATC-BC-001, candidate ATC-BC-002, candidate ATC-SEC-EXEC-001 and approved ATC-STD-600; it does not resolve the ATCB-v1 incompatibility by itself. |
| `atclang/specs/vm/SPEC.md` | `1eea02ac3bdf1220bd761e3d50033619cd28577d` | ATC-VM-001 v0.1.0-DRAFT | Only four high-level VM requirements; no bytecode geometry, opcode mapping or version bridge. |
| `a-townchain/specs/ATC-VM-CONF-001-VM-CONFORMANCE.md` | `44bed77022cffdc95f761edd9ed1d6db665006f5` | SPEC-DRAFT | Chain-side conformance outline; no executable vector contract yet. |
| `atc-standards/change-requests/SCR-0129.md` | `7248d6ddc0c119c4258dccb4e47afa74ed84b69e` | PENDING_OWNER_APPROVAL | ATCB v1 normative carrier/SSOT assignment to ATCLang and RV-001 enforcement are still pending Owner approval. |

### Incompatibility — concrete protocol consequences

This is not a naming difference. The first six bytes and all subsequent parsing diverge:
- Frozen ATC-BC-001 reads bytes 4–5 as a big-endian u16 format version; runtime reads byte 4 as container version and byte 5 as generation.
- Frozen ATC-BC-001 uses big-endian counts/operands; runtime uses little-endian counts/operands.
- Frozen ATC-BC-001 has no in-container checksum; runtime requires a 32-byte SHA-256 tail.
- Opcode IDs have different meanings. For example, 0x02 is `LoadLocal` in ATC-BC-001 but `Add` in the runtime; 0x03 is `StoreLocal` in ATC-BC-001 but `Sub` in the runtime.
- The instruction models differ: signed i64 constants and function/local operations in ATC-BC-001 versus u64 stack words, vector storage and direct instruction-index jumps in the runtime.

Therefore the canonical runtime cannot be claimed to implement frozen ATC-BC-001 v1.0.0. A VM spec freeze that merely documents the runtime's current ATCB format would silently supersede or contradict a frozen normative bytecode standard.

### Required resolution sequence

1. **Do not change ATC-BC-001 in place.** Preserve its frozen version and exact evidence.
2. Resolve SCR-0129's pending Owner decision on ATCB normative carrier/SSOT assignment and classify the known ATCB copies under RV-001.
3. Create a dedicated, authorized change request for the format incompatibility. It must choose one explicit path:
   - bring the canonical VM runtime into conformance with frozen ATC-BC-001; or
   - approve a new, separately versioned bytecode family/generation and a formal migration/deprecation contract, preserving ATC-BC-001 for its existing consumers.
4. Reconcile ATC-BC-002 and ATC-SMART-CONTRACT-EXECUTION-001 against that choice. Owner-ratified option decisions in the SCE tracking documents do not make the candidate standards normative or authorize implementation/release.
5. Update ATC-VM-001 only after the bytecode format authority, versioning, parser boundary and opcode semantics are unambiguous.
6. Build independent golden vectors and a differential decoder from the approved specification, not from the canonical runtime implementation.
7. Run ATCLang compiler, VM parser, node admission and tooling consumers against the same vectors and exact source SHAs.

**Decision: ATC-VM-001 spec freeze is BLOCKED at P0.** The current runtime behavior must not be copied into ATC-VM-001 as normative text until this conflict is resolved. This finding also blocks the proposed `vm_specification` registry reassignment.

## 3. ShivaCore capability consumers and schema

### Source evidence

- Registry blob `81cb6898001804d9a1c774e302cf39248d7860fc` has broad `kernel -> atc-shivacore`; repository inventory marks `atc-shivacore` canonical.
- `globus-os/modules/atc-shivacore/kernel/Cargo.toml` blob `9043f13a948d55e9e039524b6cdb97b7801d69c7` is the active runtime crate.
- `atc-shivacore/STATUS.md` blob `9421f45a861e5e47eadc9eaaa4023d4932c37d77` explicitly names GlobusOS as implementation and CI owner.
- `atc-shivacore/docs/specs/SHIVA-KERNEL-REUSE-001.md` blob `dfd8744dabda2d136a501851f94fbcf8c550701d` defines the OS-neutral reusable kernel contract.
- `profiles/atc-shivacore.yaml` blob `8ddea2305311a87fac57296803c576c83e387ca7` currently classifies the support repository as `domain: kernel`. It does not distinguish runtime from contract/specification.
- `profiles/globus-os.yaml` is present in the profile inventory; its exact content and all profile consumers must be included in the next full local validation.

### Consumer-discovery result and limitation

Additional organization-wide default-branch searches were performed after the initial report:

| Search expression | Results returned | Interpretation |
|---|---:|---|
| `atc-shivacore` | 100 (result cap) | Broad references include source repos, monorepo mirrors, archived wiki/docs and ecosystem copies. |
| `globus-os/modules/atc-shivacore/kernel` | 100 (result cap) | Many references identify the canonical runtime path; many other hits are duplicated documentation/mirror trees. |
| `kernel_runtime` | 20 | No confirmed existing consumer of the proposed capability key; results are mostly unrelated file registers, ATCLang docs and mirrors. |
| `kernel_contracts` | 0 | No indexed consumer found for the proposed key. |
| `canonical_repo: atc-shivacore` | 4 | Central registry plus standards/mirror copies and one audit report. |

The result cap and duplicated monorepo/documentation trees mean these are discovery leads, not a complete consumer census. In particular, search results expose older paths such as `a-townchain/kernel/atc-shivacore/` and ecosystem copies such as `components/a-townchain/kernel/atc-shivacore/`; these must be classified as historical/mirror/support versus live runtime before changing ownership. Do not treat every textual reference as an executable consumer, and do not treat zero indexed results as proof of zero consumers.


GitHub code search on the organization's default branches returned:
- `vm_specification`: 9 results, primarily the canonical registry, SCR-0131, and repository/mirror copies.
- `canonical_repo: atc-shivacore`: 4 results, primarily the canonical registry, monorepo/mirror copies, and audit evidence.
- `kernel_runtime` and `kernel_contracts`: no matches for these proposed keys.
- `capabilities.kernel`: no direct matches.
- Search for `repo_registry_check.py` found the registry checker and its workflow invocation.

This is not a complete zero-consumer proof. GitHub code search is index-dependent and does not prove coverage of every private, generated, vendored, workflow, branch or external consumer. A full checkout/org-scope scan is required before changing keys.

### Expanded organization inventory and consumer classification (follow-up scan)

The linked GitHub installation exposes 33 repositories on their default `main` branches. The inventory was enumerated directly; targeted code searches were then scoped to each repository rather than relying only on one organization-wide query.

**Exact proposed-key and path search results (refreshed 2026-12-11):**

The linked installation's 33 registry repositories were enumerated from the current `registry/repositories.yaml` (Git blob SHA-1 `81cb6898001804d9a1c774e302cf39248d7860fc`). The following searches were scoped to that 33-repository set and each repository's indexed default branch:

| Search expression | Results | Classification |
|---|---:|---|
| `atc-shivacore` | 100 (result cap) | Broad references; result cap prevents a complete count. Includes support documentation, historical copies, file registers and audit material. |
| `modules/atc-shivacore/kernel` | 38 | Mostly path references in documentation, architecture/audit records and file registers; not evidence of executable consumers by itself. |
| `globus-os/modules/atc-shivacore/kernel` | 24 | Runtime ownership references in support docs, engineering/audit material and architecture documentation. |
| `kernel_runtime` | 6 | Hits in `a-townchain-os-docs` (file registers/archive references) and `atclang` (runtime reference documentation and determinism allowlist); no consumer of the proposed registry capability key was confirmed. |
| `kernel_contracts` | 0 | No indexed consumer found. |
| `kernel/atc-shivacore` | 2 | References in `atc-shivacore` support-module README files (`atc-security` and `atc-shivacore-tools`); not a runtime dependency declaration. |

The broad `atc-shivacore` query remains capped and cannot substantiate a complete repository count. Search results are index-dependent and are discovery evidence only; absence of a match does not prove absence of a consumer.

**Source classification evidence:**

| Repository/path | Exact evidence | Classification |
|---|---|---|
| `globus-os/modules/atc-shivacore/kernel/Cargo.toml` | blob `9043f13a948d55e9e039524b6cdb97b7801d69c7` | Active Rust kernel crate; canonical runtime location. |
| `globus-os/modules/atc-shivacore/STATUS.md` | blob `f8d95607565eb9b37202c2ed30aeae9fb3b134df` | Runtime/VMM status and implementation boundary; final M1.2 conformance freeze remains NOT YET. |
| `atc-shivacore/README.md` | blob `61bef10493254d9c851f6d2afee33ab701b217fa` | Explicitly says GlobusOS owns active kernel source; this repository provides contracts, HAL/ABI/boot specs and support material. |
| `atc-shivacore/.atc/repository.yaml` | blob `34e7c6dee37fd00e6299ef9290fd0f9b5dd73175` | Classifies the repository as `kernel-tooling`, not the active kernel runtime. |
| `atc-shivacore/.atc/ownership.yaml` | blob `71aa50ad708cb04ec733cb13b89e712ef422111c` | Names repository maintainers and architecture/security ownership. |
| `a-townchain/kernel/atc-shivacore/README.md` | blob `61bef10493254d9c851f6d2afee33ab701b217fa` | Supporting/migration documentation explicitly points to GlobusOS as active source; not a second runtime owner. |
| `a-townchain/kernel/atc-shivacore/Cargo.toml` | GitHub contents lookup returned 404 on `main` | No Cargo manifest at this candidate path; do not classify it as an executable kernel crate based on directory/documentation references alone. |
| `a-townchain-ecosystem/components/a-townchain/kernel/atc-shivacore/` | Search results include mirrored README/STATUS/architecture/spec files | Ecosystem mirror/documentation copy; not independent runtime evidence. |

**Result:** The semantic ownership split is supported by source evidence: `kernel_runtime -> globus-os/modules/atc-shivacore/kernel`; `kernel_contracts/support -> atc-shivacore`. The current broad `kernel -> atc-shivacore` registry key remains ambiguous and must be decomposed through an approved SCR.

**Additional manifest-boundary checks (main):**
- `globus-os/modules/atc-shivacore/kernel/Cargo.toml` exists (blob `9043f13a948d55e9e039524b6cdb97b7801d69c7`) and defines the active `shivacore` Rust kernel crate.
- `atc-shivacore/Cargo.toml` and `atc-shivacore/modules/atc-shivacore-tools/Cargo.toml` return 404; the support repository is not a root Cargo workspace or a second kernel crate at those paths.
- `atc-shivacore/modules/atc-security/Cargo.toml` exists (blob `9119a36969cbd22ecdc3adcb3154e49b2d5e06cc`) but declares a separate `atc_security` security-tools library, not the kernel runtime.
- `a-townchain/kernel/atc-shivacore/Cargo.toml` returns 404; the monorepo path is not a second executable kernel crate.

These checks strengthen the runtime-vs-support classification but do not replace the required full checkout scan of imports, scripts, workflows, vendored code and external consumers.

**Important limitation:** This is a repository-by-repository default-branch code-search census, not a complete checkout scan. GitHub code search can omit unindexed, generated, vendored, binary, external, branch-only and dynamically referenced consumers. The 33-repository enumeration and zero-hit results do not prove zero consumers. Before changing the key, still run a complete local checkout scan across tracked files, workflow YAML, scripts, manifests, profile metadata, generated views and external integration references, recording each repository HEAD and the scan artifact SHA-256.

### Schema/validator gap

- `schemas/repository.schema.yaml` blob `2b983f10d986ef7b32bd62c74b4f381c83304289` describes per-repository `.atc/repository.yaml`; it is **not** a schema for the central `registry/repositories.yaml`.
- No dedicated central repository-registry schema was found in the `schemas/` directory listing.
- `tools/repo_registry_check.py` blob `0d0bbf69fe08f42ee696f5bc85d7c8c36eb59efb` explicitly treats the capability map as informative and validates repository inventory rows/counts/layers/evidence paths. It does not validate capability keys, referenced repositories, uniqueness, semantic roles, runtime paths or cross-capability conflicts.
- `tools/consistency/registry_view_gate.py` blob `01571632b8088af5673e43fd384ad02d4977e6c3` pins generated views to `registry/standards.yaml`, not `registry/repositories.yaml`.
- `tools/gen_views/generate_views.py` blob `c061ffda46a03776e2283e49922c014c50e290d3` generates standards counts, README/manifest/status and `registry.lock` from `registry/standards.yaml`. `tools/gen_views/gen_registry_records.py` blob `227fc3d8b927d6643e880e64926798019c416422` also generates per-standard records from `registry/standards.yaml`; neither is a repository capability view generator.
- `tools/consistency/check_cross_registry.py` blob `f6c4420e143076d280ffaa41768409ce31d09720` checks standards registry, lock, taxonomy and generated views; it does not validate repository capability ownership.

**Finding:** Existing green registry consistency gates do not establish that capability ownership is valid. The central repository registry currently lacks a dedicated schema and a fail-closed capability semantic validator.

### Profile ownership and generated-view gate defects

Additional exact source checks identified two cross-registry gaps that must be included in the repository-registry gate:

| Source | Blob | Finding |
|---|---|---|
| `profiles/atc-shivacore.yaml` | `8ddea2305311a87fac57296803c576c83e387ca7` | Profile domain is broadly `kernel`; it does not distinguish runtime ownership from reusable kernel contracts/tooling. |
| `profiles/globus-os.yaml` | `ff323d4b79370a49696f2973a0f0ca30c48c5633` | Profile domain is `operating_system`; it does not declare the ShivaCore kernel-runtime ownership path. |
| `tools/consistency/registry_view_gate.py` | `01571632b8088af5673e43fd384ad02d4977e6c3` | The gate checks only `registry/standards.yaml`; it does not bind repository registry views. Its marker is named `ATC-REGISTRY-BLOB-SHA256` but the regex accepts 40 hex characters and the value is `git rev-parse HEAD:path`, i.e. a Git blob object ID (SHA-1), not SHA-256. |
| `tools/gen_views/generate_views.py` | `c061ffda46a03776e2283e49922c014c50e290d3` | Generates standards-only views and lock data from `registry/standards.yaml`. The generated-state marker uses `git hash-object` (Git blob SHA-1) under the misleading `...SHA256` label; `registry.lock` separately records a true SHA-256 of file bytes. |
| `tools/consistency/check_cross_registry.py` | `f6c4420e143076d280ffaa41768409ce31d09720` | R1–R11 cross-registry checks validate standards registry, standards files, taxonomy and standards-generated views; no repository capability/profile/.atc ownership cross-check exists. |

The default-branch Git tree contains no dedicated generated repository-capability view or repository-registry generator. Existing green standards-registry checks therefore do not prove repository-registry reproducibility.

**Required correction for the new repository gate:** use explicitly distinct names and algorithms:
- `repository_registry_git_blob_sha1`: 40-hex Git blob object ID from `git rev-parse HEAD:registry/repositories.yaml`.
- `repository_registry_sha256`: 64-hex SHA-256 of the exact registry file bytes.
- `source_commit_sha`: full 40-hex commit SHA that is the checked-out CI HEAD (recorded in CI evidence, not mislabeled as a file digest).

The generator and gate must independently recompute all three values, fail on drift, and compare the capability map against repository profiles and each repository's `.atc/repository.yaml` / `.atc/ownership.yaml`. Do not reuse the existing standards-only marker as proof of repository-registry validation.

### Required schema and consumer remediation

1. Define a versioned schema for `registry/repositories.yaml` covering capability keys, canonical repository references, role, optional canonical path, status compatibility, and repository inventory references.
2. Define explicit capability semantics: exactly one runtime implementation owner; specification authority only when approved normative artifacts exist; support/contract ownership must not be conflated with implementation ownership.
3. Add a fail-closed validator that rejects unknown repositories, archived/frozen runtime owners, invalid canonical paths, duplicate/overlapping owners, unresolved capability keys, and incompatible lifecycle states.
4. Add repository-registry view generation with an exact Git blob SHA anchor for `registry/repositories.yaml`; do not reuse the standards-only `registry_view_gate.py` as proof.
5. Add cross-registry checks for `registry/repositories.yaml`, repository profiles, .atc metadata, SCR/approval records, and canonical source path existence.
6. Scan all active repositories, workflows, scripts, generated files, integration mirrors, and external consumers from a complete checkout; document every consumer before a key migration.
7. Preserve backwards compatibility with a documented deprecation window or a single atomic migration if the schema/gates enforce no dual keys.

## 4. Proposed registry target — pending approval

The intended semantic split remains:

```yaml
capabilities:
  vm_runtime:
    canonical_repo: a-townchain
    canonical_path: components/vm

  vm_specification:
    # unresolved until ATC-VM-001 is frozen and approved

  kernel_runtime:
    canonical_repo: globus-os
    canonical_path: modules/atc-shivacore/kernel

  kernel_contracts:
    canonical_repo: atc-shivacore
```

This is an illustrative target only. Do not write it into the normative registry until the governance and validator work is approved and complete. In particular, do not introduce a null/empty canonical owner unless the new schema explicitly defines a pending/unassigned state.

## 5. Gate status

| Gate | Result |
|---|---|
| ATC-STD-202 / SCR-0131 conflict identified | PASS — correction proposal recorded |
| SCR-0131 approval reference aligned to v1.3.1 | PASS on PR branch; not merged |
| ATC-STD-202 amended via approved SCR | BLOCKED |
| ATC-VM-001 complete normative content | BLOCKED |
| ATC-VM-001 formal spec freeze | BLOCKED |
| Full ShivaCore consumer scan | PARTIAL — GitHub index only |
| Central repository-registry schema | GAP — not found |
| Capability semantic validator | GAP — current checker explicitly does not validate capability map |
| Repository-registry generated-view gate | GAP — existing gate anchors standards registry only |
| Registry diffs | PREPARED AS PROPOSAL ONLY |
| Owner approval / merge | NOT REQUESTED / NOT AUTHORIZED |

## 6. Next implementation package

1. Create a dedicated ATC-STD-202 change request resolving §3a against SCR-0127.
2. Create an ATC-VM-001 completion matrix; do not author normative opcode/gas/serialization decisions without owner-approved semantics.
3. Add the central repository-registry schema and capability validator as a separate implementation change with tests.
4. Run full org checkout consumer scan and record exact commit/path/blob evidence.
5. Produce registry-only proposed diffs after the new validator and consumer migration are in place.
6. Run standards CI, repository registry validation, generated-view reproducibility, cross-registry and affected consumer CI on exact SHAs.
7. Submit the approval package to the Owner under ATC-STD-000 §§14–18 and record the SCR decision under §20.

No runtime source, approved standard, central registry, generated view, or repository lifecycle state was changed in this audit.

## 7. SCR identifier allocation blocker

Do not create a new SCR file using `SCR-0144`. Live governance evidence already records an SCR-0144 namespace collision:

- `evidence/scr-reconciliation/GOV-02-conflict-SCR-0144.yaml` blob `b293a77a5974c4ae435b256bcc576709d48ea7d8` records a distinct KAI terminology change-request occurrence on a branch, an external technical-maturity report reference, and a third historical proposal reference that remains unbound.
- `registry/scr-conflicts.yaml` blob `08b4ef1159814d28ce61aa6921f8ad034f4caa3d` records SCR-0144 as `MULTI_REPOSITORY_REFERENCE_CONFLICT`, evidence status PARTIAL.
- `evidence/scr-reconciliation/GOV-01-main-inventory.yaml` blob `baf9bda923b338fbabfc545070f441f99bd3475a` explicitly records no canonical main SCR-0144 file and warns that absence from the scoped inventory does not prove global identifier availability.

Therefore the ATC-STD-202 §3a reconciliation request must remain an **unallocated SCR draft** until the canonical SCR allocator/Owner resolves the SCR-0144 collision and assigns a fresh identifier. Do not silently reuse, renumber or infer an available SCR ID. This is an additional formal blocker to the ATC-STD-202 alignment gate.
