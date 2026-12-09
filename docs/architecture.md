# Architecture

```mermaid
flowchart LR
    subgraph repo[This repository]
        B[data/fhir/bundles<br/>FHIR R4 transaction Bundles]
        T[data/terminology<br/>concepts-used.csv]
        V[scripts/validate_bundles.py]
        L[scripts/load-bundles.ps1]
        Q[queries/fhir-search.http]
        PY[scripts/patient_summary.py]
        TQ[queries/terminology.http]
        FC[scripts/find_cohort.py]
    end

    B --> V
    T --> V
    B -- "GitHub Actions" --> HV[Official HL7<br/>FHIR Validator]
    HV -- "checks codes" --> TX[(tx.fhir.org<br/>terminology server)]
    B --> L -- "POST transaction" --> H[(HAPI FHIR server<br/>docker compose)]
    Q -- "REST search" --> H
    PY -- "$everything" --> H
    TQ -- "$lookup / $expand ECL" --> TX
    FC -- "1. $expand ECL" --> TX
    FC -- "2. search Condition by codes" --> H
```

| Component | Why it's here |
|---|---|
| **Transaction Bundles** | One file per patient story; hand-written so every element is deliberate and explained. |
| **`validate_bundles.py`** | Fast, no-dependency check for the mistakes that are easy to make by hand (dangling references, undocumented codes). |
| **HL7 FHIR Validator in CI** | The authoritative check: R4 conformance, cardinalities, invariants, and whether every SNOMED CT / LOINC code exists with the right display. |
| **HAPI FHIR in Docker** | A real FHIR server to load data into and query, the same way an application would. |
| **`.http` query collections** | Learn the FHIR REST API, search syntax and terminology operations hands-on. |
| **`patient_summary.py`** | A minimal FHIR client: one `$everything` call, turned into a readable patient summary. |
| **tx.fhir.org** | HL7's public terminology server. It knows the whole SNOMED CT hierarchy, so it can answer "is this a kind of pneumonia?" and turn an ECL query into a list of codes. A hospital system would run its own (e.g. Snowstorm). |

## How the two halves meet

The FHIR server stores codes but doesn't know what they mean: searching for `233604007 |Pneumonia|` doesn't find Erika's `385093006 |Community acquired pneumonia|`. The terminology server knows the meaning. Finding patients by meaning therefore takes two steps:

1. Ask the terminology server to expand an ECL cohort (`<< 233604007`) into its list of codes.
2. Search the FHIR server for Conditions with any of those codes.

[`scripts/find_cohort.py`](../scripts/find_cohort.py) does exactly that.
