# ATC-PROTO-BRIDGE-001 v1.0.0 — Exact-SHA Conformance Plan

> **Status:** DRAFT / PARTIAL. This plan defines the evidence contract; it does not claim implementation conformance, test execution, security approval, or production readiness.
> **Protocol document:** `protocols/bridge/ATC-PROTO-BRIDGE-001.md`
> **Fixture set:** `protocols/bridge/conformance/v1.0.0/bridge-cbor-vectors.json`

## 1. Evidence binding

Every conformance result MUST bind the following immutable identifiers:

| Evidence field | Required value |
|---|---|
| Protocol document | Git commit SHA and blob SHA |
| Implementation | Repository, canonical path, commit SHA, tree SHA |
| Test harness | Repository, path, commit SHA, tree SHA |
| Vector fixture | Commit SHA and blob SHA |
| Standards baseline | atc-standards main commit SHA |
| Dependency baseline | Exact commit SHAs for crypto, identity, capability, validator authority, storage and destination execution |
| Runtime | OS/architecture, compiler/toolchain, dependency lockfile digest |
| Execution | Workflow ID, run ID, job ID, attempt, conclusion and logs |
| Review | Reviewer identity, review role, decision, date and linked findings |

A result is valid only when all referenced SHAs resolve and the workflow ran against the exact implementation, test and fixture revisions recorded. A later source commit invalidates the previous result for that source. A green check from another commit, a local-only run without reproducible logs, or a documentation-only assertion MUST NOT count as CI_VERIFIED or VERIFIED.

## 2. Canonical implementation boundaries

The only bridge implementation target is `a-townchain/components/interop`. The archived `atc-interop` repository and redundant `apps/atc-interop` mirror are not implementation authorities.

The test harness MUST consume existing canonical providers; it MUST NOT add a parallel implementation of:
- secp256k1, hashing or cryptographic abstraction;
- identity or capability authority;
- validator membership, voting weight or consensus;
- wallet, asset authority or custody;
- durable storage or transaction execution.

Before executable conformance work begins, the implementation inventory MUST bind the exact provider path and SHA for each authority. Missing or ambiguous providers block the affected suite.

## 3. Conformance suites and acceptance

| Suite ID | Scope | Required positive tests | Required negative / fault tests | Current status |
|---|---|---|---|---|
| CONF-BRIDGE-ENC | §5 canonical encoding | 21-field envelope, nested version array, deterministic CBOR, u128 boundaries | wrong length, indefinite array, non-minimal integer, invalid type, trailing bytes | PARTIAL — one synthetic golden vector |
| CONF-BRIDGE-ID | §4 domain binding | exact source/destination/channel binding | wrong chain/domain/direction/profile | SPECIFIED |
| CONF-BRIDGE-COMMIT | §5 payload/proof commitments | payload and proof commitment recomputation | altered payload/proof, unavailable immutable reference | SPECIFIED |
| CONF-BRIDGE-CRYPTO | §7 signatures | canonical secp256k1 valid signature, low-S acceptance | empty, malformed, tampered, high-S, wrong key/digest | BLOCKED — canonical API and vectors not SHA-bound |
| CONF-BRIDGE-QUORUM | §7 validator authority | threshold boundary, weighted valid quorum | unknown/revoked/duplicate/zero-weight validators, wrong set, overflow, insufficient quorum | BLOCKED — authority API not SHA-bound |
| CONF-BRIDGE-PROOF | §6 proof/finality | per-profile valid inclusion and finality | invalid proof, wrong root, stale proof, reorg, insufficient finality | BLOCKED — no approved active Domain Profile |
| CONF-BRIDGE-REPLAY | §8 replay/nonce/order | first acceptance, persistent replay, valid ordered/window behavior | duplicate message, duplicate nonce, rollback, gap, stale window, restart | SPECIFIED |
| CONF-BRIDGE-ASSET | §9 conservation | lock/mint and burn/unlock conservation | over-mint, over-release, decimal mismatch, overflow, rounding, duplicate credit | SPECIFIED; execution backend not bound |
| CONF-BRIDGE-ATOMIC | §9–§10 atomic state machine | durable commit and idempotent retry | failure injection at every commit boundary, crash/restart, partial execution | BLOCKED — destination transaction API not SHA-bound |
| CONF-BRIDGE-RELAYER | §11 authorization | least-privilege authorized submitter | unauthorized/revoked/overprivileged relayer, mutation attempt | BLOCKED — canonical identity/capability APIs not SHA-bound |
| CONF-BRIDGE-RECOVERY | §12 recovery/halt | deterministic restart and authorized unhalt | corrupted snapshot, conflicting state, unauthorized unhalt | SPECIFIED |
| CONF-BRIDGE-RESOURCE | §13 limits | exact-limit success | over-limit proof, payload, queue, rate and concurrency | SPECIFIED |
| CONF-BRIDGE-AUDIT | §14 audit | complete event and redaction | secret leakage, missing identity/outcome fields | SPECIFIED |
| CONF-BRIDGE-COMPAT | §16 versioning | supported versions and migration window | downgrade, unknown critical field, unsupported major | SPECIFIED |
| CONF-BRIDGE-E2E | §17–§19 full route | proof → attestation → destination execution → ACK | every failure/recovery path, no unauthorized state mutation | BLOCKED — no active route/profile |

## 4. Golden vector set

The fixture file currently contains:
- `BRIDGE-CBOR-001`: one synthetic deterministic CBOR envelope, payload/proof commitments, message-ID preimage, message ID, canonical envelope and signing digest;
- ten negative-vector mutation requirements for encoding, range, commitment and digest behavior.

The fixture is explicitly **not** a valid source proof, validator signature, activated domain profile or executable transfer. The ten negative entries are test definitions, not yet independent byte-for-byte negative fixtures. The vector set MUST NOT be described as complete.

Before CONF-BRIDGE-ENC can pass:
1. Two independent CBOR implementations MUST reproduce every expected byte and digest.
2. The canonical Rust implementation MUST reproduce the same results.
3. Positive and negative fixtures MUST be executable tests, not only JSON documentation.
4. u128 values at 2^64−1, 2^64, 2^128−1 and 2^128 MUST be covered.
5. The fixture's source, test and blob SHAs MUST be captured in the execution record.

## 5. Execution order

1. Bind canonical implementation/provider paths and exact SHAs.
2. Implement and test deterministic encoding, message ID and commitments.
3. Bind canonical secp256k1 API and validator-set authority; execute signature/quorum suites.
4. Define and approve the first Domain Profile; implement real proof/finality verification.
5. Bind canonical persistence and destination transaction execution; execute replay, atomicity and conservation suites.
6. Execute relayer, recovery, resource, audit and compatibility suites.
7. Run cross-component E2E and restart/failure injection.
8. Obtain independent Security and Architecture reviews, then Technical review closure and Owner decision.

A later stage MUST NOT be treated as passed because an earlier stage is green.

## 6. Review evidence

Technical review must map all 28 `REQ-BRIDGE-001..028` requirements to a normative clause, implementation owner, test ID and exact-SHA evidence.

Security review must be independent of the author/implementer and assess ATC-STD-242 P1–P6, including threat coverage, control effectiveness, residual risk, incident linkage and honest ACTIVE/PARTIAL/PLANNED status.

Architecture review must verify canonical SSOT ownership, crypto/identity/capability/validator/storage authority reuse, dependency direction and absence of duplicate implementations.

The three reviews MUST record reviewer identity, exact reviewed commit SHA, findings, severity, disposition and PASS/REQUEST_CHANGES. Owner approval is a separate decision and MUST NOT be inferred from review completion.

## 7. Current gate disposition

| Gate | State | Reason |
|---|---|---|
| CI | BLOCKED / QUEUED | Workflow jobs have not completed on current reviewed HEAD. |
| Technical review | REQUEST_CHANGES | Pre-review findings BR-TECH-001..004 and BR-CONF-001 recorded in PR-155-pre-review.md; executable cross-implementation evidence remains open. |
| Independent Security review | OPEN | No independent reviewer or formal ATC-STD-242 review record is present. |
| Architecture review | REQUEST_CHANGES | BR-ARCH-001..003: ATC-STD-241/242/243 retain stale atc-interop path; ATC-STD-243 slot criteria are mis-scoped; provider SHAs remain unbound. |
| Exact-SHA conformance | PARTIAL | Evidence contract and one synthetic serialization vector exist; implementation/provider bindings and executable tests remain open. |
| Owner APPROVED / freeze | BLOCKED | No three-review PASS package, no closed critical findings and no Owner decision record. |

## 8. Change control

ATC-STD-241 and ATC-STD-242 require change-control and slot-activation evidence. This draft PR does not alter the protocol registry or claim activation. The formal SCR identifier/allocation and required review chain MUST be verified and attached before any normative approval or registry status change. Do not invent an SCR number or mark an unverified SCR as DECIDED.

