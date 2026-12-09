# DataIsFire 🔥

[![Validate FHIR data](https://github.com/KatyFisch/DataIsFire/actions/workflows/validate.yml/badge.svg)](https://github.com/KatyFisch/DataIsFire/actions/workflows/validate.yml)
![FHIR R4](https://img.shields.io/badge/FHIR-R4%204.0.1-orange)
![Data: synthetic](https://img.shields.io/badge/data-100%25%20synthetic-blue)

A hands-on workspace for learning how clinical data is structured and exchanged in modern hospital information systems, with **HL7 FHIR**, **SNOMED CT**, **LOINC** and the **German** standards (ICD-10-GM, ISiK, MII).

The approach: write realistic but synthetic patient stories as FHIR resources by hand, validate them with the official tooling, load them into a real FHIR server, and query them the way an application would. Each step is documented, including what I learned along the way.

## What's inside

```
DataIsFire/
├── data/
│   ├── fhir/bundles/          Synthetic patients as FHIR R4 transaction Bundles
│   └── terminology/           Every code used, with its system and purpose
├── docs/                      Primers, architecture and learning log
├── queries/
│   ├── fhir-search.http       FHIR REST/search examples, runnable in VS Code
│   ├── snomed-ecl.md          SNOMED CT cohort queries (ECL)
│   └── terminology.http       Terminology server requests ($lookup, $expand, ...)
├── scripts/
│   ├── validate_bundles.py    Structural checks (no dependencies)
│   ├── load-bundles.ps1       Loads all bundles into a FHIR server
│   ├── patient_summary.py     FHIR client: prints a one-page patient summary
│   └── find_cohort.py         Finds patients by meaning (ECL cohort → FHIR search)
├── docker-compose.yml         Local HAPI FHIR server
└── .github/workflows/         CI: structural checks + official HL7 FHIR Validator
```

## The sample data

Three patient stories at the fictional *Klinikum Musterstadt*. Each bundle tells a small clinical story end to end:

| | Patient 001 | Patient 002 | Patient 003 |
|---|---|---|---|
| Setting | Inpatient, 5 days | Outpatient check-up | Inpatient, 3 days (surgical) |
| Diagnoses | Community-acquired pneumonia, hypertension | Type 2 diabetes, hypertension | Acute appendicitis |
| Observations | Temperature, heart rate, respiratory rate, SpO₂, blood pressure, CRP, leukocytes | HbA1c, fasting glucose, weight, height, BMI, blood pressure | Leukocytes |
| Other | Penicillin allergy → non-beta-lactam antibiotic, chest X-ray | Metformin | Laparoscopic appendectomy, coded with SNOMED CT and OPS |
| Resources | 16 | 13 | 7 |

Things to look at:

- **Dual coding**: each diagnosis carries SNOMED CT *and* ICD-10-GM in one `CodeableConcept`, with the German term in `text`.
- **Linked resources**: `Encounter.diagnosis` points to Conditions with a role (admission diagnosis, comorbidity); `MedicationRequest.reasonReference` points to the indication; BMI is `derivedFrom` weight and height.
- **Units**: every quantity uses UCUM (`mm[Hg]`, `10*3/uL`, `Cel`).

The design decisions behind the data are explained in [data/README.md](data/README.md).

## Quick start

### 1. Validate the data

Requires Python 3.10+, no packages needed:

```powershell
python scripts/validate_bundles.py --summary
```

On every push, GitHub Actions also runs the **official HL7 FHIR Validator** against the R4 spec, with a terminology server that checks every SNOMED CT and LOINC code.

### 2. Run a FHIR server and load the data

Requires Docker Desktop:

```powershell
docker compose up -d
```

```powershell
./scripts/load-bundles.ps1
```

Then open <http://localhost:8080> to browse, or <http://localhost:8080/fhir/Patient/pat-001/$everything> for everything about patient 001.

### 3. Query it

Open [`queries/fhir-search.http`](queries/fhir-search.http) in VS Code with the *REST Client* extension. It has 14 example requests: read, search by SNOMED CT/ICD-10-GM/LOINC code, value thresholds, chained search, `_include`/`_revinclude`, `$everything`, history.

### 4. Print a patient summary

A small Python client fetches `Patient/{id}/$everything` and turns the Bundle into a readable summary: stays, diagnoses with ICD-10-GM codes, allergies, latest vital signs and lab values, procedures with OPS codes, and medication. Requires [uv](https://docs.astral.sh/uv/):

```powershell
uv run scripts/patient_summary.py pat-001
```

### 5. Ask a terminology server

[`queries/snomed-ecl.md`](queries/snomed-ecl.md) defines three patient cohorts by meaning with SNOMED CT's Expression Constraint Language, e.g. "any pneumonia" or "any finding in the lung". [`queries/terminology.http`](queries/terminology.http) sends them to HL7's public terminology server [tx.fhir.org](https://tx.fhir.org), together with code lookup, validation and subsumption ("is this a kind of pneumonia?"). No setup or licence needed.

### 6. Find patients by meaning

The FHIR server only matches exact codes, so searching for *Pneumonia* doesn't find a patient coded with *Community acquired pneumonia*. This script asks the terminology server for every code in an ECL cohort first, then searches HAPI for those codes:

```powershell
uv run scripts/find_cohort.py pneumonia
```

```
Step 1: tx.fhir.org returned 188 SNOMED CT codes
Step 2: patients in HAPI with one of these codes:

Erika Mustermann (pat-001): Community acquired pneumonia
```

The other cohorts are `diabetes` and `lung`.

## Documentation

| | |
|---|---|
| [01 · EHRs and hospital IT](docs/01-ehr-and-hospital-it.md) | What an EHR/HIS is, the three layers of interoperability, one patient's journey mapped to FHIR resources |
| [02 · HL7 FHIR](docs/02-hl7-fhir.md) | Resources, references, data types, REST, search, profiles, FHIR vs HL7 v2 |
| [03 · SNOMED CT](docs/03-snomed-ct.md) | Concepts, descriptions, relationships, hierarchies, subsumption, ECL, licensing |
| [04 · The German context](docs/04-german-healthcare-standards.md) | BfArM, gematik, KBV, MII, ISiK and the German code systems |
| [Architecture](docs/architecture.md) | How the pieces fit together |
| [Learning log](docs/learning-log.md) | What I did and learned, session by session |
| [Roadmap](ROADMAP.md) | What's done, and ideas beyond this project |

## Status

1. ✅ **Foundation**: sample data, validation, docs
2. ✅ **FHIR hands-on**: local server, search, third patient, Python client
3. ✅ **SNOMED CT**: browser, ECL cohorts, terminology server requests
4. ✅ **Bringing it together**: find patients by meaning (ECL cohort → FHIR search)

## Disclaimer

All patients, practitioners, organisations and identifiers in this repository are **fictional**. Nothing here is medical advice, and the clinical scenarios are simplified for learning. SNOMED CT codes are used for illustration; SNOMED CT is © SNOMED International, and use of the terminology itself requires a licence (in Germany via BfArM). LOINC® is © Regenstrief Institute, Inc.

## Licence

Code and documentation: [MIT](LICENSE).
