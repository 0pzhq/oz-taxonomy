#!/usr/bin/env python3
"""Restore exact role-hint baselines from the pinned source URLs in a manifest.

Usage:
  python3 tools/acquire_role_hint_baselines.py --manifest inputs/baselines/manifest.json

The manifest's sha256 and bytes describe the decoded JSON. A gzip source also
records compressedSha256 and compressedBytes. Existing local files are verified,
never silently replaced. This tool does not alter release indexes or catalogs.
"""

from __future__ import annotations

import argparse
import gzip
import hashlib
import json
from pathlib import Path
from urllib.parse import urlparse
from urllib.request import Request, urlopen


def digest(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest()


def verify(raw: bytes, expected_bytes: int, expected_hash: str, label: str) -> None:
    if len(raw) != expected_bytes or digest(raw) != expected_hash:
        raise ValueError(f"{label}: exact byte count or SHA-256 mismatch")


def restore(manifest_path: Path, timeout: float) -> None:
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    if manifest.get("schema") != "oz.role-hints.baselines.v1":
        raise ValueError("Unsupported baseline manifest")
    root = manifest_path.parent.resolve()
    count = 0
    for catalog, locales in manifest["catalogs"].items():
        for locale, entry in locales.items():
            label = f"{catalog}/{locale}"
            relative = Path(entry["path"])
            if relative.is_absolute():
                raise ValueError(f"{label}: baseline path must be relative")
            destination = (root / relative).resolve()
            if not destination.is_relative_to(root):
                raise ValueError(f"{label}: baseline path escapes the manifest directory")
            if destination.exists():
                verify(destination.read_bytes(), entry["bytes"], entry["sha256"], label)
                print(f"Verified existing {label}", flush=True)
                count += 1
                continue
            url = entry["sourceUrl"]
            if urlparse(url).scheme != "https":
                raise ValueError(f"{label}: HTTPS source required")
            request = Request(url, headers={"User-Agent": "OZ-Role-Hints-Baseline-Restore/1"})
            with urlopen(request, timeout=timeout) as response:
                raw = response.read()
            if entry.get("sourceEncoding") == "gzip":
                verify(raw, entry["compressedBytes"], entry["compressedSha256"], label + " gzip")
                raw = gzip.decompress(raw)
            elif entry.get("sourceEncoding") not in (None, "identity"):
                raise ValueError(f"{label}: unsupported source encoding")
            verify(raw, entry["bytes"], entry["sha256"], label)
            destination.parent.mkdir(parents=True, exist_ok=True)
            destination.write_bytes(raw)
            print(f"Restored {label}: {len(raw):,} verified bytes", flush=True)
            count += 1
    print(f"Verified {count} baseline locale editions.")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--manifest", type=Path, required=True)
    parser.add_argument("--timeout", type=float, default=60)
    args = parser.parse_args()
    try:
        restore(args.manifest.resolve(), args.timeout)
    except (OSError, ValueError, KeyError, TypeError) as exc:
        parser.exit(1, f"Baseline restoration failed: {exc}\n")


if __name__ == "__main__":
    main()
