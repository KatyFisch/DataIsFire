"""Find patients by meaning: SNOMED CT cohort (ECL) -> FHIR search.

Step 1: the terminology server (tx.fhir.org) expands an ECL query
        into the list of every SNOMED CT code that matches it.
Step 2: the FHIR server (HAPI) searches for Conditions with any of those codes.

Usage:
    uv run scripts/find_cohort.py pneumonia
    uv run scripts/find_cohort.py diabetes
    uv run scripts/find_cohort.py lung
"""

import sys

import requests

TX_URL = "https://tx.fhir.org/r4"  # terminology server
FHIR_URL = "http://localhost:8080/fhir"  # HAPI FHIR server
SNOMED = "http://snomed.info/sct"
HEADERS = {"Accept": "application/fhir+json"}

# The three cohorts from queries/snomed-ecl.md. tx.fhir.org rejects the
# |term| parts, so here they are codes only:
#   233604007 Pneumonia, 73211009 Diabetes mellitus, 46635009 Diabetes type 1,
#   404684003 Clinical finding, 363698007 Finding site, 39607008 Lung structure
COHORTS = {
    "pneumonia": "<< 233604007",
    "diabetes": "<< 73211009 MINUS << 46635009",
    "lung": "<< 404684003 : 363698007 = << 39607008",
}


def expand_ecl(ecl):
    """Step 1: ask the terminology server for every code matching the ECL query."""
    response = requests.get(
        f"{TX_URL}/ValueSet/$expand",
        # requests URL-encodes these for us, unlike in the .http file
        params={"url": f"{SNOMED}?fhir_vs=ecl/{ecl}", "count": 5000},
        headers=HEADERS,
        timeout=60,
    )
    response.raise_for_status()
    value_set = response.json()

    # The answer is a ValueSet; expansion.contains lists the matching concepts
    # as {"system": ..., "code": "181007", "display": ...}. Keep just the codes.
    collection = value_set["expansion"]["contains"]
    codes = [item["code"] for item in collection]
    return codes


def to_token_list(codes):
    """Turn ["181007", "233604007"] into the FHIR token search value."""
    # FHIR token search: "system|code", and a comma means OR:
    #   "http://snomed.info/sct|181007,http://snomed.info/sct|233604007"
    snomed = "http://snomed.info/sct|"
    joined = ("," + snomed).join(codes)
    return snomed + joined


def search_conditions(codes):
    """Step 2: find every Condition with one of the codes, plus its Patient."""
    entries = []
    # HAPI refuses a request with 1400+ codes ("413 Payload Too Large"),
    # so we send the codes in batches of 200.
    for start in range(0, len(codes), 200):
        batch = codes[start : start + 200]
        # POST .../_search does the same as GET ...?code=..., but the
        # parameters go in the request body, where there's more room.
        response = requests.post(
            f"{FHIR_URL}/Condition/_search",
            data={"code": to_token_list(batch), "_include": "Condition:subject"},
            headers=HEADERS,
            timeout=30,
        )
        response.raise_for_status()
        entries += response.json().get("entry", [])
    return entries


def print_results(entries):
    """Print one line per matching diagnosis: patient name and diagnosis."""
    # The search result contains two kinds of entries:
    #   entry["search"]["mode"] == "match"    -> a Condition that matched
    #   entry["search"]["mode"] == "include"  -> its Patient, via _include
    patients = {}  # "Patient/pat-001" -> Patient resource
    conditions = []

    # Sort the mixed list. Patients are keyed by "Patient/<id>", the same text
    # a Condition uses in subject.reference, so the lookup below is direct.
    for entry in entries:
        resource = entry["resource"]
        if resource["resourceType"] == "Patient":
            patients[f"Patient/{resource['id']}"] = resource
        elif resource["resourceType"] == "Condition":
            conditions.append(resource)

    # One line per diagnosis, e.g.
    #   Erika Mustermann (pat-001): Community acquired pneumonia
    for condition in conditions:
        reference = condition["subject"]["reference"]  # e.g. "Patient/pat-001"
        patient = patients[reference]

        name = patient["name"][0]
        full_name = " ".join(name["given"]) + " " + name["family"]

        # The diagnosis is coded twice (SNOMED CT and ICD-10-GM): show SNOMED CT.
        for coding in condition["code"]["coding"]:
            if coding["system"] == SNOMED:
                diagnosis = coding["display"]

        print(f"{full_name} ({patient['id']}): {diagnosis}")

    if not conditions:
        print("No patients in this cohort.")


def main():
    if len(sys.argv) != 2 or sys.argv[1] not in COHORTS:
        print(f"Usage: uv run scripts/find_cohort.py <{'|'.join(COHORTS)}>")
        sys.exit(1)

    ecl = COHORTS[sys.argv[1]]
    print(f"Cohort: {ecl}\n")

    codes = expand_ecl(ecl)
    print(f"Step 1: tx.fhir.org returned {len(codes)} SNOMED CT codes")

    entries = search_conditions(codes)
    print("Step 2: patients in HAPI with one of these codes:\n")
    print_results(entries)


if __name__ == "__main__":
    main()
