"""Rebuild the 18 localized global editions without reassigning IDs or roles."""
from __future__ import annotations
import argparse
from concurrent.futures import ThreadPoolExecutor
import gzip
from pathlib import Path
import unicodedata

from manufacture_catalogs import (ROOT, LOCALES, compact, deterministic_gzip, digest,
                                  pretty, require, save, strict_json, validate_payload)
from release_taxonomy_2027 import inputs, read, PREFIX

RELEASE = "TAXONOMY-2027-R2"
BASE = "TAXONOMY-2027-R1"
PROGRAM = ROOT / "catalogs/programs" / RELEASE


def translations(locale, rows):
    lines = (PROGRAM / "i18n" / (locale + ".tsv")).read_text(encoding="utf8").splitlines()
    require(lines[0] == "id\tname\tdefinition\tsearch" and len(lines) == len(rows) + 1,
            f"Invalid table for {locale}")
    names = set()
    for source, line in zip(rows, lines[1:], strict=True):
        key, label, description, aliases = line.split("\t")
        require(key == source["id"], f"Unexpected ID {key} in {locale}")
        require(label.strip() == label and label and description.strip() and aliases.strip()
                and all(x.strip() for x in aliases.split("|")), f"Empty field for {key} in {locale}")
        normalized = unicodedata.normalize("NFKC", label).casefold()
        require(normalized not in names, f"Duplicate {label} in {locale}")
        names.add(normalized)
        if source["family"] == "02-20":
            require(label == source["name"], f"Currency renamed in {locale}")
        yield key, label, description, aliases.split("|")


def edition(name, locale, entry, pointer, rows, base, target, hints):
    source = (base / entry["fullFile"]).read_bytes()
    require(digest(source) == pointer["sha256"] == entry["fullSha256"], "Base content mismatch")
    data = strict_json(source)
    items = data["items"][-len(rows):]
    for item, (key, label, desc, aliases) in zip(items, translations(locale, rows), strict=True):
        require(item["id"] == key and item["p"].endswith(item["n"]), f"Incorrect baseline for {key}")
        require(set(item.get("interestKeywords", [])) <= set(aliases), f"Lost alias for {key} in {locale}")
        require(item["n"] == label or item["n"] in aliases, f"Lost earlier title for {key}")
        item.update(n=label, p=item["p"].removesuffix(item["n"]) + label, d=desc, interestKeywords=aliases)
    require(all(item.get("roleHints", []) == hints.get(item["id"], []) for item in data["items"]),
            f"Role hints differ from the mapping for {name}/{locale}")
    if target.name == RELEASE:
        validate_payload(data, explicit=False)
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
    return {"catalog": name, "locale": locale, "records": len(data["items"]), "reviewed": len(rows),
            "hinted": sum("roleHints" in item for item in data["items"]), "sha256": sha,
            "idsSha256": digest(compact(sorted(item["id"] for item in data["items"])))}



def build(client=False):
    base = ROOT / "releases" / (BASE + ("-CLIENT" if client else ""))
    release = RELEASE + ("-CLIENT" if client else "")
    target = ROOT / "releases" / release

    def metadata(path):
        return strict_json((base / path).read_bytes().replace(base.name.encode(), release.encode()))

    rows = inputs()
    mapping_root = ROOT / "role-hints" / ("OZ-ROLE-HINTS-004-WEB" if client else "OZ-ROLE-HINTS-004")
    mapping = (mapping_root / "decisions.json").read_bytes()
    mapping_sha = digest(mapping)
    hints = {r["id"]: r.get("roleHints", []) for r in strict_json(mapping)}
    mapping_path = (mapping_root / "decisions.json").relative_to(ROOT).as_posix()
    manifest = metadata("MANIFEST.json")
    bundle = metadata("index.json")
    require(bundle["mappingSha256"] == manifest["mappingSha256"] == mapping_sha, "Role mapping mismatch")
    report = {"schema": "oz.taxonomy.localization.validation.v1", "status": "PASS",
              "baseline": base.name, "release": release, "files": [],
              "translationReview": "AI-assisted language review of 4,803 Topics in 18 locales. Independent native review pending."}
    for name, root_index in (("MASTER", "master-index.json"), ("MAINSTREAM", "index.json")):
        path = name.lower() + "/index.json"
        idx = read(base / path)
        for k in ("releaseManifest", "validationReport", "distributionRevision"):
            idx[k] = idx[k].replace(base.name, release)
        cat = manifest["catalogs"][name]
        idx["release"] = cat["release"] = bundle["catalogs"][name]["release"] = release.replace("TAXONOMY", "OZ-" + name)
        with ThreadPoolExecutor(max_workers=4) as pool:
            futures = [pool.submit(edition, name, lang, cat["locales"][lang],
                                  idx["locales"][lang], rows, base, target, hints) for lang in LOCALES]
            checks = [task.result() for task in futures]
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

