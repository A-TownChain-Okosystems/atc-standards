# Bridge Provider Binding and Standards Consistency Audit

**Disposition:** BLOCKED — provider contracts are only partially available; no bridge activation or protocol freeze is justified.
**Audit date:** 2026-12-30
**Scope:** Read-only inspection of canonical candidate providers and normative standards. This report does not modify provider repositories, standards main, registries, or runtime behavior.

## 1. Exact source baselines

| Repository | Ref / commit | Role |
|---|---|---|
| `A-TownChain-Okosystems/a-townchain` | `main` `b2efe708beb681fea6611eee7088510dbd101ac9` | Blockchain / bridge implementation candidate |
| `A-TownChain-Okosystems/globus-os` | `main` `c0685dbea50161f3b4b832f6f60a44c9ddbbd694` | Canonical ShivaCore kernel capability authority and identity-login core |
| `A-TownChain-Okosystems/atc-standards` | `main` `6dd2881cd9c0c03871fcdf37004419c85331f3e2` | Normative standards baseline |

Blob SHAs below identify exact file contents, not commit SHAs.

## 2. Provider binding inventory

### 2.1 Cryptography

| Candidate source | Exact blob SHA | Observed interface / behavior | Bridge disposition |
|---|---|---|---|
| `a-townchain/components/node/src/validator.rs` | `72c4b30300ef9f469d354cb49539b24b300d5a49` | Uses `secp256k1` ECDSA, SHA-256, 64-byte compact signatures, compressed 33-byte keys, proposal-domain tag `ATC-PROPOSE-V1`; public verification against the local ValidatorSet. | Reusable implementation candidate, but proposal signing is not a bridge-attestation API. No bridge key-purpose binding or shared Crypto Abstraction Layer is exposed. |
| `a-townchain/components/node/Cargo.toml` | `15d61e44dd5e2bea4d9a94aea16252b0616e6336` | Direct `secp256k1 = 0.31` and `sha2 = 0.10` dependencies. | Confirms concrete dependency; does not establish a canonical cross-component provider interface. |
| `a-townchain/specs/ATC-CRYPTO-001-CRYPTOGRAPHY.md` | `6a1fb3203eddec418db36459a2bd473953781a6a` | Status `SPEC-DRAFT`; implementation and tests explicitly PENDING. Defines L1 TX V2 rules, not a bridge-attestation API. | BLOCKED as normative bridge crypto authority until spec freeze, implementation and tests are evidenced. |

**Finding CRYPTO-BIND-001 (BLOCKED):** Do not add a second bridge-local secp256k1 implementation. The node's proposal verifier is not semantically interchangeable with bridge attestations. Bind a bridge-specific domain/key-purpose API through the canonical crypto authority before executable signature vectors can be considered authoritative.

### 2.2 Identity

| Candidate source | Exact blob SHA | Observed interface / behavior | Bridge disposition |
|---|---|---|---|
| `a-townchain/components/node/src/identity.rs` | `af145d28a0cc829f83f923bab87df0680dc0ab55` | `ChainIdentity`, `RuntimeContext`, `TransactionDomain`; validates chain/network/genesis and protocol/VM versions. | Chain/runtime identity only. It does not expose a DID authority, bridge-domain registry, validator key-purpose lifecycle or source/destination domain profile API. |
| `globus-os/system/identity-core/src/lib.rs` | `70cec02dc84fa885d92121141e630e9266f7efb8` | `no_std` credential-record parser and Argon2id password verifier for login. | This is authentication credential verification, not chain/DID/bridge identity. Must not be mis-bound as bridge identity provider. |
| `globus-os/modules/atc-shivacore/kernel/src/identity_check.rs` | `07b4211d230ad7bfdf73d63bc361af0cccc77043` | Kernel `IdentityGate` delegates password verification to `globus-identity-core`. | OS login gate, not blockchain domain identity. |

**Finding IDENTITY-BIND-001 (BLOCKED):** No inspected source establishes the canonical bridge identity/DID authority or the binding of source/destination domain identifiers to authorized bridge participants. The chain identity and OS login providers are distinct concerns and cannot be substituted for that authority.

### 2.3 Validator and consensus authority

| Candidate source | Exact blob SHA | Observed interface / behavior | Bridge disposition |
|---|---|---|---|
| `a-townchain/components/node/src/validator.rs` | `72c4b30300ef9f469d354cb49539b24b300d5a49` | Local `ValidatorSet` with `id`, `pubkey`, `voting_power`, `is_active`; deterministic proposer selection; proposal signature verification. | No immutable authority record, set snapshot ID, activation/retirement boundaries, key-purpose binding or external canonical set authority. |
| `a-townchain/components/node/src/consensus.rs` | `3d426e76e0faab791e7b7099d4ea789ef2c186cb` | `Vote`, `QuorumCertificate`, local `ConsensusEngine`; 2/3 quorum and local in-process key storage. | Consensus votes are not bridge attestations. No bridge-set authority or network-exchanged quorum certificate is evidenced. |
| `a-townchain/standards/protocols/validator/ATC-PROTO-VALIDATOR-001.md` | `428323fb1e7569cf3febb01eb4ab103f0e42447c` (previously inspected source inventory) | Draft validator protocol; canonical validator source path not resolved in its Gate-0 review. | Not a frozen authority contract. |

**Finding VALIDATOR-BIND-001 (BLOCKED):** Existing local consensus structures cannot be treated as an activated bridge validator authority. In addition, the inspected consensus arithmetic uses `(2 * total_power).div_ceil(3)`, `signed_power * 3 >= total_power * 2`, and unchecked accumulation in `total_voting_power`. These expressions need overflow-safe review before reuse. No threshold is to be copied into a second bridge-specific authority.

### 2.4 Capability authority

| Candidate source | Exact blob SHA | Observed interface / behavior | Bridge disposition |
|---|---|---|---|
| `globus-os/modules/atc-shivacore/kernel/src/cap_authority.rs` | `3b026dafbc17beb9220430fe86626c27cfc36ea8` | Single `CapabilityAuthority`; shared Arc; create/delegate/revoke/check/check_any; fail-closed checks and audit events. | Canonical kernel authority candidate. No bridge service PID/resource binding, capability issuance policy or integration call from `a-townchain/components/interop` is evidenced. |
| `globus-os/modules/atc-shivacore/kernel/src/capability.rs` | `719cb0b10c7830898ba72459000f8756e88be2f7` | CapabilityTable, typed resource rights, owner checks, attenuation and revocation. | Kernel primitive; not a bridge-specific authorization adapter. |
| `a-townchain/kernel/atc-shivacore/sdk/src/capability.rs` | `8cf1d70beb177ce6e59177b69008336337246dc5` | Separate SDK CSpace/capability representation. | Not the canonical kernel Authority; do not bind it as a second authorization SSOT. |

**Finding CAPABILITY-BIND-001 (PARTIAL):** The kernel's single CapabilityAuthority is identifiable, but the bridge service is not wired to it. Integration must occur through a service boundary/adapter; no bridge-local authority is allowed.

### 2.5 Storage and destination state

| Candidate source | Exact blob SHA | Observed interface / behavior | Bridge disposition |
|---|---|---|---|
| `a-townchain/components/storage/src/store.rs` | `3755e0ce0f41e645ad40d00838403a624244a730` | `KvStore` over `InMemoryStore`; FNV-1a development fingerprint explicitly not cryptographic. | Not durable storage, not atomic transaction storage, not a replay ledger and not a secure state root. |
| `a-townchain/components/system/src/state.rs` | `0eb6a9ea9c2404e3cb6a517543d2e6ca128304d4` | Contract memory words and deterministic SHA-256 state-root helper. | Does not expose atomic multi-record asset/replay/message commit or durable storage. |
| `a-townchain/components/interop/modules/atc-bridge/src/lockbox.rs` | `a85db132110d7e91399e6d1eb48ad4f46144e1b2` | In-memory HashMaps, checked u128 deposit/withdraw arithmetic. | Arithmetic tests exist, but no persistence, proof binding or atomic cross-domain commit. |

**Finding STORAGE-BIND-001 (BLOCKED):** No inspected provider satisfies the protocol's durable replay + atomic asset-accounting + message-state transaction requirement. Do not claim persistence or production custody from the in-memory KV/Lockbox.

## 3. Current bridge implementation: executable conformance blockers

| Source | Exact blob SHA | Observed defect / limitation |
|---|---|---|
| `components/interop/modules/atc-bridge/Cargo.toml` | `ad9cfe651fbce220a6bed6a91fba2b35d3f36f3b` | Empty `[dependencies]`; no crypto, proof, identity, persistence or canonical authority provider is bound. |
| `src/validator.rs` | `263b0a211f0f9bb256dded93a99109a3df3c5613` | Counts non-empty byte strings from validator names; does not parse or verify cryptographic signatures or voting weights. |
| `src/relay.rs` | `6cd135267974392b6e73e955f24f75daf36142f1` | `submit()` stores arbitrary events and accepts `signatures: vec![]`; no proof/finality/replay checks. |
| `src/lockbox.rs` | `a85db132110d7e91399e6d1eb48ad4f46144e1b2` | In-memory accounting only. |
| `src/config.rs` | `5d1746a7164376c2ab64ff4e6ec5f1ccaf894bee` | Hard-coded ATC/Ethereum chain IDs, validator threshold and fee; no approved Domain Profile/authority lookup. |

**Conformance disposition:** Existing bridge unit tests test only local data-structure behavior. They do not prove cryptographic signature validity, proof/finality, validator authority/quorum, durable replay protection, cross-domain accounting or atomic state transitions.

Do not create green-looking bridge tests by asserting that the current insecure API is acceptable. The implementation must first expose provider-bound interfaces. The following executable suites are required after those interfaces exist:

1. `CONF-BRIDGE-CRYPTO`: valid signature, wrong key, wrong domain, altered digest, malformed SEC1 key, malformed compact signature, high-S, revoked/inactive bridge-purpose key.
2. `CONF-BRIDGE-QUORUM`: exact authority snapshot, weighted threshold boundary, duplicate/unknown/revoked validator, wrong set ID, overflow boundary.
3. `CONF-BRIDGE-PROOF`: valid inclusion/finality, wrong chain/channel, malformed proof, untrusted root, insufficient finality, conflicting checkpoint/reorg, unsupported profile.
4. `CONF-BRIDGE-REPLAY`: duplicate message, duplicate nonce, ordered gap, unordered window boundary, restart/failover/snapshot restore.
5. `CONF-BRIDGE-ASSET`: decimals/conversion ratios, fee beneficiary, dust, overflow/underflow, lock/mint and burn/unlock conservation.
6. `CONF-BRIDGE-ATOMIC`: fault injection at every write boundary; no partial spendable credit; idempotent retry after commit.
7. `CONF-BRIDGE-E2E`: independent implementation vectors and source-to-destination proof/attestation/commit/acknowledgement.

## 4. Standards consistency review

Normative baseline: `atc-standards/main` `6dd2881cd9c0c03871fcdf37004419c85331f3e2`.

| Standard | Exact blob SHA | Finding | Disposition |
|---|---|---|---|
| ATC-STD-241 v1.2.0 | `f956264d7b6218009dee22587d4927ee12416f8b` | §1 still names `atc-interop` as the interoperability layer, although the canonical implementation is `a-townchain/components/interop`; the old standalone repo is archived/non-canonical. | PATH/OWNERSHIP DRIFT — requires governed correction. |
| ATC-STD-242 v1.2.0 | `51f571fcbdb4ed26d24785688c6c67f9e262f8ce` | §1 likewise names `atc-interop`; this is stale implementation ownership/path metadata. | PATH/OWNERSHIP DRIFT — requires governed correction. |
| ATC-STD-243 v1.2.0 | `aea71b3e0b6409d9642047c63af8e9bd6c7c5c84` | §1 names `atc-interop`; §6 P1–P5 specify kernel/userspace, boot/driver QEMU, syscall ABI, device support and resource isolation, which are OS/kernel criteria, not cross-chain messaging criteria. | SCOPE/REQUIREMENT MISBINDING — critical normative inconsistency. |

ATC-STD-241 and ATC-STD-242 contain general Interoperability family rules and Bridge/Bridge Security slot criteria. This audit does not infer that either standard currently proves an implementation is secure: both standards explicitly require slot-activation evidence. ATC-STD-243's OS-specific criteria must not be used as evidence for bridge messaging conformance.

**Change-control restriction:** These are approved v1.2.0 standards. No direct edits, registry changes, or version/status changes are made by this report. Corrective normative changes require the formal SCR → VERSION → UPDATE → COMPAT (where applicable) → AUDIT → REGISTRY process.

## 5. SCR allocation and Owner decision

- Existing `change-requests/SCR-0141.md` has blob SHA `4bf7367375d2f4d2cf27674af4200e9e3b34a6df` and concerns architecture-layer/dependency reconciliation; it is unrelated to Bridge protocol work and is explicitly provisional/pending Owner validation. It MUST NOT be reused.
- `change-requests/SCR-0116.md` records historical SCR tracking fragmentation and explicitly says its identifier required Owner validation.
- The scoped `evidence/scr-reconciliation/GOV-01-main-inventory.yaml` snapshot (blob `baf9bda923b338fbabfc545070f441f99bd3475a`; snapshot commit `5ef28537b8d076dd9548b86ca53819d869a34d1a`) says the inventory is PARTIAL, `SCR-0140` is reserved by open PR #116, `SCR-0144` has no canonical main file but has separate branch/external-report evidence, and absence from the scoped tree is not proof of global availability.
- Therefore no new SCR identifier can be safely allocated from the inspected evidence. Do not guess SCR-0145 or any later number.
- ATC-STD-CHANGE-001 v1.1.0 (blob `1c1599569c7d5534632079464a302b9b994ab301`) requires the SCR change-control pipeline and states the Owner is Accountable; an independent Auditor is a separate role.

**Governance disposition:** SCR allocation BLOCKED pending authoritative allocation evidence and Owner validation. Owner APPROVED is not recorded. No independent Security Review has been performed; this report is not that review.

## 6. Gate summary

| Gate | Result | Closure evidence required |
|---|---|---|
| Crypto provider binding | BLOCKED | Canonical bridge signing/verifying API, key-purpose binding, exact provider SHA and vectors |
| Identity/domain binding | BLOCKED | Canonical DID/domain authority and profile registry API with exact SHA |
| Validator authority | BLOCKED | Authoritative immutable validator snapshot + approved threshold profile + safe arithmetic |
| Capability authority | PARTIAL | Bridge service integration to the existing kernel CapabilityAuthority without a parallel authority |
| Storage/atomicity | BLOCKED | Durable transaction API and crash/fault-injection evidence |
| Executable conformance | BLOCKED | Provider-bound executable suites listed above |
| Standards consistency | REQUEST_CHANGES | Governed corrections for stale paths and ATC-STD-243 scope mismatch |
| Independent Security Review | NOT PERFORMED | Named independent reviewer and review evidence against ATC-STD-242 P1–P6 |
| SCR / Owner decision | BLOCKED | Verified SCR allocation, required reviews, formal Owner decision artifact |

**Final disposition:** The protocol remains DRAFT. PR #155 remains review-only. No production bridge, external domain, asset mapping, validator set, relayer or registry activation is authorized by this audit.
