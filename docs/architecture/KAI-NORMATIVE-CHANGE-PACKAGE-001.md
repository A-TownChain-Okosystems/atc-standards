---
document:
  id: KAI-NORMATIVE-CHANGE-PACKAGE-001
  title: "KAI Ecosystem — Normative Change Package"
  version: "0.1.0"
  status: "DRAFT"
  normative: false
  authority: "Proposal package only; no standard amendment or Owner decision is made by this document"
  source_main_sha: "5ef28537b8d076dd9548b86ca53819d869a34d1a"
  related:
    - "SCR-0141 (PROVISIONAL / CONFLICT / PENDING)"
    - "SCR-0142 (PENDING; registry proposal)"
    - "ATC-ARCH-001"
    - "ATC-ARCH-002"
    - "ATC-STD-000"
    - "ATC-STD-100"
    - "ATC-STD-202"
    - "ATC-STD-204"
    - "AD-026"
---

# KAI Ecosystem — Normative Change Package

> **DRAFT / NON-NORMATIVE / NOT APPROVED.** This package prepares clause-level changes for the KAI architecture transformation. It does not amend any approved standard, allocate an SCR identifier, approve AD-026 changes, or establish new normative authority. The Owner has authorized the broad transformation scope; the applicable SCR, review, approval, versioning and migration gates remain mandatory.

## 1. Executive decision proposal

Adopt an orthogonal architecture model instead of adding another universal numeric layer system.

The target architecture must distinguish:

1. Product and technology pillars.
2. System responsibility domains.
3. Language and technology layers.
4. Repository identity, classification and ownership.
5. Actual dependency and runtime-flow graphs.
6. Cross-cutting governance/security/control-plane capabilities.

A taxonomy mapping is not a dependency. A product pillar does not depend on another pillar merely because a repository appears at a higher or lower ordinal layer. Actual dependencies must be declared and evidenced under ATC-STD-204.

**Recommendation:** revise the normative architecture sources and registries as one controlled migration. Do not introduce KAI L0–L9 as a new numbered hierarchy.

## 2. Product architecture target

The KAI product model contains seven independent pillars:

| Pillar ID | Canonical product identity | Responsibility |
|---|---|---|
| PILLAR-ATCLANG | ATCLang | Language, compiler and tooling |
| PILLAR-SHIVACORE | ShivaCore | Microkernel, capability and security boundary |
| PILLAR-AURORA | Aurora AI | AI system, inference, agents and intelligence |
| PILLAR-ATC-CHAIN | A-TownChain | Blockchain protocol, consensus and canonical chain state |
| PILLAR-ATC-VM | ATC-VM | Deterministic virtual machine and state transition execution |
| PILLAR-GLOBUSOS | GlobusOS | Operating system and desktop platform |
| PILLAR-GENESIS | Genesis Engine | AI-assisted game/software creation domain |

KAI is the overarching architecture name; KAI-OS is an alias for the architecture, not a second OS. GlobusOS is the OS. ShivaCore is the microkernel. a-townchain-os is the integration/build/deployment layer. The seven product pillars are not to be presented as one universal product-runtime dependency chain.

This table is a target proposal, not a change to the current normative source until approved.

## 3. Proposed amendment — ATC-ARCH-001

**Current:** v1.0.0 APPROVED.  
**Proposed treatment:** prepare a MAJOR revision candidate (2.0.0) because the scope and component inventory are materially clarified. Exact version remains subject to ATC-STD-000 §§21–22 and compatibility analysis.

### 3.1 Proposed replacement for §1 — Normative Definition

"KAI is the overarching architecture of the A-TownChain technology ecosystem. KAI-OS may be used as an alias for this architecture. KAI/KAI-OS is not a separate operating system, kernel, repository or independent runtime product. GlobusOS is the operating system. ShivaCore is the microkernel."

### 3.2 Proposed replacement for §3 — Product pillars

Replace the current six-item component table with the seven-pillar table in §2 of this package. Each pillar must declare:
- logical component identity;
- normative specification/catalog SSOT;
- canonical runtime implementation SSOT and path, where applicable;
- exposed interfaces and authority boundary;
- product-level dependencies only where supported by an approved contract.

The table must not imply that the logical identity repository is necessarily the physical runtime implementation repository.

### 3.3 Proposed replacement for §4 — Architecture ordering

Remove the ordinal list as a universal implementation or runtime order. Replace it with seven peer product pillars and a separate integration/control-plane view. If a build sequence remains required, it must be explicitly identified as a release/readiness plan, not a product hierarchy or inferred runtime dependency.

### 3.4 Proposed clarification for §§5–7

Preserve role separation. Add explicit invariants:
- KAI/KAI-OS is not a second OS.
- ShivaCore is the microkernel; GlobusOS is the OS.
- A-TownChain consensus and canonical state are not owned by Aurora or Genesis.
- ATC-VM is the deterministic execution runtime; ATCLang is the language/compiler.
- Aurora AI is not an OS and is not a consensus authority.
- Genesis Engine is a peer product domain, not a subordinate mode of GlobusOS or Aurora.
- a-townchain-os integrates and deploys; it does not create duplicate component implementations.

No runtime dependency may be inferred from this role table.

## 4. Proposed Owner decision — AD-026

AD-026 currently records a binding sequential L0–L7 build/dependency hierarchy. It cannot be silently reinterpreted as a responsibility-only model.

The Owner should decide explicitly between:

- **Option A — Preserve AD-026 unchanged:** keep its sequential build gates and clarify that they govern only the declared build/release sequence. Actual runtime dependencies are independently determined by ATC-STD-204. This option may still constrain parallel standalone development.
- **Option B — Split build readiness from dependency semantics (recommended):** retain historical gate evidence and milestone history, but revise the normative decision so build readiness sequencing and actual dependency edges are separate records. The dependency graph is sourced only from manifests/contracts under ATC-STD-204. Build gates may sequence integration/release without asserting product subordination.
- **Option C — Replace the hierarchy:** withdraw the sequential hierarchy as an active normative model and replace it with named responsibility domains, typed repository ownership and actual dependency edges. Requires complete migration and explicit deprecation treatment.

No option is selected by this proposal. The Owner decision must be recorded in the canonical decision register with exact source commit, authority, date, rationale and impact.

## 5. Proposed amendment — ATC-STD-100

**Current:** v2.0.0 APPROVED; language/technology layers L0–L8.

The current §6 text refers to AD-026 as L0–L12, while the live decision register records AD-026 L0–L7. This is a source inconsistency.

**Proposed correction:** retain the L0–L8 language/technology model unchanged in scope. Correct the AD-026 cross-reference to the exact approved AD-026 revision and state explicitly:

"Language and technology layers L0–L8 are a separate classification axis. They do not define product ownership, repository dependency direction, runtime execution order or AD-026 build readiness. AD-026 is a separately governed decision; its current approved scope and identifiers must be cited exactly."

Candidate version: v2.0.1 if the change is limited to stale reference/clarification; reassess if any normative language-layer semantics change. Do not renumber the language layers as part of this correction.

## 6. Proposed amendment — ATC-STD-202

**Current:** v1.2.0 APPROVED.

The repository classification standard currently uses AD-026 layer values and has legacy component/repository rows. The registry also combines component identity and canonical implementation fields in ways that obscure spec/runtime splits.

### 6.1 Proposed classification schema

Each repository record should distinguish:

- `repository_id`: stable repository identity.
- `product_pillars[]`: product association; not a dependency.
- `responsibility_domains[]`: named responsibilities; not an ordinal dependency.
- `language_technology_layers[]`: ATC-STD-100 mapping.
- `build_gate_id`: optional reference to a build/readiness gate.
- `repository_role`: specification, runtime implementation, integration, governance, tooling, documentation, archived source or mirror.
- `specification_ssot`: canonical normative/catalog source, if applicable.
- `implementation_ssot`: canonical runtime repository.
- `implementation_path`: exact path inside that repository.
- `historical_origin`: migrated source repository and migration commit/PR evidence.
- `lifecycle_status`: active, frozen, archived, deprecated or retired with evidence.

### 6.2 Required ownership invariants

- One canonical runtime implementation per capability.
- Specification authority may be separate from runtime implementation.
- A frozen or archived source repository is not an active runtime consumer by default.
- Repository existence, naming or classification does not establish runtime dependency.
- No second kernel, VM, consensus algorithm, wallet or capability implementation may be introduced to satisfy a classification rule.
- The organization inventory count must be generated from the live organization census, not maintained as a manually divergent header and count field.

Candidate version: MAJOR revision if layer/direction semantics change; otherwise determine whether an additive MINOR release is sufficient after consumer impact analysis.

## 7. Proposed amendment — ATC-STD-204

**Current:** v1.0.0 APPROVED. Existing controls for declared edges, registered interfaces, directionality, DAG and integration tests must remain.

### 7.1 Typed edge model

Every graph edge must have a type:
- `BUILD_ORDER` — build/release sequencing only; not a runtime dependency.
- `COMPILE_TIME` — build/compiler dependency.
- `RUNTIME_SERVICE` — runtime service/API dependency.
- `PROTOCOL_DATA` — protocol or data-contract dependency.
- `OPTIONAL_INTEGRATION` — optional integration with explicit failure behavior.

Governance, documentation and evidence references must be recorded as references, not executable dependency edges, unless an actual interface contract exists.

### 7.2 Required edge evidence

Each dependency edge must identify:
- provider and consumer repository IDs;
- edge type and direction;
- contract/interface ID and version, when applicable;
- source manifest, import, call site or protocol binding;
- owner and security level;
- conformance test path and runnable test identifier;
- exact source commit and blob evidence;
- deprecation/migration state.

A product-pillar mapping or layer label cannot create an edge. A `BUILD_ORDER` relation must not be used to claim runtime dependence.

### 7.3 Interface lifecycle

An interface remains `seed` until provider/consumer contracts, test paths and CI conformance are evidenced. Promotion to `active` requires passing tests on the exact relevant commits. Consumers that are archived, frozen or migrated must be reconciled before activation.

Candidate version: v1.1.0 if additive typed edge semantics are backward compatible; use a MAJOR revision if existing edge interpretation or validation behavior changes incompatibly.

## 8. ATC-STD-000 governance assessment

Current ATC-STD-000 main is v1.3.1 APPROVED. Its existing process includes Technical, Security and Architecture reviews, Owner approval, SCR lifecycle, SemVer, breaking-change and conflict-resolution clauses.

**No amendment to ATC-STD-000 is proposed at this stage.** The architecture migration should first use the existing process. A separate governance amendment is justified only if implementation proves a concrete procedural gap, such as inability to coordinate atomic multi-repository schema/standard/validator migrations or to record typed SSOT ownership.

The stale ATC-STD-000 v1.3.0 reference in SCR-0141 must be corrected in the SCR record as part of its next governed revision.

## 9. Registry and validator migration

After normative approval, update in this order:

1. Standards and Owner decision records.
2. Repository and dependency/interface schemas.
3. Canonical registries.
4. Validators and negative/positive tests.
5. CI gates and generated views.
6. Repository metadata and documentation.
7. Implementation manifests and consumer conformance.
8. Deprecation of old fields and taxonomy labels.

Do not deploy a partially migrated state. A schema validator must reject ambiguous ownership, duplicate runtime SSOTs, unknown edge types, invalid consumers and unsupported layer references.

## 10. Required source and implementation checks

Before standards PR can leave Draft:
- live organization inventory and exact repository lifecycle status;
- all seven product pillars mapped to logical component IDs;
- ShivaCore physical implementation path verified in GlobusOS;
- ATC-VM spec/runtime separation verified;
- consensus specification/runtime split verified;
- all dependencies reconciled against Cargo/npm/Python manifests, imports and call sites;
- all IFC-0001..0010 provider/consumer contracts and test paths checked;
- ATC-ARCH-002 COM-ARCH-201..210 traced to implementation and evidence;
- current ATC-STD-000 version references corrected;
- SCR-0141 identity conflict resolved through explicit Owner evidence and canonical registry process.

## 11. SCR identity and approval status

SCR-0141 is PENDING and its own file marks its identifier provisional. The unmerged Draft PR #120 proposes a machine-readable SCR registry and marks SCR-0141 CONFLICT/PROVISIONAL. SCR-0140 and SCR-0142 are reserved in that proposal.

This package does not allocate or reuse an SCR number. KAI-NORM-01..08 are work-package identifiers only. No normative standard change may be represented as approved until the canonical SCR identity, reviews and Owner decision are recorded.

## 12. Acceptance criteria

- [ ] Owner decision on AD-026 scope is recorded in the canonical decision register.
- [ ] ATC-ARCH-001 seven-pillar model and component boundaries are reviewed and approved.
- [ ] ATC-STD-100 cross-reference correction is approved and validated.
- [ ] ATC-STD-202 typed repository ownership schema is approved and reconciled with live inventory.
- [ ] ATC-STD-204 typed edge and conformance evidence rules are approved and validator-tested.
- [ ] ATC-STD-000 is changed only if a proven governance gap requires it.
- [ ] ATC-ARCH-002 COM-ARCH-201..210 impact is traced.
- [ ] SCR identity conflict is resolved by explicit Owner evidence and effective registry.
- [ ] Every migration has positive and negative tests, rollback strategy and exact-SHA evidence.
- [ ] No duplicate runtime SSOT is introduced.
- [ ] CI is evaluated on the exact final commit; green CI alone does not mean VERIFIED.

## 13. Current disposition

**PROPOSAL ONLY — NOT APPROVED.** This document is a draft package for review. It does not change any approved standard, AD-026 decision, registry, schema, validator or implementation. The next step is source-to-code dependency evidence and resolution of the SCR identity conflict before normative edits are proposed for approval.


## 14. Additional source-to-code findings from WP-02

The current live code/manifest audit adds implementation facts that affect the normative change package:

1. **Node→VM contract gap:** both standalone and migrated Node Cargo manifests lack a direct ATC-VM dependency, despite their READMEs describing VM integration. The current Node main loop runs a local development ConsensusEngine/TxLedger round and does not demonstrate ATC-VM execution.
2. **Consensus-policy overlap:** Node-local ValidatorSet/proposer selection and Vote/QuorumCertificate/ConsensusEngine logic overlap with the designated `atc-algorithm` selection component. The two proposer-selection implementations differ (weighted round-robin versus stake-weighted hash-derived selection).
3. **Node ownership conflict:** standalone `atc-node` README claims canonical Node runtime ownership; the a-townchain migration manifest marks standalone atc-node frozen and migrated to `a-townchain/components/node`; the monorepo component README describes the migrated path. The umbrella CI matrix tests the frozen standalone snapshot, not the migrated Node package.
4. **Snapshot drift:** the umbrella's imported subtrees are not all synchronized to current source HEADs. a-townchain has 67 changed shared blobs and 7,343 source-only files; ATCLang, Aurora AI and Genesis Engine also have drift. The subtree sync is manual-dispatch and pushes directly to main.
5. **Legacy workspace members:** the umbrella root Cargo workspace still includes atc-node, atc-mining and atc-wallet snapshots although the monorepo migration manifest marks atc-node frozen and atc-mining/atc-wallet archived. They are not listed as the five imported subtrees in the umbrella migration manifest.

These facts do not authorize an automatic implementation choice. They require a governed ownership decision and explicit evidence before any normative source can declare the runtime path complete.

## 15. Proposed additions to ATC-STD-202 — snapshot provenance and lifecycle

Add a typed imported-snapshot record (exact schema names subject to schema-owner review):

- `source_repository_id`
- `source_default_branch`
- `source_commit_sha`
- `snapshot_repository_id`
- `snapshot_path`
- `snapshot_tree_sha`
- `snapshot_sync_commit_sha`
- `last_verified_at`
- `sync_state` (current, lagging, diverged, blocked, retired)
- `writable_authority` (source, target, explicitly shared under an approved policy)

Normative invariants:
- Imported subtree is a snapshot, not a second SSOT, unless an approved ownership transfer explicitly says otherwise.
- Every integration CI result must report the canonical source SHA and snapshot SHA it tested.
- A snapshot with changed or missing source files must be reported as lagging/diverged; it cannot be used as evidence for canonical source conformance.
- Frozen/archived repositories must not be root workspace members by default. A compatibility fixture requires an explicit purpose, owner, lifecycle, test scope and deprecation plan.
- A repository may not claim canonical ownership in its README if its registry/migration record marks it frozen or migrated elsewhere.

## 16. Proposed additions to ATC-STD-204 — canonical-source CI evidence

For every component CI result, require two separate evidence classes:

- **Canonical-source conformance:** test executed against the current owner repository at an exact commit SHA.
- **Umbrella snapshot integration:** test executed against the imported subtree at an exact umbrella commit SHA, with a verified source-to-snapshot mapping.

Acceptance requires:
- source and snapshot commit/tree identifiers;
- changed/missing file counts;
- dependency manifest path and interface contract version;
- workflow run/job/step and test identifiers;
- artifact digest for generated reports;
- explicit status when source and snapshot diverge.

A successful snapshot test cannot be promoted to canonical-source CI_VERIFIED if the source-to-snapshot mapping is missing or stale.

## 17. Owner decision package — Node runtime SSOT

Before changing Node code or registry ownership, record one explicit Owner decision:

- **Option N1:** standalone `atc-node` remains the canonical Node runtime repository; a-townchain/components/node becomes a read-only mirror or is removed from active runtime ownership.
- **Option N2 (consistent with the current migration manifest):** `a-townchain/components/node` is the canonical Node runtime; standalone atc-node remains frozen historical source/compatibility evidence and is removed from active umbrella runtime workspace membership after migration checks.
- **Option N3:** split Node distribution/runtime shell from protocol orchestration; this requires typed capability boundaries and separate SSOT declarations, not two overlapping Node engines.

Recommendation: N2 unless a newer Owner decision supersedes the migration manifest. This is a recommendation, not an approved decision.

Regardless of option, the chosen Node runtime must integrate the canonical ATC-VM through a versioned contract and must delegate consensus policy to the canonical algorithm contract rather than maintaining a second proposer/finality policy.

## 18. Updated acceptance criteria

Add to §12:

- [ ] Owner resolves Node runtime SSOT (N1/N2/N3) and records exact migration/ownership decision.
- [ ] Canonical Node Cargo manifest declares and uses the approved ATC-VM interface; deterministic execution/state-transition tests pass.
- [ ] Node-local proposer/validator/quorum/finality logic is reconciled with the canonical atc-algorithm contract; no divergent duplicate policy remains.
- [ ] Umbrella subtree source/snapshot mapping exists for each imported component and includes exact source commit, snapshot tree and sync commit.
- [ ] Umbrella CI reports canonical-source conformance separately from snapshot integration.
- [ ] Frozen/archived repository snapshots are excluded from active runtime workspace membership unless explicitly approved as compatibility fixtures.
- [ ] Subtree sync uses a protected branch/PR path and does not directly push to protected main without an approved exception.
