#!/usr/bin/env python3
"""Manufacture independently published catalogs from committed canonical sources.

Reads the current repository MASTER and approved MAINSTREAM indexes. No network,
manual ANYTHING list, translator, or runtime Topic identity transformation occurs.
The public subtree contains gzip objects and manifests; full JSON stays in the
release artifact for inspection. Use validate_catalogs.py independently afterwards.
"""
from __future__ import annotations

import argparse
import copy
import gzip
import hashlib
import io
import json
import re
from pathlib import Path
from urllib.parse import urlparse
from catalog_exclusions import excluded_ids, governed_sources

ROOT = Path(__file__).resolve().parents[1]
LOCALES = "en he ru ja zh-hans ko es pt-br hi de fr it pl uk nl el cs sv".split()
SCHEMA = "oz.navigator.v4.expanded-review"
COMPATIBILITY = {"minCatalogApi": 1, "maxCatalogApi": 1, "payloadSchema": SCHEMA}
CHANNELS = "website web-pwa chrome-store google-play extension standalone agent public-data".split()
OPTIONAL_CHANNELS = "website web-pwa standalone public-data".split()
ROLES = set("looking-for seek-help answers offering offer-help expertise expressing opinions experiences exploring learning debating connecting companionship networking creating collaborating organizing".split())


def require(ok, message):
    if not ok:
        raise ValueError(message)


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def compact(value):
    return json.dumps(value, ensure_ascii=False, separators=(",", ":")).encode("utf-8")


def pretty(value):
    return (json.dumps(value, ensure_ascii=False, indent=2) + "\n").encode("utf-8")


def strict_json(raw):
    def pairs(values):
        result = {}
        for key, value in values:
            require(key not in result, f"Duplicate JSON member: {key}")
            result[key] = value
        return result
    return json.loads(raw.decode("utf-8"), object_pairs_hook=pairs)


def deterministic_gzip(raw):
    target = io.BytesIO()
    with gzip.GzipFile(filename="", mode="wb", compresslevel=9, fileobj=target, mtime=0) as stream:
        stream.write(raw)
    return target.getvalue()


def save(path, raw, immutable=False):
    if immutable and path.exists():
        require(path.read_bytes() == raw, f"Immutable resource would change: {path}")
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(raw)


def local_url(repo, url):
    parsed = urlparse(url)
    prefix = "/0pzhq/oz-taxonomy/main/"
    require(parsed.scheme == "https" and parsed.netloc == "raw.githubusercontent.com" and
            parsed.path.startswith(prefix) and not parsed.query and not parsed.fragment,
            "Source index must reference committed repository resources")
    rel = Path(parsed.path[len(prefix):])
    require(not rel.is_absolute() and ".." not in rel.parts, "Unsafe source path")
    return repo / rel


def selectable(item):
    return item.get("disposition") not in ("STRUCTURE", "CONTEXT") and not item.get("retiredEditorial")


def canonical_fields(item):
    keys = ("id", "t", "o", "l", "tiers", "adult", "hasSource", "sourceParent",
            "sourceEligibility", "disposition", "promoted", "treat", "retiredEditorial",
            "roleHints", "relatedSourceIds", "activityAliasIds")
    return {k: item[k] for k in keys if k in item}


def read_sources(repo, pinned_release=None):
    if pinned_release is not None:
        require(pinned_release and Path(pinned_release).name == pinned_release and pinned_release != "..",
                "Invalid regional source release")
    indexes = {}
    for name, file in (("MASTER", "master-index.json"), ("MAINSTREAM", "index.json")):
        path = repo / "releases" / pinned_release / name.lower() / "index.json" if pinned_release else repo / file
        indexes[name] = strict_json(path.read_bytes())
    require(indexes["MASTER"]["releaseManifest"] == indexes["MAINSTREAM"]["releaseManifest"],
            "MASTER and MAINSTREAM must use the same approved source release")
    manifest_path = local_url(repo, indexes["MASTER"]["releaseManifest"])
    if pinned_release:
        require(manifest_path == repo / "releases" / pinned_release / "MANIFEST.json",
                "Regional source indexes must reference the pinned release")
    raw_manifest = manifest_path.read_bytes()
    manifest = strict_json(raw_manifest)
    require(manifest.get("schema") == "oz.role-hints.release.v1", "Unsupported source release")
    sources = {}
    for catalog in ("MASTER", "MAINSTREAM"):
        idx = indexes[catalog]
        require(idx["catalog"] == catalog and set(idx["languages"]) == set(LOCALES),
                f"{catalog}: expected 18 locale editions")
        require(set(manifest["catalogs"][catalog]["locales"]) == set(LOCALES),
                f"{catalog}: release locale mismatch")
        sources[catalog] = {}
        reference = None
        for locale in LOCALES:
            entry = manifest["catalogs"][catalog]["locales"][locale]
            raw = (manifest_path.parent / entry["fullFile"]).read_bytes()
            gz = (manifest_path.parent / entry["bootstrapFile"]).read_bytes()
            require((len(raw), digest(raw)) == (entry["fullBytes"], entry["fullSha256"]),
                    f"{catalog}/{locale}: source JSON integrity failed")
            require((len(gz), digest(gz)) == (entry["bootstrapBytes"], entry["bootstrapSha256"]),
                    f"{catalog}/{locale}: source gzip integrity failed")
            require(gzip.decompress(gz) == raw, f"{catalog}/{locale}: decoded source differs")
            require((idx["locales"][locale]["bytes"], idx["locales"][locale]["sha256"]) ==
                    (len(raw), digest(raw)), f"{catalog}/{locale}: index and release disagree")
            data = strict_json(raw)
            validate_payload(data, explicit=False)
            require(data["locale"] == locale, f"{catalog}/{locale}: locale identity mismatch")
            core = [canonical_fields(item) for item in data["items"]]
            if reference is None:
                reference = core
            require(core == reference, f"{catalog}/{locale}: canonical or role-hint parity failed")
            sources[catalog][locale] = data
    master = {i["id"]: i for i in sources["MASTER"]["en"]["items"]}
    approved = {i["id"]: i for i in sources["MAINSTREAM"]["en"]["items"]}
    require(approved.keys() <= master.keys(), "MAINSTREAM has an ungoverned canonical ID")
    for key, item in approved.items():
        left, right = canonical_fields(item), canonical_fields(master[key])
        # The approved MAINSTREAM source intentionally prunes references and
        # legacy activity aliases that fall outside its distribution inventory.
        for field in ("relatedSourceIds", "activityAliasIds"):
            require(set(left.pop(field, [])) <= set(right.pop(field, [])),
                    f"MAINSTREAM adds an ungoverned {field}: {key}")
        require(left == right, f"MAINSTREAM changes canonical fields: {key}")
    require(digest(compact(sorted(approved))) == indexes["MAINSTREAM"]["eligibleIdsSha256"],
            "Approved MAINSTREAM eligibility inventory differs")
    sources["MASTER"] = governed_sources(repo, sources["MASTER"], sources["MAINSTREAM"])
    for data in sources["MASTER"].values():
        validate_payload(data, explicit=False)
    return sources, indexes, manifest, digest(raw_manifest)


def validate_payload(data, explicit=True):
    require(data.get("version") == SCHEMA, "Unsupported payload schema")
    items = data.get("items")
    require(isinstance(items, list), "Missing canonical records")
    ids = [item.get("id") for item in items]
    require(all(isinstance(i, str) and i for i in ids) and len(ids) == len(set(ids)),
            "Duplicate or empty canonical identity")
    by_id = dict(zip(ids, items))
    require("oz:root" in by_id and by_id["oz:root"].get("sourceParent") is None, "Missing root")
    for item in items:
        require(bool(item.get("n")), f"Missing localized name: {item['id']}")
        parent = item.get("sourceParent")
        require(parent is None or parent in by_id, f"Missing parent: {item['id']}")
        visited = set()
        while parent:
            require(parent not in visited, "Source ancestry cycle")
            visited.add(parent)
            parent = by_id[parent].get("sourceParent")
        if "roleHints" in item:
            hints = item["roleHints"]
            require(1 <= len(hints) <= 6 and len(set(hints)) == len(hints) and set(hints) <= ROLES,
                    f"Invalid role hints: {item['id']}")
            require(item.get("disposition") not in ("STRUCTURE", "CONTEXT"), "Structural role hints")
    for entrance in data.get("l1", []):
        for group in entrance["groups"]:
            arrays = [group["items"], group["leaves"]]
            for branch in group["branches"]:
                arrays.append(branch["items"])
                if branch.get("topic") is not None:
                    arrays.append([branch["topic"]])
            require(all(isinstance(i, int) and not isinstance(i, bool) and 0 <= i < len(items)
                        for array in arrays for i in array), "Broken navigation reference")
    if explicit:
        selected = data.get("selectableTopicIds")
        require(isinstance(selected, list) and selected == sorted(set(selected)),
                "Selectable identities must be sorted and unique")
        require(set(selected) <= by_id.keys(), "Selectable identity has no canonical record")
        require(all(selectable(by_id[i]) for i in selected), "Structural or retired Topic selected")
    return data


def closure(data, selected):
    by_id = {item["id"]: item for item in data["items"]}
    keep = set(selected) | {"oz:root"}
    queue = list(keep)
    while queue:
        item = by_id[queue.pop()]
        refs = list(item.get("relatedSourceIds", []))
        if item.get("sourceParent"):
            refs.append(item["sourceParent"])
        for key in refs:
            require(key in by_id, f"Unknown source relationship: {key}")
            if key not in keep:
                keep.add(key)
                queue.append(key)
    return keep


def project(data, selected, keep_all=False):
    keep = {i["id"] for i in data["items"]} if keep_all else closure(data, selected)
    result = copy.deepcopy(data)
    result["items"] = [copy.deepcopy(i) for i in data["items"] if i["id"] in keep]
    index = {item["id"]: n for n, item in enumerate(result["items"])}
    def refs(values):
        return [index[data["items"][n]["id"]] for n in values if data["items"][n]["id"] in selected]
    for entrance in result["l1"]:
        groups = []
        for group in entrance["groups"]:
            group["items"] = refs(group["items"])
            group["leaves"] = refs(group["leaves"])
            group["selectable"] = False
            branches = []
            for branch in group["branches"]:
                branch["items"] = refs(branch["items"])
                key = data["items"][branch["topic"]]["id"] if branch.get("topic") is not None else None
                branch["topic"] = index[key] if key in selected else None
                if branch["items"] or branch["topic"] is not None:
                    branches.append(branch)
            group["branches"] = branches
            if group["items"] or group["leaves"] or branches:
                groups.append(group)
        entrance["groups"] = groups
    result["selectableTopicIds"] = sorted(selected)
    validate_payload(result)
    return result


def eligibility(kind):
    channels = CHANNELS if kind == "mainstream" else OPTIONAL_CHANNELS
    return {"policyId": "oz.catalog.public." + kind + ".v1", "access": "public",
            "advertise": channels, "acquire": channels, "activate": channels,
            "requiresEntitlement": False}


def publish_catalog(output, config, *, catalog_id, name, kind, path, editions, source,
                    description, country=None, localized=None):
    selected = editions[next(iter(editions))]["selectableTopicIds"]
    policy = eligibility(kind)
    manifest = {"schemaVersion": 1, "catalogId": catalog_id, "type": kind,
                "release": config["release"], "publishedAt": config["publishedAt"],
                "publisherId": config["publisher"]["id"], "compatibility": COMPATIBILITY,
                "fallbackLanguage": "en", "dependencies": [], "eligibilityPolicyId": policy["policyId"],
                "source": source, "selectableCount": len(selected),
                "selectableIdsSha256": digest(compact(selected)), "locales": {}}
    if kind in ("mainstream", "anything"):
        manifest["releaseSetId"] = config["release"]
    for locale, payload in editions.items():
        require(payload["selectableTopicIds"] == selected, "Cross-language selectable mismatch")
        raw = compact(payload)
        gz = deterministic_gzip(raw)
        filename = f"{locale}.{digest(raw)}.json"
        relative = f"/catalogs/{path}/objects/{filename}.gz"
        save(output / "public" / relative.lstrip("/"), gz, immutable=True)
        save(output / "full" / path / filename, raw, immutable=True)
        manifest["locales"][locale] = {
            "mediaType": "application/json", "decodedBytes": len(raw), "decodedSha256": digest(raw),
            "representations": {"gzip": {"encoding": "gzip", "path": relative,
                                          "bytes": len(gz), "sha256": digest(gz)}}}
    raw_manifest = pretty(manifest)
    current = f"/catalogs/{path}/manifest.json"
    immutable = f"/catalogs/{path}/releases/{config['release']}/manifest.{digest(raw_manifest)}.json"
    save(output / "public" / current.lstrip("/"), raw_manifest)
    save(output / "public" / immutable.lstrip("/"), raw_manifest, immutable=True)
    entry = {"id": catalog_id, "displayName": name,
             "localized": localized or {"en": {"name": name, "description": description}},
             "scope": "country" if country else "global", "countries": [country] if country else [],
             "type": kind, "defaultEnabled": kind == "mainstream", "autoEnableForCountry": bool(country),
             "languages": list(editions), "fallbackLanguage": "en", "availability": "available",
             "release": config["release"],
             "manifest": {"path": immutable, "sha256": digest(raw_manifest), "bytes": len(raw_manifest),
                          "currentPath": current},
             "eligibility": policy, "compatibility": COMPATIBILITY, "dependencies": [],
             "publisher": config["publisher"]}
    return entry, manifest


def publish_cards(repo, output, entrances):
    """Keep L0 immutable and serve one shared index for the lower levels."""
    areas = {area["id"] for area in entrances}
    groups = [group for area in entrances for group in area["groups"]]
    lower = {group["id"] for group in groups} | {b["id"] for group in groups for b in group["branches"]}
    canonical = set(strict_json((repo / "catalogs/navigation-visuals.json").read_bytes()))
    blocked = excluded_ids(repo)
    require(len(areas) == 17 and len(canonical) == 425 and areas | lower == canonical - blocked,
            "Source navigation and card inventory differ")
    hashes = set()
    for version, ids in ((1, areas), (2, canonical - areas)):
        directory = f"catalogs/cards/v{version}"
        index = (repo / directory / "index.json").read_bytes()
        data = strict_json(index)
        cards = data["cards"]
        require(data["version"] == version and cards.keys() == ids, f"Incorrect v{version} card inventory")
        for key, pair in cards.items():
            slug = Path(pair["background"]).stem
            if version == 1:
                require(re.fullmatch(r"[a-z0-9-]+", slug) and key == "oz:l1:mainstream:" + slug,
                        "Invalid L0 association")
            else:
                require(re.fullmatch(r"b[0-9]{3}", slug), "Invalid branch art filename")
            stem = f"/assets/oz-cards/v{version}/{slug}"
            require(pair == {"avatar": stem + "-avatar.webp", "background": stem + ".webp"},
                    f"Incorrect card pair for {key}")
            for path in pair.values():
                raw = (repo / directory / Path(path).name).read_bytes()
                require(raw[:4] == b"RIFF" and raw[8:12] == b"WEBP" and
                        int.from_bytes(raw[4:8], "little") + 8 == len(raw), f"Invalid card WebP: {path}")
                checksum = digest(raw)
                require(checksum not in hashes, f"Duplicate card artwork: {path}")
                hashes.add(checksum)
                save(output / "public" / path[1:], raw, immutable=True)
        if version == 2:
            # All images have neutral filenames. Never expose excluded navigation IDs.
            index = compact({"version": version, "cards": {k: v for k, v in cards.items() if k in lower}})
        save(output / "public" / directory / "index.json", index, immutable=True)


def geographic_index(master, entities, cards):
    """Bind reviewed IDs to their own nearest navigation backgrounds."""
    rows = master["items"]
    parents = {row["id"]: row.get("sourceParent") for row in rows}
    groups, branches = {}, {}
    for area in master["l1"]:
        for group in area["groups"]:
            for index in group["items"]:
                groups[rows[index]["id"]] = group["id"]
            for branch in group["branches"]:
                branches[branch["id"]] = branch["id"]
                if branch.get("topic") is not None:
                    branches[rows[branch["topic"]]["id"]] = branch["id"]
                for index in branch["items"]:
                    branches[rows[index]["id"]] = branch["id"]

    avatars = {}
    for slug, entity in entities.items():
        require(re.fullmatch(r"g[0-9]{3}", slug) and entity["ids"], "Invalid geographic identity")
        for key in entity["ids"]:
            require(key in parents and key not in avatars, f"Unknown or duplicate geographic ID: {key}")
            avatars[key] = f"/assets/oz-cards/geo-v1/{slug}.webp"
    topics = {}
    for key in parents:
        if key not in avatars:
            continue
        current, group = key, None
        while current and current not in branches:
            group = group or groups.get(current)
            current = parents[current]
        owner = branches.get(current, group)
        require(owner in cards, f"Missing geographic parent artwork: {key}")
        topics[key] = {"avatar": avatars[key], "background": cards[owner]["background"]}
    return {"version": 1, "topics": topics}


def publish_additional_cards(repo, output, master):
    source = repo / "catalogs/cards/geo-v1"
    data = strict_json((source / "entities.json").read_bytes())
    require(data["version"] == 1 and len(data["entities"]) == 212, "Invalid geographic inventory")
    public = output / "public"
    cards = strict_json((public / "catalogs/cards/v2/index.json").read_bytes())["cards"]
    index = geographic_index(master, data["entities"], cards)
    require(len(index["topics"]) == 1286, "Incomplete geographic assignments")
    branches = strict_json((repo / "catalogs/cards/branches-v1/index.json").read_bytes())
    parents = {item.get("sourceParent") for item in master["items"]}
    backgrounds = {card["background"] for card in cards.values()}
    require(branches["version"] == 1 and len(branches["cards"]) == 525 and
            branches["cards"].keys() <= parents - cards.keys() - index["topics"].keys(),
            "Invalid expandable branch inventory")
    for card in branches["cards"].values():
        require(re.fullmatch(r"/assets/oz-cards/branches-v1/x[0-9]{3}\.webp", card["avatar"]) and
                card["background"] in backgrounds, "Invalid expandable branch artwork")
    hashes = set()
    for folder, payload, field in (("geo-v1", index, "topics"), ("branches-v1", branches, "cards")):
        for path in sorted({pair["avatar"] for pair in payload[field].values()}):
            raw = (repo / "catalogs/cards" / folder / Path(path).name).read_bytes()
            require(raw[:4] == b"RIFF" and raw[8:12] == b"WEBP" and
                    int.from_bytes(raw[4:8], "little") + 8 == len(raw), f"Invalid card WebP: {path}")
            hashes.add(digest(raw))
            save(public / path[1:], raw, immutable=True)
        save(public / "catalogs/cards" / folder / "index.json", compact(payload), immutable=True)
    require(len(hashes) == len(data["entities"]) + len(branches["cards"]), "Duplicate avatar artwork")


def manufacture(repo, output, config, include_regions=True, include_candidates=False):
    publication_kind = "review-candidate" if include_candidates else "production"
    existing_receipt = output / "PUBLICATION.json"
    if existing_receipt.exists():
        require(strict_json(existing_receipt.read_bytes()).get("publicationKind") == publication_kind,
                "Use separate output directories for production and review-candidate publications")
    sources, indexes, source_manifest, manifest_digest = read_sources(repo)
    publish_cards(repo, output, sources["MASTER"]["en"]["l1"])
    publish_additional_cards(repo, output, sources["MASTER"]["en"])
    neutral = Path("catalogs/cards/neutral-v1/index.json")
    library = strict_json((repo / neutral).read_bytes())
    require(set(library["byAncestor"]) == {area["id"] for area in sources["MASTER"]["en"]["l1"]}
            and set(library["byAncestor"].values()) == set(library["palettes"])
            and library["rows"] == list(range(6)), "Invalid neutral card palettes")
    save(output / "public" / neutral, compact(library), immutable=True)
    master_selected = {i["id"] for i in sources["MASTER"]["en"]["items"] if selectable(i)}
    mainstream_selected = {i["id"] for i in sources["MAINSTREAM"]["en"]["items"] if selectable(i)}
    anything_selected = master_selected - mainstream_selected
    require(mainstream_selected <= master_selected, "MAINSTREAM is not a selectable subset")
    partition = {"master": sorted(master_selected), "mainstream": sorted(mainstream_selected),
                 "anything": sorted(anything_selected)}
    require(not mainstream_selected & anything_selected and
            mainstream_selected | anything_selected == master_selected, "Partition invariant failed")
    registry = {"schemaVersion": 1, "registryId": config["registryId"],
                "generation": config["generation"], "publishedAt": config["publishedAt"],
                "trust": {"mode": "same-origin-https", "description": "Registry authority uses the approved HTTPS origin; immutable manifest and payload bytes are SHA-256 verified."},
                "catalogs": []}
    reports = {"schema": "oz.catalog.manufacturing-report.v1", "release": config["release"],
               "sourceCommit": config.get("globalSourceRevision", config["sourceRevision"]), "sourceManifestSha256": manifest_digest,
               "sourceRelease": source_manifest["release"], "selectablePredicate": "disposition not in STRUCTURE/CONTEXT and retiredEditorial is not true",
               "catalogs": {}, "languages": LOCALES, "publicationKind": publication_kind,
               "heldRegionalCatalogs": [],
               "partition": {"master": len(master_selected), "mainstream": len(mainstream_selected),
                             "anything": len(anything_selected), "intersection": 0,
                             "unionEqualsMaster": True},
               "translationReview": config.get("translationReview", "Existing qualified editions preserved; no new global translation or native review claimed.")}
    for name, kind, selected in (("MAINSTREAM", "mainstream", mainstream_selected),
                                 ("ANYTHING", "anything", anything_selected)):
        src_catalog = "MAINSTREAM" if kind == "mainstream" else "MASTER"
        editions = {locale: project(sources[src_catalog][locale], selected, kind == "mainstream")
                    for locale in LOCALES}
        source = {"revision": source_manifest["catalogs"][src_catalog]["release"],
                  "sha256": source_manifest["catalogs"][src_catalog]["locales"]["en"]["fullSha256"],
                  "taxonomyRevision": config.get("globalSourceRevision", config["sourceRevision"]),
                  "provenance": indexes[src_catalog]["releaseManifest"]}
        global_config = {**config,
                         "release": config.get("globalRelease", config["release"]),
                         "publishedAt": config.get("globalPublishedAt", config["publishedAt"])}
        # A global catalog is described in every language it is published in.
        descriptions = json.loads((repo / "catalogs/governance/catalog-descriptions.json").read_text(encoding="utf-8"))[kind]
        require(set(descriptions) == set(editions), f"Catalog description languages differ from editions: {name}")
        require(all(isinstance(text, str) and text.strip() for text in descriptions.values()), f"Missing catalog description: {name}")
        entry, manifest = publish_catalog(
            output, global_config, catalog_id=("oz.catalog.navigator.mainstream" if kind == "mainstream" else "oz.catalog.global.anything"),
            name=name, kind=kind, path="global/" + kind, editions=editions, source=source,
            description=descriptions["en"],
            localized={locale: {"name": name, "description": descriptions[locale]} for locale in editions})
        registry["catalogs"].append(entry)
        reports["catalogs"][name] = {"id": entry["id"], "sourceRecordCount": len(sources[src_catalog]["en"]["items"]),
                                     "recordCount": len(editions["en"]["items"]), "selectableCount": len(selected),
                                     "structuralOrSupportingCount": len(editions["en"]["items"]) - len(selected),
                                     "selectableIdsSha256": manifest["selectableIdsSha256"],
                                     "localeCount": len(editions)}
    if include_regions:
        from manufacture_regions import manufacture_regions
        # Independently qualified regional editions retain their original labels and
        # ancestors when global catalog language changes. Validate the full pinned
        # source (including the current exclusion ledger) before using it.
        pins = set()
        for path in (repo / "catalogs/sources").glob("*.json"):
            source = strict_json(path.read_bytes())
            if include_candidates or source["releaseStatus"] == "RELEASE_QUALIFIED":
                pin = source["masterBaseline"]
                pins.add((pin["release"], pin["masterSha256"]))
        require(len(pins) <= 1, "Regional catalogs require a common MASTER baseline")
        if pins:
            release, master_hash = pins.pop()
            if release != source_manifest["release"]:
                del sources
                sources, _, source_manifest, _ = read_sources(repo, release)
            require((source_manifest["release"], source_manifest["sourceMasterSha256"]) == (release, master_hash),
                    "Regional MASTER baseline mismatch")
        for entry, report in manufacture_regions(repo, output, config, sources["MASTER"], include_candidates):
            if entry is None:
                reports["heldRegionalCatalogs"].append(report)
                continue
            registry["catalogs"].append(entry)
            reports["catalogs"][entry["displayName"]] = report
    save(output / "public/catalogs/catalogs.json", pretty(registry))
    for filename in ("registry-v1.schema.json", "manifest-v1.schema.json"):
        save(output / "public/catalogs/schema" / filename, (repo / "catalogs/schema" / filename).read_bytes())
    save(output / "reports/partition.json", pretty(partition))
    save(output / "reports/manufacturing.json", pretty(reports))
    inventory = [{"path": file.relative_to(output / "public").as_posix(), "bytes": file.stat().st_size,
                  "sha256": digest(file.read_bytes())} for file in sorted((output / "public").rglob("*")) if file.is_file()]
    save(output / "PUBLICATION.json", pretty({"schema": "oz.catalog.publication.v1", "release": config["release"],
                                            "publicationKind": publication_kind,
                                            "fileCount": len(inventory), "bytes": sum(i["bytes"] for i in inventory),
                                            "files": inventory}))
    return reports


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", type=Path, default=ROOT)
    parser.add_argument("--output-dir", type=Path, default=ROOT / "releases/OZ-CATALOG-002")
    parser.add_argument("--release-config", type=Path, default=ROOT / "catalogs/release.json")
    parser.add_argument("--without-regions", action="store_true")
    parser.add_argument("--include-candidates", action="store_true",
                        help="Build a separate review-only publication including source-qualified regional candidates")
    args = parser.parse_args()
    try:
        result = manufacture(args.repo.resolve(), args.output_dir.resolve(),
                             strict_json(args.release_config.read_bytes()), not args.without_regions, args.include_candidates)
    except (ValueError, KeyError, OSError, TypeError) as exc:
        parser.exit(1, f"Catalog manufacturing failed: {exc}\n")
    print(json.dumps({"release": result["release"], "partition": result["partition"],
                      "catalogs": result["catalogs"]}, indent=2))


if __name__ == "__main__":
    main()
