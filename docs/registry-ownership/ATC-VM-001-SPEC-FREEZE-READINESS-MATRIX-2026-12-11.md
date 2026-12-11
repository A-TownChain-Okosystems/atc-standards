# ATC-VM-001 Spec-Freeze Readiness Matrix

**Status:** DRAFT / NOT FREEZE-READY  
**Target:** ATC-VM-001 in `atclang/specs/vm/SPEC.md`  
**Rule:** Runtime source is implementation evidence, not an implicit normative decision.

## Source baseline

- `atclang/specs/vm/SPEC.md` — blob `1eea02ac3bdf1220bd761e3d50033619cd28577d`, ATC-VM-001 v0.1.0-DRAFT / SPEC-DRAFT.
- `a-townchain/components/vm/src/vm.rs` — blob `54904bfda28eb8d0b81910ef1f9de0c4cc306e84`.
- `a-townchain/components/vm/src/artifact.rs` — blob `122bf399f3c36db4a668d8f19187e6291bb11ac3`.
- `a-townchain/components/vm/src/envelope.rs` — blob `b253ffc3ad2b3b2e8bcc15bd2810119304d52f5d`.
- `a-townchain/components/vm/src/ops.rs` — blob `43e1ab6869b083a23c130e927ee043b3f49170ba`.
- `atclang/specs/bytecode/SPEC.md` — blob `a0ea6df1066ec850d203fd049308559c1cb976b3`, ATC-BC-001 v1.0.0 SPEC-FROZEN; its big-endian geometry/opcode set conflicts with the runtime's little-endian ATCB container.
- `a-townchain/standards/atc/candidates/ATC-BC-002-CANDIDATE.md` — blob `faf7544d865ef1c9361802b8570b63cd4d9ec8e6`, non-normative candidate.
- `a-townchain/standards/atc/candidates/ATC-SMART-CONTRACT-EXECUTION-001-CANDIDATE.md` — blob `c7af358bd22d898efbd8d8aa4973976abcb9561e`, non-normative integration candidate.
- `atc-standards/change-requests/SCR-0129.md` — blob `7248d6ddc0c119c4258dccb4e47afa74ed84b69e`, pending Owner approval for ATCB normative carrier/SSOT assignment.

## Normative completion matrix

| ID | Contract area | Required normative decisions | Existing implementation evidence | Freeze state |
|---|---|---|---|---|
| VM-SPEC-001 | Abstract machine | Machine state, PC, stack, frames, invocation, return and trap semantics | `vm.rs` | GAP |
| VM-SPEC-002 | Opcode registry | Stable numeric IDs, mnemonic mapping, operand encoding, stack effects, pre/postconditions, generation availability | `vm.rs`, `ops.rs` | GAP |
| VM-SPEC-003 | Integer semantics | Word width, signedness, overflow, underflow, division edge cases, shifts and comparison semantics | u64 stack words and checked arithmetic in `vm.rs` | GAP |
| VM-SPEC-004 | Storage/state | Key/value types, namespace, read/write ordering, visibility, rollback and atomicity | Runtime storage limit in `vm.rs` | GAP |
| VM-SPEC-005 | ATCB artifact | Header, magic, version, byte order, count/length, opcode stream, digest domain, canonical form and validation precedence | `artifact.rs` | GAP |
| VM-SPEC-006 | ATCE envelope | Envelope version, nested artifact rules, hash domain separation, canonical encoding and rejection behavior | `envelope.rs` | GAP |
| VM-SPEC-007 | Gas model | Every opcode cost, dynamic cost formula, metering point, out-of-gas behavior and version activation | `GAS_TABLE_V1` in `vm.rs` | GAP |
| VM-SPEC-008 | Resource limits | Code, ops, stack, storage, memory, call depth, execution budget and configurable protocol bounds | 65,536 ops; 4,096 stack; 65,536 storage in runtime | GAP |
| VM-SPEC-009 | Error contract | Stable error IDs, offsets, error precedence, traps, revert semantics and partial-effect guarantees | E-001..E-012 in `artifact.rs`; runtime errors in `vm.rs` | GAP |
| VM-SPEC-010 | Determinism | Host inputs, ordering, arithmetic, time/randomness restrictions, canonical encoding and cross-platform equivalence | Existing checked operations and digest logic | GAP |
| VM-SPEC-011 | Host interface | Host-call ABI, syscall imports, context fields, authorization, return values and failure semantics | Must be reconciled with ATCLang/chain host boundaries | GAP |
| VM-SPEC-012 | Verification | Static validation, execution gate, verifier/executor separation and invalid-program behavior | Verifier/execution gate in `vm.rs` | GAP |
| VM-SPEC-013 | Compatibility | VM version, bytecode generation, protocol version, forward/backward compatibility, migration and hard-fork activation | V1/V2 generation behavior in `vm.rs` | GAP |
| VM-SPEC-014 | Security model | Untrusted bytecode, denial-of-service, memory/storage isolation, host authority and state-transition safety | Partial implementation evidence only | GAP |
| VM-SPEC-015 | Conformance | Normative positive/negative vectors, malformed artifact matrix, differential oracle, fuzz/property tests and fixtures | Existing test coverage must be inventoried; no independent normative oracle established | GAP |
| VM-SPEC-016 | Traceability | Every MUST/SHOULD has requirement ID, implementation mapping, test mapping, risk and evidence | Current draft lacks complete traceability | GAP |
| VM-SPEC-017 | Normative dependency/format authority | Resolve ATC-BC-001 frozen format vs runtime ATCB layout; reconcile ATC-BC-002, SCE candidate, SCR-0129 and ATC-VM-001 without dual SSOT | Exact incompatible container layouts/opcode IDs; SCR-0129 pending Owner approval | P0 BLOCKER |

## Owner decision register

The following are design decisions, not values to infer from the Rust implementation:

1. Is the VM's arithmetic model fixed-width u64, or should the normative machine expose another integer domain?
2. Are ATCB and ATCE independently versioned formats, and what exact canonical byte encoding and digest domains apply?
3. Is the current 65,536 / 4,096 / 65,536 limit set protocol-normative, configurable, or a runtime safety ceiling?
4. Which opcode set and generation are consensus-visible, and what activation mechanism changes them?
5. What is the exact state-commit boundary and guarantee against partial state mutation after traps/reverts?
6. Which host calls are part of the VM standard versus chain-specific host ABI?
7. What are the normative gas schedule and dynamic cost formulas?
8. What independent conformance oracle and versioned test-vector package establish cross-implementation determinism?
9. Does the canonical runtime conform to frozen ATC-BC-001, or is a new bytecode format/generation required under a separately approved SCR? Who owns the normative transition and consumer migration?

Each decision requires an accountable owner, rationale, compatibility/security analysis, and approval record before being made normative.

## Freeze exit criteria

- [ ] All VM-SPEC-001..017 rows resolved or explicitly excluded by approved scope.
- [ ] ATC-BC-001 vs. runtime ATCB format conflict resolved through an authorized, versioned governance change; no dual normative encoding remains.
- [ ] Normative byte layouts and opcode tables machine-readable and versioned.
- [ ] Gas and error tables complete, stable and cross-referenced.
- [ ] Compatibility and hard-fork policy approved.
- [ ] Security review completed; threat model and resource-exhaustion tests attached.
- [ ] Independent conformance vectors pass against canonical runtime.
- [ ] Negative/malformed input and property/fuzz suites pass.
- [ ] Every requirement linked to implementation and exact test evidence.
- [ ] Formal review and approval under ATC-STD-000 §§14–18; SCR decision under §20.

**Current decision: NO FREEZE.** The ATCB v1 format conflict is a P0 blocker. The current runtime can inform the specification but cannot substitute for owner-approved semantics or override the frozen ATC-BC-001 contract.
