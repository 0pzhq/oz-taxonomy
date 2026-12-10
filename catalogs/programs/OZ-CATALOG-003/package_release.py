#!/usr/bin/env python3
"""Prepare deterministic OZ-CATALOG-003 delivery archives after source freeze.

Use --plan for read-only preparation. Writing requires --frozen and an empty
output directory. No catalog manufacture, governance changes, deployment, or
approval promotion occurs here. All archive paths are relative and portable.
"""
from __future__ import annotations

import argparse
import csv
from dataclasses import dataclass
import hashlib
import html
import importlib.util
import io
import json
from pathlib import Path, PurePosixPath
import re
import sys
import tempfile
from unittest.mock import patch
import zipfile

sys.dont_write_bytecode = True
PROGRAM = "OZ-CATALOG-003"
DELIVERY = PROGRAM
PROGRAM_PATH = Path("catalogs/programs") / PROGRAM
ROOT = Path(__file__).resolve().parents[3]
COUNTRIES = ("KR", "IL", "JP", "IN", "DE", "FR", "BR", "AR", "MX", "IT", "CO", "PE")
STAMP = (2026, 12, 10, 0, 0, 0)
TEXT_SUFFIXES = {".json", ".csv", ".md", ".txt", ".html", ".py", ".mjs", ".js", ".log"}
RESEARCH_SUFFIXES = {".json", ".csv", ".md", ".txt"}
EXCLUDED_PARTS = {".git", "__pycache__", "node_modules", ".cache", ".pytest_cache",
                  "private", "space-snapshots", "space_snapshots", "raw-pages", "raw_pages"}
TRACE = re.compile(rb"/(?:workspace/scratch|mnt/data|home/(?:oai/share|agent|runner))\b")
RAW_KEYS = {"rawhtml", "rawtext", "publisherbody", "articlebody", "pagehtml",
            "responsebody", "spacesnapshot", "privatesnapshot"}
OPERATIONAL_DIAGNOSTIC_EXCLUSIONS = {
    "oz-taxonomy/" + PROGRAM_PATH.as_posix() + "/reports/edition1/browser-local-environment.json",
    "research/europe_israel/browser-environment-check.json",
}
OPERATIONAL_DIAGNOSTIC_REASON = (
    "Historical machine environment diagnostic, not a research source or candidate record; "
    "original retained in source history and the complete first-edition archive."
)


def require(condition, message):
    if not condition:
        raise ValueError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def pretty(value):
    return (json.dumps(value, ensure_ascii=False, indent=2, sort_keys=True) + "\n").encode("utf-8")


def load(path):
    return json.loads(path.read_text(encoding="utf-8"))


def archive_name(value):
    value = str(value)
    path = PurePosixPath(value)
    require(value and not path.is_absolute() and ".." not in path.parts and
            "\\" not in value and not any(c in value for c in "\r\n\x00"),
            "Unsafe archive member path")
    require(all(part not in EXCLUDED_PARTS for part in path.parts),
            "Excluded archive member path")
    return path.as_posix()


def contained(path, root):
    require(not path.is_symlink(), "Symlinks are not release inputs")
    resolved = path.resolve(strict=True)
    require(resolved.is_relative_to(root.resolve(strict=True)), "Input escapes its selected root")
    return resolved


def check_raw_keys(value):
    if isinstance(value, dict):
        for key, child in value.items():
            clean = re.sub(r"[^a-z]", "", str(key).lower())
            require(not (clean in RAW_KEYS and child), "Publisher bodies or private snapshots are excluded")
            check_raw_keys(child)
    elif isinstance(value, list):
        for child in value:
            check_raw_keys(child)


@dataclass(frozen=True)
class Payload:
    path: Path | None
    data: bytes | None
    size: int
    digest: str

    @classmethod
    def file(cls, path, *, inspect_research=False):
        require(path.is_file() and not path.is_symlink(), "Release input is not a regular file")
        raw = path.read_bytes()
        if path.suffix.lower() in TEXT_SUFFIXES:
            require(not TRACE.search(raw), "Absolute scratch trace in selected input: " + path.name)
        if inspect_research and path.suffix.lower() == ".json":
            check_raw_keys(json.loads(raw))
        return cls(path.resolve(), None, len(raw), sha(raw))

    @classmethod
    def generated(cls, raw):
        if isinstance(raw, str):
            raw = raw.encode("utf-8")
        return cls(None, raw, len(raw), sha(raw))

    def read(self):
        raw = self.data if self.path is None else self.path.read_bytes()
        require(len(raw) == self.size and sha(raw) == self.digest,
                "Frozen input changed during packaging; discard this attempt and regenerate")
        return raw


class Package:
    def __init__(self, name, kind, country=None):
        self.name, self.kind, self.country = name, kind, country
        self.files = {}

    def add(self, name, payload, *, replace=False):
        name = archive_name(name)
        require(replace or name not in self.files or self.files[name].digest == payload.digest,
                "Conflicting archive member: " + name)
        self.files[name] = payload

    def generated(self, name, value):
        self.add(name, Payload.generated(value))

    def inventory(self):
        return [{"path": name, "bytes": item.size, "sha256": item.digest}
                for name, item in sorted(self.files.items())]

    def embed_inventory(self):
        rows = self.inventory()
        self.generated("PACKAGE-INVENTORY.json", pretty({
            "program": PROGRAM, "delivery": DELIVERY, "artifactKind": self.kind, "country": self.country,
            "publicationKind": "review-candidate", "fileCount": len(rows),
            "bytes": sum(row["bytes"] for row in rows),
            "inventoryExcludes": ["PACKAGE-INVENTORY.json", "SHA256SUMS.txt"], "files": rows}))
        self.generated("SHA256SUMS.txt", "".join(row["sha256"] + "  " + row["path"] + "\n" for row in rows))


def walk(root, *, suffixes=None, exclusions=None, prefix=""):
    require(root.is_dir(), "Required input directory is absent: " + root.name)
    for path in sorted(root.rglob("*")):
        relative = path.relative_to(root)
        if any(part in EXCLUDED_PARTS or part.startswith(".") for part in relative.parts):
            continue
        require(not path.is_symlink(), "Symlink found in selected input tree")
        if not path.is_file():
            continue
        if suffixes is not None and path.suffix.lower() not in suffixes:
            if exclusions is not None:
                exclusions.append({"path": prefix + relative.as_posix(),
                                   "reason": "Not a research data/document format; no factory dependency"})
            continue
        contained(path, root)
        yield relative.as_posix(), path


def source_dependencies(repo):
    """Record the actual files read by the existing authoritative read_sources."""
    spec = importlib.util.spec_from_file_location("oz_release_factory", repo / "tools/manufacture_catalogs.py")
    factory = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(factory)
    recorded = {}
    original = Path.read_bytes

    def traced(path):
        resolved = contained(path, repo)
        raw = original(path)
        recorded[resolved.relative_to(repo).as_posix()] = Payload(resolved, None, len(raw), sha(raw))
        return raw

    with patch.object(Path, "read_bytes", traced):
        editions, indexes, manifest, manifest_sha = factory.read_sources(repo)
    del editions
    for index in indexes.values():
        for item in index["locales"].values():
            for key in ("url", "gzipUrl"):
                if key in item:
                    relative = factory.local_url(repo, item[key]).relative_to(repo).as_posix()
                    require(relative in recorded, "Validator index references an uncaptured source dependency")
    return recorded, {"readMethod": "Existing tools/manufacture_catalogs.py:read_sources",
                      "sourceRelease": manifest["release"], "sourceManifestSha256": manifest_sha,
                      "fileCount": len(recorded),
                      "files": [{"path": name, "bytes": value.size, "sha256": value.digest}
                                for name, value in sorted(recorded.items())]}


def omit_operational_diagnostic(name, exclusions):
    if name not in OPERATIONAL_DIAGNOSTIC_EXCLUSIONS:
        return False
    require(exclusions is not None, "Operational diagnostic omission must be recorded")
    exclusions.append({"path": name, "reason": OPERATIONAL_DIAGNOSTIC_REASON})
    return True


def add_tree(package, root, prefix, *, suffixes=None, research=False, exclusions=None):
    for name, path in walk(root, suffixes=suffixes, exclusions=exclusions, prefix=prefix):
        target = prefix + name
        if not omit_operational_diagnostic(target, exclusions):
            package.add(target, Payload.file(path, inspect_research=research))


def publication_files(build):
    receipt = load(build / "PUBLICATION.json")
    files = {}
    for row in receipt["files"]:
        name = archive_name(row["path"])
        require(name.startswith("catalogs/"), "Publication receipt includes unrelated website files")
        path = contained(build / "public" / name, build / "public")
        item = Payload.file(path)
        require((item.size, item.digest) == (row["bytes"], row["sha256"]),
                "Publication receipt mismatch: " + name)
        require(name not in files, "Duplicate publication receipt path")
        files[name] = item
    observed = {name for name, _ in walk(build / "public/catalogs")}
    require(observed == {name[len("catalogs/"):] for name in files},
            "PUBLICATION.json does not exactly cover public/catalogs")
    require(receipt["fileCount"] == len(files) and receipt["bytes"] == sum(x.size for x in files.values()),
            "Publication receipt aggregate mismatch")
    return receipt, files


def overlay_package(candidate, baseline):
    current_receipt, current = publication_files(candidate)
    old_receipt, old = publication_files(baseline)
    require(current_receipt.get("publicationKind") == "review-candidate", "Expected an explicit candidate publication")
    registry = json.loads(current["catalogs/catalogs.json"].read())
    old_registry = json.loads(old["catalogs/catalogs.json"].read())
    entries = {entry["id"]: entry for entry in registry["catalogs"]}
    require(len(entries) == len(registry["catalogs"]), "Duplicate catalog IDs in candidate registry")
    require({x["id"] for x in old_registry["catalogs"]} <= entries.keys(),
            "Candidate registry drops an existing catalog")
    for entry in old_registry["catalogs"]:
        if entry["type"] in ("mainstream", "anything"):
            require(entries[entry["id"]] == entry, "Existing global registry entry changed")
    package = Package(DELIVERY + "-catalogs-only-overlay.zip", "catalogs-only-deployment-overlay")
    for name, value in old.items():
        package.add(name, value)
    changed_aliases, retained = [], []
    for name, value in current.items():
        if name in old and old[name].digest != value.digest:
            mutable = name == "catalogs/catalogs.json" or (name.endswith("/manifest.json") and "/releases/" not in name)
            require(mutable and "/objects/" not in name, "Immutable catalog collision: " + name)
            changed_aliases.append(name)
        package.add(name, value, replace=True)
    for name, value in old.items():
        if "/objects/" in name or "/releases/" in name:
            require(package.files[name].digest == value.digest, "Baseline immutable resource changed")
            retained.append(name)
    evidence = {"baselineRelease": old_receipt["release"], "candidateRelease": current_receipt["release"],
                "baselineCatalogIds": sorted(x["id"] for x in old_registry["catalogs"]),
                "candidateCatalogIds": sorted(entries), "baselineImmutableFilesPreserved": len(retained),
                "baselineFilesAddedToCandidateOverlay": sorted(set(old) - set(current)),
                "updatedMutablePointers": sorted(changed_aliases),
                "overlayScope": "catalogs/** relative to the website output root; no unrelated website files",
                "deployment": "Candidate overlay; production deployment remains founder-owned"}
    return package, entries, evidence


def country_builds(root, repo, entries, candidate):
    found = {}
    for path in sorted(root.rglob("ARTIFACTS.json")):
        if any(part in EXCLUDED_PARTS for part in path.parts):
            continue
        data = load(path)
        if data.get("artifactKind") != "single-country-reproduction":
            continue
        country = data.get("country")
        require(country in COUNTRIES and country not in found, "Duplicate or unknown country artifact bundle")
        build = path.parent
        entry = load(build / "registry-entry.json")
        require(entry == entries.get(data["catalogId"]), "Country artifact registry entry is stale: " + country)
        rows = data["files"]
        names = {row["path"] for row in rows}
        require(len(names) == len(rows), "Duplicate country artifact inventory member")
        require(names == {name for name, _ in walk(build)} - {"ARTIFACTS.json"}, "Country artifact inventory is incomplete")
        require(data["fileCount"] == len(rows) and data["bytes"] == sum(row["bytes"] for row in rows),
                "Country artifact inventory aggregates differ")
        for row in rows:
            name = archive_name(row["path"])
            item = Payload.file(contained(build / name, build))
            require((item.size, item.digest) == (row["bytes"], row["sha256"]), "Country artifact checksum mismatch")
            if name.startswith("public/"):
                require(name.startswith("public/catalogs/countries/" + country.lower() + "/"),
                        "Country artifact contains a combined registry or unrelated publication")
                require((candidate / name).is_file() and sha((candidate / name).read_bytes()) == item.digest,
                        "Country artifact differs from combined publication: " + country)
        report = load(build / "manufacturing.json")
        for field, relative in (("sourceSha256", report["sourcePath"]),
                                ("governanceSha256", "catalogs/governance/canonical-additions.json"),
                                ("releaseConfigSha256", "catalogs/release.json")):
            require(sha(contained(repo / archive_name(relative), repo).read_bytes()) == report[field],
                    "Country reproduction inputs are stale: " + country)
        for row in report["factoryFiles"]:
            require(sha(contained(repo / archive_name(row["path"]), repo).read_bytes()) == row["sha256"],
                    "Country factory version differs: " + country)
        found[country] = build
    require(set(found) == set(COUNTRIES), "Expected one reproduced artifact bundle for each of twelve countries")
    return found


def verify_reports(repo, *, frozen):
    issues = []
    for country in COUNTRIES:
        root = repo / PROGRAM_PATH / "reports/countries" / country
        manifest = load(root / "report-manifest.json")
        reconciliation = load(root / "reconciliation-report.json")
        if reconciliation.get("inputConsistency"):
            issues.append({"country": country, "reason": "Report input consistency is unresolved"})
        checks = {**manifest["inputSha256"], manifest["generator"]: manifest["generatorSha256"]}
        for relative, digest in checks.items():
            if sha(contained(repo / archive_name(relative), repo).read_bytes()) != digest:
                issues.append({"country": country, "reason": "Report input changed", "path": relative})
        for name, digest in manifest["generatedFiles"].items():
            require(sha(contained(root / archive_name(name), root).read_bytes()) == digest,
                    "Generated country report checksum mismatch: " + country)
    if frozen:
        require(not issues, "Country reports are stale or inconsistent; rerun generate_reports.py before packaging")
    return issues


def landing(title, links, notice):
    link_html = "".join('<li><a href="' + html.escape(href, quote=True) + '">' + html.escape(label) + '</a></li>'
                        for label, href in links)
    return ('<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
            '<title>' + html.escape(title) + '</title><style>body{max-width:900px;margin:50px auto;padding:0 24px;'
            'font:17px/1.65 system-ui;color:#173632;background:#f5f8f5}a{color:#005f69}li{margin:14px 0}</style>'
            '<h1>' + html.escape(title) + '</h1><p>' + html.escape(notice) + '</p><ul>' + link_html + '</ul></html>\n')


def shared_readme(dependency_info, preservation, exclusions=()):
    omitted_diagnostics = sorted(item["path"] for item in exclusions
                                 if item["path"] in OPERATIONAL_DIAGNOSTIC_EXCLUSIONS)
    diagnostic_notice = ""
    if omitted_diagnostics:
        diagnostic_notice = (
            "## Omitted machine environment diagnostics\n\n"
            "The following historical operational files are intentionally omitted from this delivery:\n\n"
            + "".join("- `" + path + "`\n" for path in omitted_diagnostics)
            + "\nThese are machine environment diagnostics, not research source or candidate records. "
            "Their original files remain in source history and the complete first-edition archive. "
            "The historical evidence folder's README explains that its results do not qualify E2. "
            "`PACKAGING.json` records these exclusions; current technical evidence and its test logs are included.\n\n"
        )
    return f"""# {DELIVERY} · Offline research and manufacturing archive

Open `index.html`, then the twelve-country dashboard. Search and editorial review work offline.
External publisher links require internet access. Source evidence records bounded factual research
and original editorial copy; publisher articles, photographs, private Space snapshots, and raw
page bodies are excluded. The research remains partial and does not meet the initial 500–1,000
contribution ambition in every country. Coverage reports identify examined and unexamined material.

## What is included

- `oz-taxonomy/`: frozen compiled sources, shared governance, original program reports and
  normalized research, the existing catalog factory, schemas, fixtures, acceptance tests,
  and all {dependency_info['fileCount']} actual local files read by `read_sources`.
- `research/`: original workstream source registers, candidate ledgers, review documents,
  source backlogs and semantic audits. Local research helper scripts and their old package
  inventories are excluded; this archive's inventories describe the delivered files.
- `artifacts/candidate/`: actual combined candidate payloads, manifests, publication receipt,
  decoded inspection editions and recorded manufacturing/technical evidence.
- `artifacts/countries/`: actual independently reproduced country artifacts.
- `artifacts/baseline/`: earlier publication resources used for preservation checks.
- `PACKAGING.json`: pinned dependency inventory, preservation evidence, distribution exclusions and scope.
- `PACKAGE-INVENTORY.json` and `SHA256SUMS.txt`: exact content hashes, with explicit self-exclusions.
  The adjacent archive inventory also includes these two internal inventory files.

{diagnostic_notice}## Reproduce catalogs without network access

Python 3.10 or newer is required. Catalog manufacture uses the Python standard library.
From the extracted `oz-taxonomy` directory, choose new, empty output directories:

    python3 tools/manufacture_catalogs.py --include-candidates --output-dir ../reproduced-candidate
    python3 catalogs/programs/OZ-CATALOG-003/reproduce_country.py KR --include-candidates --output-dir ../reproduced-KR

Replace `KR` with any supplied ISO country code. Source URLs in indexes are provenance identifiers;
the existing factory resolves the supplied local pinned files and does not fetch them.
The pinned source release is `{dependency_info['sourceRelease']}` and its manifest SHA-256 is
`{dependency_info['sourceManifestSha256']}`. Independent reproduction preserves source provenance.

Schema qualification uses the existing `jsonschema` Python dependency, which must already be
installed if validation is to run offline. From the same directory:

    python3 tools/validate_catalogs.py ../reproduced-candidate --allow-candidates --report ../reproduced-validation.json
    python3 -m unittest discover -s tests -p test_catalogs.py -v

The archived Client and browser acceptance results report the tests actually run. Their replay
requires the separately pinned OZ Client checkout and the Node/browser dependencies named in
the included qualification scripts; these runtimes and that separate repository are not bundled.
No Client deployment overlay is required by this catalog delivery.

## Deployment and independent country bundles

The separate `{DELIVERY}-catalogs-only-overlay.zip` contains only `catalogs/**`,
relative to the existing website output root, with no `public/` wrapper.
It preserves {preservation['baselineImmutableFilesPreserved']} earlier immutable resource files
and all prior catalog identities. It updates the combined registry and current pointers to the
candidate resources. Merge it additively into the existing website output root within the staging
workflow. Do not replace or delete the website directory with this small archive, and do not
publish a single-country `registry-entry.json` as the combined registry. Unrelated website files
are absent from the overlay and must remain present in the founder's deployment workspace.

Each small country ZIP contains its own actual payloads, manifest, authoring source and reports.
It is independently inspectable and updateable through the existing factory, but is not a
self-contained factory distribution. Use this shared archive for pinned global inputs and tools.

All country catalogs remain review candidates. Technical qualification is separate from native
human review, rights clearance, and production approval. Consult the actual per-country status;
packaging does not approve content. Production deployment remains founder-owned.

ZIP timestamps are fixed at 2026-12-10 00:00:00, member ordering and permissions are fixed,
and SHA-256 inventories identify every delivered byte. No current clock time is embedded.
"""


def country_readme(country, source):
    return f"""# {DELIVERY} · {country} independent candidate bundle

Open `index.html` for the searchable native/English report. This bundle contains
{len(source['items'])} selectable catalog Topics in the recorded locales, the actual independently
manufactured payloads and manifest under `artifacts/`, its compiled authoring source and governance
under `source/`, normalized source research, and editorial/native-review reports under `reports/`.
Technical, rights, and native-human-review status are reported separately in `QUALIFICATION.md`.
No approval is implied by this archive.

This small ZIP is not a self-contained manufacturing environment. Reproduction requires the
matching `{DELIVERY}-offline-research-manufacturing.zip`, which supplies the pinned MASTER and
MAINSTREAM JSON/gzip inputs, shared governance, factory, schemas and tests. Extract that shared
archive and run from its `oz-taxonomy` directory into a new, empty output directory:

    python3 catalogs/programs/OZ-CATALOG-003/reproduce_country.py {country} --include-candidates --output-dir ../reproduced-{country}

The matching shared archive already contains this release's exact compiled source. Do not combine
authoring files from different releases or assign canonical IDs locally. `artifacts/registry-entry.json`
is one registry entry for integration review, not a replacement global catalog registry.
Use the combined catalogs-only overlay and the existing staging workflow for distribution.
Production deployment remains founder-owned. These are candidates awaiting their documented reviews.

`PACKAGE-INVENTORY.json` and `SHA256SUMS.txt` cover the bundled content with explicit self-exclusions.
The external ZIP inventory includes every member, including these inventory documents.
"""


def assemble(args):
    repo = args.repo_root.resolve(strict=True)
    candidate = args.candidate_build_dir.resolve(strict=True)
    countries_root = args.country_build_dir.resolve(strict=True)
    baseline = (args.baseline_build_dir or repo.parent / "baseline-candidate").resolve(strict=True)
    research = (args.research_dir or repo.parent / "research").resolve(strict=True)
    require(baseline != candidate, "Baseline and candidate builds must be separate")
    issues = verify_reports(repo, frozen=args.frozen)
    dependencies, source_info = source_dependencies(repo)
    overlay, entries, preservation = overlay_package(candidate, baseline)
    builds = country_builds(countries_root, repo, entries, candidate)
    sources = {}
    for path in sorted((repo / "catalogs/sources").glob("*.json")):
        data = load(path)
        codes = data.get("countryCodes", [])
        if len(codes) == 1 and codes[0] in COUNTRIES:
            require(codes[0] not in sources, "More than one compiled source for a country")
            sources[codes[0]] = (path, data)
    require(set(sources) == set(COUNTRIES), "Twelve compiled country sources are required")
    shared = Package(DELIVERY + "-offline-research-manufacturing.zip", "shared-offline-research-manufacturing")
    exclusions = []
    for name, value in dependencies.items():
        shared.add("oz-taxonomy/" + name, value)
    factory = ["tools/manufacture_catalogs.py", "tools/manufacture_regions.py", "tools/validate_catalogs.py",
               "tests/test_catalogs.py", "catalogs/release.json", "catalogs/README.md", "catalogs/CONTRACT.md"]
    for name in factory:
        shared.add("oz-taxonomy/" + name, Payload.file(repo / name))
    for name in ("README.md", "DATA.md", "TAXONOMY.md", "LICENSE", "LICENSE.md", "LICENSE.txt"):
        if (repo / name).is_file():
            shared.add("oz-taxonomy/" + name, Payload.file(repo / name))
    for directory in ("catalogs/sources", "catalogs/governance", "catalogs/schema", "catalogs/fixtures", str(PROGRAM_PATH)):
        add_tree(shared, repo / directory, "oz-taxonomy/" + directory + "/", suffixes=TEXT_SUFFIXES,
                 exclusions=exclusions)
    old_inventories = {"SHA256SUMS", "SHA256SUMS.txt", "SOURCE_PACKAGE_FILES.json", "file-inventory.json"}
    for group in ("asia", "europe_israel", "latin_america"):
        for name, path in walk(research / group, suffixes=RESEARCH_SUFFIXES,
                               exclusions=exclusions, prefix="research/" + group + "/"):
            target = "research/" + group + "/" + name
            if omit_operational_diagnostic(target, exclusions):
                continue
            if path.name in old_inventories:
                exclusions.append({"path": target, "reason": "Original workstream inventory includes omitted local helpers; archive inventory supersedes it"})
                continue
            shared.add(target, Payload.file(path, inspect_research=True))
    for name, path in walk(candidate):
        require(name == "PUBLICATION.json" or name.startswith(("public/catalogs/", "full/", "reports/")),
                "Unexpected combined build member: " + name)
        shared.add("artifacts/candidate/" + name, Payload.file(path))
    add_tree(shared, baseline / "public/catalogs", "artifacts/baseline/public/catalogs/")
    shared.add("artifacts/baseline/PUBLICATION.json", Payload.file(baseline / "PUBLICATION.json"))
    packages = [overlay, shared]
    for country in COUNTRIES:
        path, source = sources[country]
        package = Package(DELIVERY + "-" + country + "-candidate.zip", "country-artifacts-and-source", country)
        add_tree(package, builds[country], "artifacts/")
        add_tree(shared, builds[country], "artifacts/countries/" + country + "/")
        relative = path.relative_to(repo).as_posix()
        package.add("source/" + relative, Payload.file(path))
        for name in ("catalogs/release.json", "catalogs/governance/canonical-additions.json",
                     (PROGRAM_PATH / "research" / (country + ".json")).as_posix()):
            package.add("source/" + name, Payload.file(repo / name))
        add_tree(package, repo / PROGRAM_PATH / "reports/countries" / country,
                 "reports/countries/" + country + "/", suffixes=TEXT_SUFFIXES)
        package.generated("README.md", country_readme(country, source))
        notice = "Candidate status, native review and rights remain as recorded. Reproduction requires the matching shared offline factory archive."
        package.generated("index.html", landing(DELIVERY + " · " + country,
            [("Search native and English concepts", "reports/countries/" + country + "/index.html"),
             ("Bundle instructions", "README.md"), ("Artifact inventory", "artifacts/ARTIFACTS.json")], notice))
        package.generated("reports/index.html", landing(country + " country report",
            [("Country concepts and source evidence", "countries/" + country + "/index.html"),
             ("Bundle instructions", "../README.md")], notice))
        package.embed_inventory()
        packages.append(package)
    packaging = {"program": PROGRAM, "delivery": DELIVERY, "publicationKind": "review-candidate", "zipTimestamp": "2026-12-10T00:00:00Z",
                 "sourceDependencies": source_info, "baselinePreservation": preservation,
                 "reportConsistencyIssues": issues,
                 "researchExclusions": sorted((item for item in exclusions if item["path"].startswith("research/")),
                                              key=lambda x: x["path"]),
                 "distributionExclusions": sorted(exclusions, key=lambda x: x["path"]),
                 "approval": "Packaging changes no technical, native, rights or production approval status",
                 "compression": "ZIP Deflate level 9; precompressed gzip members stored; fixed ordering and mode 0644",
                 "runtime": {"manufacturing": "Python >=3.10, standard library; no network",
                             "schemaValidation": "Existing jsonschema dependency must be installed",
                             "clientReplay": "Separate pinned Client checkout and Node/browser dependencies"}}
    shared.generated("PACKAGING.json", pretty(packaging))
    shared.generated("README.md", shared_readme(source_info, preservation, exclusions))
    shared.generated("index.html", landing(DELIVERY + " · Offline release review",
        [("Browse twelve country catalogs", "oz-taxonomy/" + (PROGRAM_PATH / "reports/index.html").as_posix()),
         ("Offline reproduction and deployment instructions", "README.md"),
         ("Pinned inputs and preservation evidence", "PACKAGING.json")],
        "Original research, governed catalog candidates and existing factory inputs. Production deployment remains founder-owned."))
    program_readme = "oz-taxonomy/" + (PROGRAM_PATH / "README.md").as_posix()
    if program_readme not in shared.files:
        shared.generated(program_readme, "# OZ-CATALOG-003\n\nOpen reports/index.html for the program dashboard and country reports.\nThe archive-root README.md documents exact offline reproduction and candidate publication boundaries.\n")
    shared.embed_inventory()
    return packages, packaging


def write_zip(target, package):
    with zipfile.ZipFile(target, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9, allowZip64=True) as archive:
        archive.comment = b""
        for name, item in sorted(package.files.items()):
            info = zipfile.ZipInfo(name, STAMP)
            info.create_system = 3
            info.external_attr = 0o100644 << 16
            info.compress_type = zipfile.ZIP_STORED if name.endswith((".gz", ".zip")) else zipfile.ZIP_DEFLATED
            archive.writestr(info, item.read(), compress_type=info.compress_type, compresslevel=9)


def write_release(packages, output, packaging):
    output = output.resolve()
    require(not output.exists() or output.is_dir() and not any(output.iterdir()),
            "Release output directory must be new or empty")
    output.mkdir(parents=True, exist_ok=True)
    receipts = []
    with tempfile.TemporaryDirectory(prefix=".oz-package-", dir=output) as temporary:
        staging = Path(temporary)
        table = io.StringIO(newline="")
        writer = csv.DictWriter(table, fieldnames=["archive", "path", "bytes", "sha256"], lineterminator="\n")
        writer.writeheader()
        for package in packages:
            target = staging / package.name
            write_zip(target, package)
            raw = target.read_bytes()
            rows = package.inventory()
            receipt = {"program": PROGRAM, "delivery": DELIVERY, "artifactKind": package.kind, "country": package.country,
                       "publicationKind": "review-candidate", "archive": package.name,
                       "archiveBytes": len(raw), "archiveSha256": sha(raw), "fileCount": len(rows),
                       "uncompressedBytes": sum(row["bytes"] for row in rows), "files": rows}
            (staging / (package.name + ".inventory.json")).write_bytes(pretty(receipt))
            receipts.append({key: value for key, value in receipt.items() if key != "files"})
            for row in rows:
                writer.writerow({"archive": package.name, **row})
        # The same captured input may occur in more than one artifact. Recheck it
        # once at the end, before exposing any archive as a completed delivery.
        seen = set()
        for package in packages:
            for item in package.files.values():
                if item.path is not None and item.path not in seen:
                    item.read()
                    seen.add(item.path)
        (staging / "FILE-INVENTORY.csv").write_text(table.getvalue(), encoding="utf-8", newline="")
        (staging / "PACKAGING.json").write_bytes(pretty(packaging))
        (staging / "README.md").write_text(
            "# " + DELIVERY + " delivery\n\nAll archives are review candidates. Open the shared offline archive's index.html.\n\n"
            "The catalogs-only overlay contains only catalogs/ files, with no public/ wrapper; merge it additively into the existing website output root.\n"
            "Small country bundles require the matching shared offline archive for factory reproduction.\n"
            "PACKAGING.json and the shared README explicitly record omitted historical machine environment diagnostics; original evidence remains in source history and the first-edition archive.\n"
            "Production deployment remains founder-owned. See each archive's README and the recorded qualification reports.\n\n"
            "SHA256SUMS.txt covers the exact delivered files except itself. FILE-INVENTORY.csv enumerates all ZIP members.\n",
            encoding="utf-8")
        delivered = [{"path": path.name, "bytes": path.stat().st_size, "sha256": sha(path.read_bytes())}
                     for path in sorted(staging.iterdir()) if path.is_file()]
        (staging / "ARTIFACTS.json").write_bytes(pretty({"program": PROGRAM, "delivery": DELIVERY, "publicationKind": "review-candidate",
            "archives": receipts, "files": delivered, "inventoryExcludes": ["ARTIFACTS.json", "SHA256SUMS.txt"]}))
        (staging / "SHA256SUMS.txt").write_text("".join(sha(path.read_bytes()) + "  " + path.name + "\n"
            for path in sorted(staging.iterdir()) if path.is_file()), encoding="utf-8")
        for path in sorted(staging.iterdir()):
            path.replace(output / path.name)
    return receipts


def main():
    global DELIVERY
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo-root", type=Path, default=ROOT)
    parser.add_argument("--candidate-build-dir", type=Path, required=True)
    parser.add_argument("--country-build-dir", type=Path, required=True)
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--baseline-build-dir", type=Path,
                        help="Earlier publication whose immutable files and catalog identities must be preserved")
    parser.add_argument("--research-dir", type=Path, help="Original asia/europe_israel/latin_america workstream data")
    parser.add_argument("--delivery-label", default=PROGRAM, help="Distinct edition label for archive names")
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--plan", action="store_true", help="Inspect archive membership without writing archives")
    mode.add_argument("--frozen", action="store_true", help="Confirm final source/report/artifact freeze and write archives")
    args = parser.parse_args()
    try:
        require(re.fullmatch(r'OZ-CATALOG-003(?:-[A-Z0-9]+)?', args.delivery_label), "Invalid delivery label")
        DELIVERY = args.delivery_label
        packages, packaging = assemble(args)
        if args.plan:
            result = {"mode": "plan-only", "archiveCount": len(packages),
                      "archives": [{"name": p.name, "files": len(p.files),
                                    "uncompressedBytes": sum(x.size for x in p.files.values())} for p in packages],
                      "sourceDependencyCount": packaging["sourceDependencies"]["fileCount"],
                      "reportConsistencyIssues": packaging["reportConsistencyIssues"],
                      "preservation": packaging["baselinePreservation"]}
        else:
            receipts = write_release(packages, args.output_dir, packaging)
            result = {"mode": "written", "archiveCount": len(receipts), "archives": receipts}
        print(json.dumps(result, ensure_ascii=False, indent=2))
    except (OSError, ValueError, KeyError, TypeError, zipfile.BadZipFile) as error:
        parser.exit(1, "Release packaging failed: " + str(error) + "\n")


if __name__ == "__main__":
    main()
