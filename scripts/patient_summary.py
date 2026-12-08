"""Print a one-page summary of a patient from the FHIR server.

Usage:
    uv run scripts/patient_summary.py pat-001
"""

import sys
from collections import defaultdict

import requests

BASE_URL = "http://localhost:8080/fhir"
ICD10GM = "http://fhir.de/CodeSystem/bfarm/icd-10-gm"
OPS = "http://fhir.de/CodeSystem/bfarm/ops"


def fetch_everything(patient_id):
    """Return the $everything Bundle for one patient as a dict."""
    url = f"{BASE_URL}/Patient/{patient_id}/$everything"
    response = requests.get(url, headers={"Accept": "application/fhir+json"}, timeout=10)
    response.raise_for_status()
    return response.json()


def group_by_type(bundle):
    """Sort the Bundle's resources into lists by resourceType."""
    groups = defaultdict(list)
    for entry in bundle.get("entry", []):
        resource = entry["resource"]
        groups[resource["resourceType"]].append(resource)
    return groups


def format_patient(patient):
    """One header line: name, gender, birth date and medical record number."""
    name = patient.get("name", [{}])[0]
    full_name = " ".join(name.get("given", []) + [name.get("family", "")])
    mrn = next((i["value"] for i in patient.get("identifier", [])
                if any(c.get("code") == "MR" for c in i.get("type", {}).get("coding", []))), "no MRN")
    return f"{full_name}, {patient.get('gender', 'unknown')}, born {patient.get('birthDate', '?')}   {mrn}"


# --- Helpers for FHIR data types -------------------------------------------

def label(concept):
    """Readable name of a CodeableConcept: its text, else the first coding's display."""
    concept = concept or {}
    if concept.get("text"):
        return concept["text"]
    for coding in concept.get("coding", []):
        if coding.get("display"):
            return coding["display"]
    return "unnamed"


def first_code(concept):
    """The code of the first Coding in a CodeableConcept, or None."""
    codings = (concept or {}).get("coding", [])
    return codings[0].get("code") if codings else None


def find_code(concept, system):
    """The code from one specific code system in a CodeableConcept, or None."""
    for coding in (concept or {}).get("coding", []):
        if coding.get("system") == system:
            return coding.get("code")
    return None


def format_number(value):
    """142.0 -> 142, 38.9 -> 38.9"""
    return int(value) if isinstance(value, float) and value.is_integer() else value


def format_date(value):
    """Keep only the date part of a FHIR dateTime: 2026-11-02T09:15:00+01:00 -> 2026-11-02"""
    return value[:10] if value else "?"


# --- One function per section of the summary -------------------------------

def format_encounters(encounters):
    lines = []
    for enc in sorted(encounters, key=lambda e: e.get("period", {}).get("start", "")):
        kind = enc.get("class", {}).get("display") or enc.get("class", {}).get("code", "?")
        period = enc.get("period", {})
        lines.append(f"{kind}, {format_date(period.get('start'))} to {format_date(period.get('end'))}")
    return lines


def format_conditions(conditions):
    lines = []
    for cond in conditions:
        icd = find_code(cond.get("code"), ICD10GM)
        icd_part = f" (ICD-10-GM {icd})" if icd else ""
        status = first_code(cond.get("clinicalStatus")) or "status unknown"
        lines.append(f"{label(cond.get('code'))}{icd_part}, {status}")
    return lines


def format_allergies(allergies):
    lines = []
    for allergy in allergies:
        reactions = [label(m) for r in allergy.get("reaction", []) for m in r.get("manifestation", [])]
        reaction_part = f", reaction: {', '.join(reactions)}" if reactions else ""
        criticality = allergy.get("criticality", "unknown")
        lines.append(f"{label(allergy.get('code'))} ({criticality} criticality){reaction_part}")
    return lines


def format_observation(obs):
    """One measurement: name, value with unit, and a flag like (H) if abnormal."""
    if "valueQuantity" in obs:
        q = obs["valueQuantity"]
        value = f"{format_number(q.get('value'))} {q.get('unit', '')}"
    elif obs.get("component"):  # e.g. blood pressure: systolic and diastolic as components
        parts = [c["valueQuantity"] for c in obs["component"] if "valueQuantity" in c]
        value = "/".join(str(format_number(p.get("value"))) for p in parts) + f" {parts[0].get('unit', '')}"
    else:
        value = "no value"
    flag = first_code(obs.get("interpretation", [None])[0])
    flag_part = f" ({flag})" if flag else ""
    return f"{label(obs.get('code'))}: {value.strip()}{flag_part}"


def format_observations(observations, category):
    """The latest value of each measurement in one category (vital-signs or laboratory)."""
    selected = [o for o in observations
                if category in [first_code(c) for c in o.get("category", [])]]
    latest = {}
    for obs in sorted(selected, key=lambda o: o.get("effectiveDateTime", "")):
        latest[first_code(obs.get("code"))] = obs  # later measurements overwrite earlier ones
    return [format_observation(obs) for obs in latest.values()]


def format_procedures(procedures):
    lines = []
    for proc in procedures:
        when = proc.get("performedDateTime") or proc.get("performedPeriod", {}).get("start")
        ops = find_code(proc.get("code"), OPS)
        ops_part = f" (OPS {ops})" if ops else ""
        lines.append(f"{label(proc.get('code'))}{ops_part}, {format_date(when)}")
    return lines


def format_medications(medication_requests):
    lines = []
    for med in medication_requests:
        dosage = ", ".join(d.get("text", "") for d in med.get("dosageInstruction", []) if d.get("text"))
        lines.append(f"{label(med.get('medicationCodeableConcept'))}: {dosage or 'no dosage'} [{med.get('status', '?')}]")
    return lines


def print_section(title, lines):
    print(f"\n{title}")
    for line in lines or ["none recorded"]:
        print(f"  {line}")


if __name__ == "__main__":
    patient_id = sys.argv[1] if len(sys.argv) > 1 else "pat-001"
    bundle = fetch_everything(patient_id)
    groups = group_by_type(bundle)

    print(format_patient(groups["Patient"][0]))
    print_section("Stays", format_encounters(groups["Encounter"]))
    print_section("Diagnoses", format_conditions(groups["Condition"]))
    print_section("Allergies", format_allergies(groups["AllergyIntolerance"]))
    print_section("Vital signs (latest)", format_observations(groups["Observation"], "vital-signs"))
    print_section("Lab results (latest)", format_observations(groups["Observation"], "laboratory"))
    print_section("Procedures", format_procedures(groups["Procedure"]))
    print_section("Medication", format_medications(groups["MedicationRequest"]))
