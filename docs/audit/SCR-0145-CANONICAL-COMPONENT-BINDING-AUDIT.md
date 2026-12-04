# SCR-0145 — Canonical Component Binding Audit

**Status:** RESIDUAL / ownership decisions required  
**Audit date:** 2026-12-04  
**Purpose:** Record live repository evidence for the seven KAI release components. This document is an audit record, not an ownership decision and not release authorization.

## Evidence rules

- Repository HEADs and Git tree/blob SHAs below are observed on the named repositories' `main` branches at audit time.
- A path existing in a repository does not by itself establish canonical ownership.
- A matching Git blob SHA establishes identical file content at that path; it does not establish that one repository is authoritative.
- No repository was modified by this audit.
- The Unified Release Manifest's component bindings must not be populated from illustrative fixtures as if they were approved canonical bindings.

## Current evidence

| KAI component | Candidate repository | Candidate canonical path | Observed main commit | Evidence / assessment |
|---|---|---|---|---|
| ShivaCore | `A-TownChain-Okosystems/globus-os` | `modules/atc-shivacore/kernel` | `b4d506cbff0c0d370fe0ef5507114b66159f175f` | Kernel Cargo manifest blob `9043f13a948d55e9e039524b6cdb97b7801d69c7`; kernel crate root blob `4752af44d3552e49ba60b3cf7870642257124687`. Matches the documented in-repository kernel location. |
| GlobusOS | `A-TownChain-Okosystems/globus-os` | repository root `.` | `b4d506cbff0c0d370fe0ef5507114b66159f175f` | Root Cargo manifest blob `216c99800953b9620ad38646ec143010296f0c4e`; repository metadata classifies it as OS. |
| A-TownChain | `A-TownChain-Okosystems/a-townchain` | repository root `.` | `bd79758a6045bef09472e2dc1fce98551f15fb04` | Root Cargo manifest blob `9ed874093c2f661a514a883ba469049d7cabab9e`; repository metadata classifies it as CORE / blockchain. |
| ATC-VM | `A-TownChain-Okosystems/atc-vm` **and** embedded copy `A-TownChain-Okosystems/a-townchain` | Standalone repo root `.`; embedded path `components/vm` | Standalone repo `21132a49355eb5fd6ea4b8a7b4e4deb5d9be60f0`; monorepo `bd79758a6045bef09472e2dc1fce98551f15fb04` | Standalone tree has 60 entries; embedded subtree has 66. Tree comparison: 49 identical, 11 differing, 6 embedded-only. Cargo manifest and README blobs are identical across both locations; implementation files differ and the embedded copy contains six additional files, including ATCB-v2/ATCE-related tests. This is a material fork/drift finding; canonical source and mirror direction remain unresolved. |
| ATCLang | `A-TownChain-Okosystems/atclang` **and** embedded copy `A-TownChain-Okosystems/a-townchain` | Separate repo path `crates/atc-core`; embedded path `ai/atclang` | Separate repo `516482abbfa93196ed44ed4c718d63ca43654d5f`; monorepo `bd79758a6045bef09472e2dc1fce98551f15fb04` | Both copies have ATC-STD-201 metadata. Tree comparison: 176 entries in separate repo vs 186 embedded; 152 identical blob/tree SHAs, 24 differing, 10 embedded-only. This is material drift, not a byte-identical mirror. Canonical source remains unresolved. |
| Aurora-AI | `A-TownChain-Okosystems/aurora-ai` | repository root `.` | `e05b172b9fe65a5fd7b5e27f8c77558422e67cf6` | Root architecture blob `d35f410beb1479c94af1b510628a6c99a562dc9a`; repository metadata classifies it as AI. |
| Genesis Engine | `A-TownChain-Okosystems/genesis-engine` **and** embedded copy `A-TownChain-Okosystems/a-townchain` | Separate repo root `.`; embedded path `ai/genesis-engine` | Separate repo `3c2be8c11c00bf5b6a1a4de87760004e9c5d35ef`; monorepo `bd79758a6045bef09472e2dc1fce98551f15fb04` | Both copies have matching ATC-STD-201 repository/ownership metadata. Tree comparison: 275 entries each; 264 identical blob/tree SHAs, 11 differing. Canonical source remains unresolved until divergence and release ownership are reconciled. |

## Key findings

1. **ATC-VM duplicate implementation drift:** standalone `atc-vm` and embedded `a-townchain/components/vm` are not byte-identical. They share 49 identical tree/blob objects; 11 differ and six exist only in the embedded subtree. Their Cargo manifest and README are identical, but implementation files differ. The embedded component metadata uses repository name `atc-vm`, while its host repository is `a-townchain`. Neither location may be declared canonical solely from these facts.
2. **ATCLang duplicate implementation drift:** the standalone repository and the embedded `a-townchain/ai/atclang` copy share 152 identical tree/blob objects, but 24 differ and 10 exist only in the embedded copy. This is an ownership/canonicality blocker.
3. **Genesis Engine duplicate implementation drift:** standalone and embedded copies share 264 of 275 tree/blob objects; 11 differ. This is an ownership/canonicality blocker.
4. **ShivaCore is not a standalone repository in this evidence set:** its kernel implementation is nested in `globus-os/modules/atc-shivacore/kernel`. The release binding must preserve that path and must not invent a separate ShivaCore repository.
5. The component repository metadata files describe classification and maintainers, but do not alone resolve duplicate implementation authority or prove release artifact provenance.

## Required decisions before release-manifest activation

- Approve one canonical source location for ATC-VM and explicitly classify the other repository/location as archived, mirror, integration-only, or separately scoped; record migration/deprecation conditions.
- Resolve ATCLang standalone-vs-embedded ownership. Compare the 24 changed objects and 10 embedded-only entries; identify whether they are intentional deltas, stale copies, or distinct scopes. Do not bulk-copy or merge without an approved migration plan.
- Resolve Genesis Engine standalone-vs-embedded ownership. Review the 11 changed objects and define one SSOT plus mirror/update policy.
- Confirm the exact canonical paths for the seven components in the normative registry/ADR, then bind full commit SHA, tree SHA, relevant path/blob SHA, and provenance evidence to each release.
- Add an automated drift gate for any approved mirror relationship. A mirror relationship must have a declared direction and deterministic comparison rule; otherwise fail closed.
- Only after these decisions may non-fixture component bindings be entered into the Unified Release Manifest.

## Acceptance state

**BLOCKED / RESIDUAL.** The current repository evidence is sufficient to identify candidate locations and duplicate-tree drift, but insufficient to authorize all seven canonical release bindings. This audit makes no product implementation, release, migration, or main-branch change.
