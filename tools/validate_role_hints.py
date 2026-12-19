#!/usr/bin/env python3
"""Independently verify the role-hints release against the frozen locale bytes.

This validator does not import the manufacturer. It reads the artifacts anew,
checks all records, and removes the canonical appended field directly from the
JSON text to prove that the original bytes are recoverable without modification.
"""

import argparse
import collections
import gzip
import hashlib
import json
from pathlib import Path
import re
import sys


ROLES = (
    "looking-for", "seek-help", "answers", "offering", "offer-help", "expertise",
    "expressing", "opinions", "experiences", "exploring", "learning", "debating",
    "connecting", "companionship", "networking", "creating", "collaborating", "organizing",
)
LOCALES = set("cs de el en es fr he hi it ja ko nl pl pt-br ru sv uk zh-hans".split())
SCHEMA = "oz.navigator.v4.expanded-review"
PROVENANCE = "72f95422f1d3fac21865d8c70c721bec0e6440b4d4078f84a0938f4a548ebddb"
COUNTS = {"MASTER": 8224, "MAINSTREAM": 7625}
CATALOG_IDS = {"MASTER": "oz.catalog.navigator.expanded-review", "MAINSTREAM": "oz.catalog.navigator.mainstream"}
CATALOG_RELEASES = {"MASTER": "OZ-MASTER-ROLES-001", "MAINSTREAM": "OZ-MAINSTREAM-004"}
EN_BASELINES = {
    "MASTER": (5018474, "cd282d4bf4a38196c10962838af90363a48a409671b53727429df07d820313f5"),
    "MAINSTREAM": (4629506, "0cfc0cd6f936a1b48c633c84790291483b24f1a984792b49381540bb06a314f6"),
}
CLASSES = ("BROWSE", "ACTIVITY_WITHOUT_DISPOSITION", "REFERENCE_OR_SPECIALIST_REFERENCE", "STRUCTURE_OR_CONTEXT")
CLASS_COUNTS = {"MASTER": (4791, 375, 110, 2948), "MAINSTREAM": (4301, 333, 109, 2882)}
ELIGIBLE_IDS_SHA256 = "c7e603042b4a13b75074dde84e62a51ad00e4d855fbff5cb59ecfba33b9518e6"
EXAMPLES = {
    "oz:od:10020500000000000": ["looking-for", "offering", "expertise", "networking", "answers", "learning"],
    "oz:activity:find-a-cofounder": ["looking-for", "collaborating", "networking", "offering"],
    "oz:activity:play-pickup-basketball": ["looking-for", "organizing", "companionship", "connecting"],
    "oz:activity:start-a-band": ["creating", "collaborating", "looking-for", "organizing"],
    "oz:activity:learn-a-family-recipe": ["learning", "experiences", "expertise", "companionship"],
    "oz:activity:check-in-on-someone": ["offer-help", "companionship", "seek-help", "connecting"],
    "oz:activity:ask-an-impossible-question": ["debating", "answers", "opinions", "exploring"],
    "oz:activity:get-a-document-translated": ["seek-help", "offer-help", "expertise", "looking-for"],
    "oz:activity:borrow-a-tool": ["looking-for", "offering", "seek-help", "offer-help"],
    "oz:activity:walk-and-talk": ["companionship", "connecting", "organizing"],
    "oz:od:80120000000000000": ["looking-for", "companionship", "learning", "expertise", "organizing"],
    "oz:od:75120301007000000": ["learning", "exploring", "experiences", "debating", "expertise"],
    "oz:od:30031803000000000": ["experiences", "seek-help", "answers", "expertise", "offer-help"],
    "oz:od:80010404004006000": ["opinions", "connecting", "experiences", "debating"],
    "oz:od:90040106016000000": ["exploring", "experiences", "answers", "connecting"],
    "oz:mc:0dfd6297639af286d626": ["experiences", "expressing", "seek-help", "companionship"],
    "oz:mc:6438fcc027dc421b8f27": ["companionship", "connecting", "expressing"],
    "oz:od:10070400000000000": ["learning", "expertise", "opinions", "answers"],
    "oz:od:50040101005016000": None,
}
CHECK_NAMES = {
    "C1": "Every roleHints value is an array of 1–6 strings",
    "C2": "Only the 18 canonical Role IDs occur",
    "C3": "Hint arrays have no duplicate Roles",
    "C4": "STRUCTURE and CONTEXT records have no hints",
    "C5": "Every required entry has hints or an explicit skip reason",
    "C6": "Original records, order and exact source bytes are preserved",
    "C7": "The complete l1 navigation block is unchanged",
    "C8": "MAINSTREAM inherits MASTER hints, including order and absence",
    "C9": "All locale editions have identical hints for identical IDs",
    "C10": "All reference examples are present and match or have documented deviations",
    "C11": "Any list shared by more than half a class is reported and explained",
    "X_BASELINE": "All 36 baseline files match their identities and frozen English pins",
    "X_ARTIFACTS": "Payload and gzip files match manifest bytes, hashes and file names",
    "X_FORMAT": "Hints are the last record key and the payload remains compact JSON",
    "X_IDENTITY": "Schema, provenance, top-level metadata, ID sets and locale order are preserved",
    "X_DECISIONS": "All 5,276 eligible entries have exactly one valid authoritative decision",
}
APPENDED_HINT = re.compile(rb',"roleHints":\[(?:"[a-z-]+"(?:,"[a-z-]+")*)?\](?=\})')


def sha(data):
    return hashlib.sha256(data).hexdigest()


def compact_bytes(value):
    return json.dumps(value, ensure_ascii=False, separators=(",", ":")).encode("utf-8")


def read_json(path):
    return json.loads(path.read_bytes())


def inside(directory, relative):
    if not isinstance(relative, str) or not relative:
        raise ValueError("A manifest file path is missing")
    path = (directory / relative).resolve()
    path.relative_to(directory.resolve())
    return path


def is_compact(data):
    """Whitespace is allowed in string values, never between JSON tokens."""
    quoted = escaped = False
    for byte in data:
        if quoted:
            if escaped:
                escaped = False
            elif byte == 92:
                escaped = True
            elif byte == 34:
                quoted = False
        elif byte == 34:
            quoted = True
        elif byte in (9, 10, 13, 32):
            return False
    return not quoted


def class_of(item):
    if "disposition" not in item:
        return CLASSES[1]
    value = item["disposition"]
    if value == "BROWSE":
        return CLASSES[0]
    if value in ("REFERENCE", "SPECIALIST_REFERENCE"):
        return CLASSES[2]
    if value in ("STRUCTURE", "CONTEXT"):
        return CLASSES[3]
    return "UNEXPECTED_DISPOSITION"


class Audit:
    def __init__(self):
        self.checks = {key: {"description": label, "tested": 0, "failures": 0, "errors": []}
                       for key, label in CHECK_NAMES.items()}

    def check(self, key, condition, message):
        check = self.checks[key]
        check["tested"] += 1
        if not condition:
            check["failures"] += 1
            if len(check["errors"]) < 100:
                check["errors"].append(message)
        return bool(condition)

    def finish(self):
        for value in self.checks.values():
            value["status"] = "PASS" if value["tested"] and not value["failures"] else "FAIL"
        return all(value["status"] == "PASS" for value in self.checks.values())


def valid_hints(value, roles=ROLES, maximum=6):
    return (isinstance(value, list) and 1 <= len(value) <= maximum
            and all(isinstance(role, str) and role in roles for role in value)
            and len(set(value)) == len(value))


def validate(args, *, release="OZ-ROLE-HINTS-001", catalog_releases=CATALOG_RELEASES,
             english_pins=EN_BASELINES, allowed_roles=ROLES, max_hints=6,
             reference_prefix=False):
    audit = Audit()
    audit.checks["C1"]["description"] = f"Every roleHints value is an array of 1–{max_hints} strings"
    audit.checks["C2"]["description"] = f"Only the {len(allowed_roles)} canonical Role IDs occur"
    baseline_manifest = read_json(args.baseline_manifest)
    release_manifest = read_json(args.release_dir / "MANIFEST.json")
    decisions_bytes = args.decisions.read_bytes()
    raw_decisions = json.loads(decisions_bytes)
    audit.check("X_BASELINE", baseline_manifest.get("schema") == "oz.role-hints.baselines.v1", "Unexpected baseline manifest schema")
    audit.check("X_ARTIFACTS", release_manifest.get("schema") == "oz.role-hints.release.v1", "Unexpected release manifest schema")
    audit.check("X_IDENTITY", release_manifest.get("release") == release, "Unexpected release manifest identity")
    audit.check("X_IDENTITY", release_manifest.get("payloadSchema") == SCHEMA, "Unexpected release payload schema")
    audit.check("X_IDENTITY", release_manifest.get("sourceMasterSha256") == PROVENANCE, "Unexpected release source provenance")
    audit.check("X_DECISIONS", release_manifest.get("mappingSha256") == sha(decisions_bytes), "Manifest mappingSha256 does not identify the exact decisions bytes")
    audit.check("X_DECISIONS", isinstance(raw_decisions, list), "Decisions must be a JSON list")
    if not isinstance(raw_decisions, list):
        raw_decisions = []
    decisions = {}
    for row_number, decision in enumerate(raw_decisions):
        if not audit.check("X_DECISIONS", isinstance(decision, dict), f"Decision {row_number} is not an object"):
            continue
        identifier = decision.get("id")
        if not audit.check("X_DECISIONS", isinstance(identifier, str) and identifier not in decisions,
                           f"Decision {row_number} has an invalid or duplicate ID: {identifier}"):
            continue
        hinted, skipped = "roleHints" in decision, "skipReason" in decision
        audit.check("X_DECISIONS", hinted != skipped, f"{identifier}: exactly one of roleHints or skipReason is required")
        if hinted:
            audit.check("X_DECISIONS", valid_hints(decision["roleHints"], allowed_roles, max_hints), f"{identifier}: invalid decision hints")
        if skipped:
            reason = decision["skipReason"]
            audit.check("X_DECISIONS", isinstance(reason, str) and bool(reason.strip())
                        and "\n" not in reason and "\r" not in reason, f"{identifier}: missing or multiline skip reason")
        decisions[identifier] = decision

    audit.check("X_BASELINE", set(baseline_manifest.get("catalogs", {})) == set(COUNTS), "Baseline must contain exactly MASTER and MAINSTREAM")
    audit.check("X_ARTIFACTS", set(release_manifest.get("catalogs", {})) == set(COUNTS), "Release must contain exactly MASTER and MAINSTREAM")
    audit.check("X_BASELINE", baseline_manifest.get("sourceMasterSha256") == PROVENANCE, "Baseline source provenance differs")
    report = {"schema": "oz.catalog.role-hints.validation.v1", "status": "FAIL", "files": [],
              "coverage": {}, "roleUsage": {}, "repeatedLists": {}, "referenceExampleDeviations": [],
              "decisionCount": len(decisions), "checks": audit.checks}
    baseline_english = {}
    english_hints = {}
    master_hints = {}
    english_ids = {}

    for catalog in COUNTS:
        baseline_locales = baseline_manifest.get("catalogs", {}).get(catalog, {})
        catalog_release = release_manifest.get("catalogs", {}).get(catalog, {})
        output_locales = catalog_release.get("locales", {})
        audit.check("X_BASELINE", set(baseline_locales) == LOCALES, f"{catalog}: baseline locale set differs from all 18 locales")
        audit.check("X_ARTIFACTS", set(output_locales) == LOCALES, f"{catalog}: release locale set differs from all 18 locales")
        audit.check("X_IDENTITY", catalog_release.get("catalogId") == CATALOG_IDS[catalog], f"{catalog}: wrong catalog ID in manifest")
        audit.check("X_IDENTITY", catalog_release.get("release") == catalog_releases[catalog], f"{catalog}: wrong catalog release in manifest")
        for locale in ["en", *sorted(LOCALES - {"en"})]:
            context = f"{catalog}/{locale}"
            base_entry, output_entry = baseline_locales.get(locale), output_locales.get(locale)
            if not isinstance(base_entry, dict) or not isinstance(output_entry, dict):
                continue
            try:
                baseline_bytes = inside(args.baseline_manifest.parent, base_entry["path"]).read_bytes()
                payload_bytes = inside(args.release_dir, output_entry["fullFile"]).read_bytes()
                packed_bytes = inside(args.release_dir, output_entry["bootstrapFile"]).read_bytes()
                baseline, payload = json.loads(baseline_bytes), json.loads(payload_bytes)
            except (OSError, ValueError, KeyError, TypeError) as exc:
                audit.check("X_ARTIFACTS", False, f"{context}: cannot read artifact: {exc}")
                continue
            audit.check("X_BASELINE", (len(baseline_bytes), sha(baseline_bytes)) == (base_entry.get("bytes"), base_entry.get("sha256")), f"{context}: baseline bytes or SHA-256 mismatch")
            if locale == "en":
                audit.check("X_BASELINE", (len(baseline_bytes), sha(baseline_bytes)) == english_pins[catalog], f"{context}: does not match the task's frozen English baseline")
                baseline_english[catalog] = baseline
            audit.check("X_BASELINE", b'"roleHints":' not in baseline_bytes, f"{context}: baseline unexpectedly already contains roleHints")
            audit.check("X_BASELINE", is_compact(baseline_bytes), f"{context}: baseline is not compact JSON")
            audit.check("X_ARTIFACTS", (len(payload_bytes), sha(payload_bytes)) == (output_entry.get("fullBytes"), output_entry.get("fullSha256")), f"{context}: payload bytes or SHA-256 mismatch")
            audit.check("X_ARTIFACTS", Path(output_entry["fullFile"]).name == f"{locale}.{sha(payload_bytes)}.json", f"{context}: payload filename does not identify its exact digest")
            audit.check("X_ARTIFACTS", (len(packed_bytes), sha(packed_bytes)) == (output_entry.get("bootstrapBytes"), output_entry.get("bootstrapSha256")), f"{context}: gzip bytes or SHA-256 mismatch")
            audit.check("X_ARTIFACTS", Path(output_entry["bootstrapFile"]).name == f"{locale}.{sha(payload_bytes)}.json.gz", f"{context}: gzip filename does not identify decoded payload")
            try:
                unpacked = gzip.decompress(packed_bytes)
                audit.check("X_ARTIFACTS", unpacked == payload_bytes, f"{context}: gzip does not decode to the exact full payload")
            except (OSError, EOFError, ValueError) as exc:
                audit.check("X_ARTIFACTS", False, f"{context}: invalid gzip: {exc}")
            audit.check("X_ARTIFACTS", (output_entry.get("sourceBytes"), output_entry.get("sourceSha256")) == (len(baseline_bytes), sha(baseline_bytes)), f"{context}: release source identity is not the baseline")
            audit.check("X_ARTIFACTS", output_entry.get("sourceUrl") == base_entry.get("sourceUrl"), f"{context}: source URL differs from baseline manifest")
            audit.check("X_FORMAT", is_compact(payload_bytes), f"{context}: payload contains whitespace outside strings")

            if not audit.check("X_IDENTITY", isinstance(payload, dict) and isinstance(baseline, dict), f"{context}: payload root is not an object"):
                continue
            audit.check("X_IDENTITY", list(payload) == list(baseline), f"{context}: top-level keys or their order changed")
            audit.check("X_IDENTITY", payload.get("version") == baseline.get("version") == SCHEMA, f"{context}: payload schema changed")
            audit.check("X_IDENTITY", payload.get("masterSha256") == baseline.get("masterSha256") == PROVENANCE, f"{context}: master provenance changed")
            audit.check("X_IDENTITY", payload.get("locale") == baseline.get("locale") == locale, f"{context}: payload locale differs")
            audit.check("X_IDENTITY", {k: v for k, v in payload.items() if k != "items"} == {k: v for k, v in baseline.items() if k != "items"}, f"{context}: top-level values changed")
            audit.check("C7", payload.get("l1") == baseline.get("l1"), f"{context}: l1 changed")
            items, baseline_items = payload.get("items"), baseline.get("items")
            if not audit.check("C6", isinstance(items, list) and isinstance(baseline_items, list), f"{context}: items is not an array"):
                continue
            audit.check("C6", len(items) == len(baseline_items) == COUNTS[catalog], f"{context}: record count changed")
            ids = [item.get("id") for item in items if isinstance(item, dict)]
            baseline_ids = [item.get("id") for item in baseline_items if isinstance(item, dict)]
            audit.check("X_IDENTITY", len(ids) == len(items) and all(isinstance(i, str) for i in ids) and len(set(ids)) == COUNTS[catalog], f"{context}: invalid or duplicate record IDs")
            audit.check("C6", ids == baseline_ids, f"{context}: record IDs or their order changed")
            if locale == "en":
                english_ids[catalog] = ids
            audit.check("X_IDENTITY", ids == english_ids.get(catalog), f"{context}: locale record order differs from English")
            if catalog == "MAINSTREAM":
                audit.check("X_IDENTITY", sha(compact_bytes(sorted(ids))) == ELIGIBLE_IDS_SHA256, f"{context}: frozen eligible ID digest changed")

            hints = {}
            for position, (item, old_item) in enumerate(zip(items, baseline_items)):
                if not isinstance(item, dict) or not isinstance(old_item, dict):
                    audit.check("C6", False, f"{context}/record {position}: not an object")
                    continue
                identifier = item.get("id")
                label = f"{context}/{identifier}"
                stripped = {key: value for key, value in item.items() if key != "roleHints"}
                audit.check("C6", list(stripped.items()) == list(old_item.items()), f"{label}: existing keys, values or key order changed")
                has_hints = "roleHints" in item
                if has_hints:
                    roles = item["roleHints"]
                    hints[identifier] = roles
                    shape_ok = isinstance(roles, list) and 1 <= len(roles) <= max_hints and all(isinstance(r, str) for r in roles)
                    audit.check("C1", shape_ok, f"{label}: roleHints is not an array of 1–{max_hints} strings")
                    audit.check("C2", isinstance(roles, list) and all(isinstance(r, str) and r in allowed_roles for r in roles), f"{label}: unknown Role ID")
                    audit.check("C3", shape_ok and len(set(roles)) == len(roles), f"{label}: duplicate Role IDs")
                    audit.check("X_FORMAT", list(item)[-1] == "roleHints", f"{label}: roleHints is not the last key")
                audit.check("C4", not (old_item.get("disposition") in ("STRUCTURE", "CONTEXT") and has_hints), f"{label}: excluded entry has hints")
                decision = decisions.get(identifier, {})
                required = old_item.get("disposition") == "BROWSE" or "disposition" not in old_item
                skip_reason = decision.get("skipReason")
                if required:
                    audit.check("C5", has_hints or isinstance(skip_reason, str) and bool(skip_reason.strip()), f"{label}: mandatory entry is unreviewed")
                if class_of(old_item) != CLASSES[3]:
                    audit.check("X_DECISIONS", bool(decision), f"{label}: eligible entry lacks a decision")
                    audit.check("X_DECISIONS", (has_hints and decision.get("roleHints") == item.get("roleHints") and "skipReason" not in decision) or (not has_hints and isinstance(skip_reason, str) and bool(skip_reason.strip()) and "roleHints" not in decision), f"{label}: manufactured hint/absence differs from its decision")

            restored_bytes, removed = APPENDED_HINT.subn(b"", payload_bytes)
            audit.check("C6", removed == len(hints) and restored_bytes == baseline_bytes, f"{context}: removing only the appended hints does not reconstruct the exact original bytes")
            if locale == "en":
                english_hints[catalog] = hints
            audit.check("C9", hints == english_hints.get(catalog), f"{context}: hint values, order or absence differ across locales")
            if catalog == "MASTER":
                master_hints[locale] = hints
            else:
                source_hints = master_hints.get(locale)
                audit.check("C8", source_hints is not None and set(ids).issubset(set(english_ids.get("MASTER", []))), f"{context}: MAINSTREAM IDs are not a MASTER subset")
                if source_hints is not None:
                    for identifier in ids:
                        audit.check("C8", (identifier in hints) == (identifier in source_hints) and hints.get(identifier) == source_hints.get(identifier), f"{context}/{identifier}: MAINSTREAM hint differs from MASTER")
            id_set = set(ids)
            for identifier, expected in EXAMPLES.items():
                if catalog == "MASTER":
                    audit.check("C10", identifier in id_set, f"{context}/{identifier}: reference example missing")
                if identifier not in id_set:
                    continue
                actual = hints.get(identifier)
                deviation = next((row for row in release_manifest.get("referenceExampleDeviations", []) if isinstance(row, dict) and row.get("id") == identifier and row.get("expected") == expected and row.get("actual") == actual and isinstance(row.get("reason"), str) and row["reason"].strip()), None)
                audit.check("C10", actual == expected or (reference_prefix and expected and actual and actual[:len(expected)] == expected) or deviation is not None, f"{context}/{identifier}: unexplained reference-example difference")
                if actual != expected and deviation and locale == "en":
                    report["referenceExampleDeviations"].append({"catalog": catalog, "id": identifier, "expected": expected, "actual": actual, "reason": deviation.get("reason") if deviation else None})
            report["files"].append({"catalog": catalog, "locale": locale, "records": len(items), "hinted": len(hints), "bytes": len(payload_bytes), "sha256": sha(payload_bytes), "baselineBytesRecoveredExactly": restored_bytes == baseline_bytes})

    if "MASTER" in baseline_english:
        eligible = {item["id"] for item in baseline_english["MASTER"]["items"] if class_of(item) != CLASSES[3]}
        audit.check("X_DECISIONS", set(decisions) == eligible and len(eligible) == 5276, "Decision IDs are not exactly the 5,276 eligible MASTER IDs")
    audit.check("X_ARTIFACTS", len(report["files"]) == 36, "Exactly 36 locale payloads must be verified")
    audit.check("C8", set(english_ids.get("MAINSTREAM", [])).issubset(english_ids.get("MASTER", [])) and len(set(english_ids.get("MASTER", [])) - set(english_ids.get("MAINSTREAM", []))) == 599, "MASTER-minus-MAINSTREAM identity difference is not 599")

    for catalog, source in baseline_english.items():
        hints = english_hints.get(catalog, {})
        coverage, repetitions = {}, {}
        usage = {role: {"total": 0, "first": 0} for role in allowed_roles}
        for roles in hints.values():
            if not valid_hints(roles, allowed_roles, max_hints):
                continue
            for role in roles:
                usage[role]["total"] += 1
            usage[roles[0]]["first"] += 1
        for class_name in CLASSES:
            class_items = [item for item in source["items"] if class_of(item) == class_name]
            hinted = sum(item["id"] in hints for item in class_items)
            skipped = sum(item["id"] not in hints and "skipReason" in decisions.get(item["id"], {}) for item in class_items)
            coverage[class_name] = {"total": len(class_items), "hinted": hinted, "skipped": skipped, "notReviewed": len(class_items) - hinted - skipped}
            combos = collections.Counter(tuple(hints[item["id"]]) for item in class_items if item["id"] in hints and valid_hints(hints[item["id"]], allowed_roles, max_hints))
            repeated = []
            for roles, count in combos.most_common():
                over_half = count * 2 > len(class_items)
                explanation = next((row.get("reason") for row in release_manifest.get("repetitionExplanations", []) if isinstance(row, dict) and row.get("catalog") == catalog and row.get("class") == class_name and row.get("roleHints") == list(roles) and isinstance(row.get("reason"), str) and row["reason"].strip()), None)
                if over_half:
                    audit.check("C11", explanation is not None, f"{catalog}/{class_name}: {list(roles)} occurs {count}/{len(class_items)} without explanation")
                repeated.append({"roleHints": list(roles), "count": count, "classTotal": len(class_items), "overHalf": over_half, **({"explanation": explanation} if over_half else {})})
            audit.check("C11", True, f"{catalog}/{class_name}: frequency analysis completed")
            repetitions[class_name] = {"distinctLists": len(combos), "lists": repeated}
        audit.check("X_BASELINE", tuple(coverage[c]["total"] for c in CLASSES) == CLASS_COUNTS[catalog], f"{catalog}: class counts differ from the supplied baseline")
        report["coverage"][catalog] = coverage
        report["roleUsage"][catalog] = usage
        report["repeatedLists"][catalog] = repetitions
    report["status"] = "PASS" if audit.finish() else "FAIL"
    report["errorCount"] = sum(value["failures"] for value in audit.checks.values())
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--baseline-manifest", required=True, type=Path)
    parser.add_argument("--release-dir", required=True, type=Path)
    parser.add_argument("--decisions", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    try:
        report = validate(args)
    except (OSError, ValueError, TypeError, KeyError, AttributeError) as exc:
        report = {"schema": "oz.catalog.role-hints.validation.v1", "status": "FAIL", "fatalError": str(exc)}
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": report["status"], "files": len(report.get("files", [])), "errors": report.get("errorCount", report.get("fatalError")), "output": str(args.output)}))
    return 0 if report["status"] == "PASS" else 1


if __name__ == "__main__":
    sys.exit(main())
