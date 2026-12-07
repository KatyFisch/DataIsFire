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

## 2026-12-07: Repository set up

**Did:** Set up the repository structure, two synthetic patient stories as FHIR R4 transaction Bundles, a validation script and CI.

**Learned:**
- A diagnosis is usually coded twice: SNOMED CT for the clinical meaning, ICD-10-GM for billing and statistics. FHIR handles this with several `Coding`s in one `CodeableConcept`.
- `display` must match the code system's official term; the localised wording belongs in `CodeableConcept.text`.
- Transaction Bundles with `PUT` and fixed ids can be loaded again and again without creating duplicates.

**Still unclear:**
- …

**Next:** Start the local FHIR server and go through the search queries (Phase 1).
