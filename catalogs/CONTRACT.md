# Catalog publication contract v1

OZ-CATALOG-002 implements the locked OZ-CATALOG-001 product decisions. Catalog selection changes discovery vocabulary. Canonical Topic identity and existing participation are independent.

## Registry and trust

`/catalogs/catalogs.json` is the only inventory entry point. Its v1 schema is `schema/registry-v1.schema.json`; each immutable manifest follows `schema/manifest-v1.schema.json`. Clients use the registry origin's existing HTTPS trust and constrain every path and redirect to that origin and `/catalogs/`. Development permits loopback HTTP only. Mutable pointers use revalidation; immutable content uses a one-year cache. The registry does not claim a signature. Ed25519 publisher signing, key rotation and entitlement-backed private publication remain future work; they are not prerequisites for this authorized public release.

Registry display metadata can use a declared language fallback. Listing never fetches manifests or payloads. A new compatible published entry requires no client release. Host-channel allowlists remain independent of advertised eligibility. MAINSTREAM is the sole initial store/extension/Agent offering. Public WWW, web/PWA and standalone hosts may offer the authorized public ANYTHING complement and KOREA candidate. No user-gated resources are relabeled public by this contract.

## Stable identities and resources

| Catalog | ID | Path | Default |
| --- | --- | --- | --- |
| MAINSTREAM | `oz.catalog.navigator.mainstream` | `/catalogs/global/mainstream/` | Enabled on fresh eligible Personas |
| ANYTHING | `oz.catalog.global.anything` | `/catalogs/global/anything/` | Explicit opt-in |
| KOREA | `oz.catalog.region.kr` | `/catalogs/countries/kr/` | Initial KR GeoIP, unless manually overridden |

A catalog directory contains `manifest.json`, `releases/<release>/manifest.<sha256>.json`, and `objects/<locale>.<decoded-sha256>.json.gz`. The registry pins immutable manifest bytes and SHA-256. Each locale manifest pins both opaque gzip transfer bytes and decoded UTF-8 JSON bytes. Serve `.json.gz` as `application/gzip` without `Content-Encoding`; clients hash before decompressing, then hash decoded bytes before parsing. No new network matching identity is introduced. KOREA's row describes the explicit staged candidate; the default production registry omits it until the recorded native review is accepted.

## Payload and selectable inventory

Payloads retain `version: oz.navigator.v4.expanded-review`, `locale`, `masterSha256`, `items` and `l1`, adding a sorted unique `selectableTopicIds` array. Catalog API v1 consumers must use this explicit set for every discovery action. A retained ancestor or reference outside the set grants no Topic action. MAINSTREAM uses its existing approved inventory; ANYTHING is the selectable MASTER difference. A canonical source row is selectable when its disposition is not STRUCTURE or CONTEXT and `retiredEditorial` is not true. Existing REFERENCE/SPECIALIST_REFERENCE concepts remain included; their classifications are preserved. This projection adds no synthesized group identities. Previously joined legacy subjects remain in durable participation state.

MAINSTREAM and ANYTHING share one release-set identifier and source revision. Selectable sets must be disjoint and reconstruct selectable MASTER in each of the 18 global locales. Required source parents and related-source closure may overlap. All fields of retained source records are preserved. Numeric navigation indices are rebuilt against the final item order. The 17 existing global entrances remain; empty groups are pruned, and synthetic groups cannot become selectable. Role hints remain presentation advice.

## Lifecycle

Installation is shared and verified, keyed by catalog ID, release and locale. Activation is Persona-owned and atomic. Only enabled or explicitly requested resources are acquired. Explicit ON and OFF survive restart, locale change, travel and registry refresh. Bootstrap begins with MAINSTREAM while the existing server GeoIP query runs; a matching eligible regional pack can finish afterward. A country code is not a language, Pin or Persona identity.

Composition deduplicates canonical IDs deterministically. Locale-specific regional presentation may augment labels and aliases but may not redefine the canonical meaning. A failed update retains the last usable verified composition. Disabling all catalogs still retains joined Topics, subscriptions, saved interests, Spots, INTROs, Chats, private messages, Peers and Pins. Mandatory distribution/admission policy applies independently.

## Independent publication

`python3 tools/manufacture_catalogs.py --output-dir <release-dir>` resolves the current committed MASTER/MAINSTREAM indexes, validates all input hashes and regenerates both globals. Add a release-qualified country source to `catalogs/sources/` and rerun the same command. `python3 tools/validate_catalogs.py <release-dir>` independently checks publication bytes and partition evidence. The deployable subtree is `<release-dir>/public/catalogs`; full JSON and provenance stay in the release archive. WWW stages that subtree without rebuilding or modifying legacy endpoints.

Use `--include-candidates` with a separate output directory for the authorized staged KOREA review bundle. Its receipt declares `publicationKind: review-candidate` and independent validation requires `--allow-candidates`. Default manufacture declares `publicationKind: production` and includes only release-qualified regions. Review status is taken from recorded source evidence; an engineering validation result does not substitute for native review. Production promotion requires the accepted native review and a new release/generation, followed by normal manufacturing and qualification.
