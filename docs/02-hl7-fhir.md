# 02 · HL7 FHIR

**FHIR** (*Fast Healthcare Interoperability Resources*, pronounced "fire") is the HL7 standard for exchanging healthcare data over web technology: REST, JSON/XML, OAuth. This repository uses **FHIR R4 (4.0.1)**, the version the German national profiles are built on.

Spec: <https://hl7.org/fhir/R4/>

## Core ideas

### 1. Resources

Everything is a **resource**: a small, self-contained building block with a type, a logical `id`, and a defined set of elements.

```json
{
  "resourceType": "Observation",
  "id": "obs-001-crp",
  "status": "final",
  "code": { "coding": [{ "system": "http://loinc.org", "code": "1988-5" }] },
  "subject": { "reference": "Patient/pat-001" },
  "valueQuantity": { "value": 142, "unit": "mg/L", "system": "http://unitsofmeasure.org", "code": "mg/L" }
}
```

Resources used in this repo: `Patient`, `Practitioner`, `Organization`, `Encounter`, `Condition`, `Observation`, `AllergyIntolerance`, `Procedure`, `MedicationRequest`, `Bundle`.

### 2. References

Resources link to each other with `Reference` elements (`"subject": {"reference": "Patient/pat-001"}`). The record is a **graph**, not one big document. Inside a transaction Bundle, references use `urn:uuid:` placeholders that the server resolves when it stores the resources.

### 3. Data types worth knowing by heart

| Type | What it is | Example |
|---|---|---|
| `Coding` | One code from one code system | `{system, code, display}` |
| `CodeableConcept` | One concept, possibly coded in several systems + free text | SNOMED CT + ICD-10-GM + `text` |
| `Quantity` | A number with a UCUM unit | `{value: 38.9, system: UCUM, code: "Cel"}` |
| `Identifier` | A business id (MRN, insurance number) | `{system, value}` |
| `Reference` | A pointer to another resource | `{reference: "Patient/pat-001"}` |
| `Period` | Start and end | Encounter admission → discharge |

**`id` vs `identifier`:** `id` is the server's technical key and can differ between servers. `identifier` is the real-world business key (MRN, insurance number) and stays the same everywhere. Search by identifier when you integrate systems.

### 4. REST API

| Interaction | HTTP |
|---|---|
| read | `GET [base]/Patient/pat-001` |
| search | `GET [base]/Observation?subject=Patient/pat-001&category=laboratory` |
| create | `POST [base]/Patient` |
| update | `PUT [base]/Patient/pat-001` |
| delete | `DELETE [base]/Patient/pat-001` |
| history | `GET [base]/Patient/pat-001/_history` |
| transaction | `POST [base]` with a `Bundle` of type `transaction` |
| capabilities | `GET [base]/metadata` |

All of these can be tried in [`queries/fhir-search.http`](../queries/fhir-search.http).

### 5. Search

Search parameters have **types**. The token type is the one you'll use most with terminologies:

- `code=http://snomed.info/sct|44054006`: exact code in exact system
- `code=44054006`: code in any system
- `code:text=diabetes`: free-text match
- `code:below=http://snomed.info/sct|73211009`: subsumption, only if the server is connected to a terminology server that knows the SNOMED CT hierarchy

Plus modifiers and result shaping: `_include`, `_revinclude`, chained parameters (`subject:Patient.family=…`), `_sort`, `_count`, `_summary`, `_elements`.

### 6. Profiles and Implementation Guides

The base spec is deliberately loose: almost everything is optional. **Profiles** (`StructureDefinition`s) narrow it down for one use case, e.g. "a German hospital `Patient` MUST have an identifier with the insurance number". An **Implementation Guide (IG)** is a published package of profiles, extensions, ValueSets and examples. A resource can claim conformance in `meta.profile`, and a validator then checks it against those rules.

### 7. Terminology resources

| Resource | Purpose |
|---|---|
| `CodeSystem` | Defines codes (or points to an external one like SNOMED CT) |
| `ValueSet` | Selects codes from one or more CodeSystems for one purpose, e.g. "allowed allergy substances" |
| `ConceptMap` | Maps codes between systems, e.g. SNOMED CT → ICD-10-GM |

Operations: `$validate-code`, `$lookup`, `$expand`, `$subsumes`, `$translate`.

## FHIR vs HL7 v2 vs CDA

| | HL7 v2 | CDA | FHIR |
|---|---|---|---|
| Since | 1989 | 2005 | 2014 (R4: 2019) |
| Format | Pipe-delimited segments (`PID|…`) | XML documents | JSON/XML resources over REST |
| Typical use | Messages inside the hospital (ADT, orders, results) | Discharge letters, documents | APIs, apps, cross-organisation exchange, national programmes |
| Still relevant? | Very: most hospital interfaces still run on it | Shrinking | Growing fast |

In practice a modern hospital system has to speak **both** v2 (to existing devices and subsystems) and FHIR. Mapping v2 → FHIR is a roadmap item for this repo.

## Things that confused me at first (fill in)

- …
