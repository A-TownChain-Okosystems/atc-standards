# ATCB-v1 Runtime Format Conflict — Owner Decision Pack

**Status:** NON-NORMATIVE DECISION PROPOSAL  
**Date:** 2026-12-11  
**Decision authority:** Owner under ATC-STD-000 §14.1; reviews under §§14–18; SCR decision under §20  
**Merge / implementation authority:** Not granted by this document.

## 1. Decision required

The frozen ATC-BC-001 format and the current canonical VM runtime's ATCB parser are incompatible. The system must select one versioned bytecode contract and one migration policy before ATC-VM-001 can be frozen.

This is a protocol-format decision, not a documentation-only cleanup.

## 2. Exact incompatibility

| Property | Frozen ATC-BC-001 v1.0.0 | Current canonical runtime |
|---|---|---|
| Source | `atclang/specs/bytecode/SPEC.md`, blob `a0ea6df1066ec850d203fd049308559c1cb976b3` | `a-townchain/components/vm/src/artifact.rs`, blob `122bf399f3c36db4a668d8f19187e6291bb11ac3` |
| Header | Magic 4B + format version u16 BE + count u32 BE | Magic 4B + container version u8 + generation u8 + count u32 LE |
| Operand endianness | Big-endian | Little-endian |
| Integrity | No checksum in ATCB; ATCA artifact layer | SHA-256 tail inside ATCB |
| Opcode set | ConstI64, LoadLocal, StoreLocal, Add…Call, Return, relative Jump/JumpIfFalse, Pop | Push(u64), arithmetic, Dup/Swap, Eq/Lt, Load/Store, Caller, absolute jumps, Halt, Assert/Revert/RevertIf |
| Opcode meaning | 0x02 = LoadLocal; 0x03 = StoreLocal | 0x02 = Add; 0x03 = Sub |

The same magic `ATCB` does not make these encodings compatible. A parser cannot safely infer which format is present.

## 3. Decision options

### Option A — Conform the canonical VM runtime to frozen ATC-BC-001 (recommended)

Keep ATC-BC-001 v1.0.0 as the sole normative ATCB-v1 contract. Adapt the canonical VM runtime to decode and execute that contract.

Required implementation work:
- Implement the frozen ATCB-v1 parser exactly: u16 BE version, u32 BE count, big-endian operands, no ATCB checksum.
- Translate decoded ATC-BC-001 instructions into one internal VM instruction representation; retain one interpreter, not a second VM.
- Implement missing VM semantics (function/local operations, call/return, signed i64 arithmetic and relative control flow) or define approved host/compiler lowering that preserves exact semantics.
- Move runtime-only storage/caller/contract effects behind a separately specified host ABI; do not smuggle them into frozen ATCB-v1.
- Keep ATCA/ATCE artifact integrity/authentication as a separate layer with explicit domain separation.
- Generate golden vectors from ATC-BC-001, then test ATCLang encoder → VM decoder → execution on exact SHAs.

Advantages:
- Honors the frozen standard and existing compiler-side normative contract.
- Avoids silently redefining ATCB-v1.
- Produces one canonical bytecode format and one VM interpreter.
- Keeps format migration and host ABI concerns separated.

Costs / risks:
- Runtime parser and instruction semantics need substantial changes.
- Existing runtime-specific ATCB artifacts require an explicit compatibility/migration policy; no silent fallback.
- The current candidate ATC-BC-002 and SCE integration text must be reconciled, not copied blindly.

### Option B — Keep the current runtime format and formally supersede the frozen ATC-BC-001 contract

Treat the current little-endian ATCB layout as the intended future bytecode format and amend/revoke the frozen ATC-BC-001 contract through a new approved standard version and SCR.

Required work:
- Preserve ATC-BC-001 v1.0.0 as historical immutable evidence.
- Publish a new, explicitly versioned format standard with unambiguous magic/version/endianness/opcode semantics.
- Reconcile ATCLang compiler/codegen, conformance vectors, toolchain adapters and all external consumers.
- Define legacy ATCB-v1 rejection or migration; never dual-accept ambiguous bytes.
- Rework SCR-0129 and the normative carrier/registry assignment.

Advantages:
- Preserves more of the current runtime implementation.
- May reduce immediate interpreter changes.

Costs / risks:
- Reverses an already frozen bytecode contract.
- Requires broad compiler/toolchain/consumer migration.
- Increases governance and compatibility burden.
- Risks preserving a runtime-local encoding as protocol authority without independent normative validation.

### Option C — Support both encodings with version-specific decoders and one interpreter

Retain frozen ATC-BC-001 and introduce the runtime encoding as a separately versioned format, both decoding into one internal VM instruction representation.

Required work:
- Give the new format an unambiguous format identifier/version; do not overload the current ambiguous ATCB-v1 header.
- Keep the ATC-BC-001 decoder immutable and conformant.
- Specify activation, deployment eligibility, migration and deprecation for each format.
- Maintain one execution engine and one conformance semantics layer.
- Add independent vectors and parser differential tests for both formats.

Advantages:
- Supports migration without immediate removal of either artifact family.
- Preserves historical ATC-BC-001 compatibility.

Costs / risks:
- Adds two parser/encoding surfaces and long-term compatibility burden.
- Requires strict network activation and admission rules to prevent ambiguous or mixed-generation execution.
- Conflicts with the one-format objective unless the second format is explicitly transitional and time-bounded.

## 4. Recommendation

**Recommend Option A as the default engineering direction.**

Reasoning:
1. ATC-BC-001 is already marked SPEC-FROZEN and explicitly claims normative status. An implementation mismatch must be corrected against the frozen contract unless the Owner explicitly changes that contract.
2. The VM should consume the canonical language bytecode, not create an incompatible competing encoding under the same `ATCB` magic.
3. One internal VM instruction model and one interpreter can preserve the no-duplicate-VM principle while allowing the parser/decoder to be corrected.
4. Host storage, caller identity, chain context and transaction rollback belong in separately specified interfaces, not as implicit extensions to ATCB-v1.
5. The current runtime ATCB layout must remain a migration artifact until a formal decision; it must not be re-labelled as ATCB-v1 by documentation.

This recommendation is not an Owner decision. If the Owner selects B or C, the standards and migration work must be revised accordingly before implementation.

## 5. Required decisions before ATC-VM-001 spec freeze

- [ ] Owner selects A, B or C.
- [ ] SCR-0129 status and normative carrier assignment resolved.
- [ ] New SCR ID allocated by the authorized allocator; SCR-0144 must not be reused or guessed.
- [ ] ATC-BC-001 status and change path confirmed.
- [ ] ATC-BC-002 candidate reconciled with the selected path.
- [ ] ATC-SMART-CONTRACT-EXECUTION-001 candidate reconciled with the selected path.
- [ ] ATC-VM-001 scope and dependencies updated.
- [ ] Host ABI, storage/caller semantics, gas, error model and transaction atomicity assigned to explicit normative contracts.
- [ ] Independent bytecode vectors and differential decoder approved.
- [ ] Consumer inventory and exact-SHA migration plan complete.

## 6. No-change boundary

Until the above decisions are recorded:
- Do not change the frozen ATC-BC-001 file.
- Do not change the canonical VM parser/runtime format.
- Do not mark ATC-VM-001 SPEC-FROZEN.
- Do not reassign `vm_specification` in the repository registry.
- Do not create a new SCR file with a guessed identifier.
- Do not claim conformance or production readiness from passing tests of the current runtime format alone.
