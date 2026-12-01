# MAINSTREAM releases and integrity

Catalog releases are versioned separately from the website, human application and OZ-AGENT software. This page records the documented public release; the [published index](https://0pzhq.github.io/taxonomy/index.json) is the authority for the currently distributed version and file locations.

## OZ-MAINSTREAM-003

- Catalog ID: `oz.catalog.navigator.mainstream`
- Payload schema (`version` field): `oz.navigator.v4.expanded-review` (distinct from the catalog release identifier)
- Canonical records in each locale: 7,625
- Default locale: English (`en`)
- Public language editions: English, Hebrew, Russian, Japanese, Simplified Chinese, Korean, Spanish, Brazilian Portuguese and Hindi.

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

Download all nine editions through the index. The [English repository JSON](https://raw.githubusercontent.com/0pzhq/oz-taxonomy/main/mainstream.json) is also available as the identical English artifact for this release. The repository URL follows `main`; for a fixed release use the versioned locale URL in the index. Verify downloaded bytes against the intended release before use. These digests are for the exact uncompressed UTF-8 JSON files. The offline release payloads were checked for byte size, SHA-256, unique IDs and identical ID sets across all nine editions when these documents were prepared on December 1, 2026. The final documentation sweep also confirmed that all nine versioned files committed in the distribution repository match the verified offline artifacts, and that both committed English copies match. This is repository and artifact verification, not an end-to-end HTTP availability test, a new live deployment or an exhaustive editorial review.

## Compatibility and updates

1. Read the index and choose the intended locale and release.
2. Fetch the exact versioned bytes; verify size and checksum and validate the expected schema and IDs.
3. Keep a verified previous snapshot until a replacement passes validation.
4. Re-resolve stored references against the new catalog. Preserve meaning and canonical identity, rather than matching by label alone.
5. For live operations, use a client whose active catalog passes that release's compatibility and integrity checks. Do not publish or renew against an incompatible catalog.

SHA-256 establishes byte agreement with a trusted expected digest, not publisher authentication by itself. Retrieve index and data from the established HTTPS publication channels.

## Content and publication boundary

MAINSTREAM is a conservatively selected public catalog for broad-audience discovery. Catalog membership and editorial classification flags alone are not a determination of legal compliance, platform approval or suitability for every interaction. It is not an independently audited guarantee that every label, translation or editorial record is appropriate in every context. Participant content, communications and application behavior have their own requirements.

This repository carries taxonomy documentation and the exact public English MAINSTREAM JSON. It does not copy participant data, credentials or private design materials. The repository URL is an additional retrieval location, not an independent release or a replacement for the production catalog endpoint. No new license or formal ontology is declared here.

## Related sources

- [Public catalog documentation](https://0pzhq.github.io/taxonomy/README.md)
- [Opportunity Zone knowledge library](https://github.com/0pzhq/0pzhq.github.io/blob/main/KNOWLEDGE.md)
- [OZ-AGENT compatibility and operation](https://github.com/0pzhq/oz-agent)
