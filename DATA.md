# Data access and schema

**TAXONOMY-2027-R2** contains MAINSTREAM (`OZ-MAINSTREAM-2027-R2`, 13,626 records) and MASTER (`OZ-MASTER-2027-R2`, 14,354 records) in 18 locale editions each. The [4,803 additions](catalogs/programs/TAXONOMY-2027-R2/README.md) have localized labels and descriptions. Earlier English titles remain searchable. The language pass was AI-assisted, with independent native review pending. Existing records retain their translations, IDs, order, Role hints and eligibility.

Choose a source edition in the [MAINSTREAM index](index.json) or [MASTER index](master-index.json). The separate [runtime distribution](https://0pzhq.github.io/taxonomy/index.json) lists nine MAINSTREAM-003 locales. OZ Agent v0.3.5 uses only the pinned English file. Web clients consume the [registry](https://0pz.me/catalogs/catalogs.json) and catalog manifests.

## Start with a reason, resolve an exact concept

Human-facing examples and the [Visual Atlas](https://0pz.me/visual/en/) explain why a concept might matter. They are not canonical identifiers or network evidence. The data below resolves a Topic; it does not resolve a person or confer participation authority. Roles, Intentions and Moods belong to separate expression families. The [machine orientation](llms.txt) and [complete reference](llms-full.txt) connect the vocabulary to the current product story.

## Download

- [English MAINSTREAM JSON](https://raw.githubusercontent.com/0pzhq/oz-taxonomy/main/mainstream.json): current MAINSTREAM-2027-R2, with Role hints.
- [18-language MAINSTREAM index](index.json) ([raw JSON](https://raw.githubusercontent.com/0pzhq/oz-taxonomy/main/index.json)): locale codes, versioned download URLs, exact byte sizes and SHA-256 digests.
- [18-language MASTER index](master-index.json) ([raw JSON](https://raw.githubusercontent.com/0pzhq/oz-taxonomy/main/master-index.json)): the full 14,354-record editions, including all MASTER-only records.
- [Release manifest](releases/TAXONOMY-2027-R2/MANIFEST.json): identities of all 36 JSON editions, deterministic gzip downloads and their verified source baselines.
- [Legacy runtime English JSON](https://0pzhq.github.io/taxonomy/mainstream.json): unchanged MAINSTREAM-003, retained for OZ Agent v0.3.5.
- [Runtime distribution index](https://0pzhq.github.io/taxonomy/index.json): unchanged runtime release and supported locales.
- [Published schema documentation](https://0pzhq.github.io/taxonomy/README.md)

Verify each download against the index for its intended release. The repository supplies MAINSTREAM-2027-R2 and the legacy runtime retains MAINSTREAM-003. Select a versioned locale URL from the index and keep its verified bytes, release and digest. Each source edition has compact UTF-8 JSON and deterministic gzip representations.

## Verify a web catalog

1. Fetch [catalogs.json](https://0pz.me/catalogs/catalogs.json) and apply the host channel policy. Select an available entry by `id`. For the target language, resolve `localized` display text with `fallbackLanguage`. A registry label and a translated payload have independent checks.
2. Resolve `manifest.path` on the registry origin under `/catalogs/`. Check the byte count and SHA-256 against the registry, then match `catalogId`, `release` and language inventory. Keep the last verified copy if the new one fails.
3. Read `manifest.locales[locale].representations.gzip`. Verify raw `bytes` and `sha256`, then decompress with bounds and verify the locale's `decodedBytes` and `decodedSha256`. Check schema and locale before indexing. See the [contract](catalogs/CONTRACT.md).
4. Resolve the exact ID and check `selectableTopicIds`. In OZ-CATALOG-004-R2, MAINSTREAM has 10,579 selectable IDs and ANYTHING has 628. Their disjoint union contains all 11,207 selectable MASTER IDs. The 13,626 MAINSTREAM rows and 748 ANYTHING rows include supporting records that can overlap.
5. To check availability, compare the generation and both manifest hashes in the [served registry](https://0pz.me/catalogs/catalogs.json) with the [generation 2027010202 snapshot](releases/OZ-CATALOG-004/2027010202/catalogs.json). The [publication receipt](releases/OZ-CATALOG-004/2027010202/PUBLICATION.json) and [validation report](releases/OZ-CATALOG-004/2027010202/validation.json) describe the build. Resolve paths from the snapshot on the registry origin.

## Navigation visuals

The [navigation mapping](catalogs/navigation-visuals.json) associates each canonical navigation ID with a symbol. MASTER retains 17 entrances, 43 groups and 365 branches. Entrances can also carry an inline WebP `avatar`. Render these decorations alongside their labels.

The [detail card index](catalogs/cards/detail-v1/index.json) keeps physical artwork under `entries`. Each `aliases` row is `[topic ID, symbol, original topic ID]`. Look up the original in `entries` and reuse its avatar and background together. The new Topic retains its own ID, symbol, text and Role hints. Card aliases affect presentation only.

## Graph shape

Both catalogs retain the payload schema identifier `oz.navigator.v4.expanded-review`. The catalog release (`OZ-MAINSTREAM-2027-R2` or `OZ-MASTER-2027-R2`) is supplied by its index and is distinct from the JSON `version` field. The payload's `masterSha256` remains `72f95422f1d3fac21865d8c70c721bec0e6440b4d4078f84a0938f4a548ebddb`: it identifies the original source master, while the index records each enriched file's new content digest.

| Field | Interpretation |
| --- | --- |
| `version`, `locale` | Payload schema identifier and language |
| `l1` | Navigation entrances |
| `items` | Indexed array of canonical records |
| `items[].id` | Exact, case-sensitive canonical identifier |
| `items[].roleHints` | Optional ordered array of 1–6 unique Role IDs, best fit first; language-neutral hints with no restriction on Role choice |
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

Existing optional metadata may be absent or empty; `roleHints` follows the nonempty-array rules below. Navigation nodes have their own IDs; do not assume they are canonical item IDs. Array indexes are snapshot-local, not permanent IDs. A valid catalog record is not necessarily an appropriate participation choice. Editorial metadata describes the data; it does not establish platform approval or a complete permission policy. Preserve opaque metadata and consult the compatible runtime for operational decisions.

## Role hints

`roleHints` suggests Roles that read naturally with the particular entry. The first is its most natural fit. All 18 Roles remain available on every Topic. An absent field means **no hint**; it never means that no Roles are allowed. An empty array is not written.

The values use the client's canonical IDs and are identical, including order, for the same entry in every language. MAINSTREAM inherits the MASTER decision by ID. Entries with `disposition` equal to `STRUCTURE` or `CONTEXT` have no hints. Two entries with the same name may have different hints because their paths and meanings differ.

| Group | Role IDs |
| --- | --- |
| Looking for | `looking-for`, `seek-help`, `answers` |
| Offering | `offering`, `offer-help`, `expertise` |
| Expressing | `expressing`, `opinions`, `experiences` |
| Exploring | `exploring`, `learning`, `debating` |
| Connecting | `connecting`, `companionship`, `networking` |
| Creating | `creating`, `collaborating`, `organizing` |

For example, the Borrow a Tool entry carries this fragment:

```json
{"id":"oz:activity:borrow-a-tool","roleHints":["looking-for","offering","seek-help","offer-help"]}
```

The enrichment supplies data for discovery copy or contextual ordering. It does not change client behavior, matching rules or admission policy. The [classification decisions](role-hints/OZ-ROLE-HINTS-004/decisions.json) record each reviewed ID's ordered hints or its reason for being skipped.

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
        or index["release"] != "OZ-MAINSTREAM-2027-R2"
        or index["distributionRevision"] != "TAXONOMY-2027-R2"):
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
if (len(items) != len(by_id) or len(items) != 13626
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

## Reproduce the enrichment

For TAXONOMY-2027-R2, follow the [January release instructions](catalogs/programs/TAXONOMY-2027-R2/README.md#reproduce-the-release) to build the shared edition, the separate Client edition and both global web catalogs. The [catalog factory](catalogs/README.md) also describes qualification of the independent regional review bundle.

### Historical Role hints

The commands below reproduce the original 9 December Role-hint insertion. Later editorial corrections changed descriptions and their hashes. Use the indexed editions above for current bytes. Keep the original qualification outputs separate.

The [baseline manifest](role-hints/OZ-ROLE-HINTS-001/baselines/manifest.json) pins source commits, source URLs, decoded sizes and SHA-256 digests. The restoration tool verifies both compressed transport bytes and decoded JSON when a source uses gzip. Run these commands from the repository root, choosing a fresh output directory:

```sh
python3 tools/acquire_role_hint_baselines.py --manifest role-hints/OZ-ROLE-HINTS-001/baselines/manifest.json
python3 tools/manufacture_role_hints.py --baseline-manifest role-hints/OZ-ROLE-HINTS-001/baselines/manifest.json --decisions role-hints/OZ-ROLE-HINTS-001/decisions.json --output-dir /tmp/oz-role-hints-rebuild
python3 tools/validate_role_hints.py --baseline-manifest role-hints/OZ-ROLE-HINTS-001/baselines/manifest.json --release-dir /tmp/oz-role-hints-rebuild --decisions role-hints/OZ-ROLE-HINTS-001/decisions.json --output /tmp/oz-role-hints-validation.json
```

The builder inserts only a final `roleHints` member in eligible records, preserving every other original byte. It performs no semantic classification. The independent validator checks C1–C11, exact baseline recovery, navigation, locale parity and release integrity. See the published [validation report](releases/OZ-ROLE-HINTS-001/reports/validation.json) and [release manifest](releases/OZ-ROLE-HINTS-001/MANIFEST.json).

## Independent reuse

The catalog can be inspected and used for advisory reasoning without running OZ-AGENT. An application can resolve concepts against the published data, preserving canonical IDs and provenance. Do not infer network routes, live presence or permissions from the static taxonomy. Review licensing terms before redistribution; public retrieval is not a license grant.

See [releases and integrity](RELEASES.md) and [agent integration](AGENTS.md).
