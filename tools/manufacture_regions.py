"""Manufacture country editions from reviewed sources and shared governance.

Country editorial sources reuse canonical MASTER records or reference additions
registered in the same repository's canonical governance ledger. No country code
or catalog identity is included in network Topic identity.
"""
from __future__ import annotations

import copy
import re
from pathlib import Path

from manufacture_catalogs import (SCHEMA, canonical_fields, compact, digest, project,
                                  publish_catalog, require, strict_json)


def manufacture_regions(repo, output, config, master_editions, include_candidates=False):
    governance_path = repo / "catalogs/governance/canonical-additions.json"
    governance = strict_json(governance_path.read_bytes())
    require(governance["schema"] == "oz.taxonomy.canonical-additions.v1", "Unknown canonical governance")
    governed = {item["id"]: item for item in governance["concepts"]}
    require(len(governed) == len(governance["concepts"]), "Duplicate governed canonical ID")
    master = {item["id"]: item for item in master_editions["en"]["items"]}
    require(not set(governance.get("tombstones", [])) & governed.keys(), "A retired identity was reused")
    for source_path in sorted((repo / "catalogs/sources").glob("*.json")):
        raw_source = source_path.read_bytes()
        data = strict_json(raw_source)
        require(data["schema"] == "oz-regional-source-1", "Unknown regional source")
        release_status = data.get("releaseStatus")
        require(release_status in ("SOURCE_QUALIFIED_CANDIDATE", "RELEASE_QUALIFIED"),
                "Regional source has no recognized qualification status")
        if release_status == "RELEASE_QUALIFIED":
            require(data["review"]["nativeHumanReview"] == "COMPLETED",
                    "Regional release has not completed its native review")
        elif not include_candidates:
            yield None, {"id": data["catalogId"], "name": data["name"]["en"],
                         "releaseStatus": release_status, "review": data["review"],
                         "source": source_path.relative_to(repo).as_posix(),
                         "reason": "Native review remains outstanding; use --include-candidates for a review-only bundle."}
            continue
        # Held sources have no active regional baseline. Check identity collisions
        # only against the pinned MASTER that actually supplies this edition.
        require(not master.keys() & governed.keys(), "Regional addition collides with existing MASTER identity")
        countries = data["countryCodes"]
        require(len(countries) == 1 and re.fullmatch("[A-Z]{2}", countries[0]), "Invalid regional country")
        country = countries[0]
        require(data["catalogId"] == "oz.catalog.region." + country.lower(), "Regional stable identity mismatch")
        require(data["masterBaseline"]["commit"] == config["sourceRevision"], "Regional mapping is for a different MASTER revision")
        languages = data["languages"]
        require("en" in languages and set(languages) <= master_editions.keys(), "Unsupported regional language")
        records = data["items"]
        selected = {item["id"] for item in records}
        require(len(selected) == len(records), "Duplicate regional Topic")
        sources = {s["id"]: s for s in data["sources"]}
        require(len(sources) == len(data["sources"]), "Duplicate provenance source")
        for item in records:
            require(item["sourceIds"] and set(item["sourceIds"]) <= sources.keys(), "Unqualified regional source")
            require(set(item["localized"]) == set(languages), "Missing regional localization")
            require(item["eligibility"] == {"adultRequired": False, "reasonCodes": []}, "Unreviewed regional eligibility")
            if item["canonicalStatus"] == "EXISTING_MASTER":
                require(item["id"] in master, "Reused Topic is absent from MASTER")
                require(item["roleHints"] == master[item["id"]].get("roleHints"), "Regional source changes authoritative role hints")
            else:
                require(item["canonicalStatus"] == "NEW_REGIONAL_CANONICAL" and item["id"] in governed,
                        "New canonical concept lacks shared governance")
                for key, value in governed[item["id"]].items():
                    if key == "sourceIds":
                        # Shared identity can have country-specific evidence.
                        # The central ledger keeps the union; each country cites
                        # the evidence actually used for its own presentation.
                        require(set(item[key]) <= set(value), f"Governance provenance mismatch: {item['id']}")
                    else:
                        require(item.get(key) == value, f"Governance mismatch: {item['id']} {key}")
                require(set(item["existingIdsReviewed"]) <= master.keys(), "Semantic comparison references an unknown ID")
            for localized in item["localized"].values():
                require(bool(localized["name"].strip()) and bool(localized["description"].strip()), "Missing regional copy")
        editions = {}
        for locale in languages:
            review = copy.deepcopy(master_editions[locale])
            by_id = {item["id"]: item for item in review["items"]}
            positions = {item["id"]: n for n, item in enumerate(review["items"])}
            for record in records:
                key = record["id"]
                localized = record["localized"][locale]
                if key in by_id:
                    row = by_id[key]
                    before = canonical_fields(row)
                    # These are authorized regional display/search additions.
                    # Existing canonical identity, flags and role hints survive.
                    require(row["n"] == localized["name"], "Existing canonical label changed without override review")
                    row["d"] = localized["description"]
                else:
                    row = {"id": key, "t": record["type"], "o": "EDITORIAL", "l": record["categoryIndex"],
                           "fac": {}, "tiers": [], "adult": False, "hasSource": False, "promoted": True,
                           "retiredEditorial": False,
                           "treat": "ACTIVITY_CANDIDATE" if record["type"] == "A" else "REGIONAL_CANDIDATE",
                           "relatedSourceIds": [],
                           "n": localized["name"], "d": localized["description"], "g": record["group"],
                           "p": record["group"] + " → " + localized["name"],
                           "roleHints": record["roleHints"], "canonicalDefinition": record["canonicalDefinition"]}
                    before = None
                    positions[key] = len(review["items"])
                    review["items"].append(row)
                    by_id[key] = row
                row["sourceLabels"] = {**row.get("sourceLabels", {}),
                                       **{lang: text["name"] for lang, text in record["localized"].items()}}
                aliases = list(row.get("sourceAliases", []))
                for lang, text in record["localized"].items():
                    for alias in text.get("aliases", []):
                        value = {"language": lang, "value": alias, "kind": "regional_alias", "source": data["catalogId"]}
                        if value not in aliases:
                            aliases.append(value)
                row["sourceAliases"] = aliases
                row["searchTerms"] = list(dict.fromkeys([*row.get("searchTerms", []), *localized.get("searchKeywords", [])]))
                row["regionalPresentation"] = {"catalogId": data["catalogId"], "country": country,
                                               "sourceIds": record["sourceIds"],
                                               "nativeHumanReview": data["review"]["nativeHumanReview"]}
                if before is not None:
                    require(canonical_fields(row) == before, "Regional display changed canonical semantics")
                entrance = next((e for e in review["l1"] if e["id"] == record["categoryId"]), None)
                require(entrance is not None, "Unknown regional navigation entrance")
                group = next((g for g in entrance["groups"] if g["id"] == record["groupId"]), None)
                require(group is not None, "Unknown regional navigation group")
                if before is None:
                    row["g"] = group["name"]
                    row["p"] = " → ".join((entrance["label"], group["name"], localized["name"]))
                position = positions[key]
                if position not in group["items"]:
                    group["items"].append(position)
                if position not in group["leaves"]:
                    group["leaves"].append(position)
            editions[locale] = project(review, selected)
        regional_config = {**config,
                           "release": data.get("release", config["release"]),
                           "publishedAt": data.get("publishedAt", config["publishedAt"])}
        source = {"revision": regional_config["release"] + "-" + country,
                  "sha256": digest(raw_source), "taxonomyRevision": config["sourceRevision"],
                  "provenance": "https://github.com/0pzhq/oz-taxonomy/blob/main/" + source_path.relative_to(repo).as_posix()}
        descriptions = data.get("description", {})
        localized = {lang: {"name": data["name"][lang], "description": descriptions[lang]}
                     for lang in languages if lang in descriptions}
        if not localized:
            require(country == "KR", "Country registry descriptions must be localized in the source")
            localized["en"] = {"name": data["name"]["en"], "description": "A first catalog of Korean cultural and everyday activities."}
            localized["ko"] = {"name": data["name"]["ko"], "description": "한국의 문화와 일상에서 함께할 수 있는 활동을 담은 첫 카탈로그입니다."}
        require(set(localized) == set(languages), "Missing localized country registry description")
        entry, manifest = publish_catalog(output, regional_config, catalog_id=data["catalogId"], name=data["name"]["en"],
                                          kind="regional", path="countries/" + country.lower(), editions=editions,
                                          source=source, description=localized["en"]["description"], country=country,
                                          localized=localized)
        report = {"id": entry["id"], "release": entry["release"], "recordCount": len(editions["en"]["items"]),
                  "releaseStatus": release_status,
                  "selectableCount": len(selected), "localeCount": len(editions), "languages": languages,
                  "reusedMasterIdentities": len(selected & master.keys()), "newGovernedIdentities": len(selected & governed.keys()),
                  "sourceCount": len(sources), "sourceSha256": digest(raw_source),
                  "governanceSha256": digest(governance_path.read_bytes()), "review": data["review"], "rights": data["rights"],
                  "partitionScope": "Global partition is the pinned MASTER snapshot before governed regional additions."}
        yield entry, report
