# Catalog releases and integrity

Catalog releases are versioned separately from the website, human application and OZ-AGENT software. The [MAINSTREAM index](index.json) and [MASTER index](master-index.json) provide current downloads and expected digests. The separate [runtime distribution index](https://0pzhq.github.io/taxonomy/index.json) continues to describe the retained runtime release.

## Catalog registry generation 2027010203 · 2 January 2027

[TAXONOMY-2027-R3](releases/TAXONOMY-2027-R3/MANIFEST.json) adds 270 [people and relationship topics](catalogs/programs/TAXONOMY-2027-R3/README.md) in 18 languages. [OZ-CATALOG-005](releases/OZ-CATALOG-005/2027010203/catalogs.json) contains 10,685 MAINSTREAM and 792 ANYTHING selectable topics. [Validation](releases/OZ-CATALOG-005/2027010203/validation.json) covers the public build. Earlier publication snapshots remain available.

## Catalog registry generation 2027010202 · 2 January 2027

[TAXONOMY-2027-R2](releases/TAXONOMY-2027-R2/MANIFEST.json) revises the labels, descriptions and search terms of the 4,803 January Topics in all 18 editions. [Source tables and review scope](catalogs/programs/TAXONOMY-2027-R2/README.md) cover 86,454 title positions. The editorial process was AI-assisted. Independent native review is pending.

[OZ-CATALOG-004-R2](releases/OZ-CATALOG-004/2027010202/catalogs.json) retains the 10,579 MAINSTREAM and 628 ANYTHING selectable IDs, role hints, artwork and ordering. The [receipt](releases/OZ-CATALOG-004/2027010202/PUBLICATION.json) and [validation report](releases/OZ-CATALOG-004/2027010202/validation.json) cover the produced files. Deployment is separate.

## Catalog registry generation 2027010201 · 2 January 2027

[TAXONOMY-2027-R1](releases/TAXONOMY-2027-R1/MANIFEST.json) appends 3,618 Activities and 1,185 Interests across [nine collections](catalogs/programs/TAXONOMY-2027-R1/README.md). MAINSTREAM has 13,626 source records and MASTER has 14,354 per locale. The 4,803 new Topics use English text in all 18 locale editions pending local review. Earlier localized records keep their IDs and positions. The [Client edition](releases/TAXONOMY-2027-R1-CLIENT/MANIFEST.json) uses the [web Role mapping](role-hints/OZ-ROLE-HINTS-004-WEB/MANIFEST.json).

[OZ-CATALOG-004](releases/OZ-CATALOG-004/2027010201/catalogs.json) partitions the 11,207 selectable MASTER IDs into 10,579 MAINSTREAM and 628 ANYTHING Topics. The [publication receipt](releases/OZ-CATALOG-004/2027010201/PUBLICATION.json) and [validation report](releases/OZ-CATALOG-004/2027010201/validation.json) describe this build. Check the [served registry](https://0pz.me/catalogs/catalogs.json) separately for deployment.

## Catalog registry generation 2026122803 · 28 December 2026

[TAXONOMY-2026-R2](releases/TAXONOMY-2026-R2/MANIFEST.json) revises wording and search terms for the [December additions](catalogs/programs/TAXONOMY-2026/README.md) across 18 languages. Earlier records, IDs, order, symbols, eligibility and Role hints are unchanged. The original language editions remain available at their existing URLs. Independent native-speaker review is pending.

[OZ-CATALOG-002-R8](releases/OZ-CATALOG-002/2026122803/catalogs.json) retains 5,776 selectable MAINSTREAM Topics and 628 ANYTHING Topics. See the [publication receipt](releases/OZ-CATALOG-002/2026122803/PUBLICATION.json) and [validation report](releases/OZ-CATALOG-002/2026122803/validation.json). Check the [served registry](https://0pz.me/catalogs/catalogs.json) separately for deployment.

[TAXONOMY-2026-R2-CLIENT](releases/TAXONOMY-2026-R2-CLIENT/MANIFEST.json) contains the same localized content with the [Client and website Role recommendations](role-hints/OZ-ROLE-HINTS-003-WEB/MANIFEST.json). Run `python3 tools/release_taxonomy_2026.py --client` after building the shared edition to reproduce the 36 Client files. The Client edition keeps the public root indexes unchanged.

## Catalog registry generation 2026122802 · 28 December 2026

[TAXONOMY-2026](releases/TAXONOMY-2026/MANIFEST.json) adds 278 Activities and 1,049 Interests in all 18 languages. [OZ-CATALOG-002-R7](releases/OZ-CATALOG-002/2026122802/catalogs.json) contains 5,776 selectable MAINSTREAM Topics and 628 selectable ANYTHING Topics. The 12 country candidates retain their earlier baseline. The [program](catalogs/programs/TAXONOMY-2026/README.md) documents the inputs, artwork and language review.

## Catalog registry generation 2026122503 · 25 December 2026

[Navigation visuals](releases/OZ-TAXONOMY-VISUALS-001/MANIFEST.json) and the [Client editions](releases/OZ-TAXONOMY-VISUALS-001-CLIENT/MANIFEST.json) share 425 symbols and 17 embedded WebP avatars across all 18 languages. Removing these fields recovers each prior edition byte for byte. [OZ-CATALOG-002-R6](releases/OZ-CATALOG-002/2026122503/catalogs.json) retains the existing eligibility rules, role hints and selectable inventory.

## Catalog registry generation 2026122502 · 25 December 2026

[OZ-TAXONOMY-LANGUAGE-002](releases/OZ-TAXONOMY-LANGUAGE-002/MANIFEST.json) revises names, descriptions, navigation and search vocabulary across 18 languages. The [Client editions](releases/OZ-TAXONOMY-LANGUAGE-002-CLIENT/MANIFEST.json) use the same text with the existing Client Role hints. The Agent remains pinned to English MAINSTREAM-003.

The [OZ-CATALOG-002-R5 registry](releases/OZ-CATALOG-002/2026122502/catalogs.json) retains 4,578 selectable MAINSTREAM Topics and 499 ANYTHING Topics. See the [publication receipt](releases/OZ-CATALOG-002/2026122502/PUBLICATION.json) and [validation](releases/OZ-CATALOG-002/2026122502/validation.json).

## Catalog registry generation 2026122501 · 25 December 2026

[OZ-TAXONOMY-LANGUAGE-001](releases/OZ-TAXONOMY-LANGUAGE-001/MANIFEST.json) updates all 18 language editions of MAINSTREAM and MASTER. The [Client bundle](releases/OZ-TAXONOMY-LANGUAGE-001-CLIENT/MANIFEST.json) keeps its separate Role hints. OZ Agent v0.3.5 retains English MAINSTREAM-003.

The [OZ-CATALOG-002-R4 registry](releases/OZ-CATALOG-002/2026122501/catalogs.json) contains 4,578 selectable MAINSTREAM Topics and 499 ANYTHING Topics after the existing safety exclusions. See the [production receipt](releases/OZ-CATALOG-002/2026122501/PUBLICATION.json) and [validation](releases/OZ-CATALOG-002/2026122501/validation.json). Check the [live registry](https://0pz.me/catalogs/catalogs.json) for deployment status.

## Catalog registry generation 2026121201 · 12 December 2026

The production build includes both global catalogs with their names and descriptions in all 18 locales. Generation `2026121101` observed on the public site on 12 December had the current manifests and only English registry display metadata. The new generation allows cached clients to distinguish the corrected registry. All 36 global locale payloads and both immutable manifests are unchanged. The [live registry](https://0pz.me/catalogs/catalogs.json) determines which generation is served.

- [Registry snapshot](releases/OZ-CATALOG-002/2026121201/catalogs.json) · [clean production receipt](releases/OZ-CATALOG-002/2026121201/PUBLICATION.json) · [validation](releases/OZ-CATALOG-002/2026121201/validation.json). A seeded deployment can retain additional historical files.
- OZ-CATALOG-002 publishes MAINSTREAM with 4,578 selectable Topics and ANYTHING with 515, in 18 locales. The disjoint union matches the 5,093 selectable IDs of MASTER. Use the explicit selectable inventory for web discovery.
- OZ-CATALOG-003-E2 identifies the factory program and [twelve country candidates](catalogs/programs/OZ-CATALOG-003/reports/dashboard.json). The separate review build contains 36 global and 24 country payloads. Native, rights and final editorial reviews remain open. Only the two globals enter the production registry.
- The catalog index compatibility note now distinguishes the web registry from the retained Agent endpoint. Only those four index metadata digests were refreshed in the regional preservation ledger. Every source payload, the Role-hint mapping and all earlier country records are unchanged by this update.
- [OZ Agent v0.3.5](https://github.com/0pzhq/oz-agent/releases/tag/v0.3.5) retains the English MAINSTREAM-003 pin and OZ-052. The [operating skill](https://raw.githubusercontent.com/0pzhq/oz-agent/v0.3.5/SKILL.md) documents its runtime limits.

## OZ-EDITORIAL-003 · 12 December 2026

The [authoring synchronization](https://github.com/0pzhq/oz-taxonomy/commit/5d5a35b8c67f25a22168b891739b190e83c64315) carried approved descriptions into the regional research and expansion sources. It preserved the existing global partition and country review status.

## OZ-EDITORIAL-002 — 11 December 2026

This language-quality correction improves the wording of existing catalog descriptions in all 18 languages. Catalog membership, canonical IDs, names, hierarchy, classifications, Role hints, record order, locale coverage and eligibility are unchanged. Only the text of existing description fields changed.

- The 36 MAINSTREAM and MASTER editions of `OZ-ROLE-HINTS-001` were re-released as new content-addressed files with new SHA-256 digests. [MASTER](master-index.json), [MAINSTREAM](index.json) and the [release manifest](releases/OZ-ROLE-HINTS-001/MANIFEST.json) point to the corrected files. The previous files stay at their original URLs, byte for byte.
- `mainstream.json` serves the corrected MAINSTREAM English edition. The original source provenance, `masterSha256`, is unchanged.
- Country sources, global registry descriptions and the preserved first-edition receipts carry the same approved corrections. Registry generation is `2026121101`; release identifiers are unchanged.
- The enrichment tools rebuild the original uncorrected bytes from the baselines. The corrected editions are the published files above.

## OZ-ROLE-HINTS-001 — 9 December 2026

This additive data release supplies optional `roleHints` for individual entries. It includes **OZ-MAINSTREAM-004** and **OZ-MASTER-ROLES-001**, each in all 18 existing languages.

| Property | MAINSTREAM | MASTER |
| --- | --- | --- |
| Catalog release | `OZ-MAINSTREAM-004` | `OZ-MASTER-ROLES-001` |
| Catalog ID | `oz.catalog.navigator.mainstream` | `oz.catalog.navigator.expanded-review` |
| Records per locale | 7,625 | 8,224 |
| Locale editions | 18 | 18 |
| Payload schema | `oz.navigator.v4.expanded-review` | `oz.navigator.v4.expanded-review` |
| Current index | [index.json](index.json) | [master-index.json](master-index.json) |

`roleHints` contains 1–6 unique canonical Role IDs in order of fit. MASTER owns each decision; MAINSTREAM and every locale inherit the identical value by canonical ID. A missing field means no hint. All 18 Roles remain available. `STRUCTURE` and `CONTEXT` records have no hints.

At the original enrichment step only the final `roleHints` member was inserted where assigned. Subsequent editorial releases corrected descriptions. The original source provenance remains `masterSha256 = 72f95422f1d3fac21865d8c70c721bec0e6440b4d4078f84a0938f4a548ebddb`; each enriched payload receives a new content hash and filename. The MAINSTREAM eligible-ID digest remains `c7e603042b4a13b75074dde84e62a51ad00e4d855fbff5cb59ecfba33b9518e6`.

### Artifacts and verification

- [Release manifest](releases/OZ-ROLE-HINTS-001/MANIFEST.json): all 36 full JSON editions, deterministic gzip files, sizes, hashes and source-baseline identities.
- [Authoritative semantic decisions](role-hints/OZ-ROLE-HINTS-001/decisions.json): one decision per reviewed MASTER ID, including skip reasons.
- [Baseline manifest](role-hints/OZ-ROLE-HINTS-001/baselines/manifest.json): immutable source commit URLs and exact input identities.
- [Independent validation](releases/OZ-ROLE-HINTS-001/reports/validation.json): C1–C11 and release-integrity results.
- [Reproduction instructions](DATA.md#reproduce-the-enrichment): restore, manufacture and validate using the repository's tools.

The complete release lives under `releases/OZ-ROLE-HINTS-001/`. Use the current indexes for exact locale download URLs and digests. Historical MAINSTREAM-003 artifacts remain accessible at their original versioned locations.

### Compatibility

The [English Agent endpoint](https://0pzhq.github.io/taxonomy/mainstream.json) and [runtime index](https://0pzhq.github.io/taxonomy/index.json) remain on MAINSTREAM-003. The current repository `mainstream.json` serves MAINSTREAM-004 for indexed retrieval. The web distribution projects both source catalogs through OZ-CATALOG-002. The original C1–C11 checks and 9 December HTTP checks are historical. Read the current indexes and the production validation above for the corrected files.

## OZ-MAINSTREAM-003 — retained baseline

- Catalog ID: `oz.catalog.navigator.mainstream`
- Payload schema (`version` field): `oz.navigator.v4.expanded-review` (distinct from the catalog release identifier)
- Canonical records in each locale: 7,625
- Default locale: English (`en`)
- Repository distribution revision: `OZ-EUROPE-E1-001` (published).
- Public language editions: 18. English, Hebrew, Russian, Japanese, Simplified Chinese, Korean, Spanish, Brazilian Portuguese, Hindi, German, French, Italian, Polish, Ukrainian, Dutch, Greek, Czech and Swedish.
- Frozen eligible-ID SHA-256: `c7e603042b4a13b75074dde84e62a51ad00e4d855fbff5cb59ecfba33b9518e6`.

| Locale | JSON bytes | SHA-256 |
| --- | ---: | --- |
| en | 4,629,506 | `0cfc0cd6f936a1b48c633c84790291483b24f1a984792b49381540bb06a314f6` |
| he | 5,083,617 | `f0ed876171eef0d0f8878ef58cff04cb7150e2f279a640616d310544bcafb101` |
| ru | 7,533,873 | `40f25a9dca2ab660832bf690381236ce84371e9af9cb72e941a0446c90dfa661` |
| ja | 6,621,168 | `ed0fe68fa019c9d716dfe1b125e71dadab02e39f8562c006d8e864288fd5f84e` |
| zh-hans | 4,566,193 | `11ea5c531c25034932b9b6fa0602d726eab8fa63fba4c43ced64ab6ff9177ebe` |
| ko | 4,692,645 | `3a2e5b8ab163c067dadd413f7110bd9761283a184d0b78cb153d17401dd99499` |
| es | 4,747,429 | `f8f0408d7dd5d2441029346fe30fa9a1f03626c0ffd887eded35461307a9bb38` |
| pt-br | 4,759,812 | `88fa0b425a146b536aff1478a79f5479c10698c47fd56689e1a18316cae796b0` |
| hi | 5,885,221 | `99480af4e08fc6f87dd3e459a968b303fa8c700e27dc7609fc9024f751a55080` |
| de | 5,806,802 | `1ebdd6371836ef3a29b7cccf2d830ee494c23c4782af38548daa72fca6661992` |
| fr | 5,884,630 | `137fdc5611b9cc6002d6fa4a40362d0b73ec54f5e4fe9c99608ad4ea2cd9f232` |
| it | 5,810,532 | `9e5523cdc59c9c6f9c13b55bbb88d8d243021ea162962c9a0b76fca35e069d6b` |
| pl | 5,841,729 | `13dcc434a2b5b217387bd5a59636e65f71734634bf48070f12cfe76430583f21` |
| uk | 6,932,786 | `96ee011fd5a99eb59180a47820573ed9e9d726c37d7f6c1d9306ba79587461a6` |
| nl | 5,807,877 | `c80228e7cb9aee6787dd40c49aa5fa48a856a6d767e9e27dbb69d936ac17dd82` |
| el | 7,166,079 | `f5d39f1744ac16158a4f0681cb53820b44aad379005149cb192fab011ab4f6cd` |
| cs | 5,815,288 | `fbe5c9b9920dd2536b1d48fd6586d3b96ad644c1b3770261c31f9cf6fec0c7d8` |
| sv | 5,685,487 | `ffe9fc04056aa979230d9d3c57c6bd9455e973afb8f0459907df68bc4f244898` |

The table above records the original MAINSTREAM-003 bytes. Its English JSON remains at the [legacy runtime endpoint](https://0pzhq.github.io/taxonomy/mainstream.json); the [baseline manifest](role-hints/OZ-ROLE-HINTS-001/baselines/manifest.json) records pinned retrieval sources for all eighteen editions. The original nine versioned runtime files and nine European editions under `releases/OZ-EUROPE-E1-001/full/` remain unchanged. The 8 December documentation refresh did not change their data. Each European edition passed structural, identity, hierarchy and frozen eligibility checks; independent native-language review was not performed. See [European release details](EUROPE-E1-001.md).

## Compatibility and updates

1. Read the index and choose the intended locale and release.
2. Fetch the exact versioned bytes; verify size and checksum and validate the expected schema and IDs.
3. Keep a verified previous snapshot until a replacement passes validation.
4. Re-resolve stored references against the new catalog. Preserve meaning and canonical identity, rather than matching by label alone.
5. For live operations, use a client whose active catalog passes that release's compatibility and integrity checks. Do not publish or renew against an incompatible catalog.

SHA-256 establishes byte agreement with a trusted expected digest, not publisher authentication by itself. Retrieve index and data from the established HTTPS publication channels.

## Content and publication boundary

MAINSTREAM is a conservatively selected public catalog for broad-audience discovery. Catalog membership and editorial classification flags alone are not a determination of legal compliance, platform approval or suitability for every interaction. It is not an independently audited guarantee that every label, translation or editorial record is appropriate in every context. Participant content, communications and application behavior have their own requirements.

This repository carries taxonomy documentation, the current English MAINSTREAM JSON, all eighteen enriched MAINSTREAM and MASTER editions, and their manufacturing evidence. Existing European MAINSTREAM-003 artifacts remain as release history. Catalog downloads contain no participant data or credentials and do not replace an installed consumer's configured runtime endpoint. Existing licensing terms are unchanged.

## Related sources

- [Public catalog documentation](https://0pzhq.github.io/taxonomy/README.md)
- [Opportunity Zone knowledge library](https://github.com/0pzhq/0pzhq.github.io/blob/main/KNOWLEDGE.md)
- [OZ-AGENT compatibility and operation](https://github.com/0pzhq/oz-agent)

- [Taxonomy AI entrance](llms.txt)
- [Complete machine reference](llms-full.txt)
