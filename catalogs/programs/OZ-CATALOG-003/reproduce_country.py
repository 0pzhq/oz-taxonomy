#!/usr/bin/env python3
"""Reproduce one country through the existing regional catalog factory.

Example, from the repository root:
    python3 catalogs/programs/OZ-CATALOG-003/reproduce_country.py IL \
        --output-dir /tmp/oz-il --include-candidates

The output contains country-only public/full resources, a registry entry for
review, the manufacturing report and ARTIFACTS.json. It is not a replacement
catalog registry or a production deployment. All source inputs are read from
the supplied pinned repository; no network access or new catalog format is used.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys
import tempfile


ROOT = Path(__file__).resolve().parents[3]
sys.dont_write_bytecode = True


def reproduce(repo: Path, country: str, output: Path, *, include_candidates: bool = False,
              release_config: Path | None = None) -> dict:
    repo = repo.resolve(strict=True)
    output = output.resolve()
    config_path = (release_config or repo / "catalogs/release.json").resolve(strict=True)
    sys.path.insert(0, str(repo / "tools"))
    from manufacture_catalogs import digest, pretty, read_sources, require, strict_json
    from manufacture_regions import manufacture_regions

    country = country.upper()
    require(len(country) == 2 and country.isascii() and country.isalpha(), "Use an ISO country code")
    require(not output.exists() or (output.is_dir() and not any(output.iterdir())),
            "Use an empty country artifact output directory")
    matches = []
    for source_path in sorted((repo / "catalogs/sources").glob("*.json")):
        raw = source_path.read_bytes()
        data = strict_json(raw)
        if data.get("countryCodes") == [country]:
            matches.append((source_path, raw, data))
    require(len(matches) == 1, f"Expected exactly one authoring source for {country}")
    source_path, source_raw, data = matches[0]
    if data.get("releaseStatus") != "RELEASE_QUALIFIED":
        require(include_candidates,
                "This source remains a review candidate; pass --include-candidates to reproduce it")
    config_raw = config_path.read_bytes()
    config = strict_json(config_raw)
    governance_path = repo / "catalogs/governance/canonical-additions.json"
    governance_raw = governance_path.read_bytes()
    master_editions, _, _, source_manifest_sha = read_sources(repo)
    relative_source = source_path.relative_to(repo)

    # The relative source path is deliberately identical to the authoritative
    # repository path, so the existing factory emits the original provenance URL.
    with tempfile.TemporaryDirectory(prefix=f"oz-country-{country.lower()}-") as temporary:
        authoring = Path(temporary)
        staged_source = authoring / relative_source
        staged_source.parent.mkdir(parents=True)
        staged_source.write_bytes(source_raw)
        staged_governance = authoring / governance_path.relative_to(repo)
        staged_governance.parent.mkdir(parents=True)
        staged_governance.write_bytes(governance_raw)
        manufactured = list(manufacture_regions(authoring, output, config,
                                                master_editions["MASTER"], include_candidates))
    require(len(manufactured) == 1 and manufactured[0][0] is not None,
            "The selected country was not manufactured")
    entry, manufacturing = manufactured[0]
    manifest_path = output / "public" / entry["manifest"]["path"].lstrip("/")
    manifest = strict_json(manifest_path.read_bytes())
    expected_provenance = "https://github.com/0pzhq/oz-taxonomy/blob/main/" + relative_source.as_posix()
    require(manifest["source"]["provenance"] == expected_provenance,
            "Country reproduction changed source provenance")
    require(manifest["source"]["sha256"] == digest(source_raw), "Country source digest changed")
    publication_kind = ("production" if data["releaseStatus"] == "RELEASE_QUALIFIED"
                        else "review-candidate")
    factory_files = ["tools/manufacture_catalogs.py", "tools/manufacture_regions.py",
                     "catalogs/programs/OZ-CATALOG-003/reproduce_country.py"]
    report = {
        "program": "OZ-CATALOG-003", "artifactKind": "single-country-reproduction",
        "publicationKind": publication_kind, "country": country,
        "catalogId": entry["id"], "release": entry["release"],
        "sourcePath": relative_source.as_posix(), "sourceSha256": digest(source_raw),
        "governanceSha256": digest(governance_raw), "releaseConfigSha256": digest(config_raw),
        "masterSourceManifestSha256": source_manifest_sha,
        "taxonomySourceRevision": config["sourceRevision"],
        "factoryFiles": [{"path": path, "sha256": digest((repo / path).read_bytes())}
                         for path in factory_files],
        "registryIntegration": "registry-entry.json is an entry, not a replacement combined registry",
        "manufacturing": manufacturing,
    }
    (output / "registry-entry.json").write_bytes(pretty(entry))
    (output / "manufacturing.json").write_bytes(pretty(report))
    files = [{"path": path.relative_to(output).as_posix(), "bytes": path.stat().st_size,
              "sha256": digest(path.read_bytes())}
             for path in sorted(output.rglob("*")) if path.is_file()]
    inventory = {
        "program": "OZ-CATALOG-003", "artifactKind": "single-country-reproduction",
        "publicationKind": publication_kind, "country": country, "catalogId": entry["id"],
        "release": entry["release"], "fileCount": len(files),
        "bytes": sum(item["bytes"] for item in files), "inventoryExcludes": ["ARTIFACTS.json"],
        "files": files,
    }
    (output / "ARTIFACTS.json").write_bytes(pretty(inventory))
    return inventory


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("country", help="ISO country code, for example IL or KR")
    parser.add_argument("--repo", type=Path, default=ROOT)
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--release-config", type=Path)
    parser.add_argument("--include-candidates", action="store_true",
                        help="Explicitly reproduce an unapproved review candidate")
    args = parser.parse_args()
    try:
        result = reproduce(args.repo, args.country, args.output_dir,
                           include_candidates=args.include_candidates,
                           release_config=args.release_config)
    except (OSError, ValueError, KeyError) as error:
        parser.exit(1, f"Country reproduction failed: {error}\n")
    print(json.dumps({key: result[key] for key in
                      ("country", "catalogId", "release", "publicationKind", "fileCount", "bytes")},
                     ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
