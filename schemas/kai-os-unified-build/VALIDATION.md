# SCR-0145 Schema Validation Record

**Current proposal status:** DRAFT / NOT NORMATIVE.
**Validator:** `tools/validate_kai_os_build_schemas.py`.
**Canonical CI:** `.github/workflows/test-suite.yml` → `KAI-OS Unified Build Schema Validation (SCR-0145)`.

## Required checks

- JSON parsing for all five Draft 2020-12 schemas.
- Draft 2020-12 metaschema validation.
- Target build manifest schema version `0.3.0` reflects the required release-identity fields added in this revision.
- Exact six target IDs in target, capability and unified release schemas.
- Unified Release Manifest: exactly one entry for each of the six targets and exactly one binding for each of the seven canonical components.
- Cross-binding of all target source-set digests to the release-level source-set digest.
- Target manifests require structured signature-verification and provenance-verification evidence references (verifier ID, result, evidence URI and verified digest). Producer-asserted `signature_verified` / `verified` booleans are rejected. Evidence references remain claims until independently checked by the release verifier; schema conformance alone never establishes cryptographic validity.
- Declarative Update Plan: mandatory preflight, backup/restore point, ordered migration steps, post-update checks, recovery/rollback and fail-closed approval policy.
- Update plans cannot self-authorize execution; execution mode is constrained to `declarative_only`, approval is mandatory and manual gate override is forbidden.
- Negative fixtures reject missing mandatory backup, manual gate override and an unsupported rollback method when rollback is declared supported.
- Unified Source Set sample validation.
- Six per-target build-manifest samples.
- Build-version, release-channel, UTC build timestamp, positive daily counter and SemVer release-tag fields.
- Cross-field binding of build version and release tag to the product version.
- Daily-counter monotonicity and uniqueness are release-registry/CI responsibilities; a single-manifest JSON Schema cannot prove them.
- Architecture/target mismatch rejection.
- Feature capability matrix with exactly one entry per target.
- Negative fixtures reject legacy producer-asserted verification booleans, duplicate/missing release targets, duplicate/missing component bindings, product/build-version mismatch and target/source-set digest mismatch.
- Duplicate/missing capability target rejection.

## Evidence

- Run `45653650987` completed SUCCESS on earlier PR head `455c2e83e4c25488915888523af811c9e84e1224`; the schema validator step completed SUCCESS.
- Subsequent schema hardening added SemVer patterns, target/architecture binding and Draft 2020-12 `contains` cardinality constraints for each target. Those changes require a fresh run on the latest PR head.
- Do not transfer the earlier run's success to later commits.
- Latest-head verification remains PENDING until a new exact-head CI run completes.

## CI failure analysis and correction

- On PR head `5344e6a2cd77ad6473904019c7887e0ca045cc2a`, Ruff lint passed but Ruff format check failed only because the new validator fixture had noncanonical formatting. The ATC Code Quality workflow failed its same Ruff format baseline; its Python syntax and protocol generator checks passed.
- Formatting was corrected in the proposal branch and a negative fixture was added for target/source-set digest mismatch.
- The first validation attempt after adding the Update Plan caught two additional Ruff-format locations in the extended fixture; Python syntax and protocol generator checks still passed. Both exact formatter suggestions were applied in the subsequent commit. A fresh exact-HEAD run is required.
- Do not classify these fixes as verified until fresh workflows pass on the final PR head. CI results from earlier heads are not transferable.
