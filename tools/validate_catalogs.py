#!/usr/bin/env python3
"""Independently qualify the delivered catalog publication and source partition."""
from __future__ import annotations

import argparse
import gzip
import hashlib
import json
from pathlib import Path
import re
from urllib.parse import urlparse
from catalog_exclusions import governed_sources, excluded_ids

ROOT = Path(__file__).resolve().parents[1]
LOCALES = set("en he ru ja zh-hans ko es pt-br hi de fr it pl uk nl el cs sv".split())
PATH = re.compile(r"^/catalogs/(?:[A-Za-z0-9][A-Za-z0-9._-]*/)*[A-Za-z0-9][A-Za-z0-9._-]*$")
MAX_DECODED = 20 * 1024 * 1024
MAX_TRANSFER = 4 * 1024 * 1024


def need(condition, message):
    if not condition:
        raise ValueError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def parse(raw):
    def unique_pairs(pairs):
        obj = {}
        for key, value in pairs:
            need(key not in obj, "Duplicate JSON member")
            obj[key] = value
        return obj
    return json.loads(raw.decode("utf-8"), object_pairs_hook=unique_pairs)


def selected_digest(values):
    return sha(json.dumps(values, ensure_ascii=False, separators=(",", ":")).encode("utf-8"))


def resource(public, path):
    need(isinstance(path, str) and PATH.fullmatch(path) is not None, "Unsafe catalog resource path")
    need(not any(part in (".", "..") for part in path.split("/")), "Catalog path traversal")
    resolved = (public / path.lstrip("/")).resolve()
    need(resolved.is_relative_to(public.resolve()), "Catalog resource escapes publication")
    return resolved


def canonical(item):
    names = ("id", "t", "o", "adult", "hasSource", "sourceParent", "sourceEligibility",
             "disposition", "retiredEditorial", "roleHints", "relatedSourceIds", "activityAliasIds")
    return {key: item[key] for key in names if key in item}


def source_editions(repo, release=None):
    result = {}
    navigation = parse((repo / "catalogs/navigation-visuals.json").read_bytes())
    for name, filename in (("mainstream", "index.json"), ("anything", "master-index.json")):
        index = repo / filename
        if release is not None:
            need(release and Path(release).name == release and release != "..", "Invalid source release")
            index = repo / "releases" / release / ("master" if name == "anything" else "mainstream") / "index.json"
        idx = parse(index.read_bytes())
        if release is not None:
            need(idx["distributionRevision"] == release, "Unexpected source release")
        result[name] = {}
        for locale, desc in idx["locales"].items():
            prefix = "/0pzhq/oz-taxonomy/main/"
            path = urlparse(desc["url"]).path
            need(path.startswith(prefix), "Unexpected source repository")
            raw = (repo / path[len(prefix):]).read_bytes()
            need(sha(raw) == desc["sha256"] and len(raw) == desc["bytes"], "Source edition digest differs")
            result[name][locale] = parse(raw)
            if filename == "master-index.json":
                areas = result[name][locale]["l1"]
                groups = [g for a in areas for g in a["groups"]]
                branches = [b for g in groups for b in g["branches"]]
                need((len(areas), len(groups), len(branches)) == (17, 43, 365) and
                     {n["id"] for n in areas + groups + branches} == navigation.keys(),
                     f"MASTER navigation coverage mismatch: {locale}")
    result["anything"] = governed_sources(repo, result["anything"], result["mainstream"])
    return result


def inspect_cards(public, repo):
    navigation = parse((repo / "catalogs/navigation-visuals.json").read_bytes())
    areas = {key for key, node in navigation.items() if "avatar" in node}
    blocked = excluded_ids(repo)
    images, cards = set(), {}
    for version, ids in ((1, areas), (2, navigation.keys() - areas)):
        path = f"/catalogs/cards/v{version}/index.json"
        source = repo / path[1:]
        raw = resource(public, path).read_bytes()
        original = parse(source.read_bytes())
        need(original["version"] == version and original["cards"].keys() == ids,
             "Source card index differs from canonical navigation")
        active = {k: v for k, v in original["cards"].items() if k not in blocked}
        need(parse(raw) == {"version": version, "cards": active}, "Card index differs from source")
        if version == 1:
            need(raw == source.read_bytes(), "Original L0 index changed")
        cards.update(active)
        for key, pair in original["cards"].items():
            slug = key.rsplit(":", 1)[-1] if version == 1 else Path(pair["background"]).stem
            pattern = r"[a-z0-9-]+" if version == 1 else r"b[0-9]{3}"
            need(re.fullmatch(pattern, slug), "Invalid card filename")
            stem = f"/assets/oz-cards/v{version}/{slug}"
            need(pair == {"avatar": stem + "-avatar.webp", "background": stem + ".webp"},
                 f"Card association mismatch: {key}")
            for image in pair.values():
                target = (public / image[1:]).resolve()
                need(target.is_relative_to(public.resolve()), "Card path escapes publication")
                data = target.read_bytes()
                need(data == (source.parent / target.name).read_bytes() and data[8:12] == b"WEBP",
                     f"Card artwork differs from source: {image}")
                images.add(sha(data))
    need(len(areas) == 17 and len(navigation) == 425 and len(images) == 850, "Incomplete or duplicate artwork")
    return cards


def inspect_avatar(public, directory, path):
    file = (public / path[1:]).resolve()
    need(file.is_relative_to(public.resolve()), "Avatar escaped publication")
    raw = file.read_bytes()
    need(raw == (directory / file.name).read_bytes() and raw[8:12] == b"WEBP",
         f"Avatar differs from source: {path}")
    # The extended WebP header stores the alpha flag and canvas dimensions minus one.
    need(len(raw) >= 30 and raw[12:16] == b"VP8X" and raw[20] & 0x10 and
         int.from_bytes(raw[24:27], "little") == int.from_bytes(raw[27:30], "little") == 255,
         f"Expected a transparent 256-pixel avatar: {path}")
    return sha(raw)


def inspect_geography(public, repo, master, cards):
    directory = repo / "catalogs/cards/geo-v1"
    source = parse((directory / "entities.json").read_bytes())
    index = parse(resource(public, "/catalogs/cards/geo-v1/index.json").read_bytes())
    entities, topics = source["entities"], index["topics"]
    need(source["version"] == index["version"] == 1 and len(entities) == 212 and len(topics) == 1286,
         "Unexpected geographic inventory")
    labels = {entity["label"]: slug for slug, entity in entities.items()}
    need(len(labels) == len(entities), "Duplicate geographic label")
    images, expected = set(), {}
    for slug, entity in entities.items():
        need(re.fullmatch(r"g[0-9]{3}", slug) and entity["ids"], "Invalid geographic identity")
        path = f"/assets/oz-cards/geo-v1/{slug}.webp"
        images.add(inspect_avatar(public, directory, path))
        for key in entity["ids"]:
            need(key not in expected, "Duplicate geographic assignment")
            expected[key] = path
    need(len(images) == len(entities) and topics.keys() == expected.keys(), "Geographic artwork mismatch")
    # English labels serve only as an independent audit of reviewed canonical IDs.
    aliases = {"Eastern Asia": "East Asia", "Southern Asia": "South Asia", "Eastern Africa": "East Africa",
               "Northern Africa": "North Africa", "Western Africa": "West Africa"}
    rows = master["items"]
    by_id = {row["id"]: row for row in rows}
    groups = {rows[i]["id"]: g["id"] for a in master["l1"] for g in a["groups"] for i in g["items"]}
    branches = {}
    for area in master["l1"]:
        for group in area["groups"]:
            for branch in group["branches"]:
                branches[branch["id"]] = branch["id"]
                for i in branch["items"] + [branch.get("topic")]:
                    if i is not None:
                        branches[rows[i]["id"]] = branch["id"]
    for key, row in by_id.items():
        label = aliases.get(row["n"], row["n"])
        parent = by_id.get(row.get("sourceParent"), {})
        is_state = label == "Georgia" and parent.get("n") == "United States"
        need((key in expected) == (label in labels and not is_state), f"Geographic scope mismatch: {key}")
        if key not in expected:
            continue
        need(expected[key].endswith("/" + labels[label] + ".webp"), f"Geographic identity mismatch: {key}")
        ancestry = [key]
        while by_id[ancestry[-1]].get("sourceParent"):
            ancestry.append(by_id[ancestry[-1]]["sourceParent"])
        owner = next((owners[ancestor] for owners in (branches, groups) for ancestor in ancestry
                      if ancestor in owners), None)
        need(owner in cards and topics[key] == {"avatar": expected[key], "background": cards[owner]["background"]},
             f"Geographic card association mismatch: {key}")
    return topics


def inspect_expandable(public, repo, master, cards, geography):
    directory = repo / "catalogs/cards/branches-v1"
    index = parse(resource(public, "/catalogs/cards/branches-v1/index.json").read_bytes())
    need(index == parse((directory / "index.json").read_bytes()) and index["version"] == 1,
         "Expandable branch index differs from source")
    parents = {row.get("sourceParent") for row in master["items"]}
    backgrounds = {card["background"] for card in cards.values()}
    hashes = set()
    for key, pair in index["cards"].items():
        need(key in parents and key not in cards and key not in geography, f"Invalid expandable branch: {key}")
        need(re.fullmatch(r"/assets/oz-cards/branches-v1/x[0-9]{3}\.webp", pair["avatar"]) and
             pair["background"] in backgrounds, f"Invalid branch artwork: {key}")
        hashes.add(inspect_avatar(public, directory, pair["avatar"]))
    need(len(hashes) == len(index["cards"]) == 525, "Incomplete expandable artwork")
    return index["cards"]


def inspect_publication(release, repo=ROOT, schema=True, allow_candidates=False):
    public = release / "public"
    publication = parse((release / "PUBLICATION.json").read_bytes())
    publication_kind = publication.get("publicationKind")
    need(publication_kind in ("production", "review-candidate"), "Publication purpose is not declared")
    need(publication_kind == "production" or allow_candidates,
         "Review-candidate publication requires --allow-candidates and cannot be treated as production-qualified")
    registry_raw = (public / "catalogs/catalogs.json").read_bytes()
    registry = parse(registry_raw)
    schemas = {}
    if schema:
        from jsonschema import Draft202012Validator
        for name in ("registry", "manifest"):
            spec = parse((repo / f"catalogs/schema/{name}-v1.schema.json").read_bytes())
            Draft202012Validator.check_schema(spec)
            schemas[name] = Draft202012Validator(spec)
        schemas["registry"].validate(registry)
    need(registry["trust"]["mode"] == "same-origin-https", "Unsupported trust contract")
    need(len(registry["catalogs"]) == len({e["id"] for e in registry["catalogs"]}), "Duplicate catalog ID")
    entries = {e["id"]: e for e in registry["catalogs"]}
    cards = inspect_cards(public, repo)
    areas = {key for key in cards if key.startswith("oz:l1:")}
    visible = {locale: set() for locale in LOCALES}
    descriptions = parse((repo / "catalogs/governance/catalog-descriptions.json").read_bytes())
    sources = source_editions(repo)
    pinned_masters = {}
    geography = inspect_geography(public, repo, sources["anything"]["en"], cards)
    expandable = inspect_expandable(public, repo, sources["anything"]["en"], cards, geography)
    assigned = geography.keys() | expandable.keys()
    delivered = {locale: set() for locale in LOCALES}
    blocked_ids = excluded_ids(repo)
    regional_sources = {parse(p.read_bytes())["catalogId"]: parse(p.read_bytes())
                        for p in (repo / "catalogs/sources").glob("*.json")}
    governance = parse((repo / "catalogs/governance/canonical-additions.json").read_bytes())
    governed = {row["id"]: row for row in governance["concepts"]}
    output = {}
    pair = {}
    total_payloads = 0
    for entry in entries.values():
        if entry["availability"] != "available":
            continue
        pointer = entry["manifest"]
        raw = resource(public, pointer["path"]).read_bytes()
        need((len(raw), sha(raw)) == (pointer["bytes"], pointer["sha256"]), "Manifest integrity failed")
        if "currentPath" in pointer:
            need(resource(public, pointer["currentPath"]).read_bytes() == raw, "Current manifest alias differs")
        manifest = parse(raw)
        if schema:
            schemas["manifest"].validate(manifest)
        for a, b in (("id", "catalogId"), ("type", "type"), ("release", "release"),
                     ("fallbackLanguage", "fallbackLanguage"), ("compatibility", "compatibility"),
                     ("dependencies", "dependencies")):
            need(entry[a] == manifest[b], f"Registry/manifest mismatch: {a}")
        need(entry["publisher"]["id"] == manifest["publisherId"], "Publisher authority mismatch")
        need(entry["eligibility"]["policyId"] == manifest["eligibilityPolicyId"], "Eligibility context mismatch")
        need(set(entry["languages"]) == set(manifest["locales"]), "Locale inventory mismatch")
        need(entry["fallbackLanguage"] in entry["languages"], "Missing fallback locale")
        need(manifest["compatibility"]["minCatalogApi"] <= 1 <= manifest["compatibility"]["maxCatalogApi"],
             "Incompatible catalog API")
        need(entry["eligibility"]["access"] == "public" and not entry["eligibility"]["requiresEntitlement"],
             "Gated content in public static publication")
        if entry["type"] != "mainstream":
            for action in ("advertise", "acquire", "activate"):
                need(not set(entry["eligibility"][action]) & {"chrome-store", "google-play", "extension", "agent"},
                     "Unqualified optional catalog enabled for restricted distribution")
        for dep in entry["dependencies"]:
            need(dep["id"] in entries and entries[dep["id"]].get("release") == dep["release"], "Missing dependency")
        baseline = None
        baseline_core = None
        kind = entry["type"]
        if kind in ("mainstream", "anything"):
            need(set(entry["languages"]) == LOCALES, "Globals must have all 18 locales")
            # The locale payloads can all be correct even when the registry
            # displays English-only or obsolete descriptions to every user.
            expected = {locale: {"name": entry["displayName"], "description": value}
                        for locale, value in descriptions[kind].items()}
            need(set(expected) == LOCALES and entry.get("localized") == expected,
                 f"Global registry translations differ from source: {kind}")
        elif kind == "regional":
            need(entry["id"] in regional_sources, "Regional publication has no reviewed source")
            regional = regional_sources[entry["id"]]
            if regional.get("releaseStatus") != "RELEASE_QUALIFIED":
                need(allow_candidates and publication_kind == "review-candidate",
                     "Regional candidate has not completed its release review")
            else:
                need(regional["review"]["nativeHumanReview"] == "COMPLETED",
                     "Regional release has not completed its native review")
        for locale, desc in manifest["locales"].items():
            need(desc["decodedBytes"] <= MAX_DECODED, "Decoded resource exceeds budget")
            need(desc["representations"], "Missing resource representation")
            decoded = None
            for encoding, representation in desc["representations"].items():
                need(representation["encoding"] == encoding, "Codec mismatch")
                wire = resource(public, representation["path"]).read_bytes()
                need(len(wire) <= MAX_TRANSFER and len(wire) == representation["bytes"], "Transfer size mismatch")
                need(sha(wire) == representation["sha256"], "Transfer integrity failed")
                if encoding == "gzip":
                    import io
                    with gzip.GzipFile(fileobj=io.BytesIO(wire), mode="rb") as stream:
                        value = stream.read(MAX_DECODED + 1)
                else:
                    need(encoding == "identity", "Unsupported representation")
                    value = wire
                need((len(value), sha(value)) == (desc["decodedBytes"], desc["decodedSha256"]),
                     "Decoded resource integrity failed")
                need(decoded is None or value == decoded, "Representations differ")
                decoded = value
            payload = parse(decoded)
            # Check every delivered edition, including supporting records, references,
            # and regional candidates; never rely only on the selectable partition.
            need(not any(key.encode("utf-8") in decoded for key in blocked_ids),
                 f"Excluded canonical ID in {entry['id']}/{locale}")
            need(payload["version"] == "oz.navigator.v4.expanded-review" and payload["locale"] == locale,
                 "Payload schema/locale mismatch")
            rows = payload["items"]
            ids = [r["id"] for r in rows]
            by_id = {r["id"]: r for r in rows}
            need(len(ids) == len(by_id), "Duplicate canonical identity")
            choices = payload["selectableTopicIds"]
            choice_set = set(choices)
            need(choices == sorted(set(choices)) and set(choices) <= set(ids), "Invalid selectable identities")
            need((len(choices), selected_digest(choices)) == (manifest["selectableCount"], manifest["selectableIdsSha256"]),
                 "Selectable count or digest mismatch")
            need(all(by_id[key].get("disposition") not in ("STRUCTURE", "CONTEXT") and
                     not by_id[key].get("retiredEditorial") for key in choices), "Nonselectable record exposed")
            need("oz:root" in by_id and by_id["oz:root"].get("sourceParent") is None, "Canonical root missing")
            for row in rows:
                seen = set()
                parent = row.get("sourceParent")
                while parent:
                    need(parent in by_id and parent not in seen, "Broken/cyclic canonical ancestry")
                    seen.add(parent)
                    parent = by_id[parent].get("sourceParent")
            for entrance in payload["l1"]:
                for group in entrance["groups"]:
                    need(group.get("selectable") is False, "Synthetic group became selectable")
                    arrays = [group["items"], group["leaves"]]
                    for branch in group["branches"]:
                        arrays.append(branch["items"])
                        if branch.get("topic") is not None:
                            arrays.append([branch["topic"]])
                    for indices in arrays:
                        need(all(isinstance(n, int) and not isinstance(n, bool) and 0 <= n < len(rows) for n in indices),
                             "Broken navigation index")
                        need(all(rows[n]["id"] in choice_set for n in indices), "Navigation exposes supporting-only record")
            if baseline is None:
                baseline = choices
                baseline_core = {key: canonical(row) for key, row in by_id.items()}
            need(choices == baseline and {key: canonical(row) for key, row in by_id.items()} == baseline_core,
                 "Cross-language canonical or role-hint mismatch")
            if kind in sources:
                original = {row["id"]: row for row in sources[kind][locale]["items"]}
                need(all(key in original and row == original[key] for key, row in by_id.items()),
                     "Source record changed during manufacture")
                need(len(payload["l1"]) == 17 and {a["id"] for a in payload["l1"]} == areas,
                     f"Global entrance compatibility changed: {kind}/{locale}")
                delivered[locale].update(by_id.keys() & assigned)
                groups = [g for area in payload["l1"] for g in area["groups"]]
                for node in payload["l1"] + groups + [b for g in groups for b in g["branches"]]:
                    need(node["id"] in cards, f"Missing card for {kind}/{locale}/{node['id']}")
                    visible[locale].add(node["id"])
            elif kind == "regional":
                need(entry["id"] in regional_sources, "Regional publication has no reviewed source")
                regional = regional_sources[entry["id"]]
                need(choice_set == {row["id"] for row in regional["items"]}, "Regional inventory differs from source")
                # A globally adopted concept can still be new relative to the
                # frozen MASTER against which this regional edition was reviewed.
                pin = regional["masterBaseline"]
                release = pin["release"]
                if release not in pinned_masters:
                    pinned_masters[release] = source_editions(repo, release)["anything"]
                baseline_data = pinned_masters[release][locale]
                need(baseline_data["masterSha256"] == pin["masterSha256"], "Regional baseline mismatch")
                original = {row["id"]: row for row in baseline_data["items"]}
                for record in regional["items"]:
                    key = record["id"]
                    row = by_id[key]
                    need(row["n"] == record["localized"][locale]["name"] and
                         row["d"] == record["localized"][locale]["description"], "Regional copy differs from reviewed source")
                    if record["canonicalStatus"] == "EXISTING_MASTER":
                        need(key in original and canonical(row) == canonical(original[key]), "Regional reuse changes canonical semantics")
                    else:
                        need(key not in original and key in governed, "Ungoverned regional canonical identity")
                        need(row["canonicalDefinition"] == governed[key]["canonicalDefinition"] and
                             row["roleHints"] == governed[key]["roleHints"], "Regional canonical definition differs")
                    need(row["regionalPresentation"]["nativeHumanReview"] == regional["review"]["nativeHumanReview"],
                         "Published native-review status differs from its source evidence")
            total_payloads += 1
        output[entry["displayName"]] = {"id": entry["id"], "selectableCount": len(baseline),
                                         "localeCount": len(manifest["locales"]),
                                         "recordCount": len(baseline_core), "manifestSha256": sha(raw)}
        if kind in ("mainstream", "anything"):
            pair[kind] = {"ids": set(baseline), "releaseSetId": manifest["releaseSetId"],
                          "taxonomyRevision": manifest["source"]["taxonomyRevision"]}
    need(set(pair) == {"mainstream", "anything"}, "Missing global partition")
    need(all(ids == cards.keys() for ids in visible.values()), "Published branch artwork coverage mismatch")
    need(all(ids == assigned for ids in delivered.values()), "Avatar locale coverage mismatch")
    full = {r["id"] for r in sources["anything"]["en"]["items"]
            if r.get("disposition") not in ("STRUCTURE", "CONTEXT") and not r.get("retiredEditorial")}
    approved = {r["id"] for r in sources["mainstream"]["en"]["items"]
                if r.get("disposition") not in ("STRUCTURE", "CONTEXT") and not r.get("retiredEditorial")}
    need(pair["mainstream"]["ids"] == approved, "MAINSTREAM selectable inventory changed")
    need(not pair["mainstream"]["ids"] & pair["anything"]["ids"], "Global selectable overlap")
    need(pair["mainstream"]["ids"] | pair["anything"]["ids"] == full, "Global partition does not reconstruct MASTER")
    need(pair["mainstream"]["releaseSetId"] == pair["anything"]["releaseSetId"] and
         pair["mainstream"]["taxonomyRevision"] == pair["anything"]["taxonomyRevision"], "Mixed global release set")
    visited, pending = set(), set()
    def visit(key):
        need(key not in pending, "Catalog dependency cycle")
        if key in visited:
            return
        pending.add(key)
        for dep in entries[key]["dependencies"]:
            visit(dep["id"])
        pending.remove(key)
        visited.add(key)
    for key in entries:
        visit(key)
    actual = [{"path": path.relative_to(public).as_posix(), "bytes": path.stat().st_size,
               "sha256": sha(path.read_bytes())} for path in sorted(public.rglob("*")) if path.is_file()]
    need(actual == publication["files"] and len(actual) == publication["fileCount"] and
         sum(x["bytes"] for x in actual) == publication["bytes"], "Publication inventory differs from delivered bytes")
    return {"status": "PASS", "publicationKind": publication_kind,
            "catalogs": output, "localizedPayloads": total_payloads,
            "partition": {"master": len(full), "mainstream": len(approved),
                          "anything": len(full - approved), "disjoint": True, "complete": True},
            "publicFiles": len(actual), "publicBytes": publication["bytes"],
            "l0CardPairs": len(areas),
            "publishedCardIds": len(cards),
            "artworkPairs": len(parse((repo / "catalogs/navigation-visuals.json").read_bytes())),
            "geographicAvatars": len({row["avatar"] for row in geography.values()}),
            "geographicRecords": len(geography),
            "expandableBranches": len(expandable),
            "checks": ["registry-schema", "manifest-schema", "same-origin-paths", "unique-catalog-ids",
                       "manifest-integrity", "wire-integrity", "decoded-integrity", "bounded-decompression",
                       "locale-parity", "registry-translations", "role-hint-parity", "source-field-preservation", "canonical-ancestry",
                       "navigation-indices", "card-assets-and-coverage", "geographic-identity-and-ancestry",
                       "selectable-identity", "global-partition", "release-pair",
                       "channel-eligibility", "regional-review-status", "publication-purpose",
                       "dependency-graph", "excluded-canonical-ids", "delivered-publication-inventory"]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("release", type=Path)
    parser.add_argument("--repo", type=Path, default=ROOT)
    parser.add_argument("--report", type=Path)
    parser.add_argument("--allow-candidates", action="store_true",
                        help="Verify engineering invariants of a review-only candidate without claiming release approval")
    args = parser.parse_args()
    try:
        result = inspect_publication(args.release, args.repo, allow_candidates=args.allow_candidates)
    except Exception as exc:
        result = {"status": "FAIL", "error": str(exc)}
    text = json.dumps(result, ensure_ascii=False, indent=2) + "\n"
    if args.report:
        args.report.parent.mkdir(parents=True, exist_ok=True)
        args.report.write_text(text, encoding="utf-8")
    print(text, end="")
    raise SystemExit(0 if result["status"] == "PASS" else 1)


if __name__ == "__main__":
    main()
