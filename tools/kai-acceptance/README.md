# KAI Acceptance 2027 — draft implementation

Non-normative prototype for SCR-0127 and the technical evidence work in PR #149.

## Authority boundary
- SCR-0127 remains PROPOSED/PENDING; this branch does not approve it.
- PR #149 remains open and untouched. Profiles reuse its composite run identity (repository, workflow, run_id, run_attempt).
- No new standard ID, standards registry entry, delivery registry or evidence ledger is introduced.
- No registry activation, required-check change, merge gate, merge or release is performed.
- Delivery status, verification level and applicability remain separate dimensions.

## Contents
- `schemas/kai-acceptance-profile.schema.json`: JSON Schema 2020-12.
- `acceptance/2027/domains/`: 12 proposed DRAFT domain profiles.
- `acceptance/2027/repository-profiles/`: one profile per registry row (33 at the source blob SHA embedded in each profile).
- `tools/kai-acceptance/validate_profiles.py`: standard-library local structure and registry-binding validator.
- `tools/kai-acceptance/tests/`: positive and negative unit tests.

## Validation
```bash
python3 -m unittest discover -s tools/kai-acceptance/tests -v
python3 tools/kai-acceptance/validate_profiles.py
```
The validator does not call GitHub APIs, download artifacts, verify artifact digests or issue trusted attestations. It cannot promote profiles to VERIFIED. Those checks require the API-backed verifier proposed in PR #149.

Domain mappings are derived from the existing repository registry and remain review inputs, not normative applicability decisions. Non-canonical, frozen, archived and registry-exempt entries remain CONDITIONAL pending explicit scope review.


## Inventory reconciliation finding

The authoritative repository registry currently declares 33 entries and contains 33 rows, while secondary header/manifest/governance text still says 31. This branch profiles all 33 registry rows and records the exact registry blob SHA. Generated summaries are not edited here; reconcile them through their existing governance process before normative activation.
