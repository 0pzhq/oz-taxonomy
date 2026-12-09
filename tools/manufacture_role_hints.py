#!/usr/bin/env python3
"""Manufacture an additive, byte-preserving OZ roleHints catalog release.

No classification occurs here. Every eligible canonical ID must already have an
explicit semantic decision. Input JSON stays byte-for-byte intact except for
the new final record member. Run validate_role_hints.py independently afterwards.

Usage:
  python3 tools/manufacture_role_hints.py \
    --baseline-manifest inputs/baselines/manifest.json \
    --decisions inputs/role-hints.decisions.json --output-dir releases/OZ-ROLE-HINTS-001
"""

from __future__ import annotations

import argparse
import gzip
import hashlib
import io
import json
from pathlib import Path
from typing import Any


PAYLOAD_SCHEMA = "oz.navigator.v4.expanded-review"
SOURCE_MASTER_SHA256 = "72f95422f1d3fac21865d8c70c721bec0e6440b4d4078f84a0938f4a548ebddb"
RELEASE = "OZ-ROLE-HINTS-001"
ROLES = frozenset(
    "looking-for seek-help answers offering offer-help expertise expressing "
    "opinions experiences exploring learning debating connecting companionship "
    "networking creating collaborating organizing".split()
)
LOCALES = frozenset(
    "cs de el en es fr he hi it ja ko nl pl pt-br ru sv uk zh-hans".split()
)
EXCLUDED = frozenset(("STRUCTURE", "CONTEXT"))
REVIEWABLE = frozenset((None, "BROWSE", "REFERENCE", "SPECIALIST_REFERENCE"))
CATALOGS = {
    "MASTER": {
        "directory": "master",
        "release": "OZ-MASTER-ROLES-001",
        "catalogId": "oz.catalog.navigator.expanded-review",
        "count": 8224,
        "englishSha256": "cd282d4bf4a38196c10962838af90363a48a409671b53727429df07d820313f5",
        "englishBytes": 5018474,
    },
    "MAINSTREAM": {
        "directory": "mainstream",
        "release": "OZ-MAINSTREAM-004",
        "catalogId": "oz.catalog.navigator.mainstream",
        "count": 7625,
        "englishSha256": "0cfc0cd6f936a1b48c633c84790291483b24f1a984792b49381540bb06a314f6",
        "englishBytes": 4629506,
    },
}


def require(condition: bool, message: str) -> None:
    if not condition:
        raise ValueError(message)


def sha256(value: bytes) -> str:
    return hashlib.sha256(value).hexdigest()


def load_json(raw: bytes, label: str) -> Any:
    try:
        return json.loads(raw.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise ValueError(f"{label}: invalid UTF-8 JSON: {exc}") from exc


def whitespace(text: str, position: int) -> int:
    while position < len(text) and text[position] in " \r\n\t":
        position += 1
    return position


def item_spans(text: str) -> list[tuple[int, int, dict[str, Any]]]:
    """Find only top-level items[] records; nested navigation items are ignored.

    JSONDecoder supplies exact character boundaries. It does not regenerate any
    source text, normalize escapes, change numeric spellings, or reorder keys.
    """
    decoder = json.JSONDecoder()
    position = whitespace(text, 0)
    require(text[position:position + 1] == "{", "Payload must be a JSON object")
    position += 1
    result = None
    while True:
        position = whitespace(text, position)
        if text[position:position + 1] == "}":
            position += 1
            break
        key, position = decoder.raw_decode(text, position)
        require(isinstance(key, str), "Non-string top-level key")
        position = whitespace(text, position)
        require(text[position:position + 1] == ":", "Missing top-level colon")
        position = whitespace(text, position + 1)
        if key == "items":
            require(result is None, "Duplicate top-level items member")
            require(text[position:position + 1] == "[", "items must be an array")
            result = []
            position = whitespace(text, position + 1)
            while text[position:position + 1] != "]":
                start = position
                record, end = decoder.raw_decode(text, start)
                require(isinstance(record, dict), "items[] record must be an object")
                require(text[start:start + 1] == "{" and text[end - 1:end] == "}",
                        "Unexpected record boundary")
                result.append((start, end, record))
                position = whitespace(text, end)
                if text[position:position + 1] == ",":
                    position = whitespace(text, position + 1)
                else:
                    require(text[position:position + 1] == "]", "Missing items separator")
            position += 1
        else:
            _, position = decoder.raw_decode(text, position)
        position = whitespace(text, position)
        if text[position:position + 1] == ",":
            position += 1
        else:
            require(text[position:position + 1] == "}", "Missing top-level separator")
    require(whitespace(text, position) == len(text), "Trailing JSON content")
    require(result is not None, "Missing top-level items")
    return result


def read_decisions(path: Path) -> tuple[dict[str, dict[str, Any]], str]:
    raw = path.read_bytes()
    data = load_json(raw, str(path))
    require(isinstance(data, list), "Decisions must be a JSON list")
    mapping = {}
    for decision in data:
        require(isinstance(decision, dict), "Every decision must be an object")
        identifier = decision.get("id")
        require(isinstance(identifier, str) and bool(identifier), "Decision needs a nonempty ID")
        require(identifier not in mapping, f"Duplicate decision: {identifier}")
        if "roleHints" in decision:
            require(set(decision) == {"id", "roleHints"}, f"Unexpected decision keys: {identifier}")
            hints = decision["roleHints"]
            require(isinstance(hints, list) and 1 <= len(hints) <= 6,
                    f"Expected 1–6 hints: {identifier}")
            require(all(isinstance(role, str) and role in ROLES for role in hints),
                    f"Unknown Role: {identifier}")
            require(len(set(hints)) == len(hints), f"Duplicate Role: {identifier}")
        else:
            require(set(decision) == {"id", "skipReason"}, f"Missing decision or unexpected keys: {identifier}")
            reason = decision["skipReason"]
            require(isinstance(reason, str) and bool(reason.strip()), f"Empty skip reason: {identifier}")
        mapping[identifier] = decision
    return mapping, sha256(raw)


def baseline_payload(manifest_path: Path, entry: dict[str, Any], catalog: str,
                     locale: str) -> tuple[bytes, dict[str, Any]]:
    raw = (manifest_path.parent / entry["path"]).read_bytes()
    label = f"{catalog}/{locale}"
    require(len(raw) == entry["bytes"], f"{label}: baseline byte count differs")
    require(sha256(raw) == entry["sha256"], f"{label}: baseline checksum differs")
    expected = CATALOGS[catalog]
    if locale == "en":
        require(entry["sha256"] == expected["englishSha256"] and
                entry["bytes"] == expected["englishBytes"],
                f"{label}: task baseline identity differs")
    data = load_json(raw, label)
    require(isinstance(data, dict), f"{label}: payload must be an object")
    require(data.get("version") == PAYLOAD_SCHEMA, f"{label}: payload schema differs")
    require(data.get("masterSha256") == SOURCE_MASTER_SHA256,
            f"{label}: source master provenance differs")
    require(data.get("locale") == locale, f"{label}: locale differs")
    items = data.get("items")
    require(isinstance(items, list) and len(items) == expected["count"],
            f"{label}: record count differs")
    require(all(isinstance(item, dict) and isinstance(item.get("id"), str) for item in items),
            f"{label}: invalid record")
    require(len({item["id"] for item in items}) == len(items), f"{label}: duplicate ID")
    require(all("roleHints" not in item for item in items), f"{label}: baseline already has hints")
    require(all(item.get("disposition") in EXCLUDED | REVIEWABLE for item in items),
            f"{label}: unknown disposition")
    return raw, data


def enrich(raw: bytes, decisions: dict[str, dict[str, Any]]) -> bytes:
    text = raw.decode("utf-8")
    spans = item_spans(text)
    pieces = []
    previous = 0
    for _, end, item in spans:
        decision = decisions.get(item["id"])
        if not decision or "roleHints" not in decision:
            continue
        require(item.get("disposition") not in EXCLUDED, f"Excluded record: {item['id']}")
        insertion = ',"roleHints":' + json.dumps(decision["roleHints"], separators=(",", ":"))
        # raw_decode ends immediately after the record's closing brace.
        pieces.extend((text[previous:end - 1], insertion))
        previous = end - 1
    pieces.append(text[previous:])
    return "".join(pieces).encode("utf-8")


def deterministic_gzip(raw: bytes) -> bytes:
    # GzipFile emits a fixed header (including OS=255), empty filename and mtime=0.
    target = io.BytesIO()
    with gzip.GzipFile(filename="", mode="wb", compresslevel=9, fileobj=target, mtime=0) as stream:
        stream.write(raw)
    return target.getvalue()


def write_immutable(path: Path, raw: bytes) -> None:
    if path.exists():
        require(path.read_bytes() == raw, f"Refusing to overwrite different immutable bytes: {path}")
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(raw)


def manufacture(baseline_manifest: Path, decisions_path: Path, output_dir: Path) -> dict[str, Any]:
    baseline = load_json(baseline_manifest.read_bytes(), str(baseline_manifest))
    require(baseline.get("schema") == "oz.role-hints.baselines.v1", "Unsupported baseline manifest")
    require(set(baseline.get("catalogs", {})) == set(CATALOGS), "Expected MASTER and MAINSTREAM")
    require(all(set(baseline["catalogs"][catalog]) == LOCALES for catalog in CATALOGS),
            "Expected all 18 published locales for both catalogs")
    decisions, mapping_hash = read_decisions(decisions_path)
    reference = {}
    for catalog in CATALOGS:
        _, data = baseline_payload(baseline_manifest, baseline["catalogs"][catalog]["en"], catalog, "en")
        reference[catalog] = data
    master_items = {item["id"]: item for item in reference["MASTER"]["items"]}
    eligible = {identifier for identifier, item in master_items.items()
                if item.get("disposition") not in EXCLUDED}
    require(set(decisions) == eligible,
            f"Decision coverage mismatch: missing {len(eligible - decisions.keys())}, "
            f"extra {len(decisions.keys() - eligible)}")
    require(len(eligible) == 5276, "Expected 5,276 reviewed MASTER IDs")
    require(set(item["id"] for item in reference["MAINSTREAM"]["items"]) <= master_items.keys(),
            "MAINSTREAM contains IDs outside MASTER")

    # Check every source before producing any new catalog bytes. A changed
    # locale, ID order, or classification stops the release at this gate.
    for catalog in CATALOGS:
        expected_ids = [item["id"] for item in reference[catalog]["items"]]
        for locale in sorted(LOCALES):
            _, data = baseline_payload(baseline_manifest, baseline["catalogs"][catalog][locale],
                                       catalog, locale)
            require([item["id"] for item in data["items"]] == expected_ids,
                    f"{catalog}/{locale}: record identities or order differ")
            require(all(item.get("disposition") == master_items[item["id"]].get("disposition")
                        for item in data["items"]), f"{catalog}/{locale}: disposition differs")

    result = {
        "schema": "oz.role-hints.release.v1",
        "release": RELEASE,
        "payloadSchema": PAYLOAD_SCHEMA,
        "sourceMasterSha256": SOURCE_MASTER_SHA256,
        "mappingSha256": mapping_hash,
        "catalogs": {},
    }
    for catalog, config in CATALOGS.items():
        result["catalogs"][catalog] = {
            "release": config["release"],
            "catalogId": config["catalogId"],
            "locales": {},
        }
        expected_ids = [item["id"] for item in reference[catalog]["items"]]
        for locale in sorted(LOCALES):
            source = baseline["catalogs"][catalog][locale]
            raw, data = baseline_payload(baseline_manifest, source, catalog, locale)
            require([item["id"] for item in data["items"]] == expected_ids,
                    f"{catalog}/{locale}: record identities or order differ")
            require(all(item.get("disposition") == master_items[item["id"]].get("disposition")
                        for item in data["items"]), f"{catalog}/{locale}: disposition differs")
            output = enrich(raw, decisions)
            compressed = deterministic_gzip(output)
            digest = sha256(output)
            filename = f"{locale}.{digest}.json"
            full = Path(config["directory"]) / "full" / filename
            boot = Path(config["directory"]) / "bootstrap" / (filename + ".gz")
            write_immutable(output_dir / full, output)
            write_immutable(output_dir / boot, compressed)
            result["catalogs"][catalog]["locales"][locale] = {
                "fullFile": full.as_posix(),
                "fullBytes": len(output),
                "fullSha256": digest,
                "bootstrapFile": boot.as_posix(),
                "bootstrapBytes": len(compressed),
                "bootstrapSha256": sha256(compressed),
                "sourceSha256": source["sha256"],
                "sourceBytes": source["bytes"],
                "sourceUrl": source["sourceUrl"],
            }
            print(f"{catalog}/{locale}: {len(output):,} bytes; SHA-256 {digest}", flush=True)
    manifest_bytes = (json.dumps(result, ensure_ascii=False, indent=2) + "\n").encode("utf-8")
    write_immutable(output_dir / "MANIFEST.json", manifest_bytes)
    return result


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--baseline-manifest", type=Path, required=True)
    parser.add_argument("--decisions", type=Path, required=True)
    parser.add_argument("--output-dir", type=Path, required=True)
    args = parser.parse_args()
    try:
        result = manufacture(args.baseline_manifest.resolve(), args.decisions.resolve(), args.output_dir.resolve())
    except (OSError, ValueError, KeyError, TypeError) as exc:
        parser.exit(1, f"Manufacturing failed: {exc}\n")
    count = sum(len(catalog["locales"]) for catalog in result["catalogs"].values())
    print(f"Manufactured {count} locale editions and deterministic gzip files: {args.output_dir}")


if __name__ == "__main__":
    main()
