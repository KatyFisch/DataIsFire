# Sample data

> **All data in this folder is synthetic.** The patients, practitioners and the hospital ("Klinikum Musterstadt") are invented. Names follow the German placeholder convention (*Erika/Max Mustermann*). Identifiers use `.example` domains so they can never collide with real systems.

## Layout

```
data/
├── fhir/
│   └── bundles/          # FHIR R4 transaction Bundles, one per patient story
└── terminology/
    └── concepts-used.csv # Every code used in the bundles, with its system and where it appears
```

## The patient stories

| File | Patient | Setting | What it shows |
|---|---|---|---|
| [`patient-001-community-acquired-pneumonia.json`](fhir/bundles/patient-001-community-acquired-pneumonia.json) | Erika Mustermann, *1958 | Inpatient stay, 5 days | Admission diagnosis plus a comorbidity, vital signs, lab values with reference ranges, a penicillin allergy, a chest X-ray, and an antibiotic order that takes the allergy into account |
| [`patient-002-type-2-diabetes.json`](fhir/bundles/patient-002-type-2-diabetes.json) | Max Mustermann, *1971 | Outpatient check-up | Chronic problem list, HbA1c and fasting glucose, a BMI that is `derivedFrom` weight and height, and an ongoing medication |
| [`patient-003-acute-appendicitis.json`](fhir/bundles/patient-003-acute-appendicitis.json) | Lisa Musterfrau, *2002 | Emergency admission and surgery | An operation coded in SNOMED CT and OPS with a surgeon as `performer`, a diagnosis that is resolved by the procedure, and an admission lab value |

## Design decisions (and why)

- **FHIR R4 (4.0.1)**, not R5: the German national profiles (ISiK, the Medical Informatics Initiative core data set, KBV) are built on R4, so that is what hospital systems in Germany exchange today.
- **Transaction Bundles with `PUT`**: each entry carries a stable logical id (`Patient/pat-001`). Loading the same file twice updates the resources instead of creating duplicates.
- **`urn:uuid:` references inside the Bundle**: resources point to each other by their `fullUrl`. The server rewrites these to real ids when it processes the transaction. This is how FHIR links resources that don't exist on the server yet.
- **Dual coding of diagnoses**: every `Condition.code` has a SNOMED CT coding (clinical meaning, for documentation and decision support) *and* an ICD-10-GM coding (needed in Germany for billing/DRG and statistics). One `CodeableConcept`, two `Coding`s.
- **German `text`, English `display`**: `display` must match the code system's official term, so it stays English for SNOMED CT and LOINC. The German wording a clinician would see goes into `CodeableConcept.text`.
- **Medications coded with ATC**: ATC is the classification BfArM maintains for Germany and needs no extra licence. SNOMED CT medication coding is a later roadmap item.
- **UCUM units everywhere**: `valueQuantity.system = http://unitsofmeasure.org` with machine-readable codes like `mm[Hg]` or `10*3/uL`; the human-readable form goes into `unit`.

## Adding a new patient

1. Copy one of the bundles and give it the next number (`patient-003-...json`).
2. Replace every `urn:uuid:` with new UUIDs and every logical `id` with new ones.
3. Add any new codes to [`terminology/concepts-used.csv`](terminology/concepts-used.csv).
4. Run the structural check: `python scripts/validate_bundles.py` (see the main README).
