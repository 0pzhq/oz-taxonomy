# January 2027 global expansion

[TAXONOMY-2027-R1](../../../releases/TAXONOMY-2027-R1/MANIFEST.json) adds 4,803 selectable MAINSTREAM Topics in 294 families. The [source rows](additions.json) supply English names, definitions and search terms in all 18 locale editions pending local review. Earlier records retain their IDs, order and translations.

Shares refer to the planned expansion of 6,404 Topics. This release covers 75%. The remaining 25% (1,601 Topics) is unallocated. Counts round to whole Topics.

| Collection | Planned share | Activities | Interests | Added |
| --- | ---: | ---: | ---: | ---: |
| 01 · Internet businesses and emerging professions | 20% | 959 | 322 | 1,281 |
| 02 · Crypto | 5% | 240 | 80 | 320 |
| 03 · Entrepreneurship and remote work | 10% | 492 | 149 | 641 |
| 04 · Professional health services at home | 5% | 236 | 84 | 320 |
| 05 · Entertainment, events and media production | 10% | 482 | 159 | 641 |
| 06 · Lead markets and professional services | 5% | 235 | 85 | 320 |
| 07 · Business data and company directories | 5% | 234 | 86 | 320 |
| 08 · Online courses and new ways to learn | 5% | 247 | 73 | 320 |
| 09 · Food supply, logistics and business addresses | 10% | 493 | 147 | 640 |
| **Total** | **75%** | **3,618** | **1,185** | **4,803** |

The first two digits of `family` identify the collection. Activities (`A`) pair `looking-for` with `offering`. Interests (`I`) support exploration and connection. The [card index](../../cards/detail-v1/index.json) maps new IDs to symbols and 518 existing portrait and background pairs.

## Reproduce the release

From the taxonomy repository root, use Python 3.12 with `jsonschema==4.26.0` and a clean output directory. Build the shared edition from TAXONOMY-2026-R2 before the [Client edition](../../../releases/TAXONOMY-2027-R1-CLIENT/MANIFEST.json), which uses the web Role mapping.

```sh
python3 tools/release_taxonomy_2027.py
python3 tools/release_taxonomy_2027.py --client
python3 tools/manufacture_catalogs.py --output-dir dist/catalog-release
python3 tools/validate_catalogs.py dist/catalog-release --report dist/catalog-release/reports/validation.json
```

Check for 13,626 MAINSTREAM and 14,354 MASTER source records per locale. The [OZ-CATALOG-004 registry](../../../releases/OZ-CATALOG-004/2027010201/catalogs.json) covers 10,579 selectable MAINSTREAM Topics and 628 ANYTHING Topics, giving 11,207 distinct selectable MASTER IDs. See the [catalog factory](../../README.md) for regional review builds and tests. Verify deployment separately against the served registry.
