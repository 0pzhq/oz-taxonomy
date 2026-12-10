# Independent catalog manufacture

The [v1 contract](CONTRACT.md) governs the registry, manifest, explicit selectable inventory and Persona activation. The default production release manufactures two global catalogs in 18 languages. An explicit review build also contains the initial KOREA candidate in English and Korean.

| Catalog | Selectable Topics | Retained records | Languages |
| --- | ---: | ---: | ---: |
| MAINSTREAM | 4,578 | 7,625 | 18 |
| ANYTHING | 515 | 638 | 18 |
| KOREA (review candidate) | 24 | 39 | 2 |

The global pair partitions the 5,093 selectable Topics in the pinned MASTER source. Record counts include retained structure and supporting references. KOREA reuses 12 exact MASTER identities and adds 12 reviewed canonical concepts through `governance/canonical-additions.json`. Those 12 additions form a governed regional extension to this source revision; they do not silently modify the pinned global pair.

## Reproduce and qualify

```sh
python3 tools/manufacture_catalogs.py --output-dir dist/catalog-release
python3 tools/validate_catalogs.py dist/catalog-release --report dist/catalog-release/reports/validation.json
python3 tools/manufacture_catalogs.py --include-candidates --output-dir dist/catalog-review-candidate
python3 tools/validate_catalogs.py dist/catalog-review-candidate --allow-candidates --report dist/catalog-review-candidate/reports/validation.json
OZ_CATALOG_TEST_RELEASE=dist/catalog-release OZ_CATALOG_TEST_CANDIDATE=dist/catalog-review-candidate python3 -m unittest discover -s tests -p test_catalogs.py -v
```

The compiler resolves the current committed `master-index.json` and `index.json`, requires their shared release manifest, verifies all source JSON and gzip digests, and preserves every supported field of retained global records. ANYTHING is calculated on every run. The independent validator checks the serialized output against source editions, reconstructs the partition, verifies wire and decoded bytes, and checks all locale and eligibility contracts. Tests rerun manufacture byte for byte and probe corruption and path attacks.

`dist/catalog-release/public/catalogs/` is the deployable catalog subtree. `PUBLICATION.json` is its exact file inventory and digest receipt. `full/` holds the uncompressed inspection editions, while `reports/` holds partition, manufacturing and qualification evidence. Neither `full/` nor private manufacturing inputs belong in a website static overlay. Existing MASTER/MAINSTREAM endpoints remain untouched.

The production receipt declares `publicationKind: production`. It contains 36 payloads and omits KOREA until its release review is complete. `reports/manufacturing.json` records the hold and outstanding items. The separate review bundle declares `publicationKind: review-candidate`, contains all 38 payloads, and is suitable for the authorized staged KOREA integration and browser qualification. Its validator requires `--allow-candidates`; an engineering PASS does not claim native review or production approval. Always use separate output directories. WWW staging must explicitly accept candidate publications when preparing that staged overlay.

## A future country release

1. Research native use and record source URLs, factual support, rights and actual review status. Author original copy. Record each mapping to an existing canonical ID; register genuinely distinct concepts in the shared governance ledger.
2. Add a source under `catalogs/sources/` with its country, real supported locales, canonical definitions, metadata, source references, exact existing mappings and reviewed new IDs. Copy the KOREA schema as an example; do not copy its content or claim its review for another culture.
3. Complete the source's actual native review, record the reviewer/date/findings, and set `review.nativeHumanReview` to `COMPLETED` and `releaseStatus` to `RELEASE_QUALIFIED` only when that review is accepted. Advance `catalogs/release.json` with a new release and strictly higher registry generation. Keep the exact reviewed source revision. The compiler resolves every source in that directory and creates resources and registry entries for qualified countries; `--include-candidates` includes source-qualified candidates only in a review bundle.
4. Run manufacturing and independent qualification. Add channel eligibility only when that distribution is qualified. Optional regional catalogs currently target the public website, web/PWA, standalone and public-data channels; store/extension and Agent releases remain MAINSTREAM-only.
5. Stage only verified `public/catalogs/` files using WWW's catalog intake. An atomic full-directory Pages upload publishes resources and registry together. Founder-controlled deployment is separate from manufacture. Compatible clients discover the new entry without a rebuild; only enabled or explicitly requested packages are downloaded.

Update the current MASTER and MAINSTREAM repository indexes together to adopt a newer approved source. The workflow automatically regenerates both global outputs. A changed source revision requires regional mapping reconciliation before publication, and the compiler rejects a stale regional baseline. Keep retained legacy objects until their consuming clients no longer need the old hashes.

## KOREA qualification boundary

The [native review worksheet](review/korea-native-review.md) contains all 24 Korean labels, English glosses, proposed queries, source links and the reviewer/date/context fields that remain pending.

The 24-item initial candidate is source-qualified and has two engineering semantic reviews. Its original Korean and English descriptions are backed by 20 source records. No source photographs, article descriptions, choreography, lyrics or logos are copied. The Korean copy has not received a native human review. The exact outstanding review items are stored in `sources/korea.v1.json`: all 24 labels and descriptions need a tone/idiom pass, five colloquial search expressions need local discoverability review, and the cultural descriptions need external subject-matter review before claiming those qualifications. The staged candidate exercises KR GeoIP, manual activation and English/Korean language behavior. The default production registry omits KOREA, and the candidate does not claim a completed campaign launch or native-reviewed status. Promotion follows the same source-review and new-generation steps above; do not relabel a review receipt or publish its registry as a production release.

## Trust and distribution

This release reuses the existing approved HTTPS-origin authority plus exact SHA-256 pins for manifests, compressed objects and decoded JSON. It does not create signing infrastructure or claim a signed registry. It contains no newly entitlement-gated resources. Signature rotation, a private authorized-content origin, future store approval for regional content and broader Agent catalog permission remain separate work.
