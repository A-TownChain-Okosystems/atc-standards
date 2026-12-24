---
document_id: KAI-AC-2027
title: KAI-OS Technical Acceptance Contract 2027
version: 0.1.0
status: draft
normative: false
owner: A-TownChain-Okosystems
updated: 2026-12-23
allocation_status: NOT_ASSIGNED
---

# KAI-OS Technical Acceptance Contract 2027

## 1. Purpose and authority

This document defines measurable 2027 acceptance targets for the KAI-OS architecture profile implemented by GlobusOS above ShivaCore. It is a draft contract and is not an approved ATC Standard. It does not supersede ATC-ARCH-001, ATC-ARCH-002, ATC-STD-000 or any existing normative standard.

**Architecture invariant:** ShivaCore remains the sole kernel/TCB; GlobusOS remains the OS service environment. No second kernel, driver registry, VFS, network stack, runtime or capability implementation may be introduced.

## 2. Status model

Use the repository's existing evidence vocabulary. For this contract:
- `IMPLEMENTED`: implementation is present at the recorded source SHA.
- `TESTED`: the named test ran and its result is recorded.
- `CI_VERIFIED`: all required CI checks passed for the exact source SHA.
- `E2E_VERIFIED`: the complete declared path passed with reproducible environment and artifact evidence.
- `VERIFIED`: exact-SHA evidence, required gates and independent review were accepted.
- `BLOCKED`: prerequisite or required evidence is missing or failed.
- `RESIDUAL`: known gap remains or previous evidence no longer applies.

A green CI run does not by itself establish E2E_VERIFIED or VERIFIED.

## 3. Mandatory acceptance targets

The following values are minimum 2027 targets, not claims about the current implementation:

| ID | Measure | Target | Evaluation |
|---|---|---:|---|
| AC-REL-001 | Known flaky tests | 0 | No known flaky test may be silently ignored; quarantine requires owner, issue, expiry and risk acceptance. |
| AC-REL-002 | Required release-gate CI | 100% pass | Every required check must pass on the exact candidate SHA. |
| AC-REL-003 | Reproducible release builds | 100% | Every declared release artifact must satisfy the pinned reproducibility procedure. |
| AC-REL-004 | P0 release blockers | 0 | No open P0 blocker in the declared release scope. |
| AC-SEC-001 | Unaudited unsafe blocks in release scope | 0 | Every unsafe block is inventoried, justified, invariant-reviewed and test-covered. |
| AC-HW-001 | Physical E2E configurations | >= 3 | Three distinct, identified physical profiles; QEMU does not count. |
| AC-DMA-001 | DMA negative-test cases | 100% pass | All defined unauthorized, stale, out-of-range, reset and teardown cases pass. |
| AC-STO-001 | Storage recovery cases | 100% pass | All defined fault/crash/recovery cases pass and integrity is checked. |
| AC-E2E-001 | Declared release E2E paths | 100% verified | Every path has exact-SHA, environment, artifact and reviewer evidence. |

## 4. Measurement and evidence contract

Every metric record must include:
- `metric_id`, `target`, `observed`, `unit`, `status`, `measured_at`;
- repository and full source commit SHA;
- workflow run, job and step identifiers where CI applies;
- test command, environment/profile identity and exit status;
- immutable log/artifact references and SHA-256 digests;
- owner/reviewer and explicit limitations.

A metric without evidence is `BLOCKED`, not PASS. A changed source SHA invalidates evidence that is not proven applicable to the new SHA.

## 5. Release decision

Release acceptance requires all mandatory metrics to meet their targets, all P0 blockers closed, all required CI checks green on the candidate SHA, and all declared E2E paths independently reviewed. A missing or ambiguous record fails closed.

## 6. Dependency sequence

- P0 / Q1: MMIO lifecycle, LAPIC/IOAPIC registry ownership, PCI BAR validation, SMP cross-CPU TLB shootdown, QEMU map/unmap regression.
- P1 / Q2: DMA ownership, IOMMU domain lifecycle, interrupt remapping, bounded timeouts and reset paths.
- P2 / Q2-Q3: block interface, NVMe, ATCFS integration, mount/unmount and recovery.
- P3 / Q3: processes, versioned syscalls, capabilities, network stack and IPC E2E.
- P4 / Q4: display/GPU, compositor/input, package/update/installer and Secure Boot/TPM.

Downstream work must remain BLOCKED while a required upstream contract or implementation is missing.

## 7. Standard-ID allocation finding

No numeric `ATC-STD` identifier is assigned by this draft. The current registry contains an allocation inconsistency requiring resolution before normative promotion: `registry/families/FAMILY-700.yaml` defines family 700 as AI / AGENTS, while `registry/standards.yaml` assigns ATC-STD-700..706 to enterprise/business standards. Existing allocation records also prohibit treating free capacity as automatically allocatable. This draft therefore uses the project document key `KAI-AC-2027` only and must not be presented as an approved normative standard.

## 8. Promotion requirements

Before normative promotion:
1. Resolve the FAMILY-700 versus standards registry inconsistency through the prescribed taxonomy/allocation governance.
2. Run the existing allocation validator and all allocation-gate checks.
3. Select an available family/identifier only after the required allocation audit and human approval.
4. Bind the schema and sample records into the existing validator/test pipeline.
5. Obtain approval under ATC-STD-000; until then `normative: false` remains mandatory.
