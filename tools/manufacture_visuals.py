"""Build both navigation releases from the frozen language editions."""
import base64
import gzip
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from manufacture_catalogs import compact, deterministic_gzip, digest, pretty, require, save, strict_json

ROOT = Path(__file__).resolve().parents[1]
RELEASES = ROOT / "releases"
BASE = "https://raw.githubusercontent.com/0pzhq/oz-taxonomy/main/releases/"


def levels(payload):
    areas = payload["l1"]
    groups = [g for a in areas for g in a["groups"]]
    return areas, groups, [b for g in groups for b in g["branches"]]


def edition(previous, target, name, locale, entry, pointer, visuals):
    source = (previous / entry["fullFile"]).read_bytes()
    require(digest(source) == entry["fullSha256"] == pointer["sha256"], "Source hash mismatch")
    payload = strict_json(source)
    nodes = levels(payload)
    ids = [n["id"] for level in nodes for n in level]
    require(len(ids) == len(set(ids)), "Duplicate navigation ID")
    if name == "MASTER":
        require(list(map(len, nodes)) == [17, 43, 365] and set(ids) == visuals.keys(), "Coverage mismatch")
    for depth, level in enumerate(nodes):
        for node in level:
            fields = visuals[node["id"]]
            expected = {"symbol", "avatar"} if depth == 0 else {"symbol"}
            require(fields.keys() == expected and fields["symbol"], "Invalid visual metadata")
            require(not node.keys() & fields.keys(), "Unexpected previous visual metadata")
            node.update(fields)
    raw = compact(payload)
    sha = digest(raw)
    gz = deterministic_gzip(raw)
    full = f"{name.lower()}/full/{locale}.{sha}.json"
    bootstrap = full.replace("/full/", "/bootstrap/") + ".gz"
    save(target / full, raw, immutable=True)
    save(target / bootstrap, gz, immutable=True)
    recovered = strict_json(gzip.decompress((target / bootstrap).read_bytes()))
    require(recovered == payload, "Gzip mismatch")
    for level in levels(recovered):
        for node in level:
            for key, value in visuals[node["id"]].items():
                require(node.pop(key) == value, "Visual mismatch")
    require(compact(recovered) == source, f"Non-visual data changed in {name}/{locale}")
    entry.update(sourceUrl=pointer["url"], sourceSha256=digest(source), sourceBytes=len(source),
                 priorPayloadSha256=digest(source), fullFile=full, fullBytes=len(raw), fullSha256=sha,
                 bootstrapFile=bootstrap, bootstrapBytes=len(gz), bootstrapSha256=digest(gz))
    prefix = BASE + target.name + "/"
    pointer.update(url=prefix + full, bytes=len(raw), sha256=sha,
                   gzipUrl=prefix + bootstrap, gzipBytes=len(gz), gzipSha256=digest(gz))
    return {"catalog": name, "locale": locale, "records": len(payload["items"]),
            "navigation": list(map(len, nodes)), "sha256": sha, "baselineBytesRecoveredExactly": True}


def build(suffix):
    visuals = strict_json((ROOT / "catalogs/navigation-visuals.json").read_bytes())
    previous = RELEASES / ("OZ-TAXONOMY-LANGUAGE-002" + suffix)
    target = RELEASES / ("OZ-TAXONOMY-VISUALS-001" + suffix)
    def metadata(path):
        return strict_json((previous / path).read_bytes().replace(previous.name.encode(), target.name.encode()))
    bundle = metadata("index.json")
    manifest = metadata("MANIFEST.json")
    report = {"schema": "oz.taxonomy.navigation.validation.v1", "status": "PASS",
              "baseline": previous.name, "files": []}
    assets = {}
    for key, fields in visuals.items():
        if "avatar" in fields:
            path = "/catalogs/avatars/v1/" + key.split(":")[-1] + ".webp"
            require(path == fields["avatar"], "Incorrect avatar path")
            data = (ROOT / path[1:]).read_bytes()
            require(data[0:4] == b"RIFF" and data[8:12] == b"WEBP", "Expected WebP")
            assets[path] = {"bytes": len(data), "sha256": digest(data)}
            fields["avatar"] = "data:image/webp;base64," + base64.b64encode(data).decode("ascii")
    require(len({x["sha256"] for x in assets.values()}) == len(assets) == 17, "Duplicate or missing avatar")
    manifest["navigationVisuals"] = {"sha256": digest((ROOT / "catalogs/navigation-visuals.json").read_bytes()),
                                     "avatars": assets}
    for name, catalog in manifest["catalogs"].items():
        filepath = name.lower() + "/index.json"
        index = strict_json((previous / filepath).read_bytes())
        for key in ("releaseManifest", "validationReport", "distributionRevision"):
            index[key] = index[key].replace(previous.name, target.name)
        revision = index["release"] + "-V1"
        index["release"] = catalog["release"] = bundle["catalogs"][name]["release"] = revision
        require(len(index["locales"]) == len(catalog["locales"]) == 18, "Locale count")
        with ThreadPoolExecutor(max_workers=4) as pool:
            tasks = [pool.submit(edition, previous, target, name, lang, entry, index["locales"][lang], visuals)
                     for lang, entry in catalog["locales"].items()]
            report["files"].extend(task.result() for task in tasks)
        save(target / filepath, pretty(index), immutable=True)
        if not suffix:
            save(ROOT / ("master-index.json" if name == "MASTER" else "index.json"), pretty(index))
            if name == "MAINSTREAM":
                save(ROOT / "mainstream.json", (target / catalog["locales"]["en"]["fullFile"]).read_bytes())
    save(target / "MANIFEST.json", pretty(manifest), immutable=True)
    save(target / "index.json", pretty(bundle), immutable=True)
    save(target / "reports/validation.json", pretty(report), immutable=True)
    print(target.name, len(report["files"]), "editions passed")


if __name__ == "__main__":
    for suffix in ("-CLIENT", ""):
        build(suffix)
