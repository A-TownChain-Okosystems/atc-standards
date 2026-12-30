# PR #155 — Technical and Architecture Pre-Review

> **Review status:** REQUEST_CHANGES (pre-review; not an approval decision).
> **Review target:** branch spec/bridge-protocol-v1.0.0-review
> **Baseline:** atc-standards/main at 6dd2881cd9c0c03871fcdf37004419c85331f3e2
> **Scope:** protocol specification, normative references, SSOT/authority boundaries and exact-SHA conformance readiness.
> **Security review:** NOT PERFORMED — the required independent Security Reviewer must be a reviewer other than the author/implementer.

## 1. Review disposition

The bridge draft has been materially expanded and several protocol-level ambiguities have been corrected. It is not ready for APPROVED/freeze. The following findings remain open:

| Finding | Severity | Area | Status |
|---|---|---|---|
| BR-TECH-001 | P1 | Protocol umbrella envelope mapping | Corrected in draft; verify with executable cross-implementation vectors |
| BR-TECH-002 | P1 | Deterministic CBOR and u128 representation | Corrected in draft; executable boundary tests outstanding |
| BR-TECH-003 | P1 | Payload/proof commitment preimages | Corrected in draft; executable vectors outstanding |
| BR-TECH-004 | P1 | Error and observability envelope | Corrected in draft; audit schema/provider evidence outstanding |
| BR-ARCH-001 | P0 | Normative SSOT path stale in ATC-STD-241/242/243 | OPEN — separate governed correction required |
| BR-ARCH-002 | P0 | ATC-STD-243 slot criteria are mis-scoped | OPEN — separate governed correction required |
| BR-ARCH-003 | P1 | Canonical identity, validator, storage and execution provider SHAs | OPEN — implementation/API binding required |
| BR-CONF-001 | P0 | Executable conformance and exact-SHA evidence | OPEN — only a synthetic serialization fixture exists |
| BR-GOV-001 | P0 | Formal SCR allocation and review chain | BLOCKED — identifier collision/allocation authority unresolved |
| BR-SEC-001 | P0 | Independent ATC-STD-242 review | OPEN — independent reviewer not recorded |

## 2. Technical review

### BR-TECH-001 — Umbrella envelope compatibility

**Finding:** ATC-STD-PROTOCOL-001 §4 requires the nine fields protocol, version, message_type, message_id, timestamp, sender, nonce, payload and signature. A bridge-specific envelope must extend, not silently replace, this contract.

**Correction:** §5.1.1 now maps all nine umbrella fields to the bridge envelope/transport representation. The signature is explicitly carried as the validator attestation bundle; payload bytes are committed separately.

**Closure evidence required:** executable tests must prove that the outer transport representation preserves the exact nine-field semantics and that signature/payload bytes bind the stated digests.

### BR-TECH-002 — Canonical CBOR

**Finding:** The first draft mixed fixed-width integer language with deterministic CBOR. RFC 8949 deterministic encoding uses shortest permitted integer encodings; it does not serialize all schema integers as fixed-width values. A u128 range also exceeds CBOR's native uint64 range.

**Correction:** §5.2 now defines a 21-element definite-length array, nested two-element version array, shortest CBOR integer encodings, and CBOR tag 2 with minimal big-endian byte string for values above 2^64−1 through 2^128−1.

**Closure evidence required:** two independent encoders plus the canonical Rust implementation must reproduce byte-identical fixtures, including u128 boundary cases.

### BR-TECH-003 — Commitment construction

**Finding:** A commitment field without a fully defined preimage leaves multiple valid byte interpretations.

**Correction:** §5.3 now defines domain-separated SHA-256 preimages for payload and proof commitments. Domain Profiles must define canonical payload/proof encodings.

**Closure evidence required:** positive and mutation fixtures must recompute the expected commitments and reject mismatches.

### BR-TECH-004 — Error and observability

**Finding:** The umbrella standard requires machine-readable error fields and standard observability/audit fields. The earlier bridge draft listed failure classes but did not allocate stable bridge error codes or enumerate the complete audit envelope.

**Correction:** §14 now defines stable bridge error codes, retryability rules, umbrella observability fields and WHO/WHAT/WHEN/WHERE/WHY/RESULT/SIGNATURE audit attributes.

**Closure evidence required:** error-schema validation, retryability tests, audit completeness and secret-redaction tests.

## 3. Architecture and SSOT review

### BR-ARCH-001 — Stale implementation path in normative standards

The approved standards at the inspected baseline still say Interoperabilitätsschicht: atc-interop:

- standards/blockchain/ATC-STD-241.md, blob f956264d7b6218009dee22587d4927ee12416f8b, line 61.
- standards/blockchain/ATC-STD-242.md, blob 51f571fcbdb4ed26d24785688c6c67f9e262f8ce, line 61.
- standards/blockchain/ATC-STD-243.md, blob aea71b3e0b6409d9642047c63af8e9bd6c7c5c84, line 61.

This conflicts with the current canonical implementation assignment: a-townchain/components/interop. The archived standalone repository is not the implementation SSOT. Do not silently edit these approved standards in this PR. A separately allocated and approved SCR must update the normative source and any generated references. Until corrected, the stale path is an architecture/governance finding.

### BR-ARCH-002 — ATC-STD-243 contains unrelated slot criteria

At the same baseline, standards/blockchain/ATC-STD-243.md declares itself Cross-Chain Messaging, but its §6 criteria are:
- kernel/userspace boundary and no_std;
- boot/driver verification in QEMU;
- syscall/ABI stability;
- device support per platform;
- resource/isolation model.

These criteria describe OS/kernel engineering, not cross-chain messaging. ATC-STD-243 is therefore not safe to treat as a bridge conformance dependency until its slot specification is corrected through the required governance process. The Bridge Protocol draft now lists ATC-STD-243 as related, not as a blocking dependency, and records this limitation.

### BR-ARCH-003 — Authority binding

The draft prohibits duplicate cryptography, identity, capability, validator, wallet, storage and execution authorities. However, the current conformance plan does not yet bind every provider to an exact repository path, API/schema version, commit SHA and tree SHA.

The implementation owner must provide this evidence for:
- canonical secp256k1 provider;
- domain identity authority;
- validator-set authority and snapshot selection;
- capability/relayer authorization;
- persistent replay and nonce storage;
- destination state transaction/asset accounting.

Until those bindings are present, Architecture Review remains REQUEST_CHANGES.

## 4. Independent Security Review — not performed

ATC-STD-242 v1.2.0 requires evidence for:
- P1 threat catalogue;
- P2 effective protection measures;
- P3 honest implementation status (ACTIVE/PARTIAL/PLANNED);
- P4 incident/F-NNN/RCA linkage;
- P5 review of security-relevant MAJOR changes;
- P6 Interoperability family conformance.

The protocol draft has a threat catalogue and proposed controls, but effectiveness is not demonstrated by prose. The security reviewer must independently challenge quorum assumptions, validator compromise/collusion, proof/finality trust, replay persistence, asset backing, recovery/halt authority, relayer capabilities and failure-injection results. No Security PASS is claimed in this pre-review.

## 5. Conformance status

The current fixture file contains one synthetic serialization vector and ten negative mutation requirements. The positive vector is not a valid source proof or validator attestation; the negative entries are test definitions, not executable negative fixtures.

Therefore:
- serialization fixture status: PARTIAL;
- executable bridge conformance: NOT RUN;
- cryptographic signature/quorum: BLOCKED pending provider binding;
- proof/finality: BLOCKED pending an approved Domain Profile;
- persistent replay/atomic accounting: BLOCKED pending backend binding;
- E2E: NOT RUN;
- CI_VERIFIED / E2E_VERIFIED / VERIFIED: NOT CLAIMED.

## 6. Governance and SCR allocation

The repository's inspected governance evidence shows SCR identifier collisions and unresolved allocation history. SCR-0144 already appears in a conflict record; SCR-0145 is present in an existing proposal branch. The current main inventory does not establish a canonical SCR allocator/registry. Do not assign a new SCR number by guessing.

The protocol PR remains a Draft proposal. Before normative approval or registry activation, Standards Governance must establish the correct SCR allocation, attach the proposal to that record, and complete the Technical → Security → Architecture → Owner decision chain under ATC-STD-000.

## 7. Final pre-review decision

**REQUEST_CHANGES.** The protocol text is improved, but the open P0/P1 findings above prevent a freeze decision. This pre-review is not an independent security audit, not a governance approval, not an Owner decision and not implementation conformance evidence.
