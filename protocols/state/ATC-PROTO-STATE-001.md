---
protocol:
  candidate_id: ATC-PROTO-STATE-001
  title: "ATC State and Execution Protocol"
  version: "1.0.0"
  status: draft
  domain: STATE
  layer: L3
  chain_id: 658467
  umbrella: ATC-STD-PROTOCOL-001
  change_request: SCR-0144
  authority: "A-TownChain-Okosystems"
  authority: A-TownChain-Okosystems
  normative: true
---

# ATC-PROTO-STATE-001 — State and Execution Protocol

> **Status:** DRAFT. SCR-0144 is ACCEPTED and the family is registered; no network activation is authorized.
> **Change control:** SCR-0144 ACCEPTED (2027-01-02). Registry onboarding is authorized; CONF-BRONZE and network activation remain separate gates.
> **Scope:** B2-S1 through B2-S5 from owner decision P1d-B2 (2026-11-12).
> **Network scope:** network-neutral protocol contract; no Devnet-specific ABI or behavior.

## 1. Purpose and ownership

This draft protocol defines the canonical consensus state model, state commitment, execution-result binding, durable commit record and recovery contract for A-TownChain.

It separates three responsibilities:

| Responsibility | Normative owner |
|---|---|
| Transaction bytes, signing and nonce inputs | ATC-PROTO-TX-001 |
| Block/header/body identity and propagation | ATC-PROTO-BLOCK-001 |
| Consensus state model, state root and transition binding | Proposed ATC-PROTO-STATE-001 |
| Local durable log, snapshots and recovery mechanics | ATC-PROTO-STORAGE-001, constrained by STATE |
| Identity/account key canonicalization | ATC-PROTO-IDENTITY-001 |
| Contract bytecode/container and execution semantics | Existing ATC-VM / ATCE contract; no second VM |

The runtime/composition root is the sole owner of the canonical Chain and commit authority. An executor may produce an isolated candidate result, but it MUST NOT mutate the authoritative chain, state, policy registry or durable log directly.

## 2. Normative language and activation

MUST, MUST NOT, SHOULD and MAY have RFC-2119 meanings under ATC-STD-000.

This draft does not activate a network. Before protocol registration and activation:
- existing protocol versions remain in force;
- nonzero gas/fee fields remain rejected by the current fail-closed implementation;
- no StateRoot or CommitLog bytes defined here may be treated as already deployed consensus bytes;
- Genesis allocations and protocol activation parameters remain governed by their own owner-approved records.

## 3. B2-S1 — Canonical state data model and serialization

### 3.1 State identity versus commit position

A state value and its commit position are separate concepts.

The canonical state root commits to the logical consensus state. The commit context separately carries:
- chain_id: u32;
- block height: u64;
- best block hash: bytes32;
- state_version: u64;
- state_schema_version: u16;
- state_root: bytes32.

Genesis is height 0 and state_version 0. Each successfully committed block, including an empty-transaction block if permitted by BLOCK/CONSENSUS, commits exactly one state transition and increments state_version by one. Height and state_version remain separate fields even where their values are equal.

The block header's state_root is the post-state root. Parent block identity and parent state root are separately bound by the execution context and commit record.

### 3.2 State sections

The state is a fixed, versioned set of sections. Section IDs are unsigned 16-bit integers and are serialized in ascending numeric order.

| Section ID | Name | Consensus role | v1 draft status |
|---:|---|---|---|
| 0x0001 | ACCOUNTS | balances and account nonces | schema proposed below |
| 0x0002 | CONTRACT_STORAGE | canonical contract storage words | schema proposed below |
| 0x0003 | DEPLOYMENT_POLICY | committed deployment/policy authorization | reserved-empty; blocked by policy/authority schema |
| 0x0004 | VALIDATOR_STATE | validator set and consensus authorization state | reserved-empty until VALIDATOR/CONSENSUS schemas are frozen |
| 0x0005 | STAKING_STATE | stake, unbonding, rewards and slashing state | reserved-empty until STAKING schema is frozen |
| 0x0006 | ECONOMIC_STATE | fee accounting, treasury and protocol economic counters | reserved-empty until TX/BLOCK economic semantics are frozen |
| 0x0007 | CHAIN_CONFIG | consensus-visible protocol activation/configuration | reserved-empty until upgrade/configuration schema is frozen |

All seven sections MUST be represented in the state-root composition, including empty sections. A section marked reserved-empty MUST reject non-empty records. Unknown section IDs MUST be rejected for a given state_schema_version; they MUST NOT be silently omitted from the root.

A future section addition requires an explicit state_schema_version/protocol-version transition and migration rules. It MUST NOT be introduced as an implementation-local extension.

### 3.3 Canonical section and record encoding

All consensus bytes use explicit binary encoding:
- unsigned integers: fixed width, big-endian;
- byte strings: explicit length prefix, big-endian;
- maps/records: sorted by unsigned lexicographic key bytes;
- duplicate keys: invalid;
- unknown critical fields or unsupported schema versions: invalid;
- JSON, YAML, TOML, Serde/native object layout and hash-map iteration order: never consensus encoding.

The canonical state serialization envelope is:

| Field | Type | Meaning |
|---|---|---|
| magic | bytes[4] = `ATCS` | state encoding marker |
| format_version | u16 | canonical state encoding version |
| chain_id | u32 | MUST be 658467 |
| state_schema_version | u16 | schema contract |
| section_count | u16 | MUST be 7 for schema v1 |
| sections | repeated | ascending section_id, section_schema_version, record_count, records |

Each section is encoded as:
- section_id: u16;
- section_schema_version: u16;
- record_count: u64;
- each record: key_length:u32, key:bytes, value_length:u64, value:bytes.

For each section, keys MUST be strictly increasing. Empty sections have record_count=0 and no records. No padding or trailing bytes are permitted.

### 3.4 v1 record schemas

**ACCOUNTS (0x0001)**

- Key: exact canonical account identifier bytes, sourced from ATC-PROTO-IDENTITY-001. The transaction sender identifier MUST be validated against that identity contract before use. No Unicode normalization, case folding, alias rewriting or hash-to-short-integer mapping may occur inside STATE.
- Value: balance:u128 followed by next_nonce:u64, both big-endian.
- Balance is the spendable account amount in 10^-18 ATC units. Locked stake, unbonding and rewards belong to STAKING_STATE, not to an implementation-local wallet cache.
- A missing account has the canonical zero-balance/zero-nonce meaning only if the activated identity/account-creation rules explicitly permit implicit accounts. Otherwise it is an invalid reference. This rule must be frozen with TX/IDENTITY before activation.

**CONTRACT_STORAGE (0x0002)**

- Key: artifact_hash:bytes32 followed by slot:u64 big-endian.
- Value: storage_word:u64 big-endian.
- The artifact hash identifies the exact existing ATCE/Artifact identity. It is not replaced by a code hash, DID or block hash.
- Slot order is numeric; duplicate (artifact_hash, slot) keys are invalid.
- This schema reflects the existing VM u64 storage model. It does not claim native u128 VM arithmetic. A u128 economic value MUST remain in the account/economic state as u128; it MUST NOT be truncated into one VM word.

**DEPLOYMENT_POLICY, VALIDATOR_STATE, STAKING_STATE, ECONOMIC_STATE and CHAIN_CONFIG**

These sections are consensus-visible namespaces but remain reserved-empty until their owning policy, validator, staking, fee and protocol-upgrade schemas define exact keys, values, activation rules and vectors. A node MUST reject a non-empty reserved section. This prevents a local implementation from silently omitting newly consensus-relevant state.

### 3.5 Resource bounds

Every activated state schema MUST define explicit, finite limits for:
- account/identity key length;
- section record count and encoded section size;
- contract storage records per artifact and total storage words;
- policy/validator/staking/economic record sizes;
- block-body and state-delta byte length;
- operations per state delta;
- total commit-record length;
- snapshot size and recovery work.

Limits MUST be chain-configured, versioned and consensus-visible wherever they can affect transaction validity or block acceptance. Implementations MUST NOT substitute local, undocumented defaults. This draft intentionally does not invent numeric limits; their values are a pre-activation parameter gate and must have boundary vectors.

### 3.6 Identity and VM caller boundary

The canonical account identifier is owned by IDENTITY, not by the storage backend or VM adapter. The current VM context exposes a u64 caller, while transaction identity is represented as a DID/string. No canonical mapping is currently established.

Therefore:
- truncating a DID, taking a hash prefix, or casting a key to u64 is prohibited;
- an executor MUST fail closed for an operation requiring a caller mapping that has not been specified;
- the identity-to-VM-principal mapping remains an explicit cross-protocol blocker;
- this proposal does not invent an account derivation or caller algorithm.

### 3.6 Genesis state

Genesis state is the canonical initial state at height 0/state_version 0. It MUST be derived from an owner-approved, chain-specific genesis manifest and its canonical allocation records. This protocol defines no allocations, balances or validator set. Until the genesis manifest and state root are frozen, mainnet state activation remains blocked.

## 4. B2-S2 — State-root composition

### 4.1 Hash function and domains

All v1 state commitments use SHA-256. Domain strings below are exact ASCII bytes without a terminating NUL.

For each sorted record:

`leaf = SHA256("ATC-STATE-LEAF-V1" || chain_id:u32 || section_id:u16 || key_len:u32 || key || value_len:u64 || value)`

All integers in preimages are big-endian.

### 4.2 Section Merkle root

For a section with zero records:

`merkle_root = SHA256("ATC-STATE-EMPTY-V1" || chain_id:u32 || state_schema_version:u16 || section_id:u16 || section_schema_version:u16)`

For non-empty sections:
1. Compute one leaf hash per record in strictly increasing key order.
2. At each level, pair adjacent hashes from left to right.
3. For a pair, compute `SHA256("ATC-STATE-NODE-V1" || left:bytes32 || right:bytes32)`.
4. If a level has one unpaired final hash, compute `SHA256("ATC-STATE-ODD-V1" || hash:bytes32)`.
5. Repeat until one hash remains.

The section root is:

`section_root = SHA256("ATC-STATE-SECTION-V1" || chain_id:u32 || state_schema_version:u16 || section_id:u16 || section_schema_version:u16 || record_count:u64 || merkle_root:bytes32)`

### 4.3 Global state root

The global root is:

`state_root = SHA256("ATC-STATE-ROOT-V1" || chain_id:u32 || state_schema_version:u16 || section_count:u16 || (section_id:u16 || section_root:bytes32)* )`

Sections MUST be included exactly once in ascending section_id order. For schema v1, section_count MUST equal 7. Empty sections MUST contribute their canonical empty section root. A missing section, duplicate section, unknown section or changed section order is invalid.

### 4.4 Inclusion and exclusion invariants

- Changing any included record MUST change its section root and the global root, barring a SHA-256 collision.
- Changing any section's schema version MUST change the global root.
- Changing an excluded cache, debug field or non-consensus audit record MUST NOT change the state root.
- Reordering records without changing their key/value set MUST NOT change the root because canonical sorting is mandatory.
- Duplicate keys and duplicate section IDs MUST fail before hashing.

The exact-SHA vectors are a required B2-S2 acceptance artifact; this proposal does not claim those vectors have already been independently reproduced.

## 5. B2-S3 — Append-only commit log

### 5.1 Authority and writer

The append-only commit log is the only durable authority for the committed tuple:

`(chain_id, height, best_block_hash, state_root, state_version)`

Snapshots are derived accelerators only. The log has exactly one writer at a time across the process boundary. A second writer MUST fail to acquire ownership and MUST NOT append.

The storage technology (file, KV or database) is intentionally not selected here. Any backend MUST preserve the exact append-only, ordering, durability and recovery semantics below.

### 5.2 Commit record v1

A record consists of the following fields in this exact order:

| Field | Type |
|---|---|
| magic | bytes[4] = `ATCL` |
| format_version | u16 = 1 |
| record_type | u16 (0=GENESIS, 1=BLOCK_COMMIT) |
| total_length | u64 |
| sequence | u64 |
| chain_id | u32 |
| height | u64 |
| state_version | u64 |
| parent_height | u64 |
| parent_hash | bytes32 |
| parent_state_root | bytes32 |
| block_hash | bytes32 |
| post_state_root | bytes32 |
| tx_root | bytes32 |
| execution_result_hash | bytes32 |
| block_bytes_length | u64 |
| block_bytes | bytes[block_bytes_length] |
| state_delta_length | u64 |
| state_delta_bytes | bytes[state_delta_length] |
| previous_record_hash | bytes32 |
| record_hash | bytes32 |
| commit_marker | bytes[8] = `ATCCMIT1` |
| trailing_total_length | u64 |

`total_length` MUST equal the complete record byte length, including magic, record_hash, commit_marker and trailing_total_length. The trailing length MUST equal the leading length.

`record_hash = SHA256("ATC-COMMIT-LOG-RECORD-V1" || all record bytes from magic through previous_record_hash)`

The first record is the genesis record with sequence=0, height=0 and state_version=0; its previous_record_hash and parent_hash are 32 zero bytes, parent_state_root is the canonical empty-state root, and its state delta applies the approved genesis manifest to the empty state. The genesis block hash is the canonical genesis block identifier. Each block-commit record increments sequence, height and state_version by exactly one. It binds to the immediately preceding committed height/hash/state_root/state_version. The first non-genesis record has parent_height=0 and references the canonical genesis block/state.

### 5.3 Canonical state delta

The state delta is a deterministic write-set. Each operation contains:
- section_id:u16;
- operation:u8 (1=UPSERT, 2=DELETE);
- key_length:u32 + key bytes;
- expected_old_value_hash:bytes32;
- new_value_length:u64 + new value bytes (zero length for DELETE).

Operations MUST be sorted by (section_id, key bytes), with no duplicates. The expected old-value hash is SHA-256 over a domain-separated canonical old value; a distinguished domain-separated absent-value hash represents a missing key. Replay MUST verify the old value before applying the operation.

The delta MUST contain enough information to reconstruct the complete post-state from the genesis state without relying on a snapshot or re-executing the VM. After applying it, the recovery process MUST recompute the full state root and compare it with post_state_root.

### 5.4 Full block body requirement

The commit log MUST retain complete canonical block bytes. A block body MUST carry the complete canonical signed transaction bytes in order, not transaction IDs alone. Each transaction ID MUST be recomputed from its canonical bytes and checked against the block's ordered transaction commitment.

For a Contract transaction, the payload bytes MUST be the existing versioned ATCE envelope and MUST be parsed through the existing canonical ATC-VM envelope parser. A parallel bytecode/container format is prohibited. The precise update to BLOCK/TX is part of SCR-0144 and is not authorized by this proposal alone.

### 5.5 Durability and commit point

A commit is acknowledged only after:
1. the candidate block, state delta and parent tuple have passed validation;
2. the complete record, including record_hash and commit_marker, has been appended;
3. the backend has completed its durability barrier (file backend: fsync of the log file; newly created file/directory metadata must also be durably synchronized);
4. the resulting durable record is readable and structurally complete.

A partial record is never a commit. If the durability barrier returns an error or its outcome is ambiguous, the node MUST stop accepting new commits and run recovery before further writes. It MUST NOT assume either success or failure from the API error alone.

No record may be rewritten or removed during normal operation. Compaction may only create a new verified log generation under a separately versioned migration procedure; it may not make a snapshot authoritative.

## 6. B2-S4 — Recovery and integrity

### 6.1 Log-first recovery

Recovery starts from the owner-approved genesis manifest and genesis record, then scans records in sequence. For each record it MUST verify:
- magic, format version, exact lengths, commit marker and trailing length;
- record hash and previous_record_hash chain;
- chain_id;
- sequence = previous sequence + 1;
- height = previous height + 1 for BLOCK_COMMIT;
- state_version = previous state_version + 1;
- parent height/hash/state root match the previously recovered authoritative tuple;
- canonical block bytes, block hash and transaction root;
- sorted/unique state-delta operations and expected old-value hashes;
- recomputed post-state root equals the record's post_state_root.

Recovery MUST stop at the first invalid record. An incomplete final record MAY be discarded as an uncommitted tail. A complete but invalid record, an interior corruption or a broken hash chain MUST cause fail-closed recovery; the node MUST NOT silently fall back to a snapshot or an older fork.

A state_version gap invalidates the log suffix from the first gap. The invalid suffix MUST be quarantined for diagnosis and MUST NOT be treated as committed state. The node MUST require an explicit recovery/resynchronization decision before accepting new commits.

### 6.2 Snapshot contract

A snapshot is a derived cache. Its canonical envelope contains:
- magic `ATCSNP1`;
- snapshot_format_version:u16;
- chain_id:u32;
- height:u64;
- best_block_hash:bytes32;
- state_version:u64;
- state_root:bytes32;
- last_log_sequence:u64;
- last_log_record_hash:bytes32;
- canonical state bytes;
- snapshot_hash:bytes32.

The snapshot MUST be written only after the corresponding log record has passed the durability barrier. A snapshot MUST be verified against the authoritative log position and its recomputed state root before use.

Snapshot deletion MUST NOT lose information: the state MUST be rebuildable from the log alone. If a snapshot conflicts with the log, the log wins and the snapshot is discarded and rebuilt. A snapshot MUST never advance the authoritative height, version or root.

### 6.3 Failure semantics

- Disk full, I/O error, checksum failure, missing record or inconsistent recovery: stop commit processing; no stale-state fallback.
- Incomplete terminal append: discard only the incomplete tail.
- Complete invalid record: fail closed; do not silently repair bytes.
- Snapshot unavailable: replay the log.
- Snapshot mismatch: discard snapshot, replay/verify log.
- Recovery cannot establish one unique authoritative tuple: node remains unavailable for state-changing operations.

### 6.1 Threat-model coverage (ATC-STD-PROTOCOL-003)

| ID | Threat | STATE-specific attack surface | Required control / evidence | Registry status |
|---|---|---|---|---|
| M1 | Man-in-the-middle | Parent-context or commit-record substitution in transport | Authenticated peer transport and signed/committed block identity; negative substitution vectors | PLANNED |
| M2 | Replay | Re-submission of an old transaction, block or commit record | Chain/height/sequence/parent binding and replay vectors | PLANNED |
| M3 | Spoofing | Forged account, executor or writer identity | Canonical IDENTITY binding and single-writer ownership evidence | PLANNED |
| M4 | Tampering | State delta, root, block bytes or log record mutation | Domain-separated hashes, canonical bytes and corruption vectors | PLANNED |
| M5 | Eclipse | Isolated node receives a stale or selectively withheld chain view | Consensus finality and peer-diversity controls; STATE must not finalize by local snapshot | PLANNED |
| M6 | Sybil | Multiple identities attempt to influence state admission or writer ownership | Validator/identity authority from owning protocols; no STATE-local identity shortcut | PLANNED |
| M7 | Denial of service | Oversized state, log, snapshot or recovery workload | Explicit protocol resource limits and bounded recovery tests | PLANNED |
| M8 | Malformed input | Invalid lengths, ordering, duplicate keys, truncated records | Strict parser, checked arithmetic and fuzz/truncation corpus | PLANNED |
| M9 | Privilege escalation | Unauthorized mutation of policy, account or validator state | Composition-root-only commit authority and policy authorization checks | PLANNED |
| M10 | Key compromise | Compromised account, proposer or validator keys authorize state changes | IDENTITY/VALIDATOR key rotation and revocation semantics; integration tests | PLANNED |
| M11 | Downgrade | Older state schema or protocol version omits committed sections | Version pinning, unknown-section rejection and explicit migration/activation gates | PLANNED |
| M12 | Supply chain | Compromised storage/parser/crypto dependency changes consensus behavior | Dependency pinning, reproducible builds and code provenance evidence | PLANNED |

No threat is marked IMPLEMENTED or PARTIAL by this registry onboarding. Each control remains a required implementation and evidence item.

## 7. B2-S5 — Execution result bound to parent state

### 7.1 Parent execution context

Before execution, the composition root captures one immutable context:

| Field | Type |
|---|---|
| chain_id | u32 |
| protocol_version | u16 |
| parent_height | u64 |
| parent_hash | bytes32 |
| parent_state_root | bytes32 |
| parent_state_version | u64 |

Execution MUST operate on an isolated candidate state derived from exactly this context. It MUST NOT mutate the authoritative chain, state, policy registry or commit log.

### 7.2 Execution result

The executor returns an opaque ExecutionResult containing:
- the exact parent execution context above;
- tx_root:bytes32;
- post_state_root:bytes32;
- state_delta_hash:bytes32;
- gas_used:u64;
- total_fees:u128;
- canonical block-body hash:bytes32.

The result's canonical digest is domain-separated as `ATC-EXECUTION-RESULT-V1` and covers every field in fixed order. The concrete serialization and golden vectors are part of the final protocol conformance package.

The result object MUST be constructed only by the designated executor boundary; callers MUST NOT be able to fabricate an accepted result by directly populating public fields. The composition root verifies the result's provenance/type boundary and all parent-context fields against the current authoritative tuple.

This in-process result object is not a cryptographic proof of correct execution. Consensus/block validation remains responsible for deterministic execution validity according to the activated VM and protocol rules. B2-S5 specifically requires the composition root to reject a stale or foreign-parent result without re-running the VM merely to discover the parent mismatch.

### 7.3 Atomic compare-and-commit

Immediately before durable append, the composition root MUST compare all four owner-mandated expected values:
- ExpectedParentHeight;
- ExpectedParentHash;
- ExpectedStateRoot;
- ExpectedStateVersion.

The chain_id and protocol_version MUST also match the active chain context.

If any value differs:
- return COMMIT_REJECTED;
- leave state unchanged;
- leave chain unchanged;
- leave policy unchanged;
- append no commit record;
- do not retry using the stale result.

If all values match, the composition root validates the candidate state delta and post-state root, appends one complete commit record, waits for durability confirmation and only then publishes the new in-memory chain/state/policy version.

A crash before the durable commit point exposes the old authoritative tuple. A crash after the durable commit point is recovered from the log, even if the caller did not receive the success response.

## 8. Deterministic failure codes

The implementation MUST map at least these conditions to stable machine-readable errors:
- STATE_CHAIN_ID_MISMATCH
- STATE_SCHEMA_UNSUPPORTED
- STATE_SECTION_UNKNOWN
- STATE_SECTION_DUPLICATE
- STATE_RECORD_ORDER_INVALID
- STATE_RECORD_DUPLICATE
- STATE_ENCODING_NONCANONICAL
- STATE_ROOT_MISMATCH
- STATE_PARENT_HEIGHT_MISMATCH
- STATE_PARENT_HASH_MISMATCH
- STATE_PARENT_ROOT_MISMATCH
- STATE_PARENT_VERSION_MISMATCH
- STATE_DELTA_PRECONDITION_FAILED
- STATE_LOG_TRUNCATED_TAIL
- STATE_LOG_RECORD_CORRUPT
- STATE_LOG_SEQUENCE_GAP
- STATE_LOG_VERSION_GAP
- STATE_LOG_WRITER_BUSY
- STATE_DURABILITY_UNKNOWN
- STATE_SNAPSHOT_MISMATCH
- STATE_RECOVERY_REQUIRED

Errors MUST NOT reveal secret key material or mutable state contents.

## 9. B2 conformance plan and acceptance vectors

The following test groups are mandatory before any B2 gate is declared closed.

### B2-S1 — Data model and canonical bytes
- same logical account/contract state produces byte-identical serialization;
- different insertion orders produce identical serialization;
- duplicate keys, duplicate sections, unknown fields and trailing bytes reject;
- u128 maximum balance round-trips exactly;
- u64 maximum nonce round-trips exactly;
- contract storage uses exact artifact_hash/slot/word boundaries;
- reserved-empty sections reject non-empty data;
- unsupported schema version rejects.

### B2-S2 — Root composition
- canonical empty root for all seven sections;
- one-record and multi-record roots;
- odd/even Merkle leaf counts;
- insertion-order invariance;
- changing each included section changes global root;
- changing excluded cache/debug metadata does not change global root;
- section omission, reordering and duplication reject;
- root vectors reproduced by Rust and TypeScript implementations.

### B2-S3 — Commit log
- exact record-byte roundtrip;
- append/flush/fsync ordering;
- process-level single-writer exclusion;
- truncation at every byte boundary of the terminal record;
- altered record hash, previous hash, trailer and total length;
- sequence/version gap;
- duplicate height or state_version;
- disk-full and fsync-error handling with recovery-required state;
- state-delta old-value mismatch and ordering violations.

### B2-S4 — Recovery
- recovery from genesis plus log with no snapshots;
- snapshot deletion at every height;
- valid snapshot acceleration;
- corrupted snapshot rejected while log recovers state;
- snapshot/log tuple mismatch resolves in favor of log;
- complete invalid record fails closed;
- incomplete final record is discarded as uncommitted tail;
- corrupted interior record prevents silent rollback;
- recovered tuple equals (height, best_hash, state_root, state_version) exactly.

### B2-S5 — Parent binding and concurrency
- valid result on exact parent accepted;
- wrong parent hash rejected;
- wrong parent state root rejected;
- wrong parent height rejected;
- stale state_version rejected;
- two concurrent candidates from same parent: at most one commit succeeds;
- stale result rejected before VM re-execution;
- rejection leaves chain, state, policy and log byte-for-byte unchanged;
- error after VM execution but before commit leaves durable state unchanged;
- ambiguous durability outcome forces recovery before any next commit.

## 10. Explicit blockers not resolved by this proposal

| Blocker | Owning contract | Why it remains open |
|---|---|---|
| canonical DID/account identifier bytes | IDENTITY/TX | identity protocol does not yet freeze the exact byte-level account key contract |
| DID/public-key to VM caller mapping | IDENTITY/ATC-VM | current VM caller is u64; no lossless canonical mapping is established |
| fee/gas widths and semantics | TX/BLOCK | existing TX protocol leaves widths/semantics draft; no fee calculation or economic behavior may be invented |
| deployment policy record schema and authority write paths | execution admission / governance | AD-B1-04 and B2-O1 require exact committed policy semantics |
| validator/consensus state record schema | VALIDATOR/CONSENSUS | validator set, quorum and voting semantics remain draft |
| staking/reward/slashing record schema | STAKING | staking protocol remains planned/draft and economic semantics need owner approval |
| genesis allocation and genesis state root | Genesis governance | no allocation may be inferred or fabricated |
| storage backend | STORAGE implementation | technology remains open; semantics are backend-independent |
| block-body full transaction bytes | BLOCK/TX | current node payload stores transaction IDs only; protocol and implementation must be updated together |

These are explicit dependency gates, not permission to insert provisional values. Until resolved, the affected sections remain empty and operations requiring them fail closed.

## 11. Status and change control

This document is the draft specification authorized by SCR-0144 and registered as ATC-PROTO-STATE-001. It does not close B2-S1..S5, authorize P1d-C, or activate the protocol on any network.

After SCR acceptance, the protocol-family registry/generator and the conformance/security registries may be updated under the approved scope. The protocol remains draft until exact-SHA implementation evidence and CONF-BRONZE are achieved. Mainnet activation requires the full protocol upgrade process and separate human governance approval.

## 12. References

- Owner decision: `a-townchain/docs/decisions/AD-P1D-B2-FOUR-DECISIONS-2026-11-12.md`
- ATC-PROTO-TX-001
- ATC-PROTO-BLOCK-001
- ATC-PROTO-STORAGE-001
- ATC-PROTO-IDENTITY-001
- ATC-PROTO-CONSENSUS-001
- ATC-PROTO-VALIDATOR-001
- ATC-PROTO-MEMPOOL-001
- ATC-STD-PROTOCOL-001/002/003
- ATC-VM existing ATCE envelope contract
