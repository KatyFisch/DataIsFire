# Architecture: current and planned

## Today

```mermaid
flowchart LR
    subgraph repo[This repository]
        B[data/fhir/bundles<br/>FHIR R4 transaction Bundles]
        T[data/terminology<br/>concepts-used.csv]
        V[scripts/validate_bundles.py]
        L[scripts/load-bundles.ps1]
        Q[queries/fhir-search.http]
    end

    B --> V
    T --> V
    B -- "GitHub Actions" --> HV[Official HL7<br/>FHIR Validator]
    HV -- "checks codes" --> TX[(tx.fhir.org<br/>terminology server)]
    B --> L -- "POST transaction" --> H[(HAPI FHIR server<br/>docker compose)]
    Q -- "REST search" --> H
```

| Component | Why it's here |
|---|---|
| **Transaction Bundles** | One file per patient story; hand-written so every element is deliberate and explained. |
| **`validate_bundles.py`** | Fast, no-dependency check for the mistakes that are easy to make by hand (dangling references, undocumented codes). |
| **HL7 FHIR Validator in CI** | The authoritative check: R4 conformance, cardinalities, invariants, and whether every SNOMED CT / LOINC code exists with the right display. |
| **HAPI FHIR in Docker** | A real FHIR server to load data into and query, the same way an application would. |
| **`.http` query collection** | Learn the REST API and search syntax hands-on. |

## Planned

```mermaid
flowchart LR
    V2[HL7 v2 ADT / ORU<br/>sample messages] -- "mapping" --> CONV[v2 → FHIR converter]
    CONV --> H[(HAPI FHIR server)]
    B[FHIR Bundles] --> H
    H -- "ValueSet / $expand<br/>code:below" --> SN[(Snowstorm<br/>SNOMED CT terminology server)]
    H --> PY[Python client<br/>fhir.resources / requests]
    PY --> AN[Analysis notebooks<br/>cohorts via ECL, data quality]
    PY --> FL[Flatten to tables<br/>SQL-on-FHIR ViewDefinitions]
    B -. "validate against" .-> IG[ISiK / MII profiles]
```

See [ROADMAP.md](../ROADMAP.md) for the order these will be built in.
