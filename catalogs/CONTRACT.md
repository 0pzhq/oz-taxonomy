# Catalog publication contract v1

OZ-CATALOG-002 implements the locked OZ-CATALOG-001 product decisions. Catalog selection changes discovery vocabulary. Canonical Topic identity and existing participation are independent.

## Registry and trust

`/catalogs/catalogs.json` is the only inventory entry point. Its v1 schema is `schema/registry-v1.schema.json`; each immutable manifest follows `schema/manifest-v1.schema.json`. Clients use the registry origin's existing HTTPS trust and constrain every path and redirect to that origin and `/catalogs/`. Development permits loopback HTTP only. Mutable pointers use revalidation; immutable content uses a one-year cache. The registry does not claim a signature. Ed25519 publisher signing, key rotation and entitlement-backed private publication remain future work; they are not prerequisites for this authorized public release.

Registry display metadata may use a declared fallback. Both global catalogs publish display metadata in every supported language. Listing needs only the registry. Compatible clients apply their own channel allowlists in addition to the advertised eligibility. Only MAINSTREAM is eligible for the Agent, extension and store channels. A channel being allowed does not imply that its software consumes the registry.

## Stable identities and resources

| Catalog | ID | Path | Web behavior |
| --- | --- | --- | --- |
| MAINSTREAM | `oz.catalog.navigator.mainstream` | `/catalogs/global/mainstream/` | Installed and included in search by default |
| ANYTHING | `oz.catalog.global.anything` | `/catalogs/global/anything/` | Installed on eligible web devices. Search starts on and honors a saved choice |
| Regional example, KOREA | `oz.catalog.region.kr` | `/catalogs/countries/kr/` | Review candidate. A country Pin can bring an eligible edition once published |

A catalog directory contains `manifest.json`, `releases/<release>/manifest.<sha256>.json`, and `objects/<locale>.<decoded-sha256>.json.gz`. The registry pins immutable manifest bytes and SHA-256. Each locale manifest pins both opaque gzip transfer bytes and decoded UTF-8 JSON bytes. Serve `.json.gz` as `application/gzip` without `Content-Encoding`; clients hash before decompressing, then hash decoded bytes before parsing. No new network matching identity is introduced. KOREA's row describes the explicit staged candidate; the default production registry omits it until the recorded native review is accepted.

## Payload and selectable inventory

Payloads retain `version: oz.navigator.v4.expanded-review`, `locale`, `masterSha256`, `items` and `l1`, adding a sorted unique `selectableTopicIds` array. Catalog API v1 consumers must use this explicit set for every discovery action. A retained ancestor or reference outside the set grants no Topic action. MAINSTREAM uses its existing approved inventory; ANYTHING is the selectable MASTER difference. A canonical source row is selectable when its disposition is not STRUCTURE or CONTEXT and `retiredEditorial` is not true. Existing REFERENCE/SPECIALIST_REFERENCE concepts remain included; their classifications are preserved. This projection adds no synthesized group identities. Previously joined legacy subjects remain in durable participation state.

MAINSTREAM and ANYTHING share one release-set identifier and source revision. Selectable sets must be disjoint and reconstruct selectable MASTER in each of the 18 global locales. Required source parents and related-source closure may overlap. All fields of retained source records are preserved. Numeric navigation indices are rebuilt against the final item order. The 17 existing global entrances remain; empty groups are pruned, and synthetic groups cannot become selectable. Role hints remain presentation advice.

## Lifecycle

The current web client shares installed catalogs and selection across Personas on one device. Persona identity, disclosure and participation remain separate. Both globals stay installed on eligible web devices even when excluded from search. The switch for unsolicited adult ANYTHING results in AROUND YOU starts off. A joined, saved or currently open Topic has its own visibility context. A country-aware Pin can add a published eligible regional catalog. Removing the Pin alone does not remove that catalog. A country code does not determine language or Persona identity.

The client may reuse a verified composition while checking the registry in the background. Track the generation and immutable manifest identities as well as the release label. A description-only change can advance the registry without changing any payload. The Agent currently verifies its own English MAINSTREAM-003 snapshot independently.

Composition deduplicates canonical IDs deterministically. Locale-specific regional presentation may augment labels and aliases but may not redefine the canonical meaning. A failed update retains the last usable verified composition. Disabling all catalogs still retains joined Topics, subscriptions, saved interests, Spots, INTROs, Chats, private messages, Peers and Pins. Mandatory distribution/admission policy applies independently.

## Independent publication

`python3 tools/manufacture_catalogs.py --output-dir <release-dir>` resolves the current committed MASTER/MAINSTREAM indexes, validates all input hashes and regenerates both globals. Add a release-qualified country source to `catalogs/sources/` and rerun the same command. `python3 tools/validate_catalogs.py <release-dir>` independently checks publication bytes and partition evidence. WWW stages the receipt-listed files under `<release-dir>/public/`. Full JSON and provenance stay in the release archive.

Optional Explorer artwork is separate from registry acquisition and eligibility. The [L0 index](cards/v1/index.json) at `/catalogs/cards/v1/index.json` and [L1 and L2 index](cards/v2/index.json) at `/catalogs/cards/v2/index.json` map published canonical navigation IDs to same-origin WebPs under `/assets/oz-cards/v1/` and `/assets/oz-cards/v2/` respectively. Missing artwork leaves all catalog and Topic actions available.

Use `--include-candidates` with a separate output directory for the twelve-country E2 review bundle. Its receipt declares `publicationKind: review-candidate` and independent validation requires `--allow-candidates`. Default manufacture declares `publicationKind: production` and includes only release-qualified regions. Review status is taken from recorded source evidence; an engineering validation result does not substitute for native review. Production promotion requires completed native, rights and editorial reviews, a new release and registry generation, then manufacture and validation. Files present outside the advertised registry grant no activation authority.
