"""Reproduce the additive global catalog and corresponding web role editions."""
from __future__ import annotations
import argparse
import gzip
from concurrent.futures import ProcessPoolExecutor
import re
from pathlib import Path

from build_taxonomy_2026 import extend, folded
from catalog_exclusions import excluded_ids
from manufacture_catalogs import (ROOT, LOCALES, compact, deterministic_gzip, digest,
                                  pretty, require, save, strict_json, validate_payload)

RELEASE = "TAXONOMY-2027-R3"
BASE = "TAXONOMY-2027-R2"
PROGRAM = ROOT / "catalogs/programs" / RELEASE
PREFIX = "https://raw.githubusercontent.com/0pzhq/oz-taxonomy/main/"


def read(path):
    return strict_json(path.read_bytes())


def inputs():
    rows = read(PROGRAM / "additions.json")
    require(len(rows) == len({r["id"] for r in rows}) == 270, "Unexpected release size")
    require(len({folded(r["name"]) for r in rows}) == len(rows), "Duplicate additions")
    for r in rows:
        require(r["catalog"] in ("MAINSTREAM", "ANYTHING") and r["type"] in ("A", "I") and (r["adult"] == "0" or (r["adult"] == "1" and r["catalog"] == "ANYTHING")) and
                r["id"].startswith("oz:activity:" if r["type"] == "A" else "oz:concept:") and
                re.fullmatch(r"oz:(?:activity|concept):[a-z0-9-]{1,160}", r["id"]) and
                r["groupId"].startswith("l2:") and (not r["branchId"] or r["branchId"].startswith(("oz:od:", "oz:group:"))) and r["symbol"] and
                r["definition"].strip() and r["search"].strip(), "Invalid topic " + r["id"])
    require(not {r["id"] for r in rows} & excluded_ids(ROOT), "Excluded topic")
    require(sum(r["catalog"] == "MAINSTREAM" for r in rows) == 106, "Bad partition")
    require(sum(r["adult"] == "1" for r in rows) == 30, "Bad adult flag count")
    return rows


def localized(rows, locale):
    table = (PROGRAM / "i18n" / (locale + ".tsv")).read_text(encoding="utf8").splitlines()
    require(table[0] == "id\tname\tdefinition\tsearch" and len(table) == len(rows) + 1,
            f"Invalid table length for {locale}")
    result = []
    for r, line in zip(rows, table[1:], strict=True):
        key, title, definition, search = line.split("\t")
        require(key == r["id"] and title.strip() == title and 0 < len(title) <= 120
                and definition.strip() and all(x.strip() for x in search.split("|")),
                f"Bad localization for {locale}/{key}")
        result.append(dict(r, name=title, definition=definition, search=search))
    return result


def decisions(rows, client):
    suffix = "-WEB" if client else ""
    old = "OZ-ROLE-HINTS-004" + suffix
    release = "OZ-ROLE-HINTS-005" + suffix
    target = ROOT / "role-hints" / release
    mapping = read(target.parent / old / "decisions.json")
    mapping.extend({"id": r["id"], "roleHints": r["roleHints"].split("|")} for r in rows)
    require(len({r["id"] for r in mapping}) == len(mapping), "Role ID collision")
    data = pretty(mapping)
    save(target / "decisions.json", data, immutable=True)
    save(target / "MANIFEST.json", pretty({"schema":"oz.role-hints.release.v1", "release":release,
         "baseline":old, "mappingSha256":digest(data), "added":len(rows)}), immutable=True)
    return target, digest(data), {r["id"]:r.get("roleHints",[]) for r in mapping}


def edition(name, locale, entry, pointer, rows, symbols, base, target, hints):
    source = (base / entry["fullFile"]).read_bytes()
    require(digest(source) == pointer["sha256"] == entry["fullSha256"], "Base content mismatch")
    original = strict_json(source)
    added = [r for r in localized(rows, locale) if name == "MASTER" or r["catalog"] == name]
    count = len(original["items"])
    if target.name == RELEASE:
        data = extend(original, added)
    else:
        shared = ROOT / "releases" / RELEASE
        meta = read(shared / "MANIFEST.json")["catalogs"][name]["locales"][locale]
        raw = (shared / meta["fullFile"]).read_bytes()
        require(digest(raw) == meta["fullSha256"], f"Incorrect shared edition for {name}/{locale}")
        data = strict_json(raw)
        validate_payload(data, explicit=False)
        for item in data["items"]:
            if hints.get(item["id"]):
                item["roleHints"] = hints[item["id"]]
            else:
                item.pop("roleHints", None)
    # A leaf must have a single placement at the requested depth. A branch
    # member must not be silently flattened into the parent group's leaves.
    placed = {}
    for area in data["l1"]:
        for group in area["groups"]:
            for branch, members in [("", group["leaves"])] + [(b["id"], b["items"]) for b in group["branches"]]:
                for index in members:
                    if index >= count:
                        require(index not in placed and index in group["items"], "Duplicate or orphaned new leaf")
                        placed[index] = group["id"], branch
    for index, row in enumerate(added, count):
        require(placed.get(index) == (row["groupId"], row["branchId"]), "Incorrect branch " + row["id"])
        require(data["items"][index]["id"] == row["id"], "Unexpected identity")
    require(len({r["name"].casefold() for r in added}) == len(added), "Title collision")
    require(data["items"][:count] == original["items"], "An earlier record changed")
    for item in data["items"][count:]:
        item["symbol"] = symbols[item["id"]]
    require(all(item.get("roleHints", []) == hints.get(item["id"], []) for item in data["items"]),
            f"Role hints differ from the mapping for {name}/{locale}")
    body = compact(data)
    sha = digest(body)
    gz = deterministic_gzip(body)
    full = f"{name.lower()}/full/{locale}.{sha}.json"
    bootstrap = full.replace("/full/", "/bootstrap/") + ".gz"
    save(target / full, body, immutable=True)
    save(target / bootstrap, gz, immutable=True)
    require(gzip.decompress((target / bootstrap).read_bytes()) == body, "Gzip mismatch")
    entry.update(sourceUrl=pointer["url"], sourceSha256=digest(source), sourceBytes=len(source),
                 priorPayloadSha256=digest(source), fullFile=full, fullBytes=len(body), fullSha256=sha,
                 bootstrapFile=bootstrap, bootstrapBytes=len(gz), bootstrapSha256=digest(gz))
    prefix = PREFIX + "releases/" + target.name + "/"
    pointer.update(url=prefix + full, bytes=len(body), sha256=sha, topicCount=len(data["items"]),
                   gzipUrl=prefix + bootstrap, gzipBytes=len(gz), gzipSha256=digest(gz))
    return entry, pointer, {"catalog": name, "locale": locale, "records": len(data["items"]), "added": len(added),
            "hinted": sum("roleHints" in item for item in data["items"]), "sha256": sha,
            "idsSha256": digest(compact(sorted(item["id"] for item in data["items"])))}



def build(client=False):
    base = ROOT / "releases" / (BASE + ("-CLIENT" if client else ""))
    release = RELEASE + ("-CLIENT" if client else "")
    target = ROOT / "releases" / release

    def metadata(path):
        return strict_json((base / path).read_bytes().replace(base.name.encode(), release.encode()))

    rows = inputs()
    mapping_root, mapping_sha, hints = decisions(rows, client)
    mapping_path = (mapping_root / "decisions.json").relative_to(ROOT).as_posix()
    symbols = {r["id"]: r["symbol"] for r in rows}
    manifest = metadata("MANIFEST.json")
    bundle = metadata("index.json")
    bundle["mappingSha256"] = manifest["mappingSha256"] = mapping_sha
    report = {"schema": "oz.taxonomy.additions.validation.v1", "status": "PASS",
              "baseline": base.name, "release": release, "files": [],
              "translationReview": "AI-assisted editorial review of 270 people topics across 18 locales. Independent human review pending."}
    for name, root_index in (("MASTER", "master-index.json"), ("MAINSTREAM", "index.json")):
        path = name.lower() + "/index.json"
        idx = read(base / path)
        for k in ("releaseManifest", "validationReport", "distributionRevision"):
            idx[k] = idx[k].replace(base.name, release)
        cat = manifest["catalogs"][name]
        idx["release"] = cat["release"] = bundle["catalogs"][name]["release"] = release.replace("TAXONOMY", "OZ-" + name)
        with ProcessPoolExecutor(max_workers=3) as pool:
            futures = [pool.submit(edition, name, lang, cat["locales"][lang],
                                  idx["locales"][lang], rows, symbols, base, target, hints) for lang in LOCALES]
            checks = []
            for lang, task in zip(LOCALES, futures, strict=True):
                cat["locales"][lang], idx["locales"][lang], check = task.result()
                checks.append(check)
                print(release, name, lang, check["records"], flush=True)
        require(len(set((x["records"], x["hinted"], x["idsSha256"]) for x in checks)) == 1,
                "Locale identity or Role coverage mismatch")
        idx.update(topicCount=checks[0]["records"], eligibleIdsSha256=checks[0]["idsSha256"])
        idx["roleHints"].update(mappingUrl=PREFIX + mapping_path, mappingSha256=manifest["mappingSha256"],
                                hintedRecords=checks[0]["hinted"])
        idx["qualification"].update(roleHintSemanticReview="AI_ASSISTED", independentNativeReview="NOT_PERFORMED")
        report["files"].extend(checks)
        save(target / path, pretty(idx), immutable=True)
        if not client:
            save(ROOT / root_index, pretty(idx))
            if name == "MAINSTREAM":
                save(ROOT / "mainstream.json", (target / cat["locales"]["en"]["fullFile"]).read_bytes())
    save(target / "MANIFEST.json", pretty(manifest), immutable=True)
    save(target / "index.json", pretty(bundle), immutable=True)
    save(target / "reports/validation.json", pretty(report), immutable=True)
    print(release, len(report["files"]), "editions passed")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--client", action="store_true", help="Build the separate Client edition with website Role hints")
    build(parser.parse_args().client)

