"""Authoritative catalog exclusions, applied before any publication partition.

Historical signed source releases stay immutable. This transformation is the
governance boundary for their use in new catalog manufacturing.
"""
from __future__ import annotations
import copy
import json

def excluded_ids(repo):
    data = json.loads((repo / "catalogs/governance/excluded-topic-ids.json").read_text(encoding="utf-8"))
    if data.get("schema") != "oz.catalog.exclusions.v1":
        raise ValueError("Unsupported catalog exclusion ledger")
    return {row["id"] for row in data["entries"] if row["disposition"] == "EXCLUDED"}

def exclusion_closure(data, ids):
    removed = set(ids)
    while True:
        children = {row["id"] for row in data["items"] if row.get("sourceParent") in removed}
        if children <= removed:
            return removed
        removed.update(children)

def apply_exclusions(data, ids):
    removed = exclusion_closure(data, ids)
    result = copy.deepcopy(data)
    original = data["items"]
    index = {}
    result["items"] = []
    for i, row in enumerate(original):
        if row["id"] in removed:
            continue
        index[i] = len(result["items"])
        item = copy.deepcopy(row)
        for field in ("relatedSourceIds", "activityAliasIds"):
            if field in item:
                item[field] = [key for key in item[field] if key not in removed]
        result["items"].append(item)
    def positions(values):
        return [index[n] for n in values if n in index]
    for area in result["l1"]:
        groups = []
        for group in area["groups"]:
            group["items"] = positions(group["items"])
            group["leaves"] = positions(group["leaves"])
            branches = []
            for branch in group["branches"]:
                if branch["id"] in removed:
                    continue
                branch["items"] = positions(branch["items"])
                branch["topic"] = index.get(branch.get("topic"))
                if branch["items"] or branch["topic"] is not None:
                    branches.append(branch)
            group["branches"] = branches
            if group["items"] or group["leaves"] or branches:
                groups.append(group)
        area["groups"] = groups
    if "selectableTopicIds" in result:
        result["selectableTopicIds"] = [key for key in result["selectableTopicIds"] if key not in removed]
    serialized = json.dumps(result, ensure_ascii=False)
    if any(key in serialized for key in removed):
        raise ValueError("An excluded canonical ID remains in the source projection")
    return result

def governed_sources(repo, master, mainstream):
    ids = excluded_ids(repo)
    # Use English canonical ancestry to apply the same exclusion to every locale.
    remove = exclusion_closure(master["en"], ids)
    for locale, data in mainstream.items():
        if any(row["id"] in remove for row in data["items"]):
            raise ValueError(f"MAINSTREAM/{locale}: excluded ID in approved source; review required")
    return {locale: apply_exclusions(data, remove) for locale, data in master.items()}
