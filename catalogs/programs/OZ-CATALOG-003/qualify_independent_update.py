#!/usr/bin/env python3
"""Exercise twelve independent country updates using the existing factory.

Run from an unchanged authoring snapshot:
    python3 catalogs/programs/OZ-CATALOG-003/qualify_independent_update.py

All mutations occur in a temporary authoring root. For each country, the probe
changes its release, publication time and one English description, while also
advancing program-level release metadata. It verifies that the other eleven
registry entries stay identical, the target English payload changes, and every
previous immutable resource remains byte-identical. A nonzero exit and FAIL
report result if an invariant fails or the real source snapshot changes mid-run.
"""
from __future__ import annotations

import argparse
from datetime import datetime, timedelta
import json
from pathlib import Path
import sys
import tempfile
import traceback


ROOT = Path(__file__).resolve().parents[3]
COUNTRIES = {"AR", "BR", "CO", "DE", "FR", "IL", "IN", "IT", "JP", "KR", "MX", "PE"}
sys.dont_write_bytecode = True


def later(value: str, days: int) -> str:
    return (datetime.fromisoformat(value.replace("Z", "+00:00")) + timedelta(days=days)).isoformat().replace("+00:00", "Z")


def qualify(repo: Path, report: dict) -> None:
    repo = repo.resolve(strict=True)
    sys.path.insert(0, str(repo / "tools"))
    from manufacture_catalogs import digest, local_url, pretty, read_sources, require, strict_json
    from manufacture_regions import manufacture_regions

    config_path = repo / "catalogs/release.json"
    config_raw = config_path.read_bytes()
    config = strict_json(config_raw)
    governance_path = repo / "catalogs/governance/canonical-additions.json"
    governance_raw = governance_path.read_bytes()
    sources = []
    for source_path in sorted((repo / "catalogs/sources").glob("*.json")):
        raw = source_path.read_bytes()
        data = strict_json(raw)
        require(len(data["countryCodes"]) == 1, "Expected single-country source")
        sources.append((source_path, raw, data))
    require(len(sources) == 12 and {data["countryCodes"][0] for _, _, data in sources} == COUNTRIES,
            "This qualification requires exactly the twelve OZ-CATALOG-003 countries")
    for _, _, data in sources:
        require(data.get("release") and data.get("publishedAt"),
                "Every country must explicitly own its release and publication time")
        require(data["items"], "Cannot exercise a payload update in an empty country")

    source_paths = [config_path, governance_path, *[path for path, _, _ in sources]]
    factory_paths = [repo / "tools/manufacture_catalogs.py", repo / "tools/manufacture_regions.py",
                     repo / "catalogs/programs/OZ-CATALOG-003/qualify_independent_update.py"]
    indexes = [repo / "master-index.json", repo / "index.json"]
    initial_files = {path: path.read_bytes() for path in source_paths + factory_paths + indexes}
    # Use the captured source bytes below, and reject changes to the authoritative
    # input snapshot during this qualification instead of mixing source revisions.
    require(initial_files[config_path] == config_raw and initial_files[governance_path] == governance_raw,
            "Authoring snapshot changed while it was being captured")
    require(all(initial_files[path] == raw for path, raw, _ in sources),
            "Country source changed while it was being captured")
    master_editions, _, source_manifest, source_manifest_sha = read_sources(repo)
    manifest_path = local_url(repo, strict_json(initial_files[indexes[0]])["releaseManifest"])
    initial_files[manifest_path] = manifest_path.read_bytes()
    require(digest(initial_files[manifest_path]) == source_manifest_sha,
            "MASTER source manifest changed while it was being read")
    # The approved source manifest pins every full and compressed source payload;
    # read_sources has just verified those bytes against it.
    report.update({
        "taxonomySourceRevision": config["sourceRevision"], "programRelease": config["release"],
        "sourceRelease": source_manifest["release"], "sourceManifestSha256": source_manifest_sha,
        "inputFiles": [{"path": path.relative_to(repo).as_posix(), "bytes": len(raw),
                        "sha256": digest(raw)}
                       for path, raw in sorted(initial_files.items())],
        "baselineCountryCount": 12,
    })

    def immutable_files(output: Path) -> dict:
        result = {}
        for path in sorted(output.rglob("*")):
            if not path.is_file():
                continue
            relative = path.relative_to(output).as_posix()
            if relative.endswith("/manifest.json") and "/releases/" not in relative:
                continue
            result[relative] = {"bytes": path.stat().st_size, "sha256": digest(path.read_bytes())}
        return result

    def manufacture(authoring: Path, output: Path, release_config: dict) -> dict:
        entries = [entry for entry, _ in manufacture_regions(authoring, output, release_config,
                                                             master_editions["MASTER"], True)]
        require(len(entries) == 12 and all(entry is not None for entry in entries),
                "A country disappeared during independent manufacturing")
        by_id = {entry["id"]: entry for entry in entries}
        require(len(by_id) == 12, "Duplicate country identity")
        return by_id

    def manifest(output: Path, entry: dict) -> dict:
        path = output / "public" / entry["manifest"]["path"].lstrip("/")
        raw = path.read_bytes()
        require(digest(raw) == entry["manifest"]["sha256"], "Manifest reference integrity failed")
        return strict_json(raw)

    with tempfile.TemporaryDirectory(prefix="oz-independent-country-update-") as temporary:
        base = Path(temporary)
        authoring, output = base / "authoring", base / "output"
        for path in [governance_path, *[path for path, _, _ in sources]]:
            staged = authoring / path.relative_to(repo)
            staged.parent.mkdir(parents=True, exist_ok=True)
            staged.write_bytes(initial_files[path])
        previous = manufacture(authoring, output, config)
        report["baselineEntries"] = [{"country": entry["countries"][0], "catalogId": entry["id"],
                                     "release": entry["release"], "manifest": entry["manifest"]}
                                    for entry in sorted(previous.values(), key=lambda entry: entry["id"])]
        before_immutable = immutable_files(output)
        report["baselineImmutableFiles"] = len(before_immutable)
        for step, (source_path, _, original_data) in enumerate(sources, 1):
            country = original_data["countryCodes"][0]
            target = original_data["catalogId"]
            staged = authoring / source_path.relative_to(repo)
            data = strict_json(staged.read_bytes())
            original_source_sha = digest(staged.read_bytes())
            original_description = data["items"][0]["localized"]["en"]["description"]
            data["release"] += "-independent-update-probe"
            data["publishedAt"] = later(data["publishedAt"], step)
            data["items"][0]["localized"]["en"]["description"] = (
                original_description + f" Independent update qualification probe for {country}.")
            staged.write_bytes(pretty(data))
            next_config = {**config, "release": config["release"] + f"-program-probe-{step}",
                           "publishedAt": later(config["publishedAt"], step)}
            old_manifest = manifest(output, previous[target])
            current = manufacture(authoring, output, next_config)
            require(current.keys() == previous.keys(), "Independent edit changed catalog identities")
            unaffected = sorted(key for key in previous if key != target)
            require(len(unaffected) == 11 and all(previous[key] == current[key] for key in unaffected),
                    f"{country}: another country's registry entry changed")
            require(current[target]["release"] == data["release"] != previous[target]["release"],
                    f"{country}: target release did not change independently")
            require(current[target]["manifest"] != previous[target]["manifest"],
                    f"{country}: target manifest did not change")
            new_manifest = manifest(output, current[target])
            require(new_manifest["publishedAt"] == data["publishedAt"] != old_manifest["publishedAt"],
                    f"{country}: target publication time did not change independently")
            require(new_manifest["source"]["provenance"] == old_manifest["source"]["provenance"],
                    f"{country}: source provenance changed")
            require(new_manifest["selectableIdsSha256"] == old_manifest["selectableIdsSha256"],
                    f"{country}: a description-only edit changed selectable identities")
            require(new_manifest["locales"].keys() == old_manifest["locales"].keys(),
                    f"{country}: a description-only edit changed locale inventory")
            changed_locales = [locale for locale in new_manifest["locales"]
                               if new_manifest["locales"][locale]["decodedSha256"]
                               != old_manifest["locales"][locale]["decodedSha256"]]
            require(changed_locales == ["en"], f"{country}: expected exactly the edited English payload to change")
            after_immutable = immutable_files(output)
            require(all(after_immutable.get(path) == descriptor for path, descriptor in before_immutable.items()),
                    f"{country}: an earlier immutable resource disappeared or changed")
            result = {
                "country": country, "catalogId": target, "status": "PASS",
                "previousRelease": previous[target]["release"], "updatedRelease": current[target]["release"],
                "sourceSha256Before": original_source_sha, "sourceSha256After": digest(staged.read_bytes()),
                "manifestSha256Before": previous[target]["manifest"]["sha256"],
                "manifestSha256After": current[target]["manifest"]["sha256"],
                "changedPayloadLocales": changed_locales,
                "englishPayloadSha256Before": old_manifest["locales"]["en"]["decodedSha256"],
                "englishPayloadSha256After": new_manifest["locales"]["en"]["decodedSha256"],
                "unchangedOtherCatalogIds": unaffected, "unchangedOtherCountryCount": len(unaffected),
                "priorImmutableFilesVerified": len(before_immutable),
                "newImmutableFiles": len(after_immutable) - len(before_immutable),
                "priorImmutableFilesPreserved": True, "sourceProvenancePreserved": True,
                "selectableIdentitiesPreserved": True,
            }
            report["countries"].append(result)
            print(json.dumps({"country": country, "status": "PASS", "otherCountriesUnchanged": 11,
                              "priorImmutableFilesVerified": len(before_immutable)}), flush=True)
            previous, before_immutable = current, after_immutable
        report["finalImmutableFiles"] = len(before_immutable)

    changed_inputs = [path.relative_to(repo).as_posix() for path, raw in initial_files.items()
                      if not path.is_file() or path.read_bytes() != raw]
    require(not changed_inputs, "Authoritative input snapshot changed during qualification: " + ", ".join(changed_inputs))
    report.update({"status": "PASS", "countryUpdatesVerified": len(report["countries"]),
                   "unchangedCountryComparisons": sum(item["unchangedOtherCountryCount"] for item in report["countries"]),
                   "immutablePreservationComparisons": sum(item["priorImmutableFilesVerified"] for item in report["countries"]),
                   "authoritativeInputsUnchanged": True})


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--repo", type=Path, default=ROOT)
    parser.add_argument("--report", type=Path,
                        help="Default: <repo>/catalogs/programs/OZ-CATALOG-003/reports/independent-country-update.json")
    args = parser.parse_args()
    report_path = args.report or args.repo / "catalogs/programs/OZ-CATALOG-003/reports/independent-country-update.json"
    report = {
        "program": "OZ-CATALOG-003", "qualification": "independent-country-updates",
        "status": "RUNNING", "countries": [],
        "scope": "Regional factory only; temporary source edits, no production or browser actions.",
        "mutation": "Each country release, publication time and one English description; program release metadata also advances.",
    }
    try:
        qualify(args.repo, report)
    except Exception as error:
        report.update({"status": "FAIL", "error": str(error), "traceback": traceback.format_exc()})
    report_path.parent.mkdir(parents=True, exist_ok=True)
    report_path.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": report["status"], "countryUpdatesVerified": len(report["countries"]),
                      "report": str(report_path.resolve())}), flush=True)
    return 0 if report["status"] == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
