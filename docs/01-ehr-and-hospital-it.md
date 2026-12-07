# 01 · EHRs and hospital IT

## What an EHR is

An **Electronic Health Record (EHR)** is the longitudinal digital record of a patient's care: diagnoses, medications, allergies, lab results, vital signs, procedures, notes, orders. A **hospital information system (HIS / KIS, *Krankenhausinformationssystem*)** is the larger software system a hospital runs on: it contains the EHR, but also patient administration (admission, transfer, discharge), order entry, scheduling, billing and coding, and interfaces to dozens of specialist systems.

| Term | Scope |
|---|---|
| **EMR** (Electronic *Medical* Record) | Records inside one organisation. |
| **EHR** (Electronic *Health* Record) | Records meant to follow the patient across organisations. |
| **ePA** (*elektronische Patientenakte*) | Germany's national, patient-held record, run on the telematics infrastructure (TI) by gematik. Since 2025 every person with statutory insurance gets one by default unless they opt out. |
| **KIS / HIS** | The hospital's core operational system. |
| **Subsystems** | LIS (lab), RIS/PACS (radiology), PDMS (ICU), pharmacy, pathology, … |

## Why interoperability is the hard part

A typical hospital runs many systems from different vendors. Each one stores data in its own way. To get one picture of the patient you need:

1. **A shared structure** – what is a "patient", an "encounter", an "observation"? → **HL7 FHIR** (and its predecessor HL7 v2, which still does most of the work inside hospitals).
2. **A shared meaning** – what does a code mean? → **terminologies** such as **SNOMED CT** (clinical meaning), **LOINC** (lab and vital-sign tests), **ICD-10-GM** and **OPS** (billing and statistics in Germany), **UCUM** (units).
3. **Shared rules for a specific use case** – which fields are mandatory, which codes are allowed? → **profiles** and **implementation guides** (in Germany: ISiK, MII core data set, KBV, gematik).

```mermaid
flowchart LR
    S[Structure<br/>HL7 FHIR] --> I((Interoperability))
    M[Meaning<br/>SNOMED CT · LOINC · ICD-10-GM] --> I
    R[Rules<br/>Profiles & IGs] --> I
```

The jargon for these layers is **syntactic**, **semantic** and **organisational** interoperability.

## Clinical workflow ↔ data

Following one patient through the hospital is a good way to see which data gets created where. This is the story behind [`patient-001`](../data/fhir/bundles/patient-001-community-acquired-pneumonia.json):

| Step in the hospital | Data created | FHIR resource |
|---|---|---|
| Patient arrives, gets registered | Demographics, hospital MRN | `Patient` |
| Admitted to a ward | Admission, case, ward | `Encounter` (class `IMP`) |
| Nurse measures vital signs | Temperature, pulse, SpO₂, BP | `Observation` (category `vital-signs`) |
| Doctor takes history | Known hypertension, penicillin allergy | `Condition`, `AllergyIntolerance` |
| Blood is sent to the lab | CRP, leukocytes | `Observation` (category `laboratory`) |
| Chest X-ray | Imaging procedure | `Procedure` (later: `ImagingStudy`, `DiagnosticReport`) |
| Diagnosis is made | Pneumonia, coded in SNOMED CT + ICD-10-GM | `Condition`, linked from `Encounter.diagnosis` |
| Antibiotic is prescribed | Drug, dose, route, duration | `MedicationRequest` |
| Discharge | End of the stay, diagnosis resolved | `Encounter.period.end`, `Condition.abatement` |

## Questions to keep asking

- Who *creates* this data, who *reads* it, and who is *liable* for it?
- Is this data for clinical care, for billing, or for research? (Often the same fact is coded three times for three purposes.)
- What happens if this field is wrong or missing?
