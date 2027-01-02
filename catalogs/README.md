# Independent catalog manufacture

The [v1 contract](CONTRACT.md) governs the registry, manifest, explicit selectable inventory and host eligibility. Web catalog choices are shared across Personas on a device. Each Persona retains its own participation and disclosure. **OZ-CATALOG-005** builds two global catalogs for 18 locales. All 270 [people and relationship additions](programs/TAXONOMY-2027-R3/README.md) use localized text with earlier English search terms retained. The review was AI-assisted. Independent native review is pending. Earlier translations remain intact. The separate review bundle includes twelve [country candidates](programs/OZ-CATALOG-003/README.md).

| Catalog | Selectable Topics | Retained records | Languages |
| --- | ---: | ---: | ---: |
| MAINSTREAM | 10,685 | 13,732 | 18 |
| ANYTHING | 792 | 912 | 18 |

The two global catalogs partition the 11,477 selectable Topics in MASTER after the [safety exclusions](governance/excluded-topic-ids.json). The source graphs contain 13,732 MAINSTREAM records and 14,624 MASTER records per locale. Structure and supporting references can appear in both web catalogs. The [regional dashboard](programs/OZ-CATALOG-003/reports/dashboard.json) covers the country candidates and outstanding review items.

The [release configuration](release.json) selects [generation 2027010203](../releases/OZ-CATALOG-005/2027010203/catalogs.json). The [publication receipt](../releases/OZ-CATALOG-005/2027010203/PUBLICATION.json) records build files and the [validation report](../releases/OZ-CATALOG-005/2027010203/validation.json) covers qualification. Compare the [served registry](https://0pz.me/catalogs/catalogs.json) and both manifest hashes before reporting a deployment.

## Explorer card artwork

The [L0 index](cards/v1/index.json) covers the 17 areas. The [L1 and L2 index](cards/v2/index.json) covers 43 groups and 365 branches in MASTER. Each canonical navigation ID maps to one photographic avatar and one background. Both global editions and all 18 languages share these files. The public index omits excluded IDs. Explorer can fetch each index on demand and keep the embedded avatars and symbols for compact views or missing artwork.

The catalog factory writes navigation indexes under `public/catalogs/cards/` and their WebPs under `public/assets/oz-cards/`. The publication receipt records file sizes and SHA-256 digests. Keep published asset URLs immutable.

The website stages [detail artwork](cards/detail-v1/index.json) separately. Its 5,073 aliases use existing portrait and background pairs. Each alias references an original ID in `entries`, preserving the original image references, crop and orientation. The Topic ID and symbol remain independent.

## Reproduce and qualify

Use Python 3.12 and `jsonschema==4.26.0` to match the [release workflow](../.github/workflows/catalogs.yml). The commands below start with the current source indexes. To regenerate them first, follow the [source release instructions](programs/TAXONOMY-2027-R3/README.md#reproduce-the-release).

```sh
python3 tools/manufacture_catalogs.py --output-dir dist/catalog-release
python3 tools/validate_catalogs.py dist/catalog-release --report dist/catalog-release/reports/validation.json
python3 tools/manufacture_catalogs.py --include-candidates --output-dir dist/catalog-review-candidate
python3 tools/validate_catalogs.py dist/catalog-review-candidate --allow-candidates --report dist/catalog-review-candidate/reports/validation.json
OZ_CATALOG_TEST_RELEASE=dist/catalog-release OZ_CATALOG_TEST_CANDIDATE=dist/catalog-review-candidate python3 -m unittest discover -s tests -p test_catalogs.py -v
```

The compiler resolves the current committed `master-index.json` and `index.json`, requires their shared release manifest, verifies all source JSON and gzip digests, and preserves every supported field of retained global records. ANYTHING is calculated on every run. The independent validator checks the serialized output against source editions, reconstructs the partition, verifies wire and decoded bytes, and checks all locale and eligibility contracts. Tests rerun manufacture byte for byte and probe corruption and path attacks.

`dist/catalog-release/public/` is the deployable catalog and artwork subtree. `PUBLICATION.json` is its exact file inventory and digest receipt. `full/` holds the uncompressed inspection editions, while `reports/` holds partition, manufacturing and qualification evidence. Neither `full/` nor private manufacturing inputs belong in a website static overlay. Existing MASTER/MAINSTREAM endpoints remain untouched.

The production receipt declares `publicationKind: production`. It contains 36 payloads and omits the twelve regional candidates until their release review is complete. `reports/manufacturing.json` records the hold and outstanding items. The separate review bundle declares `publicationKind: review-candidate`, contains 60 current payloads (36 global and 24 country locale editions), and is suitable for the authorized staged country integration and browser qualification. Previous immutable payloads retained in a seeded output are additional inventory files, not additional current locale editions. Its validator requires `--allow-candidates`; an engineering PASS does not claim native review or production approval. Always use separate output directories. WWW staging must explicitly accept candidate publications when preparing that staged overlay.

For a registry-only update, advance `generation` and `publishedAt`. Keep `globalRelease`, `globalPublishedAt` and the manifest sources pinned if payloads are unchanged. Compare public paths and hashes with the previous release. The validator checks every global registry translation against its governed source. The public website deployment must preserve earlier immutable files.

## A future country release

1. Research native use and record source URLs, factual support, rights and actual review status. Author original copy. Record each mapping to an existing canonical ID; register genuinely distinct concepts in the shared governance ledger.
2. Add a source under `catalogs/sources/` with its country, real supported locales, canonical definitions, metadata, source references, exact existing mappings and reviewed new IDs. Copy the KOREA schema as an example; do not copy its content or claim its review for another culture.
3. Complete the source's actual native review, record the reviewer/date/findings, and set `review.nativeHumanReview` to `COMPLETED` and `releaseStatus` to `RELEASE_QUALIFIED` only when that review is accepted. Advance the country source’s own `release` and `publishedAt`, and advance `catalogs/release.json` with a strictly higher registry generation. The global pair’s `globalRelease` and `globalPublishedAt` stay pinned when global content has not changed. Keep the exact reviewed source revision. The compiler resolves every source in that directory and creates resources and registry entries for qualified countries; `--include-candidates` includes source-qualified candidates only in a review bundle.
4. Run manufacturing and independent qualification. Add channel eligibility only when that distribution is qualified. Optional regional catalogs currently target the public website, web/PWA, standalone and public-data channels; store/extension and Agent releases remain MAINSTREAM-only.
5. Stage only verified `public/catalogs/` files using WWW's catalog intake. An atomic full-directory Pages upload publishes resources and registry together. Founder-controlled deployment is separate from manufacture. Compatible clients discover the new entry without a rebuild; the consuming host decides installation and search defaults within its channel policy.

Update the current MASTER and MAINSTREAM repository indexes together to adopt a newer approved source. The workflow automatically regenerates both global outputs. A changed source revision requires regional mapping reconciliation before publication, and the compiler rejects a stale regional baseline. Keep retained legacy objects until their consuming clients no longer need the old hashes.

## Regional qualification boundary

All twelve OZ-CATALOG-003 country editions remain source-qualified review candidates. AI-assisted semantic review is recorded separately from native human review; the latter has not been performed. Final rights and editorial publication review remain outstanding. No article text or publisher media is distributed.

The [program guide](programs/OZ-CATALOG-003/README.md) explains the pinned inputs, central decisions, independent country versions, exact research coverage and report generation. The complete offline package includes one native review worksheet per country, source registers, accepted/related/deferred/rejected inventories, cross-country reconciliation and separate technical qualification. The [initial Korea worksheet](review/korea-native-review.md) remains historical evidence for the preserved 24-item baseline; use the generated current worksheet for the expanded candidate.

The production registry does not silently advertise these candidates. WWW staging requires explicit candidate acceptance, and production deployment remains founder-owned. A technical pass does not authorize relabelling a review receipt as a production release.

## Trust and distribution

This release reuses the existing approved HTTPS-origin authority plus exact SHA-256 pins for manifests, compressed objects and decoded JSON. It does not create signing infrastructure or claim a signed registry. It contains no newly entitlement-gated resources. Signature rotation, a private authorized-content origin, future store approval for regional content and broader Agent catalog permission remain separate work.
