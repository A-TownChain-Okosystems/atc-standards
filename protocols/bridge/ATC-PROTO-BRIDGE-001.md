---
protocol:
  id: ATC-PROTO-BRIDGE-001
  name: "ATC Bridge Protocol"
  version: "1.0.0"
  status: draft
  domain: BRIDGE
  chain_id: 658467
  umbrella: ATC-STD-PROTOCOL-001
  security_standards:
    - ATC-STD-241
    - ATC-STD-242
  dependencies:
    - ATC-STD-000
    - ATC-STD-PROTOCOL-001
    - ATC-STD-241
    - ATC-STD-242
    - ATC-PROTO-TX-001
  related_standards:
    - ATC-STD-243
---

# ATC-PROTO-BRIDGE-001 — Bridge Protocol v1.0.0

> **Lifecycle:** DRAFT — normative candidate text for review; not approved, frozen, activated or production-ready.
> **Version policy:** This document reserves the v1.0.0 contract target. Any incompatible change before approval is recorded in this draft's changelog; no implementation may claim conformance until the review and activation gates pass.
> **Authority:** ATC-STD-000, ATC-STD-PROTOCOL-001, ATC-STD-241 and ATC-STD-242.

## §1. Scope and design principles

This specification defines the protocol contract for authenticated, replay-protected, cross-domain message delivery and asset transfer. It specifies domain identity, canonical messages, validator attestations, proof/finality profiles, replay protection, ordering, asset accounting, relayer boundaries, recovery and conformance.

The protocol follows these principles:

1. **Proof before state change:** observation or delivery by a relayer is never proof of source-chain state.
2. **Fail closed:** missing, unsupported, ambiguous, expired or unverifiable security inputs MUST reject the operation without state mutation.
3. **Single authority:** validator membership and voting power MUST come from one versioned, authoritative validator-set snapshot for the message.
4. **Determinism:** all consensus-relevant bytes, identifiers and state transitions MUST be deterministic.
5. **Atomicity:** replay consumption, message state transition and asset accounting MUST commit atomically.
6. **Existing-first:** implementations MUST reuse canonical ATC identity, capability, cryptography, wallet, storage and execution facilities. This protocol MUST NOT introduce a duplicate wallet, cryptographic provider, consensus engine, validator authority or persistence engine.
7. **Explicit activation:** a protocol specification does not activate a bridge domain, asset mapping, verifier or relayer.

This specification does not define consensus for a remote chain, a universal light client, an arbitrary proof system, or a new custody system. Each supported remote domain requires an independently reviewed Domain Profile under §6.

## §2. Normative language and conformance terms

The keywords MUST, MUST NOT, REQUIRED, SHOULD, SHOULD NOT and MAY are interpreted according to ATC-STD-000 and ATC-STD-PROTOCOL-001.

A conforming implementation MUST distinguish:
- **specified:** a rule exists in this document;
- **implemented:** code implements the rule;
- **tested:** named tests execute the rule;
- **CI_VERIFIED:** required checks pass on the exact reviewed commit;
- **E2E_VERIFIED:** cross-component tests pass on exact referenced commits;
- **VERIFIED:** all required evidence and governance gates are closed.

A green CI run alone MUST NOT be represented as protocol or production verification.

## §3. Terminology

| Term | Definition |
|---|---|
| Domain | A cryptographically identified execution/state domain. |
| Chain reference | A canonical, domain-specific chain identifier. |
| Domain Profile | Versioned configuration binding a domain to its verifier, finality, identity, encoding and limits. |
| Message | An immutable, signed cross-domain instruction with a unique identifier. |
| Source proof | Evidence that the message or event is committed in the source domain's accepted state. |
| Finality proof | Evidence that the source state satisfies the profile's finality rule. |
| Validator set | Versioned set of authorized bridge attestors, with identities and voting weights. |
| Attestation | Validator signatures over the canonical bridge signing digest. |
| Relayer | An authenticated transport participant; not a source-state authority. |
| Channel | A versioned message stream between a fixed source and destination domain pair. |
| Asset mapping | A unique, versioned relation between representations of one canonical asset across domains. |
| Consumed message | A message whose unique replay key has been durably accepted and cannot be accepted again. |

## §4. Domain identity and chain binding

### 4.1 Domain identity

Every participating domain MUST have:
- a stable `domain_id` of exactly 32 bytes;
- a canonical `chain_ref` encoded as UTF-8 ASCII, 1–128 bytes, with no leading/trailing whitespace;
- a declared `domain_profile_id` and profile version;
- a declared finality mechanism and verifier identifier;
- a declared protocol version range.

The `domain_id` MUST be resolved from the existing canonical domain-identity authority. The activated Domain Profile MUST identify that authority by repository path, schema/version and exact commit SHA, and MUST identify the canonical record bytes and derivation rule. A profile with an unspecified or ambiguous identity authority MUST NOT be activated. Implementations MUST NOT derive identity from an IP address, hostname, RPC endpoint, display name or relayer-provided label.

A chain reference MUST be unique within its domain identity authority. An unknown, duplicate, malformed or conflicting identity MUST be rejected.

### 4.2 A-TownChain identity

The canonical A-TownChain chain identifier is `658467`. The bridge MUST encode it as an unsigned 64-bit integer in the A-TownChain domain profile. This value MUST NOT be assumed to identify any remote chain.

### 4.3 Direction binding

Every message MUST bind both source and destination `domain_id`, `chain_ref` and profile version. A message signed for one direction MUST NOT be valid in the reverse direction or on another destination.

A verifier MUST compare every envelope domain field against the locally activated channel and profile. A mismatch MUST fail before proof acceptance or state mutation.

## §5. Canonical message envelope

### 5.1 Required fields

The v1 envelope MUST contain exactly these 21 consensus-relevant fields, in the specified order. Each table row is one top-level CBOR array element; the `protocol_version` value is itself a two-element array of unsigned integers [major, minor].

| Order | Field | Type | Rule |
|---:|---|---|---|
| 1 | `protocol_id` | ASCII string | Exactly `ATC-PROTO-BRIDGE-001`. |
| 2 | `protocol_version` | unsigned 16-bit pair | Major and minor; patch is release metadata, not a wire discriminator. |
| 3 | `message_type` | enum | `LOCK`, `MINT`, `BURN`, `UNLOCK`, `ACK`, `TIMEOUT`, `RECOVERY`. |
| 4 | `message_id` | 32 bytes | SHA-256 identifier computed under §5.3. |
| 5 | `source_domain_id` | 32 bytes | Source domain identity. |
| 6 | `source_chain_ref` | ASCII string | 1–128 bytes. |
| 7 | `destination_domain_id` | 32 bytes | Destination domain identity. |
| 8 | `destination_chain_ref` | ASCII string | 1–128 bytes. |
| 9 | `channel_id` | 32 bytes | Registered channel identity. |
| 10 | `source_height` | unsigned 64-bit | Source block/height containing the event. |
| 11 | `source_event_index` | unsigned 32-bit | Event index within the source block. |
| 12 | `sender_id` | 32 bytes | Canonical sender identity. |
| 13 | `recipient_id` | 32 bytes | Canonical destination recipient identity. |
| 14 | `nonce` | unsigned 64-bit | Monotonic per sender and channel, as defined by the profile. |
| 15 | `asset_id` | 32 bytes | Canonical asset identity. |
| 16 | `amount` | unsigned 128-bit | Strictly greater than zero; no floating-point representation. |
| 17 | `payload_commitment` | 32 bytes | Commitment to the canonical payload bytes. |
| 18 | `issued_at` | unsigned 64-bit | Unix time in seconds. |
| 19 | `expires_at` | unsigned 64-bit | Must be greater than issued_at and within profile maximum TTL. |
| 20 | `validator_set_id` | 32 bytes | Exact validator-set snapshot used for attestation. |
| 21 | `proof_commitment` | 32 bytes | Commitment to source inclusion/finality proof bytes. |

Proof bytes, signatures and transport metadata are carried in the outer transport object and are not allowed to alter the canonical envelope. The transport object MUST identify the exact envelope bytes and proof bytes by their commitments.

### 5.1.1 Mapping to the mandatory nine-field protocol envelope

The detailed bridge envelope is an extension of, not a replacement for, the nine mandatory fields in ATC-STD-PROTOCOL-001 §4. The mapping is:

| ATC-STD-PROTOCOL-001 field | Bridge v1 representation |
|---|---|
| `protocol` | `protocol_id` |
| `version` | `protocol_version` |
| `message_type` | `message_type` |
| `message_id` | `message_id` |
| `timestamp` | `issued_at` |
| `sender` | `sender_id` |
| `nonce` | `nonce` |
| `payload` | Canonical payload bytes whose SHA-256 commitment is `payload_commitment`; the payload MUST include the operation-specific data required by the message type and MUST be separately length-bounded by the Domain Profile. |
| `signature` | The validator attestation bundle carried by the outer transport object and verified under §7; it MUST bind the signing digest in §5.3. |

The outer transport object MUST carry the canonical 21-field envelope, the canonical payload bytes, the source proof bytes (or immutable proof reference), and the validator attestation bundle. It MUST NOT change the bytes covered by the message ID or signing digest. The payload commitment MUST be recomputed by the receiver before proof or signature acceptance. This mapping preserves the umbrella envelope contract while allowing bridge-specific domain, channel, asset, proof and validator-set bindings.

### 5.2 Canonical encoding

The envelope MUST be encoded as a definite-length CBOR array of exactly 21 top-level elements, in the order listed in §5.1, under RFC 8949 deterministic encoding rules. The `protocol_version` element MUST be a definite-length two-element array [major, minor]. All unsigned integers MUST use the shortest permitted CBOR encoding. Values from 0 through 2^64−1 use the CBOR major type 0 representation. Values greater than 2^64−1 and no greater than 2^128−1 MUST use CBOR tag 2 followed by the shortest non-empty big-endian byte string (no leading zero byte). Values outside the declared u16/u32/u64/u128 bounds MUST be rejected. These are numeric bounds, not fixed-width byte serialization. The array representation is intentional: it makes field order unambiguous and avoids map-key ordering differences. Indefinite-length arrays/strings, non-minimal integer encodings, wrong array lengths, invalid UTF-8, floating-point amounts, trailing bytes and alternate encodings MUST be rejected.

The canonical encoder MUST emit one byte sequence for one logical envelope. The decoder MUST reject non-canonical input; it MUST NOT silently normalize it.

### 5.3 Message identifier and signing digest

The message identifier MUST be:

`message_id = SHA256("ATC-BRIDGE-MSG-V1" || 0x00 || canonical_envelope_without_message_id)`

For this preimage, the encoder MUST serialize the same 21-element schema with element 4 (`message_id`, zero-based index 3) omitted, producing a definite-length 20-element CBOR array. No null placeholder is used.

The payload and proof commitments MUST be computed as follows:

- `payload_commitment = SHA256("ATC-BRIDGE-PAYLOAD-V1" || 0x00 || canonical_payload_bytes)`
- `proof_commitment = SHA256("ATC-BRIDGE-PROOF-V1" || 0x00 || canonical_proof_bytes)`

The canonical payload and proof byte encodings MUST be defined by the activated Domain Profile. A profile MUST NOT leave either encoding implementation-defined. If a proof is represented by an immutable external reference, the referenced bytes MUST be retrievable and verified against the commitment before acceptance.

The validator signing digest MUST be:

`signing_digest = SHA256("ATC-BRIDGE-SIGN-V1" || 0x00 || canonical_envelope_with_message_id)`

The literal domain strings are ASCII and MUST be encoded exactly as shown. Concatenation is byte concatenation, not string formatting. All lengths and field encodings are those defined by §5.1 and §5.2.

A message ID collision, mismatch between recomputed and supplied ID, or mismatch between payload/proof bytes and their commitments MUST reject the message.

### 5.4 Immutability

Once created, the canonical envelope MUST NOT be modified. Any change to amount, recipient, domain, nonce, asset, proof commitment, expiry, channel or validator set creates a new message with a new identifier and new signatures.

## §6. Domain Profiles and proof/finality verification

### 6.1 Profile requirement

A Domain Profile MUST be registered and approved before a domain can participate in state-changing bridge operations. It MUST define:
- domain and chain identity;
- supported bridge protocol versions;
- source event format and canonical event parser;
- proof type and proof verifier implementation/version;
- trust root and trust-root update procedure;
- finality rule, including depth/checkpoint/consensus rule as applicable;
- maximum proof size and verification resource budget;
- source height/epoch semantics;
- timestamp and clock-skew policy;
- supported message types and asset operations;
- recovery and halt conditions;
- conformance vectors and exact-SHA verifier evidence.

A profile MUST NOT be activated with placeholder, mock, permissive or always-true verification.

### 6.2 Proof validation

A state-changing message MUST be accepted only if the verifier proves that:
1. the source event exists in the source domain;
2. the event bytes match the canonical event parser and payload commitment;
3. the event binds the exact source and destination domain/channel;
4. the source state satisfies the profile's finality rule;
5. the proof is valid under the profile's current trust root;
6. the proof and verifier version are supported and not revoked.

A relayer assertion, RPC response, transaction receipt without authenticated inclusion/finality, or non-cryptographic boolean flag MUST NOT satisfy this requirement. The source event MUST NOT require the final `message_id` or `proof_commitment` as an input to its own proof construction; source event fields MUST be sufficient to derive the canonical payload and domain/channel bindings without creating a circular dependency between the event, proof commitment and message ID.

### 6.3 Unsupported domains

If no approved and active profile exists, the domain MUST be treated as unsupported. The implementation MUST reject all state-changing operations for that domain. No generic fallback verifier is permitted.

### 6.4 Finality and reorganization

The profile MUST define what constitutes finality and how reorganization, conflicting checkpoints, validator-set changes and trust-root rotation are handled. A message that loses its finality guarantee before acceptance MUST be rejected. After acceptance, a profile-defined catastrophic finality violation MUST trigger the bridge halt procedure; it MUST NOT be silently reinterpreted as a successful transfer.

## §7. Validator attestations and quorum

### 7.1 Validator-set authority

Each validator set MUST be immutable and content-addressed by `validator_set_id`. It MUST include:
- validator identity;
- canonical public key and signature algorithm profile;
- voting weight as an unsigned integer;
- activation and retirement boundaries;
- revocation status;
- authority record and provenance.

The validator-set snapshot MUST be obtained from the configured canonical authority, never from the message submitter or relayer. The profile MUST bind the authority path, schema/version, selection rule and exact source SHA. `validator_set_id` MUST equal `SHA256("ATC-BRIDGE-VALIDATOR-SET-V1" || 0x00 || canonical_validator_set_bytes)`, where `canonical_validator_set_bytes` is deterministic CBOR of the complete ordered validator-set record, including validator identities, public keys, algorithm profiles, weights, activation/retirement boundaries and revocation state. The authority MUST define the canonical validator ordering and snapshot selection boundary. Unknown, revoked, duplicate or zero-weight validators MUST NOT count.

### 7.2 Signature verification

Each validator identity MUST bind a distinct, explicitly authorized `BRIDGE_ATTESTATION` key purpose through the existing canonical identity and validator authorities. A transaction/account key or consensus-signing key MUST NOT be reused for bridge attestations unless the authority explicitly provisions a cryptographically distinct keypair and records the bridge-only purpose; key material MUST NOT be copied into a bridge-local registry. The binding MUST include validator identity, key identifier, algorithm profile, activation/retirement boundary and revocation state. Rotation and revocation MUST be resolved from the same authoritative identity/validator lifecycle used to select the validator-set snapshot. If the canonical authorities cannot prove the bridge-attestation purpose and binding, the validator MUST be ineligible and the operation MUST fail closed.

For the initial A-TownChain bridge-attestation signature profile, implementations MUST reuse the existing canonical ATC secp256k1 implementation and MUST use:
- ECDSA over secp256k1;
- SHA-256 signing digest as defined in §5.3;
- RFC 6979 deterministic nonce generation for locally produced signatures;
- canonical low-S signatures;
- 33-byte SEC1 compressed public keys;
- fixed-width 32-byte `r` and 32-byte `s` values.

Verification MUST reject malformed encodings, invalid curve points, out-of-range scalars, high-S signatures, incorrect signing digests and signatures whose key-purpose binding is absent, inactive, revoked or not bound to the selected validator-set snapshot.

This section does not authorize a second cryptographic implementation. Other algorithms require an explicitly versioned signature profile and security review; silent algorithm negotiation is prohibited.

### 7.3 Quorum

The quorum threshold MUST be supplied by the existing canonical validator/consensus authority as part of the versioned validator-attestation profile selected for the exact validator-set snapshot. The profile MUST bind the threshold numerator, denominator, comparison operator, treatment of inactive/revoked members and snapshot-selection boundary, and MUST identify the authority path, schema/version and exact source SHA. The threshold MUST be approved by the authority owner before activation; it MUST NOT be inferred from this protocol, selected by a relayer/submitter, or introduced as a bridge-local governance rule. If no unambiguous approved threshold is available, no attestation quorum can be accepted and the operation MUST fail closed. No parallel bridge validator registry or quorum authority is permitted.

The comparison MUST use overflow-safe integer arithmetic. Duplicate signatures, unknown validators, repeated validator identities and invalid signatures MUST contribute zero weight and MUST cause validation failure when present in a submitted attestation bundle. The denominator MUST be derived exclusively from the exact immutable validator-set snapshot and its authoritative profile; a submitter MUST NOT choose or reduce it.

### 7.4 Validator-set changes

A message MUST reference exactly one validator-set snapshot. Rotation MUST have an explicit activation boundary and overlap/recovery rule. Signatures from a later or earlier set MUST NOT be mixed into one quorum. Revocation and key compromise MUST be handled by the security incident and halt procedures.

## §8. Replay protection, nonce and ordering

### 8.1 Replay key

The replay key MUST be unique and persistent:

`(protocol_id, major_version, source_domain_id, source_chain_ref, channel_id, message_id)`

A replay key MUST be inserted in the same atomic transaction as the accepted message state transition and asset-accounting update. A duplicate key MUST reject the operation without further state mutation.

### 8.2 Nonce

Nonce scope MUST be `(source_domain_id, channel_id, sender_id)`. A profile MUST define whether the channel uses strict sequential nonces or an explicitly bounded unordered window. The same nonce MUST NOT be accepted twice within its scope.

Nonce state MUST be persistent across restart, failover, snapshot restore and node replacement. Restoring from a snapshot MUST preserve the replay set or a cryptographically authenticated equivalent checkpoint.

### 8.3 Ordering

Each channel MUST declare one ordering mode:
- `ORDERED`: messages are accepted only in the next expected sequence;
- `UNORDERED_WINDOW`: messages are accepted once within a bounded replay window, with explicit gap and expiry rules.

The ordering mode MUST be fixed at channel activation. Changing it requires a new channel version or governed migration. Implementations MUST NOT infer ordering from arrival time.

### 8.4 Expiry and clock

The profile MUST define maximum message lifetime and permitted clock skew. The receiver MUST reject expired messages, messages issued too far in the future, and messages whose expiry exceeds the configured maximum. Local wall-clock time MUST NOT be the sole replay defense.

## §9. Asset identity and conservation

### 9.1 Asset mapping

Every bridged asset MUST have a unique, versioned mapping containing:
- canonical `asset_id`;
- source and destination domain identities;
- source and destination asset identifiers;
- decimals and conversion ratio;
- transfer mode;
- authorized mint/burn/lock/unlock contracts or state owners;
- maximum supply and outstanding bridge exposure;
- activation, pause and retirement conditions.

Mappings MUST be approved before use. Ambiguous, duplicate, unapproved or retired mappings MUST reject transfers.

### 9.2 Supported transfer modes

A channel MUST declare exactly one supported transfer mode per asset mapping:

- **LOCK/MINT:** lock canonical backing on the source domain, then mint the mapped representation on the destination domain.
- **BURN/UNLOCK:** burn the mapped representation on the destination domain, then unlock the corresponding backing on the source domain.

A mapping MUST NOT switch modes mid-transfer. Mode changes require a governed migration and a complete outstanding-liability reconciliation.

### 9.3 Conservation invariant

Every asset mapping MUST define positive integer conversion ratios from source and destination smallest units into one canonical accounting unit: `source_to_canonical = source_num/source_den` and `destination_to_canonical = destination_num/destination_den`. The profile MUST define the canonical unit, require exact divisibility for every accepted conversion, and specify whether any non-representable remainder is rejected or accumulated as non-spendable dust. Floating-point arithmetic and implicit decimal scaling are prohibited.

For each mapping and direction, the implementation MUST maintain the invariant in canonical units:

`destination_minted_outstanding_canonical ≤ source_locked_backing_canonical - source_unlocked_backing_canonical - source_fees_canonical`

All terms MUST be derived by checked integer conversion under the mapping's ratios; a conversion that overflows, is not exactly representable, or would make the right-hand side negative MUST be rejected without state mutation. Fees MUST be assigned to an explicit beneficiary or retained in backing and MUST NOT be silently removed from the conservation calculation. Dust MUST be accounted for separately and MUST NOT be spendable or counted as backing until reconciled by a governed rule.

For BURN/UNLOCK flows, the amount unlocked MUST NOT exceed the canonical-unit amount of valid, finalized and previously unconsumed burns for the exact mapping and direction, less only explicitly authorized fees. Implementations MUST use checked integer arithmetic for every multiplication, division, subtraction and accumulation.

### 9.4 Atomicity and no partial credit

Replay consumption, proof acceptance, message status transition, lock/mint/burn/unlock accounting and durable event record MUST be atomic within the destination state transaction. If the underlying execution environment cannot provide the required atomicity, the operation MUST use an explicit two-phase state machine with durable pending state and compensating recovery; it MUST NOT issue spendable credit before the required proof and backing conditions hold.

Any failed step MUST leave either the prior state unchanged or a durable, non-spendable pending state that can be deterministically recovered. Unbacked minting and duplicate release are prohibited.

## §10. Message lifecycle and state machine

The canonical message lifecycle is `OBSERVED → PROOF_VERIFIED → ATTESTED → READY → EXECUTED → ACKNOWLEDGED`. The following table is exhaustive; any transition not listed MUST be rejected without state mutation.

| From | To | Required trigger and evidence | Durable effects / retry rule |
|---|---|---|---|
| `OBSERVED` | `PROOF_VERIFIED` | Activated Domain Profile verifier validates source event, inclusion and finality; envelope/domain/payload/proof commitments match. | Persist verifier/profile version and proof result. Idempotent for the same immutable proof commitment. |
| `OBSERVED` | `REJECTED` | Malformed envelope, unsupported profile, invalid proof or immutable commitment mismatch. | Persist rejection code and evidence digest; terminal for this message ID. |
| `OBSERVED` | `EXPIRED` | Profile clock/TTL rules establish expiry before proof acceptance. | Persist expiry decision; terminal for this message ID. |
| `PROOF_VERIFIED` | `ATTESTED` | Distinct bridge-attestation key bindings are valid and signatures satisfy the authority-approved threshold for the referenced validator-set snapshot. | Persist exact validator-set ID, signatures, key-purpose records and threshold profile version. Idempotent for identical evidence. |
| `PROOF_VERIFIED` | `REJECTED` | Invalid, revoked, duplicate or insufficient attestation evidence. | Persist rejection code; terminal for this message ID. |
| `ATTESTED` | `READY` | Replay/nonce/order checks, channel state, asset mapping, limits and destination execution preconditions all pass. | Persist a non-spendable readiness record; do not mint, unlock or expose spendable credit. Repeated evaluation returns the same readiness result. |
| `ATTESTED` | `REJECTED` | Replay conflict, invalid nonce/order, inactive mapping, failed authorization or violated resource limit. | Persist rejection code; terminal for this message ID. |
| `READY` | `EXECUTED` | Destination transaction atomically commits replay consumption, message transition, asset accounting and audit record; all proofs and authorization remain valid at commit. | Persist transaction/result reference and accounting delta. Exactly-once effect; retry returns the prior committed result. |
| `READY` | `HALTED` | Profile/bridge/channel/mapping halt or a detected safety invariant violation before commit. | Persist halt scope and reason; no spendable credit or partial accounting. |
| `EXECUTED` | `ACKNOWLEDGED` | Authenticated acknowledgement binds exact message ID and durable destination execution result. | Persist acknowledgement and source reconciliation status; retries are idempotent. |
| `HALTED` | `RECOVERY_PENDING` | Authorized governance incident action opens a recovery case with immutable evidence bundle. | Persist incident ID, authorized actor and recovery checkpoint; state-changing transfer remains disabled. |
| `RECOVERY_PENDING` | `READY` | Recovery authority proves all invariants, reconciles replay/accounting state and records a reviewed recovery decision; fresh execution preconditions pass. | Persist recovery decision and checkpoint; no prior execution may be repeated. |
| `RECOVERY_PENDING` | `REJECTED` | Recovery authority determines the message cannot safely proceed. | Persist final disposition; terminal for this message ID. |

`REJECTED` and `EXPIRED` are terminal. `ACKNOWLEDGED` is terminal. A message in `HALTED` or `RECOVERY_PENDING` MUST NOT resume without the listed authority and evidence. The destination commit boundary MUST atomically include replay-key/nonce consumption, asset-accounting deltas, `EXECUTED` status and audit record; before that boundary, any pending state MUST remain non-spendable. A retry MUST return the prior durable outcome and MUST NOT repeat a committed effect. An operator MUST NOT manually change a message into `EXECUTED` or `ACKNOWLEDGED` without the corresponding cryptographic and state evidence.

## §11. Relayer authentication and authorization

Relayers are untrusted transport participants. They MUST authenticate using the canonical ATC identity mechanism and MUST be authorized through the existing capability/permission authority. This protocol MUST NOT create a parallel identity or capability authority.

A relayer MUST have only the permissions needed to submit, query or relay messages. It MUST NOT:
- establish validator membership;
- alter validator weights or quorum;
- replace source proofs or finality evidence;
- alter canonical envelope fields;
- mint, burn, lock or unlock assets directly;
- override replay, ordering, expiry or halt checks.

Relayer submissions MUST be idempotent. Any ATC relayer-to-relayer or relayer-to-ATC service session MUST complete the ATC-STD-PROTOCOL-001 handshake and capability exchange before privileged submission. The activated profile MUST define finite connection, request and response timeouts; retry limit; backoff strategy; circuit-breaker thresholds/reset policy; rate limits; payload limits; fee rules; abuse handling; and revocation. Infinite retries are prohibited. Relayer failure MUST NOT compromise message authenticity or asset conservation.

## §12. Persistence, recovery and halt

### 12.1 Durable records

The implementation MUST persist, at minimum:
- canonical envelope bytes and message ID;
- proof bytes or immutable proof reference plus verified commitment;
- validator-set ID and accepted signatures;
- replay key and nonce state;
- channel/profile/mapping versions;
- state transitions and execution result;
- asset accounting deltas;
- audit record and timestamps.

### 12.2 Recovery

Recovery MUST be deterministic and idempotent. On restart or failover, the implementation MUST reconstruct state from durable records and MUST NOT re-execute an already committed asset transition.

Pending messages MUST be reconciled against source proof, destination state and replay records. Missing or conflicting evidence MUST move the message to `HALTED` or `RECOVERY_PENDING`, never to successful execution.

### 12.3 Emergency halt

A bridge, channel or asset mapping MUST be pausable. A halt MUST prevent new state-changing operations for the affected scope while preserving read-only audit and recovery access. Unhalt requires the configured Owner/governance authorization and a documented incident disposition. A relayer or single validator MUST NOT unilaterally unhalt a bridge.

## §13. Resource bounds and denial-of-service controls

Every activated profile MUST specify finite limits for:
- envelope, payload and proof byte lengths;
- proof verification compute and memory;
- active channels and asset mappings;
- pending messages and per-sender queue depth;
- nonce window and message lifetime;
- relayer request rate, concurrency and retry count;
- signature bundle size and validator-set size;
- recovery batch size and execution budget.

Exceeding a limit MUST produce a machine-readable error and MUST NOT partially mutate state. Unbounded allocation, unbounded retry and unbounded proof verification are prohibited.

## §14. Errors and observability

Failures MUST use the error envelope of ATC-STD-PROTOCOL-001 §13: `error_code` in the form `ATC-PROTO-BRIDGE-NNN`, `category`, `message`, `retryable` and `severity`. The following stable code allocation is normative; implementations MUST NOT reuse a code for a different failure:

| Code | Failure | Category | Retryability rule |
|---|---|---|---|
| `ATC-PROTO-BRIDGE-001` | Unsupported domain/profile/version | PROTOCOL | No |
| `ATC-PROTO-BRIDGE-002` | Domain, chain or channel mismatch | VALIDATION | No |
| `ATC-PROTO-BRIDGE-003` | Malformed or non-canonical envelope | VALIDATION | No |
| `ATC-PROTO-BRIDGE-004` | Message ID or payload/proof commitment mismatch | CRYPTO | No |
| `ATC-PROTO-BRIDGE-005` | Invalid or insufficient source proof/finality | SECURITY | false; a corrected proof is a new submission |
| `ATC-PROTO-BRIDGE-006` | Invalid or insufficient validator attestation | CRYPTO | No |
| `ATC-PROTO-BRIDGE-007` | Validator-set mismatch or revocation | SECURITY | No |
| `ATC-PROTO-BRIDGE-008` | Replay or nonce violation | SECURITY | No |
| `ATC-PROTO-BRIDGE-009` | Expired or future-issued message | VALIDATION | No |
| `ATC-PROTO-BRIDGE-010` | Ordering violation | STATE | true only when the missing predecessor is accepted before expiry; otherwise false |
| `ATC-PROTO-BRIDGE-011` | Unknown, duplicate or retired asset mapping | VALIDATION | No |
| `ATC-PROTO-BRIDGE-012` | Conservation, precision or arithmetic violation | STATE | No |
| `ATC-PROTO-BRIDGE-013` | Unauthorized or revoked relayer | AUTHORIZATION | No |
| `ATC-PROTO-BRIDGE-014` | Resource limit exceeded | RESOURCE | true only after the finite backoff/limit-reset condition is met |
| `ATC-PROTO-BRIDGE-015` | Bridge, channel or mapping halted | STATE | false until a separately authorized unhalt; then resubmission uses the same idempotency key |
| `ATC-PROTO-BRIDGE-016` | Persistence or recovery conflict | INTERNAL | false until operator recovery has reconciled durable state |

Every critical operation MUST emit an auditable record containing the ATC-STD-PROTOCOL-001 observability fields (`protocol_id`, `protocol_version`, `message_id`, `request_id`, `trace_id`, `sender_id`, `receiver_id`, `timestamp`, `result`, `error_code`, `latency`) and the bridge-specific fields (source/destination domain, channel, actor, validator-set ID, proof commitment, state transition and asset delta). The audit record MUST additionally satisfy ATC-STD-PROTOCOL-001 §18: WHO, WHAT, WHEN, WHERE, WHY, RESULT and SIGNATURE. Secrets, private keys and sensitive payload contents MUST NOT be logged.

## §15. Security model and threat coverage

Each Domain Profile and deployment MUST maintain a threat model covering at least:
- forged or malformed messages;
- invalid, stolen or compromised validator keys;
- validator collusion, equivocation and Sybil attempts;
- false or insufficient finality;
- remote-chain reorganization;
- replay, duplicate delivery and nonce rollback;
- source/destination or channel substitution;
- proof substitution and verifier compromise;
- relayer compromise, censorship, spam and denial of service;
- asset mapping substitution, decimal mismatch and unbacked mint;
- arithmetic overflow, rounding and accounting drift;
- storage rollback, snapshot tampering and partial transaction failure;
- upgrade, downgrade and incompatible profile changes;
- emergency halt abuse and unauthorized recovery.

Controls, residual risks, incident linkage and review outcomes MUST be recorded under ATC-STD-242. A profile MUST NOT be activated while a critical threat has no effective control or an explicitly accepted Owner decision under the applicable governance rules.

## §16. Versioning and compatibility

The protocol uses Semantic Versioning MAJOR.MINOR.PATCH. Each activated profile MUST publish `supported_versions`, `minimum_version`, `maximum_version` and `deprecated_versions` as required by ATC-STD-PROTOCOL-001 §6. The wire major and minor are encoded in the envelope; PATCH is release metadata and MUST be bound to the implementation/release evidence, not silently inferred by the receiver. The wire major version is part of the signing domain and replay key. A major-version change MUST define a migration and MUST NOT make old messages valid under the new signing domain.

A receiver MUST reject unsupported versions. It MUST NOT silently downgrade, reinterpret unknown critical fields or negotiate a weaker verifier. Compatible profile changes MUST be versioned and activated at an explicit boundary. Asset mappings, validator sets, domain profiles and channels MUST retain immutable version references for historical verification.

## §17. Conformance requirements

### 17.1 Positive vectors

A conformance suite MUST include:
- canonical envelope encode/decode round trip;
- stable message ID and signing digest;
- valid source inclusion and finality proof for each activated profile;
- valid validator signatures and quorum;
- ordered and unordered channel acceptance as configured;
- first-time message acceptance and durable replay record;
- valid lock/mint and burn/unlock accounting;
- idempotent retry and restart recovery;
- exact asset conservation before and after every transition.

### 17.2 Negative vectors

A conformance suite MUST include:
- empty, malformed, tampered, high-S and wrong-domain signatures;
- unknown, revoked, duplicate and zero-weight validator;
- insufficient quorum and manipulated validator-set denominator;
- wrong source/destination domain, chain reference or channel;
- non-canonical CBOR, duplicate keys, trailing bytes and invalid field lengths;
- message ID, payload commitment or proof commitment mismatch;
- invalid proof, wrong trust root, insufficient finality and source reorganization;
- repeated message ID, repeated nonce, nonce rollback and stale replay window;
- expired and future-issued messages;
- ordering gap/duplicate according to channel mode;
- unknown, duplicate, retired or mismatched asset mapping;
- amount overflow, decimal mismatch, rounding ambiguity and conservation violation;
- unauthorized relayer and revoked relayer;
- resource-limit exhaustion, storage failure, restart and partial-execution simulation;
- halted bridge/channel and unauthorized unhalt attempt.

For every negative vector, the test MUST assert that no unauthorized spendable state or asset-accounting mutation occurred.

### 17.3 Cross-implementation vectors

Rust and any other supported implementation MUST consume the same versioned golden vectors and produce byte-identical envelopes, message IDs, signing digests, replay keys and state-transition outcomes. Test vectors MUST be stored as versioned artifacts and bound to exact source and test commit SHAs.

## §18. Normative requirement catalogue

Every requirement below is independently identifiable and has an observable acceptance criterion. The implementation owner is the canonical `a-townchain/components/interop` component owner unless the requirement explicitly belongs to an existing authority (identity, capability, cryptography, validator set, storage or destination execution). No requirement authorizes a duplicate implementation.

| Requirement ID | Normative requirement | Validation / acceptance criterion | Primary evidence owner |
|---|---|---|---|
| REQ-BRIDGE-001 | Every participating domain MUST have one stable 32-byte domain identity and canonical chain reference. | Unknown, duplicate, malformed and ambiguous identities are rejected. | Domain registry / interop |
| REQ-BRIDGE-002 | Every message MUST bind source, destination, chain references, channel and profile version. | Wrong direction, domain, chain or channel negative vectors reject without state change. | Interop |
| REQ-BRIDGE-003 | A-TownChain chain ID MUST be 658467 and MUST be encoded as unsigned 64-bit in its profile. | Golden vector verifies exact chain-ID bytes; remote IDs are never inferred from this value. | A-TownChain profile |
| REQ-BRIDGE-004 | The v1 message envelope MUST contain every required field in §5.1 and no ambiguous consensus field. | Schema validation rejects missing, duplicate, malformed and unsupported critical fields. | Interop |
| REQ-BRIDGE-005 | Envelope encoding MUST be deterministic CBOR under §5.2. | Cross-language golden bytes match; non-canonical encodings reject. | Interop |
| REQ-BRIDGE-006 | Message IDs MUST be computed exactly under §5.3. | Positive and mutation vectors reproduce the same 32-byte identifier; tampering changes/rejects it. | Interop |
| REQ-BRIDGE-007 | Validator signing digests MUST use the exact domain-separated preimage in §5.3. | Signing-digest vectors match byte-for-byte; wrong-domain signatures fail. | Canonical crypto authority / interop |
| REQ-BRIDGE-008 | An activated domain MUST have an approved Domain Profile and real proof verifier. | Missing, mock, permissive or revoked verifier profiles are rejected; unsupported domains remain disabled. | Domain profile owner |
| REQ-BRIDGE-009 | State-changing messages MUST prove source inclusion and profile-defined finality. | Invalid proof, wrong trust root, insufficient finality and reorganization vectors fail closed. | Domain verifier |
| REQ-BRIDGE-010 | Validator membership and voting weight MUST come from one immutable, content-addressed validator-set snapshot. | Submitter-supplied denominator, unknown/revoked validator and set mismatch are rejected. | Canonical validator authority |
| REQ-BRIDGE-011 | Validator signatures MUST be cryptographically verified using the specified profile and existing canonical crypto implementation. | Empty, malformed, tampered, high-S, wrong-key and wrong-digest signatures fail. | Canonical crypto authority / interop |
| REQ-BRIDGE-012 | Accepted voting weight MUST satisfy `3 × signed_weight > 2 × total_active_weight` using checked integer arithmetic. | Boundary vectors below, at and above threshold; overflow and duplicate-weight tests. | Validator authority / interop |
| REQ-BRIDGE-013 | Every accepted message MUST have a persistent unique replay key. | Duplicate delivery after process restart and snapshot restore is rejected without state mutation. | Canonical storage authority / interop |
| REQ-BRIDGE-014 | Nonce scope and channel ordering MUST follow the activated profile. | Repeated nonce, rollback, gap, stale-window and out-of-order vectors follow the declared mode. | Interop |
| REQ-BRIDGE-015 | Expiry and clock-skew limits MUST be finite and profile-defined. | Expired, future-issued and overlong-lifetime messages reject deterministically. | Domain profile / interop |
| REQ-BRIDGE-016 | Every asset MUST use one approved, unique and versioned mapping. | Unknown, duplicate, retired, wrong-domain and wrong-decimal mappings reject. | Asset authority / interop |
| REQ-BRIDGE-017 | Asset transfers MUST preserve the conservation invariant in §9.3. | Property tests prove minted outstanding never exceeds backing; burn/unlock cannot exceed finalized unconsumed burns. | Asset authority / interop |
| REQ-BRIDGE-018 | Replay consumption, message state and asset accounting MUST commit atomically or use the defined non-spendable pending state. | Failure injection at every transition proves no partial spendable credit or duplicate release. | Destination execution / storage |
| REQ-BRIDGE-019 | Message lifecycle transitions MUST be monotonic, authorized and idempotent. | Illegal-transition and duplicate-retry vectors return prior durable result and do not re-execute. | Interop |
| REQ-BRIDGE-020 | Relayers MUST authenticate and be authorized through existing identity/capability authorities. | Unauthorized, revoked and overprivileged relayer tests fail; no parallel authority is created. | Canonical identity/capability authority |
| REQ-BRIDGE-021 | Required message, proof, validator, replay, state and accounting evidence MUST persist across restart and failover. | Crash/restart, snapshot/restore and failover tests reproduce exact durable outcomes. | Canonical storage authority / interop |
| REQ-BRIDGE-022 | Bridge, channel and asset mapping MUST support fail-closed halt and governed unhalt. | Halt blocks state changes; unauthorized unhalt is rejected; audit remains readable. | Governance / interop |
| REQ-BRIDGE-023 | Every activated profile MUST define finite resource bounds. | Boundary and over-limit tests reject before state mutation; no unbounded retry/allocation. | Domain profile / interop |
| REQ-BRIDGE-024 | Critical operations MUST emit auditable records without secrets or sensitive payload leakage. | Audit schema tests verify required fields and secret-redaction tests pass. | Audit authority / interop |
| REQ-BRIDGE-025 | Unsupported versions, downgrade attempts and unknown critical fields MUST be rejected. | Compatibility and downgrade vectors reject deterministically. | Interop |
| REQ-BRIDGE-026 | Positive and negative conformance vectors MUST cover every activated domain and all security-critical transitions. | Exact-SHA test results bind vectors, source and test commits; all negative vectors assert no unauthorized state mutation. | Interop / domain profile owner |
| REQ-BRIDGE-027 | Cross-language implementations MUST produce identical canonical bytes, identifiers and state outcomes. | Shared golden vectors pass on each supported implementation and exact commit SHA. | Each implementation owner |
| REQ-BRIDGE-028 | Activation MUST require Technical, Security and Architecture PASS plus recorded Owner approval. | Review package, requirement matrix, decision record, registry and changelog are synchronized. | Standards Governance / Owner |

## §18.1 Requirement-to-evidence matrix


| Requirement group | Sections | Required evidence |
|---|---|---|
| Identity and domain binding | §4 | Domain/profile registry, mismatch tests |
| Canonical envelope | §5 | Schema, encoder/decoder, golden bytes, tamper tests |
| Proof and finality | §6 | Per-domain verifier, trust-root evidence, positive/negative proof vectors |
| Validator authority and quorum | §7 | Canonical validator-set source, crypto reuse evidence, signature/quorum tests |
| Replay and ordering | §8 | Persistent store contract, restart/rollback/duplicate tests |
| Asset conservation | §9 | Accounting model, invariant tests, atomicity/failure injection |
| State machine | §10 | Transition table, idempotency and illegal-transition tests |
| Relayer security | §11 | Identity/capability integration and authorization tests |
| Persistence/recovery/halt | §12 | Crash/restart, snapshot, recovery and halt tests |
| Resource controls | §13 | Bounded-resource tests and profile limits |
| Audit/security | §14–§15 | Threat model, audit records, incident/review evidence |
| Compatibility | §16 | Version negotiation and downgrade tests |
| Conformance | §17 | Exact-SHA vectors, CI/E2E results and cross-implementation parity |

## §19. Activation gates

The protocol MUST remain `draft` and MUST NOT be represented as active or production-ready until all of the following gates pass:

- **G0 — Requirements:** every normative requirement has a unique ID, owner, validation method and acceptance criterion.
- **G1 — Architecture:** canonical component ownership, authority boundaries and dependencies are reviewed; no duplicate implementation is introduced.
- **G2 — Cryptography:** existing canonical secp256k1 and identity/capability facilities are bound to the protocol; signature and key-format vectors pass.
- **G3 — Domain Profiles:** every enabled domain has an approved profile, real proof verifier and explicit finality rule. Unsupported domains remain disabled.
- **G4 — State and assets:** persistent replay, nonce, ordering, atomic accounting, conservation, recovery and halt controls pass.
- **G5 — Security:** threat model, security review, residual risks and incident controls satisfy ATC-STD-242.
- **G6 — Conformance:** all positive and negative vectors pass on exact source/test SHAs; cross-implementation parity passes where multiple implementations are supported.
- **G7 — Integration:** end-to-end tests prove source proof → attestation → destination execution → acknowledgement and failure/recovery paths.
- **G8 — Governance:** Technical, Security and Architecture reviews PASS; Owner approval is recorded; protocol registry, metadata and changelog are synchronized.

A gate MUST NOT be marked PASS from a plan, mock, stub, documentation-only test, `true` command, stale run or evidence from a different commit. Any unresolved critical finding blocks activation.

## §20. Initial activation scope and explicit exclusions

The protocol specification alone activates no bridge route. Until a Domain Profile, validator-set authority, asset mapping and conformance evidence are approved, the supported state-changing domain set is empty.

The initial A-TownChain identifier is chain ID 658467. No external chain, bridge route, token mapping, proof verifier, validator set, relayer or custody arrangement is implicitly approved by this specification.

The following are explicitly excluded from v1.0.0 unless a separately reviewed profile defines them:
- arbitrary smart-contract calls or arbitrary remote execution;
- generic token wrapping without an approved asset mapping;
- trusted-relayer-only transfers;
- manual balance adjustments;
- proof bypasses, emergency minting or operator overrides;
- algorithm fallback or silent crypto negotiation;
- permissionless channel creation or asset listing.

## §21. References

- ATC-STD-000 — Standards Governance & Specification Standard.
- ATC-STD-PROTOCOL-001 — ATC Protocol Standards.
- ATC-STD-241 — Interoperability / Bridge Standard.
- ATC-STD-242 — Bridge Security Standard.
- ATC-PROTO-TX-001 — ATC Transaction Protocol (dependency; status remains governed by its own registry entry).
- RFC 8949 — Concise Binary Object Representation (CBOR).
- Existing canonical ATC secp256k1 implementation and canonical identity/capability/storage authorities; implementations MUST bind exact repository paths and commit SHAs in their conformance evidence.

## Changelog

- **1.0.0-draft review revision:** expanded the initial outline into explicit domain identity, canonical envelope, message ID/signing digest, proof/finality profiles, validator-set and weighted quorum, persistent replay, ordering, asset conservation, state machine, relayer authorization, persistence/recovery/halt, resource bounds, threat coverage, conformance vectors and activation gates. Status deliberately remains `draft`; no route or production activation is authorized.
