# Data access and schema

The public MAINSTREAM release is distributed by the existing Opportunity Zone catalog publication service. This dedicated taxonomy repository also publishes the exact English release bytes in `mainstream.json`. Both locations expose the same catalog; the release index remains the distribution and integrity authority.

## Download

- [English JSON (repository)](https://raw.githubusercontent.com/0pzhq/oz-taxonomy/main/mainstream.json): stable additional retrieval location for reading, search and advisory use.
- [Stable English JSON (production distribution)](https://0pzhq.github.io/taxonomy/mainstream.json): the existing OZ-AGENT-003 runtime endpoint.
- [Release index](https://0pzhq.github.io/taxonomy/index.json): versioned file URLs, mirrors, byte sizes and SHA-256 digests for each language.
- [Published schema documentation](https://0pzhq.github.io/taxonomy/README.md)

Both English downloads are uncompressed UTF-8 JSON. Verify either against the index's `locales.en.bytes` and `locales.en.sha256` before use. The repository URL follows `main`; it does not replace the configured runtime endpoint. For reproducible work, use the versioned locale URL in the index rather than assuming that the stable English URL will always return the same version. Confirm the release and digest, then retain the verified bytes locally.

## Graph shape

The documented release uses `oz.navigator.v4.expanded-review`.

| Field | Interpretation |
| --- | --- |
| `version`, `locale` | Payload schema identifier and language |
| `l1` | Navigation entrances |
| `items` | Indexed array of canonical records |
| `items[].id` | Exact, case-sensitive canonical identifier |
| `n`, `displayLabel`, `d` | Name, optional display label, description |
| `p`, `g`, `l` | Display path, group, entrance index |
| `fac` | Optional facets |
| `interestKeywords`, `sourceAliases` | Optional keywords and alternative terminology |
| `sourceParent`, `relatedSourceIds`, `activityAliasIds` | Ancestry and related or alias references |
| `l1[].groups[].items`, `leaves` | Zero-based references into the current snapshot's items |
| `l1[].groups[].branches[]` | Branch metadata; resolve non-null topic and items indexes against that same snapshot |

Optional fields may be absent or empty. An item's navigation position or classification is not sufficient to infer participation eligibility. Preserve opaque metadata and consult the compatible runtime for operational decisions.

## Resolve a natural-language query

1. Search names, display labels, descriptions, paths, keywords and declared aliases.
2. Use full paths and navigation context to disambiguate results.
3. Resolve aliases and references within the verified snapshot. A related record is not necessarily an alias. Do not invent absent identifiers.
4. For discovery participation, verify the intended Topic using the installed service's actual catalog and eligibility behavior.

### Minimal Python example

This uses only the Python standard library. It downloads the current index and English versioned file, verifies the exact bytes and searches text fields. It does not contact the discovery network or join anything.

```python
import hashlib
import json
import unicodedata
from urllib.request import urlopen

INDEX = "https://0pzhq.github.io/taxonomy/index.json"

def get(url):
    with urlopen(url, timeout=30) as response:
        return response.read()

index = json.loads(get(INDEX))
assert index["catalog"] == "MAINSTREAM"
assert index["catalogId"] == "oz.catalog.navigator.mainstream"
entry = index["locales"]["en"]
raw = get(entry["url"])

if len(raw) != entry["bytes"]:
    raise ValueError("Unexpected catalog size")
if hashlib.sha256(raw).hexdigest() != entry["sha256"]:
    raise ValueError("Catalog checksum mismatch")

graph = json.loads(raw)
assert graph["locale"] == "en"
items = graph["items"]
by_id = {item["id"]: item for item in items}
assert len(items) == len(by_id) == index["topicCount"]

def normalize(value):
    return unicodedata.normalize("NFKC", value).casefold()

def search(query):
    q = normalize(query)
    for item in items:
        aliases = [
            a.get("value", "")
            for a in item.get("sourceAliases", [])
        ]
        fields = [
            item.get("n", ""),
            item.get("displayLabel", ""),
            item.get("d", ""),
            item.get("p", ""),
            *item.get("interestKeywords", []),
            *aliases,
        ]
        if any(q in normalize(v) for v in fields
               if isinstance(v, str)):
            yield item

for item in search("chess"):
    print(item["id"], item.get("p", item.get("n")))
```

For repeated queries, keep the verified snapshot in a local cache rather than repeatedly downloading it or feeding the full multi-megabyte payload into an LLM context. This example is intentionally simple substring search; ranking, semantic search and eligibility decisions are not implemented.

## Independent reuse

The catalog can be inspected and used for advisory reasoning without running OZ-AGENT. An application can resolve concepts against the published data, preserving canonical IDs and provenance. Do not infer network routes, live presence or permissions from the static taxonomy. Review licensing terms before redistribution; public retrieval is not a license grant.

See [releases and integrity](RELEASES.md) and [agent integration](AGENTS.md).
