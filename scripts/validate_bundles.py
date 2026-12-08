"""Structural checks for the FHIR transaction Bundles in data/fhir/bundles.

This is a fast, dependency-free sanity check. It does NOT replace the official
HL7 FHIR Validator (which CI also runs); it catches the mistakes that are easy
to make when writing FHIR JSON by hand:

  * invalid JSON
  * duplicate fullUrls or resource ids
  * request.url that does not match the resource type and id
  * references that point to nothing inside the Bundle
  * Codings without a system, or with a code system we don't expect
  * codes that are missing from data/terminology/concepts-used.csv

Usage:
    python scripts/validate_bundles.py            # check all bundles
    python scripts/validate_bundles.py --summary  # also print resource counts
"""

from __future__ import annotations

import argparse
import csv
import json
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BUNDLE_DIR = ROOT / "data" / "fhir" / "bundles"
CONCEPTS_CSV = ROOT / "data" / "terminology" / "concepts-used.csv"

# Code systems whose codes must be documented in concepts-used.csv.
CLINICAL_SYSTEMS = {
    "http://snomed.info/sct",
    "http://loinc.org",
    "http://fhir.de/CodeSystem/bfarm/icd-10-gm",
    "http://fhir.de/CodeSystem/bfarm/ops",
    "http://fhir.de/CodeSystem/bfarm/atc",
}

# Infrastructure code systems that are fine to use without documenting each code.
OTHER_KNOWN_SYSTEMS = {
    "http://unitsofmeasure.org",
    "urn:ietf:bcp:47",
    "http://terminology.hl7.org/CodeSystem/v2-0203",
    "http://terminology.hl7.org/CodeSystem/v3-ActCode",
    "http://terminology.hl7.org/CodeSystem/v3-ObservationInterpretation",
    "http://terminology.hl7.org/CodeSystem/organization-type",
    "http://terminology.hl7.org/CodeSystem/diagnosis-role",
    "http://terminology.hl7.org/CodeSystem/condition-clinical",
    "http://terminology.hl7.org/CodeSystem/condition-ver-status",
    "http://terminology.hl7.org/CodeSystem/condition-category",
    "http://terminology.hl7.org/CodeSystem/allergyintolerance-clinical",
    "http://terminology.hl7.org/CodeSystem/allergyintolerance-verification",
    "http://terminology.hl7.org/CodeSystem/observation-category",
    "https://github.com/KatyFisch/DataIsFire/tags",
}


def load_documented_concepts() -> set[tuple[str, str]]:
    with CONCEPTS_CSV.open(encoding="utf-8", newline="") as f:
        return {(row["system"], row["code"]) for row in csv.DictReader(f)}


def walk(node, path="$"):
    """Yield (path, dict) for every JSON object in the tree."""
    if isinstance(node, dict):
        yield path, node
        for key, value in node.items():
            yield from walk(value, f"{path}.{key}")
    elif isinstance(node, list):
        for i, item in enumerate(node):
            yield from walk(item, f"{path}[{i}]")


def check_bundle(path: Path, documented: set[tuple[str, str]]) -> tuple[list[str], Counter]:
    errors: list[str] = []
    counts: Counter = Counter()

    try:
        bundle = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        return [f"invalid JSON: {exc}"], counts

    if bundle.get("resourceType") != "Bundle":
        return ["top-level resourceType is not 'Bundle'"], counts
    if bundle.get("type") != "transaction":
        errors.append(f"Bundle.type is '{bundle.get('type')}', expected 'transaction'")

    entries = bundle.get("entry", [])
    full_urls: set[str] = set()
    resource_keys: set[str] = set()

    for i, entry in enumerate(entries):
        where = f"entry[{i}]"
        resource = entry.get("resource", {})
        rtype, rid = resource.get("resourceType"), resource.get("id")
        counts[rtype] += 1

        full_url = entry.get("fullUrl")
        if not full_url:
            errors.append(f"{where}: missing fullUrl")
        elif full_url in full_urls:
            errors.append(f"{where}: duplicate fullUrl {full_url}")
        full_urls.add(full_url)

        if not rtype or not rid:
            errors.append(f"{where}: resource needs resourceType and id")
            continue
        key = f"{rtype}/{rid}"
        if key in resource_keys:
            errors.append(f"{where}: duplicate resource {key}")
        resource_keys.add(key)

        request = entry.get("request", {})
        if request.get("method") != "PUT" or request.get("url") != key:
            errors.append(f"{where}: request should be 'PUT {key}', got "
                          f"'{request.get('method')} {request.get('url')}'")

    for json_path, obj in walk(bundle):
        ref = obj.get("reference")
        if isinstance(ref, str) and ref not in full_urls:
            errors.append(f"{json_path}: reference '{ref}' does not resolve inside the Bundle")

        # A Coding (or Quantity) is any object with a 'code'; skip Bundle.entry.request etc.
        if "code" in obj and isinstance(obj["code"], str):
            system = obj.get("system")
            if not system:
                errors.append(f"{json_path}: code '{obj['code']}' has no system")
            elif system in CLINICAL_SYSTEMS:
                if (system, obj["code"]) not in documented:
                    errors.append(f"{json_path}: {system}|{obj['code']} is not listed in "
                                  f"{CONCEPTS_CSV.relative_to(ROOT).as_posix()}")
            elif system not in OTHER_KNOWN_SYSTEMS:
                errors.append(f"{json_path}: unexpected code system '{system}'")

    return errors, counts


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--summary", action="store_true", help="print resource counts per bundle")
    args = parser.parse_args()

    documented = load_documented_concepts()
    bundles = sorted(BUNDLE_DIR.glob("*.json"))
    if not bundles:
        print(f"No bundles found in {BUNDLE_DIR}")
        return 1

    failed = 0
    for path in bundles:
        errors, counts = check_bundle(path, documented)
        status = "OK  " if not errors else "FAIL"
        print(f"[{status}] {path.name} ({sum(counts.values())} resources)")
        if args.summary:
            for rtype, n in sorted(counts.items()):
                print(f"         {n:>3} x {rtype}")
        for err in errors:
            print(f"         - {err}")
        failed += bool(errors)

    print(f"\n{len(bundles) - failed}/{len(bundles)} bundles passed.")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
