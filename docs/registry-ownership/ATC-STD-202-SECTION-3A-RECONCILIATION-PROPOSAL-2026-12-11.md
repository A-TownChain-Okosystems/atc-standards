# ATC-STD-202 §3a Reconciliation — Candidate Text

**Status:** NON-NORMATIVE PROPOSAL / NOT AN SCR / NOT APPROVED  
**Purpose:** Prepare a reviewable wording option to reconcile the approved ATC-STD-202 v1.2.0 with the SCR-0127 runtime migration.

## Conflict being resolved

ATC-STD-202 v1.2.0 §3a describes `atc-vm` as the standalone CORE VM runtime and says `atc-node` builds on `atc-vm`. The current repository registry and SCR-0127 migration evidence place the canonical runtime at `a-townchain/components/vm`.

The specification authority is a separate concern: ATC-VM-001 in `atclang/specs/vm/SPEC.md` remains v0.1.0-DRAFT. This proposal therefore does not designate ATCLang as an approved specification authority.

## Candidate replacement wording

> **VM runtime implementation and specification authority are separate ownership dimensions.** The canonical VM runtime implementation is maintained in the A-TownChain monorepository at `components/vm`. The former standalone `atc-vm` repository is a frozen migration source and is not the canonical runtime implementation. The normative VM specification is the separately approved ATC-VM specification artifact identified by the central standards registry. A draft specification, implementation README, or migration record does not by itself establish normative specification authority. The node runtime integrates the canonical VM runtime through the versioned VM interface and MUST NOT maintain a competing VM execution implementation.

## Required normative cross-references

Before adoption, the new standard version must identify:
- exact approved VM specification ID, version, path and blob SHA;
- canonical runtime repository/path and source commit evidence;
- VM interface/ABI and compatibility boundary;
- relationship between ATC-VM specification, ATCLang, ATC-VM runtime and node runtime;
- ownership of conformance vectors and release compatibility;
- deprecation/migration treatment of standalone `atc-vm`.

Until ATC-VM-001 is frozen and approved, the specification-authority sentence must remain unresolved or explicitly marked pending in the change-request draft. Do not assign `vm_specification -> atclang` prematurely.

## Approval sequence

1. Resolve the SCR identifier namespace conflict through the authorized allocator/Owner. Do not reuse SCR-0144 or infer the next number.
2. Submit this candidate text through a newly allocated, attributable SCR.
3. Preserve ATC-STD-202 v1.2.0 as historical approved evidence.
4. Obtain Owner decision under ATC-STD-000 §14.1 and applicable reviews/approvals under §§14–18.
5. Publish the next approved ATC-STD-202 version only after ATC-VM-001's normative status is resolved.
6. Record the SCR decision under §20 and synchronize registry/profile/generated evidence.

No change to the approved ATC-STD-202 file or registry is made by this proposal.
