# Roadmap

The goal of this project: understand how a hospital information system structures, codes and exchanges clinical data, by building a small but complete example with HL7 FHIR and SNOMED CT.

## Done ✅

### Foundation

- [x] Repository structure, README, licence
- [x] Three synthetic patient stories as FHIR R4 transaction Bundles (pneumonia, type 2 diabetes, appendicitis with surgery)
- [x] Every code documented in [`concepts-used.csv`](data/terminology/concepts-used.csv)
- [x] Structural validation script and CI with the official HL7 FHIR Validator
- [x] Primers: [EHR & hospital IT](docs/01-ehr-and-hospital-it.md), [FHIR](docs/02-hl7-fhir.md), [SNOMED CT](docs/03-snomed-ct.md), [German context](docs/04-german-healthcare-standards.md)

### FHIR hands-on

- [x] Run HAPI FHIR locally with Docker and load the bundles
- [x] Work through every request in [`queries/fhir-search.http`](queries/fhir-search.http): token, date, quantity and chained search, `_include`/`_revinclude`, `$everything`
- [x] Write a third patient by hand: inpatient surgical stay with an OPS-coded procedure
- [x] Python client that reads a patient and prints a one-page summary ([`patient_summary.py`](scripts/patient_summary.py))

### SNOMED CT

- [x] Explore the concepts used here in the SNOMED CT browser: parents, attributes, synonyms
- [x] ECL queries for three cohorts in [`queries/snomed-ecl.md`](queries/snomed-ecl.md)
- [x] Terminology server requests against the public tx.fhir.org in [`queries/terminology.http`](queries/terminology.http): `$lookup`, `$validate-code`, `$subsumes`, ECL cohorts via `$expand`

### Bringing it together

- [x] **Find patients by meaning** ([`find_cohort.py`](scripts/find_cohort.py)): expand an ECL cohort on the terminology server, then search HAPI with the resulting codes. "Any pneumonia" finds Erika, although her diagnosis is coded as the more specific *Community acquired pneumonia*.

## Beyond this project

Ideas I'd pick up in a real setting, deliberately left out here:

- **German profiles**: validate the data against the ISiK Basismodul and the MII core data set
- **HL7 v2 → FHIR**: map ADT and ORU messages to FHIR resources
- **SNOMED CT → ICD-10-GM**: a `ConceptMap` and `$translate`
- **Analytics**: flatten resources into tables (SQL-on-FHIR) and check data quality
