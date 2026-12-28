"""Reproduce the additive 18-language source release from the frozen visual editions."""
import csv
import gzip
from concurrent.futures import ThreadPoolExecutor

from build_taxonomy_2026 import BASE, PROGRAM, extend, load_rows, read, sources
from manufacture_catalogs import (ROOT, LOCALES, compact, deterministic_gzip, digest,
                                  pretty, require, save, strict_json)

RELEASE = "TAXONOMY-2026-R2"
TARGET = ROOT / "releases" / RELEASE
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


def edition(name, locale, entry, pointer, rows, symbols):
    source = (BASE / entry["fullFile"]).read_bytes()
    require(digest(source) == pointer["sha256"] == entry["fullSha256"], "Base content mismatch")
    original = strict_json(source)
    added = [r for r in rows if name == "MASTER" or r["catalog"] == name]
    data = extend(original, added)
    count = len(original["items"])
    require(data["items"][:count] == original["items"], "An earlier record changed")
    for item in data["items"][count:]:
        item["symbol"] = symbols[item["id"]]
    body = compact(data)
    sha = digest(body)
    gz = deterministic_gzip(body)
    full = f"{name.lower()}/full/{locale}.{sha}.json"
    bootstrap = full.replace("/full/", "/bootstrap/") + ".gz"
    save(TARGET / full, body, immutable=True)
    save(TARGET / bootstrap, gz, immutable=True)
    require(gzip.decompress((TARGET / bootstrap).read_bytes()) == body, "Gzip mismatch")
    entry.update(sourceUrl=pointer["url"], sourceSha256=digest(source), sourceBytes=len(source),
                 priorPayloadSha256=digest(source), fullFile=full, fullBytes=len(body), fullSha256=sha,
                 bootstrapFile=bootstrap, bootstrapBytes=len(gz), bootstrapSha256=digest(gz))
    prefix = PREFIX + "releases/" + RELEASE + "/"
    pointer.update(url=prefix + full, bytes=len(body), sha256=sha, topicCount=len(data["items"]),
                   gzipUrl=prefix + bootstrap, gzipBytes=len(gz), gzipSha256=digest(gz))
    return {"catalog": name, "locale": locale, "records": len(data["items"]), "added": len(added),
            "hinted": sum("roleHints" in item for item in data["items"]), "sha256": sha,
            "idsSha256": digest(compact(sorted(item["id"] for item in data["items"])))}


def build():
    def metadata(path):
        return strict_json((BASE / path).read_bytes().replace(BASE.name.encode(), RELEASE.encode()))

    rows = load_rows(sources()["MASTER"])
    locales = {lang: translations(rows, lang) for lang in LOCALES}
    cards = read(ROOT / "catalogs/cards/detail-v1/index.json")["entries"]
    symbols = {key: symbol for key, symbol, avatar, background in cards}
    require(all(symbols.get(r["id"]) for r in rows), "Missing Topic symbol")
    require(len(symbols) == len(cards), "Duplicate card")
    mapping = read(ROOT / "role-hints/OZ-ROLE-HINTS-001/decisions.json")
    mapping.extend({"id": r["id"], "roleHints": r["roleHints"].split("|")} for r in rows)
    require(len({r["id"] for r in mapping}) == len(mapping), "Duplicate Role assignment")
    save(ROOT / MAPPING, pretty(mapping), immutable=True)
    manifest = metadata("MANIFEST.json")
    bundle = metadata("index.json")
    bundle["mappingSha256"] = manifest["mappingSha256"] = digest(pretty(mapping))
    report = {"schema": "oz.taxonomy.additions.validation.v1", "status": "PASS",
              "baseline": BASE.name, "release": RELEASE, "files": [],
              "translationReview": "AI-assisted localization and editorial review. Independent native review pending."}
    for name, root_index in (("MASTER", "master-index.json"), ("MAINSTREAM", "index.json")):
        path = name.lower() + "/index.json"
        idx = read(BASE / path)
        for k in ("releaseManifest", "validationReport", "distributionRevision"):
            idx[k] = idx[k].replace(BASE.name, RELEASE)
        cat = manifest["catalogs"][name]
        idx["release"] = cat["release"] = bundle["catalogs"][name]["release"] = RELEASE.replace("TAXONOMY", "OZ-" + name)
        with ThreadPoolExecutor(max_workers=4) as pool:
            futures = [pool.submit(edition, name, lang, cat["locales"][lang],
                                  idx["locales"][lang], locales[lang], symbols) for lang in LOCALES]
            checks = [task.result() for task in futures]
        require(len(set((x["records"], x["hinted"], x["idsSha256"]) for x in checks)) == 1,
                "Locale identity or Role coverage mismatch")
        idx.update(topicCount=checks[0]["records"], eligibleIdsSha256=checks[0]["idsSha256"])
        idx["roleHints"].update(mappingUrl=PREFIX + MAPPING, mappingSha256=manifest["mappingSha256"],
                                hintedRecords=checks[0]["hinted"])
        idx["qualification"].update(roleHintSemanticReview="AI_ASSISTED", independentNativeReview="NOT_PERFORMED")
        report["files"].extend(checks)
        save(TARGET / path, pretty(idx), immutable=True)
        save(ROOT / root_index, pretty(idx))
        if name == "MAINSTREAM":
            save(ROOT / "mainstream.json", (TARGET / cat["locales"]["en"]["fullFile"]).read_bytes())
    save(TARGET / "MANIFEST.json", pretty(manifest), immutable=True)
    save(TARGET / "index.json", pretty(bundle), immutable=True)
    save(TARGET / "reports/validation.json", pretty(report), immutable=True)
    print(RELEASE, len(report["files"]), "editions passed")


if __name__ == "__main__":
    build()

