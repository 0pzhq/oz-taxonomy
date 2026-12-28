"""Build a separate English review pair from pinned English inputs. No production writes."""
from __future__ import annotations

import argparse
import copy
import csv
import gzip
import json
import re
import unicodedata
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

import jsonschema

from catalog_exclusions import excluded_ids, governed_sources
from manufacture_catalogs import (ROOT, compact, digest, local_url, pretty, project,
    publish_catalog, require, save, selectable, strict_json, validate_payload)

PROGRAM = ROOT / "catalogs/programs/TAXONOMY-2026"
BASE = ROOT / "releases/OZ-TAXONOMY-VISUALS-001"
INPUT = PROGRAM / "additions.en.tsv"
GOOGLE = PROGRAM / "google.en.tsv"
RELEASE = "TAXONOMY-2026-EN-REVIEW"
PARENTING = "l2:family-care:parenting-children"
CONFIG = {"generation": 2026122801, "release": RELEASE, "publishedAt": "2026-12-28T13:00:00Z"}


def read(path):
    return strict_json(path.read_bytes())


def folded(label):
    return re.sub(r"[^a-z0-9]+", "", unicodedata.normalize("NFKD", label).casefold())


def sources():
    manifest = read(BASE / "MANIFEST.json")
    editions = {}
    for name, filename in (("MASTER", "master-index.json"), ("MAINSTREAM", "index.json")):
        index = read(BASE / name.lower() / "index.json")
        require(index == read(ROOT / filename), "Baseline changed. Reconcile it before rebuilding.")
        require(local_url(ROOT, index["releaseManifest"]) == BASE / "MANIFEST.json", "Source release")
        row = manifest["catalogs"][name]["locales"]["en"]
        body = (BASE / row["fullFile"]).read_bytes()
        require(digest(body) == row["fullSha256"] == index["locales"]["en"]["sha256"],
                f"{name} English source mismatch")
        require(gzip.decompress((BASE / row["bootstrapFile"]).read_bytes()) == body, "Source gzip")
        editions[name] = validate_payload(strict_json(body), explicit=False)
    return editions


def paths(data):
    out = {}
    for area in data["l1"]:
        for g in area["groups"]:
            out[g["id"], ""] = area, g, None
            for b in g["branches"]:
                out[g["id"], b["id"]] = area, g, b
    return out


def load_rows(raw):
    regional = {r["id"]: r for r in read(ROOT / "catalogs/governance/canonical-additions.json")["concepts"]}
    retained = {i["id"] for i in raw["items"]}
    identifiers = retained | {alias for i in raw["items"] for alias in i.get("activityAliasIds", [])}
    words = {folded(i["n"]) for i in raw["items"]}
    with INPUT.open(encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f, delimiter="\t", quoting=csv.QUOTE_NONE))
    for row in rows:
        key, name, cat, kind = (row[x] for x in ("id", "name", "catalog", "type"))
        require(re.fullmatch(r"oz:(?:concept|activity):[a-z0-9-]{1,160}", key)
                and key not in identifiers, f"Canonical ID collision or format: {key}")
        require(folded(name) and folded(name) not in words, f"Repeated label: {name}")
        require(cat in {"MAINSTREAM", "ANYTHING"} and kind in {"I", "A"}, key)
        require(row["adult"] in {"0", "1"} and (cat == "ANYTHING" or row["adult"] == "0"), key)
        require(row["groupId"] != PARENTING and row["branchId"] not in excluded_ids(ROOT), key)
        require(row["search"].strip() and row["definition"].strip() and name == name.strip(), key)
        if key in regional:
            known = regional[key]
            require(known["type"] == kind and known["roleHints"] == row["roleHints"].split("|")
                    and known["eligibility"]["adultRequired"] == (row["adult"] == "1"), key)
        identifiers.add(key)
        words.add(folded(name))
    with GOOGLE.open(encoding="utf-8", newline="") as f:
        checks = list(csv.DictReader(f, delimiter="\t", quoting=csv.QUOTE_NONE))
    require([(r["id"], r["name"]) for r in checks] ==
            [(r["id"], r["name"]) for r in rows if r["type"] == "I"],
            "Missing or stale Interest check")
    for record in checks:
        url = urlsplit(record["url"])
        require(url.scheme == "https" and url.netloc == "www.google.com" and url.path == "/search"
                and parse_qs(url.query).get("q") == [record["query"]], record["id"])
    return rows


def extend(base, rows):
    data = copy.deepcopy(base)
    by_path = paths(data)
    for r in rows:
        a, g, b = by_path[(r["groupId"], r["branchId"])]
        place = [a["label"], g["name"]] + ([b["n"]] if b else [])
        adult = r["adult"] == "1"
        require(not g["name"].startswith("Adult ") or adult, "Adult group flag missing")
        terms = list(dict.fromkeys(r["search"].split("|")))
        require(all(t and t.strip() == t for t in terms), f"Invalid search term: {r['name']}")
        kind = r["type"]
        idx = len(data["items"])
        item = {"id": r["id"], "t": kind, "o": "EDITORIAL", "l": data["l1"].index(a),
                "adult": adult, "tiers": [], "hasSource": False, "promoted": True,
                "treat": "ACTIVITY_CANDIDATE" if kind == "A" else "INTEREST_CANDIDATE",
                "retiredEditorial": False, "disposition": "BROWSE", "relatedSourceIds": [],
                "n": r["name"], "g": g["name"], "p": " → ".join(place + [r["name"]]),
                "d": r["definition"], "interestKeywords": terms, "roleHints": r["roleHints"].split("|")}
        data["items"].append(item)
        g["items"].append(idx)
        (b["items"] if b else g["leaves"]).append(idx)
    validate_payload(data, explicit=False)
    return data


def partition(editions):
    ms, master = editions["MAINSTREAM"], editions["MASTER"]
    ids = lambda d: {i["id"] for i in d["items"] if selectable(i)}
    full, main = ids(master), ids(ms)
    require(main <= full, "Broken global partition")
    return {"mainstream": project(ms, main, keep_all=True), "anything": project(master, full - main)}


def inventory(data, row_ids):
    table = {}
    for idx, a in enumerate(data["l1"]):
        topics = [r for r in data["items"] if r["id"] in row_ids and r["l"] == idx]
        table[a["id"]] = (1, a["label"], {t["id"] for t in topics})
        for g in a["groups"]:
            path = a["label"] + " / " + g["name"]
            table[g["id"]] = (2, path, {t["id"] for t in topics if t["g"] == g["name"]})
            for b in g["branches"]:
                table[b["id"]] = (3, path + " / " + b["n"], {data["items"][j]["id"] for j in b["items"]})
    return table


def review(before, after, orig, pair, rows):
    new_ids = {r["id"] for r in rows}
    by_id = {r["id"]: r for r in rows}
    combined = set()
    report = {"release": RELEASE, "locale": "en", "publicationKind": "review-candidate", "catalogs": {}}
    for name, payload in pair.items():
        original = orig[name]
        added = {r["id"] for r in rows if r["catalog"].lower() == name}
        selected = set(payload["selectableTopicIds"])
        old = set(original["selectableTopicIds"])
        require(selected == old | added and not combined & selected, f"Changed eligibility in {name}")
        require(original["items"] == payload["items"][:len(original["items"])], "Existing row changed")
        require(set(paths(payload)) == set(paths(original)), "Navigation shape changed in " + name)
        require(not selected & excluded_ids(ROOT), "Excluded ID")
        require(name != "mainstream" or all(not i.get("adult") for i in payload["items"]), "Adult leak")
        combined.update(selected)
        report["catalogs"][name] = dict(before=len(old), after=len(selected), added=len(added),
            activities=sum(by_id[i]["type"] == "A" for i in added),
            interests=sum(by_id[i]["type"] == "I" for i in added),
            adult=sum(by_id[i]["adult"] == "1" for i in added))
    require(combined == {i["id"] for i in after["items"] if selectable(i)}, "Incomplete MASTER")
    # The original public IDs may include references with no active list placement.
    a = inventory(before, combined - new_ids)
    b = inventory(after, combined)
    require(a.keys() == b.keys(), "Branch IDs differ")
    branches = []
    for key, (level, path, old) in a.items():
        new = b[key][-1]
        require(old <= new, path)
        diff = new - old
        if key == PARENTING:
            require(not diff, "Parenting branch changed")
        else:
            require(diff and len(diff) * 4 >= len(old), "Coverage gap " + path)
        branches.append(dict(level=level, id=key, path=path, before=len(old), added=len(diff),
                             after=len(new), activities=sum(by_id[i]["type"] == "A" for i in diff),
                             anything=sum(by_id[i]["catalog"] == "ANYTHING" for i in diff)))
    # Direct L2 lists sit alongside their L3 branches. Check them independently.
    old_paths = paths(before)
    for (key, branch), (_, g, _) in paths(after).items():
        if branch or key == PARENTING:
            continue
        prev = old_paths[key, ""][1]
        old_leaves = {before["items"][i]["id"] for i in prev["leaves"]} & combined
        now = {after["items"][i]["id"] for i in g["leaves"]} & combined
        require(old_leaves <= now and len(now - old_leaves) * 4 >= len(old_leaves),
                "Direct group list coverage gap " + key)
        row = next(b for b in branches if b["id"] == key)
        row.update(directBefore=len(old_leaves), directAdded=len(now - old_leaves))
    report.update(added=len(rows), after=len(combined), before=len(combined)-len(rows),
                  searchTerms=sum(len(r["search"].split("|")) for r in rows),
                  coverage={f"L{j}":sum(i["level"] == j and i["added"] > 0 for i in branches)
                            for j in (1, 2, 3)}, excludedIds=len(excluded_ids(ROOT)))
    return report, branches


def build(output):
    require(not output.exists() or not any(output.iterdir()), "Choose an empty review directory")
    raw = sources()
    rows = load_rows(raw["MASTER"])
    raw["MASTER"] = governed_sources(ROOT, {"en": raw["MASTER"]},
                                     {"en": raw["MAINSTREAM"]})["en"]
    extended = {name: extend(doc, [r for r in rows if name == "MASTER" or r["catalog"] == name])
                for name, doc in raw.items()}
    pair = partition(extended)
    report, levels = review(raw["MASTER"], extended["MASTER"], partition(raw), pair, rows)
    config = {**read(ROOT / "catalogs/release.json"), **CONFIG}
    registry = {"schemaVersion": 1, "registryId": config["registryId"],
                "generation": config["generation"], "publishedAt": config["publishedAt"],
                "trust": {"mode": "same-origin-https",
                          "description": "English review only. Verify manifest, transfer and decoded hashes."},
                "catalogs": []}
    desc = read(ROOT / "catalogs/governance/catalog-descriptions.json")
    hashes = {k: digest(compact(v)) for k, v in extended.items()}
    catalog_ids = {"mainstream": "oz.catalog.navigator.mainstream", "anything": "oz.catalog.global.anything"}
    schema = ROOT / "catalogs/schema"
    for kind, edition in pair.items():
        source = {"revision": RELEASE, "taxonomyRevision": hashes["MASTER"],
                  "sha256": hashes["MAINSTREAM" if kind == "mainstream" else "MASTER"],
                  "provenance": "https://github.com/0pzhq/oz-taxonomy/tree/taxonomy-2026/catalogs/programs/TAXONOMY-2026"}
        entry, manifest = publish_catalog(output, config, catalog_id=catalog_ids[kind],
            name=kind.upper(), kind=kind, path="global/" + kind, editions={"en": edition},
            source=source, description=desc[kind]["en"])
        jsonschema.validate(manifest, read(schema / "manifest-v1.schema.json"))
        registry["catalogs"].append(entry)
        det = manifest["locales"]["en"]
        wire = det["representations"]["gzip"]
        blob = (output / "public" / wire["path"].lstrip("/")).read_bytes()
        require(digest(blob) == wire["sha256"] and digest(gzip.decompress(blob)) == det["decodedSha256"]
                and strict_json(gzip.decompress(blob)) == edition, "Invalid output payload")
    jsonschema.validate(registry, read(schema / "registry-v1.schema.json"))
    save(output / "public/catalogs/catalogs.json", pretty(registry))
    for name in ("manifest-v1.schema.json", "registry-v1.schema.json"):
        save(output / "public/catalogs/schema" / name, (schema / name).read_bytes())
    files = [{"path": f.relative_to(output / "public").as_posix(), "sha256": digest(f.read_bytes()),
              "bytes": f.stat().st_size} for f in sorted((output / "public").rglob("*")) if f.is_file()]
    receipt = {"schema": "oz.catalog.publication.v1", "release": RELEASE,
               "publicationKind": "review-candidate", "fileCount": len(files),
               "bytes": sum(f["bytes"] for f in files), "files": files}
    save(output / "PUBLICATION.json", pretty(receipt))
    report.update(additionsSha256=digest(INPUT.read_bytes()), englishSourceHashes=hashes,
                  interestChecksSha256=digest(GOOGLE.read_bytes()))
    save(output / "reports/coverage.json", pretty(levels))
    save(output / "reports/review.json", pretty(report))
    return report


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", required=True, type=Path)
    dest = parser.parse_args().output_dir.resolve()
    print(json.dumps(build(dest), indent=2))
