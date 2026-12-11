---
document_id: ATC-DOC-G0-OWNERSHIP-001
title: G0 VM and ShivaCore Registry Ownership Reconciliation
version: 0.1.0-DRAFT
status: PROPOSAL — NON-NORMATIVE
created: 2026-12-11
owner: A-TownChain-Okosystems
source_registry: registry/repositories.yaml
source_registry_blob: 81cb6898001804d9a1c774e302cf39248d7860fc
---

# G0 — VM and ShivaCore Registry Ownership Reconciliation

**Status: PROPOSAL ONLY.** This document records live source findings and a proposed registry migration. It does not change canonical ownership, approve a Change Request, modify the normative registry, or authorize implementation changes.

## 1. Decision constraints

- The normative source of repository/capability ownership is `registry/repositories.yaml`.
- The current audited registry blob is `81cb6898001804d9a1c774e302cf39248d7860fc` on `atc-standards/main`, commit `6b814d8415d4a785016e100caa44a33b1c1509e3`.
- Changes to normative ownership require an accountable Owner decision under ATC-STD-000 §14.1, the applicable review/approval requirements under §§14–18, and an SCR decision under §20.
- ATC-STD-000 §9 defines standard structure. Its v1.3.1 text clarifies that approval is governed by §18 (SCR-0143).
- No registry or generated-view mutation is authorized by this proposal.

## 2. VM — separate runtime from specification authority

### 2.1 Live evidence

| Source | Current evidence | Meaning |
|---|---|---|
| `registry/repositories.yaml` | blob `81cb6898001804d9a1c774e302cf39248d7860fc` | `vm_runtime` points to `a-townchain`; `vm_specification` points to `atc-vm`. |
| Repository inventory row for `atc-vm` | Same registry blob | `canonical: false`, `status: frozen`, `migrated_to: a-townchain/components/vm`. |
| `a-townchain/components/vm` | Runtime path declared in registry; prior exact path evidence `Cargo.toml` blob `bc8a85e40e01d5525ea35c08dc` is historical/path evidence only | Canonical runtime location. Reconfirm current tree SHA at implementation time. |
| `atc-vm/docs/specs/SPEC-OVERVIEW.md` | blob `6a0714dbaf875192c7b8eb2a89346efd0e03b4e1` | Version `0.1.0-DRAFT`; explicitly points to `atclang/specs/vm` as normative source. |
| `atclang/specs/vm/SPEC.md` | blob `1eea02ac3bdf1220bd761e3d50033619cd28577d` | `ATC-VM-001`, version `0.1.0-DRAFT`, status `SPEC-DRAFT`; spec freeze and implementation are pending. |
| `atc-vm/README.md` | blob `2c2994b8a1ee71f766cd54af320c83023c738b73` | Main still claims `atc-vm` is the canonical execution environment; this conflicts with the migration registry and current runtime ownership. |
| `atc-vm/STATUS.md` | blob `60c6a306175edbd10ac3ad7de1e3ad872cd4a3dc` | Reports build not implemented and tests not runnable; must be reconciled with the actual current tree before any status claim. |
| `ATC-STD-202` | blob `3e3cdd80109d9508cf7a8791f813965454c74972`, v1.2.0 APPROVED | §3a still normatively classifies `atc-vm` as a standalone CORE VM runtime and says `atc-node` builds on it. This approved standard conflicts with the later SCR-0127 migration and cannot be bypassed by editing the repository registry alone. |

### 2.2 VM conclusion

Runtime ownership is resolved: `a-townchain/components/vm` is the only canonical VM runtime. The standalone `atc-vm` repository is frozen/non-canonical for runtime implementation.

Specification ownership is **not** resolved. The candidate specification at `atclang/specs/vm/SPEC.md` is still DRAFT and is not an approved normative specification. `atc-vm` itself says this ATCLang path is the normative source, but its own specification overview is also a draft. Therefore neither repository may currently be represented as the approved normative VM specification authority.

### 2.3 Proposed registry disposition — not yet authorized

1. Preserve `vm_runtime -> a-townchain` with an explicit path to `components/vm`.
2. Do not treat `atc-vm` as canonical for VM runtime or as an approved normative specification solely because of the repository name or the 06.10 owner-nomination note.
3. Keep the `vm_specification` capability unresolved/pending until `ATC-VM-001` is frozen and its approval path is complete. If the schema cannot represent a pending capability, remove or disable the capability only through an approved SCR after a full consumer/schema impact analysis; do not silently repoint it.
4. Candidate future specification source: `atclang/specs/vm/SPEC.md`, conditional on spec freeze, review, approval, and consistency with ATC-STD-202.
5. Update ATC-STD-202 through its own approved SCR/version change to remove the obsolete standalone-runtime and dependency statements. Preserve historical versions and their approval evidence.

**Do not** change the registry to `vm_specification -> atclang` before the draft has been frozen/approved and ATC-STD-202 has been reconciled.

## 3. ShivaCore — separate kernel runtime from reusable contracts

### 3.1 Live evidence

| Source | Current evidence | Meaning |
|---|---|---|
| `registry/repositories.yaml` | blob `81cb6898001804d9a1c774e302cf39248d7860fc` | Capability `kernel` points to `atc-shivacore`; inventory row marks it `canonical: true`, domain `kernel`. |
| `globus-os/modules/atc-shivacore/kernel/Cargo.toml` | blob `9043f13a948d55e9e039524b6cdb97b7801d69c7` | Active kernel crate is located in GlobusOS. |
| `atc-shivacore/README.md` | blob `61bef10493254d9c851f6d2afee33ab701b217fa` | States that the active kernel source is in GlobusOS; this repository supplies contracts, specifications and support material. |
| `atc-shivacore/STATUS.md` | blob `9421f45a861e5e47eadc9eaaa4023d4932c37d77` | Names GlobusOS path as canonical implementation and GlobusOS CI as kernel CI owner. |
| `atc-shivacore/ARCHITECTURE.md` | blob `1bfa4d066af43a036ac726a3b24f2939cc739cd8` | Describes the reusable, OS-neutral microkernel/TCB contract. |
| `atc-shivacore/docs/specs/SHIVA-KERNEL-REUSE-001.md` | blob `dfd8744dabda2d136a501851f94fbcf8c550701d` | Documents kernel responsibilities, reuse boundary and evidence requirements. |
| `atc-shivacore/docs/specs/SHIVA-AI-HAL-001.md` | blob `56c95f90686d252d9f211e103ac4c1c880a330cb` | Explicitly names `atc-standards` as normative authority and says the active kernel SSOT is in GlobusOS. |

### 3.2 ShivaCore conclusion

The current `kernel` capability is semantically too broad. It conflates at least three different responsibilities:

- **Kernel runtime implementation and CI:** `globus-os/modules/atc-shivacore/kernel/`.
- **Reusable kernel contract, HAL/ABI/boot specifications and support documentation:** `atc-shivacore`.
- **Normative standards authority:** `atc-standards`.

The evidence supports a split between runtime and contract/documentation ownership. It does not support describing `atc-shivacore` as the active kernel implementation repository.

### 3.3 Proposed registry disposition — not yet authorized

Proposed target model after approval and impact analysis:

```yaml
capabilities:
  kernel_runtime:
    canonical_repo: globus-os
    role: canonical
    note: "Implementation/CI SSOT: modules/atc-shivacore/kernel/"

  kernel_contracts:
    canonical_repo: atc-shivacore
    role: canonical
    note: "Reusable kernel, HAL, ABI and boot contracts; not runtime implementation."
```

- Replace the ambiguous `kernel` capability only after all consumers, schemas, validators, profiles and generated views have been identified and migrated.
- Keep `atc-shivacore` canonical only for its explicitly scoped contract/support domain; do not imply runtime ownership.
- Keep `globus-os` as the runtime/CI owner. Its broader repository domain remains the operating system.
- `atc-standards` remains the normative authority for approved standards; a technical contract document in `atc-shivacore` does not automatically become an approved standard.

## 4. Required impact and validation gates

Before any normative registry write:

1. Record the accountable Owner decision and the applicable review/approval evidence under ATC-STD-000 §§14–18; record the SCR decision under §20.
2. Reconcile ATC-STD-202 v1.2.0 with SCR-0127 and the VM runtime migration. Do not alter an APPROVED standard outside its SCR/version process.
3. Complete the ATC-VM-001 spec-freeze and approval path, or explicitly leave the VM specification capability pending/unassigned.
4. Search all consumers of `vm_specification`, `kernel`, and any proposed replacement capability keys, including validators, schemas, repository profiles, CI workflows, generated views and ecosystem mirrors. GitHub code search did not establish a complete zero-consumer proof; run a repository-wide exact search in CI.
5. Validate the proposed capability schema and compatibility behavior before changing key names.
6. Apply registry changes only after approval; regenerate views from SSOT; run standards validation, repository audit, registry-view gate, cross-registry checks and all affected consumer CI on the exact commit.
7. Record source HEADs, file/blob SHAs, workflow run/job/step evidence and residual blockers. CI green alone does not establish VERIFIED.

## 5. Related governance work

- SCR-0131 remains PROPOSED. It addresses post-SCR-0127 capability ownership ambiguity and also includes consensus capability reconciliation; do not silently narrow or mark it approved as part of this VM/kernel proposal.
- PR #117 is a Draft documentation PR for SCR-0131. Its branch is being corrected to reference ATC-STD-000 §§14–18 and §20, rather than incorrectly using §9 as the approval authority.
- SCR-0143 established the §9/§18 clarification; ATC-STD-000 v1.3.1 is the current approved governance text.
- This document is a supporting G0 proposal, not a new SCR and not a normative ownership decision. A separate SCR/approval is required if the governance process demands it for the ShivaCore capability split.

## 6. Current disposition

**G0: PARTIAL / BLOCKED.**

- VM runtime ownership: resolved.
- VM specification authority: unresolved; ATC-VM-001 is DRAFT and ATC-STD-202 still contains an approved conflicting standalone-runtime classification.
- ShivaCore runtime location: resolved.
- ShivaCore contract/documentation ownership: evidenced.
- Registry capability split: proposed only; no owner approval or registry mutation.
- No runtime source, README on main, standards file, generated view, or repository lifecycle state was changed by this proposal.
