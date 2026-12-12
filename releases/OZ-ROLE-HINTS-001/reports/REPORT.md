# OZ Catalog Role Hints — Release Report

> Historical qualification for the 9 December enrichment. The checks below describe that input. For the corrected descriptions and current download digests, use the [release history](../../../RELEASES.md) and [catalog manifest](../MANIFEST.json).

9 December 2026

**OZ-ROLE-HINTS-001 publishes MASTER and MAINSTREAM in all 18 existing locales.** All 5,276 eligible MASTER entries were individually reviewed, including the 110 optional references. MAINSTREAM and every translation inherit the ordered arrays by canonical ID.

Only the optional final `roleHints` member was added to catalog records. All existing data, navigation, IDs, ordering, translations, schema, provenance and eligibility remain identical. Removing that member reconstructs every one of the 36 baseline files byte for byte.

## Coverage

| Catalog | Class | Records | With hints | Skipped | Not reviewed |
| --- | --- | ---: | ---: | ---: | ---: |
| MASTER | BROWSE | 4,791 | 4,776 | 15 | 0 |
| MASTER | Activities without disposition | 375 | 375 | 0 | 0 |
| MASTER | REFERENCE / SPECIALIST_REFERENCE | 110 | 110 | 0 | 0 |
| MASTER | STRUCTURE / CONTEXT (excluded) | 2,948 | 0 | 0 | 2,948 |
| MAINSTREAM | BROWSE | 4,301 | 4,288 | 13 | 0 |
| MAINSTREAM | Activities without disposition | 333 | 333 | 0 | 0 |
| MAINSTREAM | REFERENCE / SPECIALIST_REFERENCE | 109 | 109 | 0 | 0 |
| MAINSTREAM | STRUCTURE / CONTEXT (excluded) | 2,882 | 0 | 0 | 2,882 |

STRUCTURE and CONTEXT are intentionally excluded by the specification. No required or optional eligible entry is left unreviewed. The complete [skip list](skips.csv) contains an ID, name and reason for each omission.

## Role usage

| Role | MASTER entries | MASTER first | MAINSTREAM entries | MAINSTREAM first |
| --- | ---: | ---: | ---: | ---: |
| `looking-for` | 1,387 | 747 | 1,282 | 681 |
| `seek-help` | 1,129 | 115 | 976 | 100 |
| `answers` | 2,107 | 232 | 1,918 | 217 |
| `offering` | 747 | 12 | 708 | 12 |
| `offer-help` | 657 | 35 | 545 | 31 |
| `expertise` | 3,020 | 117 | 2,882 | 114 |
| `expressing` | 1,006 | 170 | 730 | 118 |
| `opinions` | 1,869 | 856 | 1,611 | 822 |
| `experiences` | 2,644 | 769 | 2,231 | 559 |
| `exploring` | 1,393 | 424 | 1,238 | 400 |
| `learning` | 2,433 | 761 | 2,333 | 730 |
| `debating` | 858 | 80 | 730 | 74 |
| `connecting` | 2,269 | 162 | 2,068 | 142 |
| `companionship` | 1,078 | 190 | 941 | 168 |
| `networking` | 299 | 29 | 294 | 28 |
| `creating` | 1,030 | 407 | 982 | 386 |
| `collaborating` | 723 | 36 | 705 | 36 |
| `organizing` | 470 | 119 | 438 | 112 |

## Acceptance results

| Check | Result | What was verified |
| --- | --- | --- |
| C1 | PASS | Every roleHints value is an array of 1–6 strings |
| C2 | PASS | Only the 18 canonical Role IDs occur |
| C3 | PASS | Hint arrays have no duplicate Roles |
| C4 | PASS | STRUCTURE and CONTEXT records have no hints |
| C5 | PASS | Every required entry has hints or an explicit skip reason |
| C6 | PASS | Original records, order and exact source bytes are preserved |
| C7 | PASS | The complete l1 navigation block is unchanged |
| C8 | PASS | MAINSTREAM inherits MASTER hints, including order and absence |
| C9 | PASS | All locale editions have identical hints for identical IDs |
| C10 | PASS | All reference examples are present and match or have documented deviations |
| C11 | PASS | Any list shared by more than half a class is reported and explained |
| X_BASELINE | PASS | All 36 baseline files match their identities and frozen English pins |
| X_ARTIFACTS | PASS | Payload and gzip files match manifest bytes, hashes and file names |
| X_FORMAT | PASS | Hints are the last record key and the payload remains compact JSON |
| X_IDENTITY | PASS | Schema, provenance, top-level metadata, ID sets and locale order are preserved |
| X_DECISIONS | PASS | All 5,276 eligible entries have exactly one valid authoritative decision |

All 19 reference examples match exactly, including the excluded CONTEXT Togo record. No combination exceeds half of a specification class. The [machine report](validation.json) includes all 36 file digests, byte counts, coverage, ordered-list frequencies and acceptance evidence.

## Independent review and compatibility evidence

All 5,276 eligible entries received an explicit semantic decision. An independent review covered 1,090 distinct entries, including every activity, all initial skips, the reference examples and subject samples. It accepted 33 refinements. The authoritative mapping and the accepted review journal are versioned together in [the classification source](../../../role-hints/OZ-ROLE-HINTS-001/).

The unchanged catalog projection from client commit `4001357e1c959fc706047dab6af482dcbf496a53` parsed all 36 files, retained the hint arrays and resolved the original navigation membership. The [projection report](client-projection.json) records the exact source blob and per-edition results. This confirms parser compatibility; consumer release pins still select their previously approved files.

A [controlled corruption probe](validator-negative-probe.json) changed one original name while coherently updating its file hashes and manifest. The validator rejected the changed content under C6, while metadata checks passed. The actual release artifacts remained unchanged.

## Publication and compatibility

The current [MAINSTREAM index](../../../index.json) selects `OZ-MAINSTREAM-004`; the [MASTER index](../../../master-index.json) selects `OZ-MASTER-ROLES-001`. Every locale has content-addressed full JSON and gzip downloads through the existing taxonomy publication channel.

At qualification time consumers retained their previous pins. Web discovery now follows the [catalog registry](https://0pz.me/catalogs/catalogs.json). The legacy runtime English endpoint and previously published immutable artifacts are preserved. No client, extension, website interface or network behavior was changed in this data release.

Hints guide presentation only. Every Role remains allowed on every Topic, and absence means no hint.
