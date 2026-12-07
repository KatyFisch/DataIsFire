# 04 · The German context

International standards (FHIR, SNOMED CT, LOINC) are adapted for Germany by several organisations. Anyone building a hospital system for the German market needs to know who defines what.

## Who's who

| Organisation | Role |
|---|---|
| **BfArM** (*Bundesinstitut für Arzneimittel und Medizinprodukte*) | Publishes **ICD-10-GM**, **OPS**, the German **ATC**, and is the **SNOMED CT National Release Center**. Also runs MIO/terminology services. |
| **gematik** | Runs the telematics infrastructure (TI): **ePA**, **E-Rezept**, **KIM** (secure mail), **ISiK** (hospital interfaces), **ISiP** (care). |
| **KBV** (*Kassenärztliche Bundesvereinigung*) | Specifies FHIR profiles for outpatient care, e.g. eRezept, eAU, and the **MIOs** (*Medizinische Informationsobjekte*: Impfpass, Mutterpass, …). |
| **HL7 Deutschland** | Publishes the **German Base Profiles** (`de.basisprofil.r4`): German identifiers, addresses, code systems. Everything else builds on these. |
| **MII** (*Medizininformatik-Initiative*) | Defines the **core data set (Kerndatensatz)** so university hospitals can share data for research. Modules: Person, Fall, Diagnose, Prozedur, Laborbefund, Medikation, … |
| **InEK** | Runs the G-DRG system; hospitals deliver §21 KHEntgG data coded in ICD-10-GM and OPS. |

## Code systems you will see in German FHIR data

| System | Canonical URL | Used for |
|---|---|---|
| ICD-10-GM | `http://fhir.de/CodeSystem/bfarm/icd-10-gm` | Diagnoses, billing, statistics |
| OPS | `http://fhir.de/CodeSystem/bfarm/ops` | Procedures, billing (*Operationen- und Prozedurenschlüssel*) |
| ATC (German edition) | `http://fhir.de/CodeSystem/bfarm/atc` | Drug classes |
| PZN | `http://fhir.de/CodeSystem/ifa/pzn` | A specific packaged product in a pharmacy |
| SNOMED CT | `http://snomed.info/sct` | Clinical meaning |
| LOINC | `http://loinc.org` | Lab tests, vital signs (German translation available) |
| KVNR | `http://fhir.de/sid/gkv/kvid-10` | Statutory health insurance number (patient identifier) |

## ISiK: *Informationstechnische Systeme in Krankenhäusern*

ISiK is the set of FHIR specifications that gematik defines **for hospital information systems**. Vendors must have their systems confirmed against ISiK, step by step (*Stufen*). It covers, among others:

- **Basismodul**: Patient, Encounter (*Kontakt Gesundheitseinrichtung*), Condition, Procedure, Coverage, Account, …
- **Medikation**, **Vitalparameter**, **Terminplanung**, **Dokumentenaustausch**, **Sicherheit**

For a HIS vendor, ISiK is one of the most directly relevant specifications: it defines what the system's FHIR API must offer. A roadmap item is to rework the sample data so it validates against the ISiK Basismodul.

## Things to check / questions I still have (fill in)

- Which ISiK stage is currently mandatory, and by when?
- How do ISiK and the MII core data set differ for the same resource (e.g. `Condition`)?
- …
