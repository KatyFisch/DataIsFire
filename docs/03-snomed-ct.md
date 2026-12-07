# 03 · SNOMED CT

**SNOMED CT** (*Systematized Nomenclature of Medicine – Clinical Terms*) is the most comprehensive clinical terminology in the world: about 370,000 active concepts covering findings, disorders, procedures, body structures, substances, organisms and more. It is maintained by **SNOMED International**. Germany became a member in 2021. **BfArM** runs the National Release Center and issues the (free) national licences.

Browser to explore it: <https://browser.ihtsdotools.org>

## Terminology vs classification

This distinction comes up all the time:

| | SNOMED CT (terminology) | ICD-10-GM (classification) |
|---|---|---|
| Purpose | Record clinical meaning as precisely as possible | Group cases into buckets for billing (DRG), statistics, epidemiology |
| Granularity | Very fine: "Community acquired pneumonia", "Lobar pneumonia", … | Coarser: J18.9 "Pneumonie, nicht näher bezeichnet" |
| Structure | Poly-hierarchical graph (a concept can have several parents) | Mono-hierarchical tree, chapters and categories |
| Rule | Pick the most specific concept | Every case lands in exactly one category |

That is why the sample data codes each diagnosis **twice**, in one `CodeableConcept` (see [`cond-001-pneumonia`](../data/fhir/bundles/patient-001-community-acquired-pneumonia.json)).

## The three building blocks

1. **Concepts**: a meaning, identified by a numeric **SCTID** such as `44054006`. The id never changes and carries no meaning of its own.
2. **Descriptions**: the human-readable terms for a concept.
   - **FSN** (*Fully Specified Name*): unique, ends with a semantic tag, e.g. `Diabetes mellitus type 2 (disorder)`
   - **Preferred term**: what you show to users, e.g. `Diabetes mellitus type 2`
   - **Synonyms**: other acceptable terms, e.g. `Type II diabetes mellitus`
   - Descriptions are language-specific; a German edition adds German terms to the same concepts.
3. **Relationships**: typed links between concepts.
   - `116680003 |Is a|`: the hierarchy (*subsumption*)
   - Attributes such as `363698007 |Finding site|`, `246075003 |Causative agent|`, `116676008 |Associated morphology|`

```mermaid
flowchart BT
    A["385093006<br/>Community acquired pneumonia"] -- "Is a" --> B["233604007<br/>Pneumonia"]
    B -- "Is a" --> C["…"]
    C -- "Is a" --> D["404684003<br/>Clinical finding"]
    A -. "Finding site" .-> L["39607008<br/>Lung structure"]
```

## Top-level hierarchies you will meet

| Concept | Used in FHIR for … |
|---|---|
| `404684003 \|Clinical finding\|` (incl. disorders) | `Condition.code`, `AllergyIntolerance.reaction.manifestation` |
| `71388002 \|Procedure\|` | `Procedure.code`, `ServiceRequest.code` |
| `123037004 \|Body structure\|` | `bodySite` everywhere |
| `105590001 \|Substance\|` | `AllergyIntolerance.code` |
| `373873005 \|Pharmaceutical / biologic product\|` | `Medication.code` |
| `363787002 \|Observable entity\|` | `Observation.code` (where LOINC isn't used) |
| `362981000 \|Qualifier value\|` | severity, route, laterality |

## Why the hierarchy matters: subsumption

Because concepts are arranged by `Is a`, you can ask *"give me everything that is a kind of X"*. Example: a study wants all patients with **any** pneumonia. If the record says `385093006 |Community acquired pneumonia|`, a plain string match on "Pneumonia" may miss it, but subsumption finds it, because 385093006 is a descendant of 233604007.

In FHIR: `GET [base]/Condition?code:below=http://snomed.info/sct|233604007` (needs a server backed by a terminology server).

## ECL: Expression Constraint Language

ECL is the query language for SNOMED CT. You use it to define ValueSets and to query terminology servers.

| ECL | Meaning |
|---|---|
| `< 233604007 \|Pneumonia\|` | all descendants (subtypes) |
| `<< 233604007 \|Pneumonia\|` | descendants **and** the concept itself |
| `> 385093006` | all ancestors |
| `<< 404684003 \|Clinical finding\| : 363698007 \|Finding site\| = << 39607008 \|Lung structure\|` | every finding located in the lung or a part of it |
| `<< 73211009 \|Diabetes mellitus\| MINUS << 46635009 \|Diabetes mellitus type 1\|` | every diabetes except type 1 |

You can try ECL in the SNOMED International browser, or later against a local Snowstorm server (see [roadmap](../ROADMAP.md)).

## Post-coordination (advanced)

When no single concept says exactly what you mean, SNOMED CT lets you combine concepts into an **expression**:

```
385093006 |Community acquired pneumonia| :
    246075003 |Causative agent| = 9861002 |Streptococcus pneumoniae|
```

Powerful, but few systems support storing and querying such expressions yet. Know that it exists.

## Licensing

- SNOMED CT is **not** free for everyone everywhere. In Germany, use is covered by the national licence via BfArM (registration required).
- Using individual codes in example data like this repository is fine. **Do not commit the SNOMED CT release files** (RF2) to a public repository. The [`.gitignore`](../.gitignore) excludes `terminology-releases/` for that reason.

## Things that confused me at first (fill in)

- …
