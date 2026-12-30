# ATC-PROTO-BRIDGE-001 — Technical Review of 28 Requirements

> **Decision:** REQUEST_CHANGES — specification-level review only.
> **Reviewed protocol commit:** `85661efb46436b811ef52f0d7dd50ccbba36f7c5`
> **Standards baseline:** `atc-standards/main` `6dd2881cd9c0c03871fcdf37004419c85331f3e2`
> **Implementation baseline:** `a-townchain/main` `b2efe708beb681fea6611eee7088510dbd101ac9`
> **Implementation tree:** `1493e0265341067fb656e1a26dbe78530da5f83a`
> **CI:** 12/12 workflow runs SUCCESS on reviewed protocol commit.
> **Scope limitation:** A successful standards CI run validates repository checks; it does not prove executable bridge conformance.

## 1. Requirement-by-requirement disposition

The review distinguishes normative clarity from implementation evidence. A requirement can be well specified while remaining unimplemented or unverified.

| Requirement | Clause | Test suite | Technical disposition | Finding / evidence gap |
|---|---|---|---|---|
| REQ-BRIDGE-001 | §4.1 | CONF-BRIDGE-ID | REQUEST_CHANGES | Domain identity authority has no verified canonical source/API. Current node identity code is chain identity, not bridge-domain/DID authority. |
| REQ-BRIDGE-002 | §4.3, §5.1 | CONF-BRIDGE-ID | PARTIAL | Direction and channel binding are specified; exact activated channel/profile registry and test vectors are absent. |
| REQ-BRIDGE-003 | §4.2 | CONF-BRIDGE-ID | PARTIAL | Chain ID 658467 is stated, but the wire-level relationship between profile chain ID, chain_ref and domain_id needs one canonical profile vector. |
| REQ-BRIDGE-004 | §5.1, §5.1.1 | CONF-BRIDGE-ENC | PARTIAL | Umbrella nine-field mapping is specified; outer transport schema still needs a machine-readable schema and executable validation. |
| REQ-BRIDGE-005 | §5.2 | CONF-BRIDGE-ENC | PARTIAL | Deterministic CBOR and u128 tag-2 encoding are specified; only one synthetic fixture exists and no independent encoder result is attached. |
| REQ-BRIDGE-006 | §5.3 | CONF-BRIDGE-ENC | PARTIAL | Message-ID preimage is specified; no executable positive/negative vectors or independent digest reproduction is attached. |
| REQ-BRIDGE-007 | §5.3, §7.2 | CONF-BRIDGE-CRYPTO | REQUEST_CHANGES | Digest is specified, but the actual canonical crypto abstraction API/provider is not identified. Key-purpose separation for bridge attestations is not explicit enough. |
| REQ-BRIDGE-008 | §6.1 | CONF-BRIDGE-PROOF | BLOCKED | No approved Domain Profile schema/registry or activated profile is bound. |
| REQ-BRIDGE-009 | §6.2–§6.4 | CONF-BRIDGE-PROOF | BLOCKED | No real proof/finality verifier or approved trust-root/finality profile is bound. |
| REQ-BRIDGE-010 | §7.1, §7.4 | CONF-BRIDGE-QUORUM | REQUEST_CHANGES | Canonical validator-set authority is not currently proven. ATC-PROTO-VALIDATOR-001 remains draft and has no exact-SHA activated authority binding. |
| REQ-BRIDGE-011 | §7.2 | CONF-BRIDGE-CRYPTO | REQUEST_CHANGES | The node validator code uses secp256k1 directly, but no shared crypto abstraction provider is established; transaction, identity, consensus and bridge key roles must remain distinct. |
| REQ-BRIDGE-012 | §7.3 | CONF-BRIDGE-QUORUM | REQUEST_CHANGES | The >2/3 bridge quorum is hard-coded in this draft while ATC-PROTO-VALIDATOR-001 §8 and ATC-PROTO-CONSENSUS-001 §9 leave quorum semantics to the consensus contract. Bridge attestation authority and threshold must be governed without creating a second validator authority. |
| REQ-BRIDGE-013 | §8.1 | CONF-BRIDGE-REPLAY | BLOCKED | No durable replay store or atomic persistence API is bound. |
| REQ-BRIDGE-014 | §8.2–§8.3 | CONF-BRIDGE-REPLAY | PARTIAL | Nonce scope/order modes are declared, but exact per-profile sequencing and persistent backend semantics remain open. |
| REQ-BRIDGE-015 | §8.4 | CONF-BRIDGE-REPLAY | PARTIAL | TTL and skew are delegated to profiles; no concrete profile values or executable boundary vectors exist. |
| REQ-BRIDGE-016 | §9.1–§9.2 | CONF-BRIDGE-ASSET | PARTIAL | Mapping fields and modes are specified; no canonical asset authority/registry or approved mapping is bound. |
| REQ-BRIDGE-017 | §9.3 | CONF-BRIDGE-ASSET | REQUEST_CHANGES | Conservation compares destination representation units to source backing without fully applying the mapping conversion ratio/decimal normalization. Define a common canonical base unit and explicit rounding/dust treatment before this invariant is normative. |
| REQ-BRIDGE-018 | §9.4 | CONF-BRIDGE-ATOMIC | BLOCKED | No canonical destination transaction API or durable journal is bound. Cross-domain atomicity/compensation is not executable or proven. |
| REQ-BRIDGE-019 | §10 | CONF-BRIDGE-ATOMIC | PARTIAL | Lifecycle states are listed, but the complete allowed-transition table, actor authorization and retry/result semantics are not enumerated for every edge. |
| REQ-BRIDGE-020 | §11 | CONF-BRIDGE-RELAYER | BLOCKED | Identity and capability protocols remain draft; no bridge service authorization API or exact-SHA integration is bound. |
| REQ-BRIDGE-021 | §12.1–§12.2 | CONF-BRIDGE-RECOVERY | BLOCKED | Current canonical storage source is an in-memory development KV store; no durable transaction, snapshot or crash-recovery provider is bound. |
| REQ-BRIDGE-022 | §12.3 | CONF-BRIDGE-RECOVERY | PARTIAL | Halt is required, but governance/capability authority, emergency activation, quorum and unhalt evidence need an exact authorization contract. |
| REQ-BRIDGE-023 | §13 | CONF-BRIDGE-RESOURCE | PARTIAL | Categories of bounds are listed; concrete numeric limits are deferred to profiles, none currently approved. |
| REQ-BRIDGE-024 | §14 | CONF-BRIDGE-AUDIT | PARTIAL | Audit fields and error codes are specified; canonical audit sink, integrity and retention provider are not bound. |
| REQ-BRIDGE-025 | §16 | CONF-BRIDGE-COMPAT | PARTIAL | Version rejection/downgrade rules exist; no supported-version matrix or executable compatibility vectors exist. |
| REQ-BRIDGE-026 | §17.1–§17.2 | ALL / CONF-BRIDGE-E2E | BLOCKED | One synthetic serialization vector and ten mutation descriptions are not a complete executable positive/negative conformance suite. |
| REQ-BRIDGE-027 | §17.3 | CROSS-IMPLEMENTATION | BLOCKED | No second implementation or byte-identical Rust/TypeScript results are bound to exact SHAs. |
| REQ-BRIDGE-028 | §19 | GOVERNANCE | PARTIAL | Gate language is clear; formal SCR allocation, three review records and Owner decision are absent. |

## 2. Canonical provider inventory — exact-SHA baseline

All paths below were inspected on `a-townchain/main` at commit `b2efe708beb681fea6611eee7088510dbd101ac9`, tree `1493e0265341067fb656e1a26dbe78530da5f83a`. These are source observations, not proof that the provider satisfies bridge requirements.

| Authority | Existing canonical candidate | Blob SHA | Assessment |
|---|---|---|---|
| secp256k1 | `components/node/src/validator.rs` | `72c4b30300ef9f469d354cb49539b24b300d5a49` | Direct secp256k1 usage exists for node proposals; not a shared Crypto Abstraction Layer API and not automatically bridge-attestation authority. |
| Crypto standard | `specs/ATC-CRYPTO-001-CRYPTOGRAPHY.md` | `6a1fb3203eddec418db36459a2bd473953781a6a` | SPEC-DRAFT; implementation PENDING. Cannot be cited as an activated provider. |
| Domain/chain identity | `components/node/src/identity.rs` | `af145d28a0cc829f83f923bab87df0680dc0ab55` | Chain identity context only; not canonical bridge-domain/DID identity authority. |
| Identity protocol | `standards/protocols/identity/ATC-PROTO-IDENTITY-001.md` | `83581680ba9b4a57c0a027316fbb3db732ee5427` | DRAFT; source path and activation evidence absent. |
| Validator set | `components/node/src/validator.rs` | `72c4b30300ef9f469d354cb49539b24b300d5a49` | In-memory validator vector and proposal verification; no proven canonical-state snapshot derivation or bridge attestation/quorum contract. |
| Validator protocol | `standards/protocols/validator/ATC-PROTO-VALIDATOR-001.md` | `428323fb1e7569cf3febb01eb4ab103f0e42447c` | DRAFT; explicitly says no canonical validator source path was resolved in its own Gate-0 review. |
| Capability | `kernel/atc-shivacore/sdk/src/capability.rs` | `8cf1d70beb177ce6e59177b69008336337246dc5` | Kernel CSpace capability model; bridge-service authorization integration not proven. |
| Persistent storage | `components/storage/src/store.rs` | `3755e0ce0f41e645ad40d00838403a624244a730` | In-memory KV store only; explicitly not a cryptographic state root or durable storage. |
| Storage protocol | `standards/protocols/storage/ATC-PROTO-STORAGE-001.md` | `8d04e785b451c265340a7838f1a725b66eb607c2` | DRAFT; canonical backend/journal/snapshot contract not activated. |
| Destination state | `components/system/src/state.rs` | `0eb6a9ea9c2404e3cb6a517543d2e6ca128304d4` | Contract memory words and state-root helper; not a transactional asset ledger or atomic destination execution API. |
| Bridge validator (current) | `components/interop/modules/atc-bridge/src/validator.rs` | `263b0a211f0f9bb256dded93a99109a3df3c5613` | Checks non-empty signature bytes and validator string membership only; no cryptographic verification. |

## 3. Additional technical findings

### BR-TECH-005 — Bridge attestation key-purpose separation (P1)

ATC-PROTO-IDENTITY-001 §4 requires explicit separation of identity, transaction/account and consensus keys. ATC-PROTO-VALIDATOR-001 §3 likewise prohibits automatic transaction-key reuse for consensus. Bridge §7.2 specifies secp256k1 but does not sufficiently define a distinct bridge-attestation key purpose, its binding to validator identity, rotation/revocation or whether it is a separate key role from consensus signing. The protocol MUST NOT silently reuse transaction or consensus keys. It must either bind an explicitly authorized existing key role with purpose-separated signing domains or define a separately governed bridge-attestation role under the existing identity/validator authorities.

### BR-TECH-006 — Validator authority and quorum not frozen (P0)

ATC-PROTO-VALIDATOR-001 and ATC-PROTO-CONSENSUS-001 are both DRAFT. The former §8 leaves quorum/rounding/treatment of inactive validators to the consensus contract; the latter §9 says finality quorum must be frozen before activation. Bridge §7.3 currently chooses >2/3 without evidence that this is the canonical bridge attestation threshold or that the selected validator set is authorized for bridge attestation. Do not mark this requirement closed until the authority owner records the threshold and its relationship to the existing validator-set lifecycle. Do not create a parallel bridge validator registry.

### BR-TECH-007 — Asset conservation units (P1)

The current inequality must be expressed in one canonical accounting unit. Source backing and destination representation may have different decimals or conversion ratios. Define exact integer conversion to canonical base units, direction-specific outstanding liabilities, fee treatment, rounding/dust handling and checked subtraction before asserting conservation.

### BR-TECH-008 — State-machine transition table (P1)

§10 names states and requires a transition table but does not provide the actual complete table. Specify each allowed edge, triggering proof, authority, durable writes, retry behavior and terminal/recovery behavior. A generic arrow sequence is insufficient for implementation and failure-injection tests.

## 4. Architecture review — pre-review disposition

**REQUEST_CHANGES.** Canonical ownership is correctly assigned to `a-townchain/components/interop`, and the protocol prohibits duplicate authorities. However, the required providers are not currently available as activated canonical APIs:

- crypto abstraction: draft only; node secp256k1 usage is not a shared provider;
- identity/domain identity: current node code is chain context, while Identity protocol is draft;
- validator authority: current node set is in-memory and Validator protocol is draft;
- capability: kernel CSpace exists, but bridge service authorization is not bound;
- persistence: current storage implementation is in-memory; Storage protocol is draft;
- destination transaction: current state module is not an atomic asset transaction service.

The approved ATC-STD-241/242 standards also retain the stale `atc-interop` implementation path. ATC-STD-243's current §6 criteria are unrelated to cross-chain messaging. These require separate governed standards corrections, not silent edits in this PR.

## 5. Security review boundary

**Independent Security Review: NOT PERFORMED.** This report is not an independent review under ATC-STD-242. An independent reviewer must challenge validator compromise/collusion, key-purpose separation, proof/finality assumptions, replay persistence, asset backing, recovery/halt authority, relayer capabilities and failure-injection evidence. No Security PASS is claimed.

## 6. Gate result

| Gate | Result | Basis |
|---|---|---|
| CI | PASS | 12/12 workflows completed successfully on `85661efb46436b811ef52f0d7dd50ccbba36f7c5`. |
| Technical review | REQUEST_CHANGES | 28 requirements assessed; open P0/P1 findings BR-TECH-005..008 and implementation/provider blockers remain. |
| Architecture review | REQUEST_CHANGES | Authority providers not activated/bound; stale normative SSOT references; draft identity/validator/storage contracts. |
| Independent Security review | OPEN | No independent reviewer or ATC-STD-242 review record. |
| Exact-SHA conformance | PARTIAL/BLOCKED | Plan and one synthetic serialization vector exist; provider bindings and executable suites are absent. |
| Owner APPROVED / freeze | BLOCKED | Reviews not PASS; SCR allocation unresolved; no Owner decision record. |

No APPROVED, frozen, active, E2E_VERIFIED or VERIFIED claim is made by this report.
