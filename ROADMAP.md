# Roadmap

Each phase ends with something that runs and an entry in the [learning log](docs/learning-log.md).

## Phase 0: Foundation ✅

- [x] Repository structure, README, licence
- [x] Two synthetic patient stories as FHIR R4 transaction Bundles
- [x] Every code documented in [`concepts-used.csv`](data/terminology/concepts-used.csv)
- [x] Structural validation script and CI with the official HL7 FHIR Validator
- [x] Primers: [EHR & hospital IT](docs/01-ehr-and-hospital-it.md), [FHIR](docs/02-hl7-fhir.md), [SNOMED CT](docs/03-snomed-ct.md), [German context](docs/04-german-healthcare-standards.md)

## Phase 1: FHIR hands-on

- [ ] Run HAPI FHIR locally with `docker compose up` and load the bundles
- [ ] Work through every request in [`queries/fhir-search.http`](queries/fhir-search.http) and note what each returns
- [ ] Add a third patient story (e.g. a surgical stay with OPS-coded procedure, `DiagnosticReport` and `ServiceRequest`)
- [ ] Write a small Python client that reads a patient and prints a one-page summary

## Phase 2: SNOMED CT in depth

- [ ] Explore each concept used here in the SNOMED CT browser: parents, attributes, synonyms
- [ ] Write ECL queries for the cohorts "any pneumonia", "any diabetes except type 1", "findings in the lung"
- [ ] Run a local **Snowstorm** terminology server (needs a BfArM licence for the release files) and connect it to HAPI so that `code:below` works
- [ ] Define a `ValueSet` with an ECL filter and use `$expand` / `$validate-code`
- [ ] Build a `ConceptMap` SNOMED CT → ICD-10-GM for the diagnoses in the sample data and use `$translate`

## Phase 3: The German profiles

- [ ] Add `meta.profile` for the **ISiK Basismodul** to Patient, Encounter and Condition, and make the bundles validate
- [ ] Compare the ISiK and MII core data set profiles for `Condition`, and document the differences
- [ ] Add a statutory-insurance `Coverage` and the German base profile identifier slices

## Phase 4: HL7 v2 → FHIR

- [ ] Write sample HL7 v2 messages (ADT^A01 admission, ORU^R01 lab result) for patient-001
- [ ] Map them to FHIR (`PID` → `Patient`, `PV1` → `Encounter`, `OBX` → `Observation`) in Python
- [ ] Check the result against the hand-written bundle

## Phase 5: Using the data

- [ ] Flatten Observations into a table (SQL-on-FHIR `ViewDefinition` or pandas)
- [ ] A simple data-quality report: missing codes, unit mismatches, implausible values
- [ ] A small dashboard or notebook: vital-sign trend for one encounter
