# SCR-0145 — Canonical Component Binding Audit

**Status:** RESIDUAL / ownership decisions required  
**Audit date:** 2026-12-04  
**Purpose:** Record live repository evidence for the seven KAI release components. This document is an audit record, not an ownership decision and not release authorization.

## Evidence rules

- Repository HEADs and Git tree/blob SHAs below are observed on the named repositories' `main` branches at audit time.
- A path existing in a repository does not by itself establish canonical ownership.
- A matching Git blob SHA establishes identical file content at that path; it does not establish that one repository is authoritative.
- File comparison counts below include blob entries only; directory/tree entries are excluded. This makes the counts comparable to file-level byte audits.
- No repository was modified by this audit.
- The Unified Release Manifest's component bindings must not be populated from illustrative fixtures as if they were approved canonical bindings.

## Current evidence

| KAI component | Candidate repository | Candidate canonical path | Observed main commit | Evidence / assessment |
|---|---|---|---|---|
| ShivaCore | `A-TownChain-Okosystems/globus-os` | `modules/atc-shivacore/kernel` | `b4d506cbff0c0d370fe0ef5507114b66159f175f` | Kernel Cargo manifest blob `9043f13a948d55e9e039524b6cdb97b7801d69c7`; kernel crate root blob `4752af44d3552e49ba60b3cf7870642257124687`. Matches the documented in-repository kernel location. |
| GlobusOS | `A-TownChain-Okosystems/globus-os` | repository root `.` | `b4d506cbff0c0d370fe0ef5507114b66159f175f` | Root Cargo manifest blob `216c99800953b9620ad38646ec143010296f0c4e`; repository metadata classifies it as OS. |
| A-TownChain | `A-TownChain-Okosystems/a-townchain` | repository root `.` | `bd79758a6045bef09472e2dc1fce98551f15fb04` | Root Cargo manifest blob `9ed874093c2f661a514a883ba469049d7cabab9e`; repository metadata classifies it as CORE / blockchain. |
| ATC-VM | `A-TownChain-Okosystems/atc-vm` **and** embedded copy `A-TownChain-Okosystems/a-townchain` | Standalone repo root `.`; embedded path `components/vm` | Standalone repo `21132a49355eb5fd6ea4b8a7b4e4deb5d9be60f0`; monorepo `bd79758a6045bef09472e2dc1fce98551f15fb04` | Standalone repository has 49 file blobs; embedded subtree has 55. File/blob comparison: 41 identical, 8 differing, 6 embedded-only. Cargo manifest and README blobs are identical; eight code files differ and six additional files exist only in the embedded copy. The existing owner-direction ADR-0002 (a-townchain-ecosystem Draft PR #264, head `67832eb7eecfd70de88e359be75c7097d77db7d7`) selects `a-townchain/components/vm` as canonical runtime (D-VM-1); it is not yet merged. The frozen standalone repository remains subject to ADR-0002's consumer-migration and archival conditions. |
| ATCLang | `A-TownChain-Okosystems/atclang` **and** embedded copy `A-TownChain-Okosystems/a-townchain` | Separate repo path `crates/atc-core`; embedded path `ai/atclang` | Separate repo `516482abbfa93196ed44ed4c718d63ca43654d5f`; monorepo `bd79758a6045bef09472e2dc1fce98551f15fb04` | Both copies have ATC-STD-201 metadata. File/blob comparison: 141 files in separate repo vs 151 embedded; 127 identical, 14 differing, 10 embedded-only. The main standards registry explicitly assigns the language capability and canonical repository inventory entry to standalone `atclang`; the embedded copy carries identical repository identity/ownership metadata but is not a separate registry repository. Canonical implementation authority is therefore assigned to `atclang`; the embedded copy's lifecycle (stale snapshot, mirror, or integration-only) and drift policy remain unresolved. |
| Aurora-AI | `A-TownChain-Okosystems/aurora-ai` | repository root `.` | `e05b172b9fe65a5fd7b5e27f8c77558422e67cf6` | Root architecture blob `d35f410beb1479c94af1b510628a6c99a562dc9a`; repository metadata classifies it as AI. |
| Genesis Engine | `A-TownChain-Okosystems/genesis-engine` **and** embedded copy `A-TownChain-Okosystems/a-townchain` | Separate repo root `.`; embedded path `ai/genesis-engine` | Separate repo `3c2be8c11c00bf5b6a1a4de87760004e9c5d35ef`; monorepo `bd79758a6045bef09472e2dc1fce98551f15fb04` | Both copies have matching ATC-STD-201 repository/ownership metadata. File/blob comparison: 210 files each; 205 identical, 5 differing, none embedded-only. The main standards registry explicitly assigns the game_engine capability and canonical repository inventory entry to standalone `genesis-engine`; the embedded copy carries identical repository identity/ownership metadata but is not a separate registry repository. Canonical implementation authority is therefore assigned to `genesis-engine`; the embedded copy's lifecycle (stale snapshot, mirror, or integration-only) and drift policy remain unresolved. |

## Key findings

1. **ATC-VM runtime direction is already recorded in ADR-0002:** owner D-VM-1 selects `a-townchain/components/vm` as canonical runtime; standalone `atc-vm` is recorded as frozen/non-canonical in the registry. The evidence comparison is 49 standalone files vs. 55 embedded files: 41 identical, 8 differing, 6 embedded-only. ADR-0002 is still in Draft PR #264 and the standalone repository is not yet archived; `atc-contracts` still has a determinism-gate consumer that must be migrated and verified before archival.
2. **ATCLang duplicate implementation drift:** standalone and embedded copies contain 141 and 151 files respectively; 127 are identical, 14 differ and 10 exist only in the embedded copy. The standards registry already names standalone `atclang` as canonical for the language capability. The remaining blocker is classifying and governing the embedded copy, not selecting a second canonical implementation.
3. **Genesis Engine duplicate implementation drift:** both copies contain 210 files; 205 are identical and 5 differ. The standards registry already names standalone `genesis-engine` as canonical for the game_engine capability. The remaining blocker is classifying and governing the embedded copy, not selecting a second canonical implementation.
4. **ShivaCore is not a standalone repository in this evidence set:** its kernel implementation is nested in `globus-os/modules/atc-shivacore/kernel`. The release binding must preserve that path and must not invent a separate ShivaCore repository.
5. The component repository metadata files describe classification and maintainers, but do not alone resolve duplicate implementation authority or prove release artifact provenance.

## Existing registry assignments and VM ownership decision reference

The main `registry/repositories.yaml` explicitly assigns `language.canonical_repo: atclang` and `game_engine.canonical_repo: genesis-engine`; both repositories are also listed with `canonical: true`. Their embedded subtrees in `a-townchain` reuse the same `.atc/repository.yaml` and `.atc/ownership.yaml` contents, but are not separately listed as canonical repositories in the registry. Thus the canonical repository authority is already specified for ATCLang and Genesis Engine; the unresolved work is classifying the embedded copies and preventing drift. The registry evidence is not a declaration that the embedded copies are approved mirrors.

## Existing VM ownership decision reference

The ATC-VM runtime direction is not an unowned open question. `a-townchain-ecosystem` Draft PR #264 contains `docs/decisions/ADR-0002-vm-canonicality-and-ownership-resolution.md`, with D-VM-1 selecting `a-townchain/components/vm` as canonical runtime and D-VM-2 conditionally authorizing archival of standalone `atc-vm` only after consumer migration and verification. The ADR is not merged; its execution chain remains open. SCR-0145 must consume this existing decision rather than create a competing VM ADR. D-VM-3 (normative specification ownership) remains separately subject to SCR-0131 §9 approval.

## Required decisions before release-manifest activation

- Track ADR-0002 D-VM-1 (`a-townchain/components/vm` canonical runtime) through review/merge; do not archive standalone `atc-vm` until the `atc-contracts` determinism-gate consumer is migrated, the gate passes against the canonical runtime, repo-wide consumer search is clean, and all ADR-0002 archival conditions are evidenced.
- Preserve the registry's canonical language binding to standalone `atclang`. Classify the embedded `a-townchain/ai/atclang` subtree as a stale snapshot, declared mirror, or integration-only source; review the 14 changed files and 10 embedded-only files and establish a one-way drift policy. Do not bulk-copy or merge without an approved migration plan.
- Preserve the registry's canonical game_engine binding to standalone `genesis-engine`. Classify the embedded `a-townchain/ai/genesis-engine` subtree as a stale snapshot, declared mirror, or integration-only source; review the 5 changed files and define a one-way drift policy.
- Confirm the exact canonical paths for the seven components in the normative registry/ADR, then bind full commit SHA, tree SHA, relevant path/blob SHA, and provenance evidence to each release.
- Add an automated drift gate for any approved mirror relationship. A mirror relationship must have a declared direction and deterministic comparison rule; otherwise fail closed.
- Only after these decisions may non-fixture component bindings be entered into the Unified Release Manifest.

## Acceptance state

**BLOCKED / RESIDUAL.** The registry supports canonical repository assignments for GlobusOS, A-TownChain, ATCLang, Aurora-AI and Genesis Engine, and the VM runtime path is covered by SCR-0127/ADR-0002 owner direction. Final release binding activation still requires the pending ADR/standard approvals, explicit classification of embedded duplicate copies, complete source-set evidence, and signature/provenance verification. This audit makes no product implementation, release, migration, or main-branch change.
