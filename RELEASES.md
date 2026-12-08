# MAINSTREAM releases and integrity

Catalog releases are versioned separately from the website, human application and OZ-AGENT software. This page records the public eighteen-language taxonomy release. The [repository index](index.json) provides all language downloads and expected digests; the [production distribution index](https://0pzhq.github.io/taxonomy/index.json) governs currently deployed runtime artifacts.

Editorial alignment (2026-12-08): the visual and machine-readable documentation has been refreshed. This is not a new catalog release, schema revision, license, or native-language qualification. The public website and taxonomy each have 18 editions; the separate production runtime index lists nine locales. Agent v0.3.3 continues to pin the English MAINSTREAM-003 bytes.

## OZ-MAINSTREAM-003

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

Download all eighteen editions through the [repository index](index.json). The English repository JSON is byte-identical to the original English release. All digests above describe exact uncompressed UTF-8 JSON. The original nine editions retain their prior release bytes; the nine European editions are published in the repository under `releases/OZ-EUROPE-E1-001/full/`. All eighteen locale payload Git blob hashes have been compared with the manufactured artifacts. Each European edition passed structural, identity, hierarchy and frozen eligibility checks. Independent native-language review has not been performed. The production catalog index defines runtime compatibility. See [European release details](EUROPE-E1-001.md).

## Compatibility and updates

1. Read the index and choose the intended locale and release.
2. Fetch the exact versioned bytes; verify size and checksum and validate the expected schema and IDs.
3. Keep a verified previous snapshot until a replacement passes validation.
4. Re-resolve stored references against the new catalog. Preserve meaning and canonical identity, rather than matching by label alone.
5. For live operations, use a client whose active catalog passes that release's compatibility and integrity checks. Do not publish or renew against an incompatible catalog.

SHA-256 establishes byte agreement with a trusted expected digest, not publisher authentication by itself. Retrieve index and data from the established HTTPS publication channels.

## Content and publication boundary

MAINSTREAM is a conservatively selected public catalog for broad-audience discovery. Catalog membership and editorial classification flags alone are not a determination of legal compliance, platform approval or suitability for every interaction. It is not an independently audited guarantee that every label, translation or editorial record is appropriate in every context. Participant content, communications and application behavior have their own requirements.

This repository carries taxonomy documentation, the exact public English MAINSTREAM JSON, and the nine European MAINSTREAM payloads, with a unified index for all eighteen language editions. It does not copy participant data, credentials or private design materials. Repository downloads expose the same canonical catalog and do not replace the configured production runtime endpoint. No new license or formal ontology is declared here.

## Related sources

- [Public catalog documentation](https://0pzhq.github.io/taxonomy/README.md)
- [Opportunity Zone knowledge library](https://github.com/0pzhq/0pzhq.github.io/blob/main/KNOWLEDGE.md)
- [OZ-AGENT compatibility and operation](https://github.com/0pzhq/oz-agent)

- [Taxonomy AI entrance](llms.txt)
- [Complete machine reference](llms-full.txt)
