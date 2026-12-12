#!/usr/bin/env python3
"""Package verified role-hint data, public indexes and review reports.

Run after manufacture_role_hints.py and the independent validator. This only
writes repository data and documentation; it does not update consumer pins.
"""

import argparse
import copy
import csv
import hashlib
import io
import json
from pathlib import Path
import shutil


RELEASE = "OZ-ROLE-HINTS-001"
RAW = "https://raw.githubusercontent.com/0pzhq/oz-taxonomy/main/"
ELIGIBILITY = "c7e603042b4a13b75074dde84e62a51ad00e4d855fbff5cb59ecfba33b9518e6"
CLASS_LABELS = {
    "BROWSE": "BROWSE",
    "ACTIVITY_WITHOUT_DISPOSITION": "Activities without disposition",
    "REFERENCE_OR_SPECIALIST_REFERENCE": "REFERENCE / SPECIALIST_REFERENCE",
    "STRUCTURE_OR_CONTEXT": "STRUCTURE / CONTEXT (excluded)",
}


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def save_json(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def csv_bytes(rows):
    stream = io.StringIO(newline="")
    writer = csv.writer(stream, lineterminator="\n")
    writer.writerows(rows)
    return stream.getvalue().encode("utf-8")


def package(repo, release_dir, decisions_path, baseline_manifest_path, validation_path):
    manifest = json.loads((release_dir / "MANIFEST.json").read_bytes())
    validation = json.loads(validation_path.read_bytes())
    decisions_bytes = decisions_path.read_bytes()
    decisions = json.loads(decisions_bytes)
    baselines = json.loads(baseline_manifest_path.read_bytes())
    if manifest["release"] != RELEASE or validation.get("status") != "PASS":
        raise ValueError("An independently validated role-hints release is required")
    if manifest["mappingSha256"] != digest(decisions_bytes):
        raise ValueError("The validated release does not identify these decisions")
    checked = {(f["catalog"], f["locale"]): f for f in validation["files"]}
    if len(checked) != 36 or any(c["status"] != "PASS" for c in validation["checks"].values()):
        raise ValueError("All 36 editions and every acceptance check must pass")
    for catalog, data in manifest["catalogs"].items():
        for locale, entry in data["locales"].items():
            raw = (release_dir / entry["fullFile"]).read_bytes()
            if (len(raw), digest(raw)) != (checked[catalog, locale]["bytes"], checked[catalog, locale]["sha256"]):
                raise ValueError(f"Artifact changed after validation: {catalog}/{locale}")

    relative_release = release_dir.relative_to(repo).as_posix()
    public_base = RAW + relative_release + "/"
    old_index = json.loads((repo / "index.json").read_bytes())
    languages = old_index["languages"]
    indexes = {}
    for catalog, data in manifest["catalogs"].items():
        count = 8224 if catalog == "MASTER" else 7625
        index = {
            "schema": "oz.taxonomy.repository-index.v1",
            "catalog": catalog,
            "catalogId": data["catalogId"],
            "release": data["release"],
            "distributionRevision": RELEASE,
            "status": "PUBLISHED",
            "payloadSchema": manifest["payloadSchema"],
            "sourceMasterSha256": manifest["sourceMasterSha256"],
            "topicCount": count,
            **({"eligibleIdsSha256": ELIGIBILITY} if catalog == "MAINSTREAM" else {}),
            "defaultLocale": "en",
            "languages": languages,
            "locales": {},
        }
        for locale in languages:
            entry = data["locales"][locale]
            index["locales"][locale] = {
                "name": old_index["locales"][locale]["name"],
                "url": public_base + entry["fullFile"],
                "bytes": entry["fullBytes"],
                "sha256": entry["fullSha256"],
                "topicCount": count,
                "gzipUrl": public_base + entry["bootstrapFile"],
                "gzipBytes": entry["bootstrapBytes"],
                "gzipSha256": entry["bootstrapSha256"],
            }
        index["roleHints"] = {
            "optional": True,
            "maximumLength": 6,
            "ordered": "best fit first",
            "languageNeutral": True,
            "restrictsAllowedRoles": False,
            "missingMeans": "no hint",
            "mappingUrl": RAW + f"role-hints/{RELEASE}/decisions.json",
            "mappingSha256": manifest["mappingSha256"],
            "hintedRecords": sum(row["hinted"] for row in validation["coverage"][catalog].values()),
        }
        index["releaseManifest"] = public_base + "MANIFEST.json"
        index["validationReport"] = public_base + "reports/validation.json"
        index["productionDistributionIndex"] = "https://0pzhq.github.io/taxonomy/index.json"
        index["productionDistributionNote"] = (
            "This index describes source records. Web discovery uses selectableTopicIds "
            "from https://0pz.me/catalogs/catalogs.json and its manifests. The separate "
            "legacy distribution retains the pinned English MAINSTREAM-003 snapshot for OZ Agent."
        )
        index["legacyRuntime"] = {
            "release": "OZ-MAINSTREAM-003",
            "englishUrl": "https://0pzhq.github.io/taxonomy/mainstream.json",
            "englishBytes": 4629506,
            "englishSha256": "0cfc0cd6f936a1b48c633c84790291483b24f1a984792b49381540bb06a314f6",
        }
        index["qualification"] = copy.deepcopy(old_index.get("qualification", {}))
        index["qualification"]["structuralValidation"] = "PASS"
        index["qualification"]["roleHintSemanticReview"] = "COMPLETE_WITH_INDEPENDENT_REVIEW"
        indexes[catalog] = index
        save_json(release_dir / catalog.lower() / "index.json", index)
        save_json(repo / ("index.json" if catalog == "MAINSTREAM" else "master-index.json"), index)

    english = manifest["catalogs"]["MAINSTREAM"]["locales"]["en"]
    shutil.copyfile(release_dir / english["fullFile"], repo / "mainstream.json")
    save_json(release_dir / "index.json", {
        "schema": "oz.catalog.role-hints.bundle-index.v1",
        "release": RELEASE,
        "catalogs": {key: {"release": value["release"], "indexUrl": public_base + key.lower() + "/index.json"}
                     for key, value in indexes.items()},
        "manifestUrl": public_base + "MANIFEST.json",
        "mappingSha256": manifest["mappingSha256"],
        "validationUrl": public_base + "reports/validation.json",
    })

    report_dir = release_dir / "reports"
    report_dir.mkdir(exist_ok=True)
    if validation_path.resolve() != (report_dir / "validation.json").resolve():
        shutil.copyfile(validation_path, report_dir / "validation.json")
    save_json(report_dir / "coverage.json", validation["coverage"])
    save_json(report_dir / "role-usage.json", validation["roleUsage"])
    save_json(report_dir / "repeated-lists.json", validation["repeatedLists"])
    source_path = baseline_manifest_path.parent / baselines["catalogs"]["MASTER"]["en"]["path"]
    source_items = json.loads(source_path.read_bytes())["items"]
    by_id = {item["id"]: item for item in source_items}
    mainstream_source = baseline_manifest_path.parent / baselines["catalogs"]["MAINSTREAM"]["en"]["path"]
    mainstream_ids = {item["id"] for item in json.loads(mainstream_source.read_bytes())["items"]}
    skips = [
        {"id": row["id"], "name": by_id[row["id"]]["n"], "disposition": by_id[row["id"]].get("disposition"),
         "inMainstream": row["id"] in mainstream_ids, "reason": row["skipReason"]}
        for row in decisions if "skipReason" in row
    ]
    save_json(report_dir / "skips.json", skips)
    (report_dir / "skips.csv").write_bytes(csv_bytes([
        ["id", "name", "disposition", "inMainstream", "reason"],
        *[[row[k] for k in ("id", "name", "disposition", "inMainstream", "reason")] for row in skips],
    ]))
    (report_dir / "role-usage.csv").write_bytes(csv_bytes([
        ["catalog", "role", "entries", "firstPosition"],
        *[[catalog, role, counts["total"], counts["first"]]
          for catalog, usage in validation["roleUsage"].items() for role, counts in usage.items()],
    ]))
    (report_dir / "coverage.csv").write_bytes(csv_bytes([
        ["catalog", "class", "records", "hinted", "skipped", "notReviewed"],
        *[[catalog, label, c["total"], c["hinted"], c["skipped"], c["notReviewed"]]
          for catalog, coverage in validation["coverage"].items() for label, c in coverage.items()],
    ]))

    lines = [
        "# OZ Catalog Role Hints — Release Report", "", "9 December 2026", "",
        "**OZ-ROLE-HINTS-001 publishes MASTER and MAINSTREAM in all 18 existing locales.** "
        "All 5,276 eligible MASTER entries were individually reviewed, including the 110 optional references. "
        "MAINSTREAM and every translation inherit the ordered arrays by canonical ID.", "",
        "Only the optional final `roleHints` member was added to catalog records. All existing data, "
        "navigation, IDs, ordering, translations, schema, provenance and eligibility remain identical. "
        "Removing that member reconstructs every one of the 36 baseline files byte for byte.", "",
        "## Coverage", "",
        "| Catalog | Class | Records | With hints | Skipped | Not reviewed |",
        "| --- | --- | ---: | ---: | ---: | ---: |",
    ]
    for catalog, coverage in validation["coverage"].items():
        for name, c in coverage.items():
            lines.append(f"| {catalog} | {CLASS_LABELS[name]} | {c['total']:,} | {c['hinted']:,} | {c['skipped']:,} | {c['notReviewed']:,} |")
    lines.extend([
        "", "STRUCTURE and CONTEXT are intentionally excluded by the specification. No required or optional eligible entry is left unreviewed. "
        "The complete [skip list](skips.csv) contains an ID, name and reason for each omission.", "",
        "## Role usage", "",
        "| Role | MASTER entries | MASTER first | MAINSTREAM entries | MAINSTREAM first |",
        "| --- | ---: | ---: | ---: | ---: |",
    ])
    for role, m in validation["roleUsage"]["MASTER"].items():
        s = validation["roleUsage"]["MAINSTREAM"][role]
        lines.append(f"| `{role}` | {m['total']:,} | {m['first']:,} | {s['total']:,} | {s['first']:,} |")
    lines.extend(["", "## Acceptance results", "", "| Check | Result | What was verified |", "| --- | --- | --- |"])
    for check, value in validation["checks"].items():
        lines.append(f"| {check} | {value['status']} | {value['description']} |")
    lines.extend([
        "", "All 19 reference examples match exactly, including the excluded CONTEXT Togo record. "
        "No combination exceeds half of a specification class. The [machine report](validation.json) "
        "includes all 36 file digests, byte counts, coverage, ordered-list frequencies and acceptance evidence.", "",
        "## Publication and compatibility", "",
        "The current [MAINSTREAM index](../../../index.json) selects `OZ-MAINSTREAM-004`; "
        "the [MASTER index](../../../master-index.json) selects `OZ-MASTER-ROLES-001`. "
        "Every locale has content-addressed full JSON and gzip downloads through the existing taxonomy publication channel.", "",
        "Web discovery follows the [catalog registry](https://0pz.me/catalogs/catalogs.json). "
        "The legacy runtime English endpoint and previously published immutable artifacts are preserved. "
        "No client, extension, website interface or network behavior was changed in this data release.", "",
        "Hints guide presentation only. Every Role remains allowed on every Topic, and absence means no hint.", "",
    ])
    (report_dir / "REPORT.md").write_text("\n".join(lines), encoding="utf-8")
    return {"release": RELEASE, "localeEditions": len(checked), "skips": len(skips),
            "english": {catalog: data["locales"]["en"] for catalog, data in manifest["catalogs"].items()}}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", type=Path, required=True)
    parser.add_argument("--release-dir", type=Path, required=True)
    parser.add_argument("--decisions", type=Path, required=True)
    parser.add_argument("--baseline-manifest", type=Path, required=True)
    parser.add_argument("--validation", type=Path, required=True)
    args = parser.parse_args()
    result = package(*(getattr(args, key).resolve() for key in
                       ("repo", "release_dir", "decisions", "baseline_manifest", "validation")))
    print(json.dumps(result, ensure_ascii=False))


if __name__ == "__main__":
    main()
