"""Reproduce the additive 18-language source release from the frozen visual editions."""
import argparse
import csv
import gzip
from concurrent.futures import ThreadPoolExecutor

from build_taxonomy_2026 import BASE, PROGRAM, extend, load_rows, read, sources
from manufacture_catalogs import (ROOT, LOCALES, compact, deterministic_gzip, digest,
                                  pretty, require, save, strict_json, validate_payload)

RELEASE = "TAXONOMY-2026-R2"
PREFIX = "https://raw.githubusercontent.com/0pzhq/oz-taxonomy/main/"
MAPPING = "role-hints/OZ-ROLE-HINTS-003/decisions.json"


def translations(rows, locale):
    if locale == "en":
        return rows
    with (PROGRAM / "i18n" / (locale + ".tsv")).open(encoding="utf8", newline="") as stream:
        translated = list(csv.DictReader(stream, delimiter="\t", quoting=csv.QUOTE_NONE))
    require([r["id"] for r in translated] == [r["id"] for r in rows], f"Translation mismatch in {locale}")
    for entry in translated:
        require(set(entry) == {"id", "name", "definition", "search"} and
                all(v and v == v.strip() for v in entry.values()), f"Incomplete {locale}/{entry['id']}")
    return [{**row, **translation} for row, translation in zip(rows, translated)]


def edition(name, locale, entry, pointer, rows, symbols, base, target, hints):
    source = (base / entry["fullFile"]).read_bytes()
    require(digest(source) == pointer["sha256"] == entry["fullSha256"], "Base content mismatch")
    original = strict_json(source)
    added = [r for r in rows if name == "MASTER" or r["catalog"] == name]
    count = len(original["items"])
    if target.name == RELEASE:
        data = extend(original, added)
    else:
        # Validate the published language graph under its own contract before applying Client roles.
        shared = ROOT / "releases" / RELEASE
        meta = read(shared / "MANIFEST.json")["catalogs"][name]["locales"][locale]
        raw = (shared / meta["fullFile"]).read_bytes()
        require(digest(raw) == meta["fullSha256"], f"Incorrect shared edition for {name}/{locale}")
        data = strict_json(raw)
        validate_payload(data, explicit=False)
        require([i["id"] for i in data["items"][count:]] == [r["id"] for r in added], "Added IDs differ")
        for item in data["items"]:
            roles = hints.get(item["id"])
            if roles:
                item["roleHints"] = roles
            else:
                item.pop("roleHints", None)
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
    return {"catalog": name, "locale": locale, "records": len(data["items"]), "added": len(added),
            "hinted": sum("roleHints" in item for item in data["items"]), "sha256": sha,
            "idsSha256": digest(compact(sorted(item["id"] for item in data["items"])))}


def build(client=False):
    # Client and website use the extended Role vocabulary. Keep the public root indexes independent.
    base = BASE.with_name(BASE.name + "-CLIENT") if client else BASE
    release = RELEASE + "-CLIENT" if client else RELEASE
    target = ROOT / "releases" / release
    mapping_path = "role-hints/OZ-ROLE-HINTS-003-WEB/decisions.json" if client else MAPPING

    def metadata(path):
        return strict_json((base / path).read_bytes().replace(base.name.encode(), release.encode()))

    rows = load_rows(sources()["MASTER"])
    locales = {lang: translations(rows, lang) for lang in LOCALES}
    cards = read(ROOT / "catalogs/cards/detail-v1/index.json")["entries"]
    symbols = {key: symbol for key, symbol, avatar, background in cards}
    require(all(symbols.get(r["id"]) for r in rows), "Missing Topic symbol")
    require(len(symbols) == len(cards), "Duplicate card")
    if client:
        mapping = read(ROOT / mapping_path)
        expected = read((ROOT / mapping_path).with_name("MANIFEST.json"))
        require(digest(pretty(mapping)) == expected["mappingSha256"], "Invalid Client Role mapping")
    else:
        mapping = read(ROOT / "role-hints/OZ-ROLE-HINTS-001/decisions.json")
        mapping.extend({"id": r["id"], "roleHints": r["roleHints"].split("|")} for r in rows)
        save(ROOT / mapping_path, pretty(mapping), immutable=True)
    require(len({r["id"] for r in mapping}) == len(mapping), "Duplicate Role assignment")
    hints = {r["id"]: r.get("roleHints", []) for r in mapping}
    manifest = metadata("MANIFEST.json")
    bundle = metadata("index.json")
    bundle["mappingSha256"] = manifest["mappingSha256"] = digest(pretty(mapping))
    report = {"schema": "oz.taxonomy.additions.validation.v1", "status": "PASS",
              "baseline": base.name, "release": release, "files": [],
              "translationReview": "AI-assisted localization and editorial review. Independent native review pending."}
    for name, root_index in (("MASTER", "master-index.json"), ("MAINSTREAM", "index.json")):
        path = name.lower() + "/index.json"
        idx = read(base / path)
        for k in ("releaseManifest", "validationReport", "distributionRevision"):
            idx[k] = idx[k].replace(base.name, release)
        cat = manifest["catalogs"][name]
        idx["release"] = cat["release"] = bundle["catalogs"][name]["release"] = release.replace("TAXONOMY", "OZ-" + name)
        with ThreadPoolExecutor(max_workers=4) as pool:
            futures = [pool.submit(edition, name, lang, cat["locales"][lang],
                                  idx["locales"][lang], locales[lang], symbols, base, target, hints) for lang in LOCALES]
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

