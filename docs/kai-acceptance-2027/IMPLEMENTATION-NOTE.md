# KAI Acceptance Framework 2027 — implementation note (non-normative)

**Status:** DRAFT / prototype only  
**Authority:** SCR-0127 (PROPOSED; owner decision pending)  
**Evidence dependency:** ATC-EVIDENCE-CONTRACT-001, PR #149 (open draft)

## Purpose
This branch develops a machine-readable acceptance-profile prototype without activating normative requirements. It extends the existing architecture acceptance proposal and reuses the repository registry and evidence-run identity. It creates no second acceptance/status SSOT or evidence ledger.

## Twelve proposed domains
1. Architecture, boundaries and canonical SSOT.
2. Implementation integrity and code quality.
3. Build reproducibility and software supply chain.
4. CI, automated testing and test stability.
5. Security, privacy and trust boundaries.
6. Interfaces, APIs, schemas and compatibility.
7. Performance, capacity and resource budgets.
8. Platform, OS and physical hardware validation.
9. Blockchain, consensus and cryptographic protocol.
10. AI, data, model and training integrity.
11. Operations, observability and recovery.
12. Governance, documentation and release readiness.

These are proposed classifications for SCR-0127 review. They do not supersede domain standards or canonical implementation repositories.

## Repository inventory
`registry/repositories.yaml` remains the SSOT. At the source blob SHA embedded in these profiles it declares 33 entries. Every row receives a profile, including archived/frozen/non-canonical and exempt entries. Such entries remain CONDITIONAL until explicit applicability decisions are recorded; no blanket NOT_APPLICABLE inference is made.

## Gates and evidence
Profiles represent G0-G9 from SCR-0127. Initial gate states are PENDING. PASS requires an exact run reference. References preserve PR #149's composite run identity and bind workflow ID, run ID/attempt, tested commit and source tree. No evidence is fabricated or backfilled.

Test-stability, fuzzing, QEMU and physical-hardware criteria defer to PR #149; they are not duplicated or weakened. Performance budgets remain component-specific. Local validation is structural only and does not establish API-backed evidence integrity.

## Governance and rollout
This prototype remains non-normative until SCR decision and review chain are complete. Registry allocation/activation, normative status changes, generated-view updates, CI enforcement and required merge gates are excluded. Existing PR #149 is untouched. Any later activation requires owner-approved reconciliation with the approved SCR and merged evidence contract.


## 8. Inventory consistency finding

The repository registry declares `count: 33` and contains 33 repository rows. However, the registry header comment and the current `AGENT_MANIFEST.md` / `GOVERNANCE.md` metadata still describe 31 repositories. This is a stale secondary-metadata inconsistency. This branch uses the 33 authoritative registry rows and binds every profile to the registry blob SHA; it intentionally does not rewrite generated manifests, governance summaries or the repository registry. Reconcile those secondary counts through their existing generation/change-control process before normative activation.
