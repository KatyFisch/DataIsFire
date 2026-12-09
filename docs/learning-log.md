# Learning log

A short entry per session: what I did, what I learned, what is still unclear. Newest first.

<!--
Template:

## YYYY-MM-DD: Title

**Did:**
**Learned:**
**Still unclear:**
**Next:**
-->

## 2026-12-09: SNOMED CT and terminology servers

**Did:** Explored the sample codes in the SNOMED CT browser, wrote ECL queries for three cohorts, and sent lookup, validation, subsumption and `$expand` requests to tx.fhir.org.

**Learned:**
- SNOMED CT is a hierarchy with meaning built in: `<< 233604007 |Pneumonia|` finds every kind of pneumonia, and attributes like *Finding site* let you ask for "anything in the lung".
- The FHIR server only matches exact codes. Finding patients by meaning needs a terminology server to expand the cohort first.
- Different SNOMED CT releases give slightly different results (189 vs 188 pneumonia concepts), which is why a coding can carry a `version`.

Then combined both in `find_cohort.py`: ECL cohort → list of codes from tx.fhir.org → FHIR search in HAPI. HAPI rejects 1,400 codes in one request, so they go in batches, as a `POST` to `Condition/_search`.

## 2026-12-08: FHIR hands-on

**Did:** Ran HAPI FHIR in Docker, loaded the bundles, went through all search queries, wrote patient 003 (appendicitis with surgery) step by step, and wrote a Python client that prints a patient summary.

**Learned:**
- Token search uses `system|code`, e.g. `code=http://snomed.info/sct|385093006`. The same syntax works for identifiers, because both are "a value from a namespace".
- `id` is the server's handle for a resource; `identifier` is a business number like the MRN.
- Chained search (`subject:Patient.family=...`) and `_revinclude` follow references in either direction.
- `$everything` returns the patient's whole compartment in one call, which is all the summary script needs.
- A `PUT` replaces the stored resource completely, so shared resources like the Organization have to be sent in full every time.

## 2026-12-07: Repository set up

**Did:** Set up the repository structure, two synthetic patient stories as FHIR R4 transaction Bundles, a validation script and CI.

**Learned:**
- A diagnosis is usually coded twice: SNOMED CT for the clinical meaning, ICD-10-GM for billing and statistics. FHIR handles this with several `Coding`s in one `CodeableConcept`.
- `display` must match the code system's official term; the localised wording belongs in `CodeableConcept.text`.
- Transaction Bundles with `PUT` and fixed ids can be loaded again and again without creating duplicates.

**Still unclear:**
- …

**Next:** Start the local FHIR server and go through the search queries (Phase 1).
