# KAI-AC-2027 — FAMILY-700 Registry Collision

- Finding ID: KAI-GOV-2027-001
- Status: OPEN / BLOCKING FOR NORMATIVE PROMOTION
- Severity: P1
- First observed: 2026-12-24
- Scope: ATC Standard-ID family allocation and registry consistency
- This record is an audit finding, not a normative amendment.

## Evidence at the audited feature-branch HEAD

1. `registry/families/FAMILY-700.yaml` declares:
   - `family_id: 700`
   - `family: AI / AGENTS`
   - `range: ATC-STD-700-799`
   - `reserved: true`
2. `registry/standards.yaml` assigns `ATC-STD-700` to Business Model Standard and `ATC-STD-701..706` to Treasury, Revenue, Cost Management, Incentive Alignment, Economic Security and Sustainability.
3. The registry records those entries as approved and normative.
4. `registry/allocation/reservations.yaml` does not contain a FAMILY-700 reservation record that resolves this discrepancy.
5. `registry/allocation/conflicts.yaml` contains open allocation findings P1-A1 through P1-A6, but no dedicated FAMILY-700 finding.
6. The current Allocation-Gate passes (reported 534/534 registry standards covered by family ranges). This confirms formal range coverage only; it does not resolve the semantic collision between the FAMILY-700 declaration and the normative business/economics records.

## Impact

- Numeric family ownership is ambiguous for IDs 700..799.
- A new KAI-OS/AI standard must not be assigned an ID from this range.
- A passing allocation gate must not be interpreted as approval of the FAMILY-700 semantic mapping.
- KAI-AC-2027 remains a non-normative draft with `allocation_status: NOT_ASSIGNED`.

## Required resolution

1. Standards governance must determine the authoritative family owner for 700..799.
2. Reconcile `FAMILY-700.yaml`, `standards.yaml`, `framework.yaml`, allocation status/reservation records and all referenced standard files as one controlled change.
3. Preserve existing standard-ID immutability; do not silently renumber approved standards.
4. Record the decision and rationale in the existing change-request / SCR governance process.
5. Update the existing allocation validator and tests to detect semantic family mismatch, not only numeric range coverage.
6. Re-run allocation, registry-consistency, cross-registry and standard-validation gates after the approved resolution.

## Non-actions / safeguards

- No registry ID was assigned to KAI-AC-2027.
- No existing standard was renumbered or reclassified.
- No FAMILY-700 file or registry entry was changed by this finding.
- This finding does not authorize an allocation decision.

## Closure criteria

Close only when an approved governance decision is linked, all relevant SSOT records agree, a regression test proves the collision is detected/resolved, and the complete allocation/registry CI suite passes on the exact resolution commit.
