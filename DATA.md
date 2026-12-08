# Data access and schema

The public MAINSTREAM taxonomy provides 18 language editions of the same 7,625 canonical records. This repository publishes the exact English release bytes in `mainstream.json` and nine European editions under `releases/OZ-EUROPE-E1-001/full/`. The [repository index](index.json) combines all eighteen download locations and checksums. The existing Opportunity Zone production distribution remains independently versioned; its inspected index lists nine locales. Consult the current index and the installed release for runtime compatibility. The 18 public website editions and 18 advisory catalog editions do not imply 18 runtime locales.

## Start with a reason, resolve an exact concept

Human-facing examples and the [Visual Atlas](https://0pz.me/visual/en/) explain why a concept might matter. They are not canonical identifiers or network evidence. The data below resolves a Topic; it does not resolve a person or confer participation authority. Roles, Intentions and Moods belong to separate expression families. The [machine orientation](llms.txt) and [complete reference](llms-full.txt) connect the vocabulary to the current product story.

## Download

- [English JSON (repository)](https://raw.githubusercontent.com/0pzhq/oz-taxonomy/main/mainstream.json): stable additional retrieval location for reading, search and advisory use.
- [Stable English JSON (production distribution)](https://0pzhq.github.io/taxonomy/mainstream.json): the existing OZ-AGENT-003 runtime endpoint.
- [18-language taxonomy index](index.json) ([raw JSON](https://raw.githubusercontent.com/0pzhq/oz-taxonomy/main/index.json)): locale codes, download URLs, exact byte sizes and SHA-256 digests.
- [Production distribution index](https://0pzhq.github.io/taxonomy/index.json): current deployed runtime files and supported locales.
- [Published schema documentation](https://0pzhq.github.io/taxonomy/README.md)

Both English downloads are uncompressed UTF-8 JSON. For MAINSTREAM-003 they contain identical bytes. Verify either against the intended release's `locales.en.bytes` and `locales.en.sha256` before use. The repository URL follows `main`; it does not replace the configured runtime endpoint. If a stable URL no longer matches the intended release, use that release's verified versioned artifact instead. For reproducible work, use the versioned locale URL in the index rather than assuming that the stable English URL will always return the same version. Confirm the release and digest, then retain the verified bytes locally.

## Graph shape

The documented release uses the payload schema identifier `oz.navigator.v4.expanded-review`. The catalog release (`OZ-MAINSTREAM-003`) is supplied by the release index; it is distinct from the JSON `version` field.

| Field | Interpretation |
| --- | --- |
| `version`, `locale` | Payload schema identifier and language |
| `l1` | Navigation entrances |
| `items` | Indexed array of canonical records |
| `items[].id` | Exact, case-sensitive canonical identifier |
| `n`, `displayLabel`, `d` | Name, optional display label, description |
| `p`, `g`, `l` | Display path, group label, zero-based entrance index (`-1` means no assigned entrance in this release) |
| `fac` | Optional facets |
| `interestKeywords` | Optional array of search keyword strings |
| `sourceLabels`, `sourceAliases` | Optional source-language labels and alias objects; each alias has a `value` string and may carry language and kind metadata |
| `sourceParent` | Canonical source-parent ID, or null for the root |
| `relatedSourceIds` | Optional related canonical source IDs; not interchangeable identifiers |
| `activityAliasIds` | Optional alternate IDs resolving to the owning canonical item |
| `treat`, `disposition`, `adult`, `sourceEligibility`, `retiredEditorial` | Editorial classification, content eligibility and history; preserve their meaning and consult the applicable runtime and policies |
| `l1[].groups[].items`, `l1[].groups[].leaves` | Zero-based references into the current snapshot's `items` array |
| `l1[].groups[].branches[]` | Branch metadata; `topic` is an item index or null, and `items` is an array of item indexes |

Optional fields may be absent or empty. Navigation nodes have their own IDs; do not assume they are canonical item IDs. Array indexes are snapshot-local, not permanent IDs. A valid catalog record is not necessarily an appropriate participation choice. Editorial metadata describes the data; it does not establish platform approval or a complete permission policy. Preserve opaque metadata and consult the compatible runtime for operational decisions.

## Resolve a natural-language query

1. Search names, display labels, descriptions, paths, keywords and declared aliases.
2. Use full paths and navigation context to disambiguate results.
3. Resolve aliases and references within the verified snapshot. A related record is not necessarily an alias. Do not invent absent identifiers.
4. For discovery participation, verify the intended Topic using the installed service's actual catalog and eligibility behavior.

### Minimal Python example

This uses only the Python standard library. It downloads the repository index and selected locale file, verifies the exact bytes and searches text fields. Change `LOCALE` to any of the eighteen listed locale codes. It does not contact the discovery network or join anything.

```python
import hashlib
import json
import unicodedata
from urllib.request import urlopen

INDEX = "https://raw.githubusercontent.com/0pzhq/oz-taxonomy/main/index.json"
LOCALE = "en"

def get(url):
    with urlopen(url, timeout=30) as response:
        return response.read()

index = json.loads(get(INDEX))
if (index["catalog"] != "MAINSTREAM"
        or index["catalogId"] != "oz.catalog.navigator.mainstream"
        or index["release"] != "OZ-MAINSTREAM-003"
        or index["distributionRevision"] != "OZ-EUROPE-E1-001"):
    raise ValueError("Unexpected catalog identity")
entry = index["locales"][LOCALE]
raw = get(entry["url"])

if len(raw) != entry["bytes"]:
    raise ValueError("Unexpected catalog size")
if hashlib.sha256(raw).hexdigest() != entry["sha256"]:
    raise ValueError("Catalog checksum mismatch")

graph = json.loads(raw)
if (graph["locale"] != LOCALE
        or graph["version"] != "oz.navigator.v4.expanded-review"):
    raise ValueError("Unsupported catalog language or schema")
items = graph["items"]
by_id = {item["id"]: item for item in items}
if (len(items) != len(by_id) or len(items) != 7625
        or len(items) != index["topicCount"]
        or len(items) != entry["topicCount"]):
    raise ValueError("Unexpected record count or duplicate IDs")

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
            item["id"],
            item.get("n", ""),
            item.get("displayLabel", ""),
            item.get("d", ""),
            item.get("p", ""),
            item.get("g", ""),
            *item.get("interestKeywords", []),
            *item.get("activityAliasIds", []),
            *aliases,
        ]
        if any(q in normalize(v) for v in fields
               if isinstance(v, str)):
            yield item

for item in search("chess"):  # use search terms appropriate to LOCALE
    print(item["id"], item.get("p", item.get("n")))
```

For repeated queries, keep the verified snapshot in a local cache rather than repeatedly downloading it or feeding the full multi-megabyte payload into an LLM context. This example is intentionally simple substring search over the documented schema, not the runtime's ranked search. It returns matching items, not canonical alias resolution, semantic ranking or participation decisions. It rejects a future incompatible schema rather than silently interpreting it.

## Independent reuse

The catalog can be inspected and used for advisory reasoning without running OZ-AGENT. An application can resolve concepts against the published data, preserving canonical IDs and provenance. Do not infer network routes, live presence or permissions from the static taxonomy. Review licensing terms before redistribution; public retrieval is not a license grant.

See [releases and integrity](RELEASES.md) and [agent integration](AGENTS.md).
