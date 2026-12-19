# OZ-ROLE-HINTS-002


Candidate manufacturing release for `OZ-MASTER-ROLES-002` and `OZ-MAINSTREAM-005`. Both use the existing expanded-review schema. The branch carries the canonical mapping, review choices and reproducible payload builder.

## Review


The worklist covered 5,276 eligible MASTER IDs and 3,715 one-sided complementary marks. Decisions use exact canonical path families together with the original editorial signals and explicit ID-level overrides. The same rules were examined with a reproducibly sampled worklist, including additions and cases left asymmetric. This was a conservative editorial pass by semantic family, with specific entries reviewed as examples and overrides. It did not independently re-read each of the 5,276 descriptions or conduct a second editorial review.

The sampled cases prompted removal of emergency and institutional providers from ordinary Offering, and removal of the self-help branch from automatic reciprocal support. Examples kept include Offering for Move a Sofa, Answers for Rewrite a CV and Enjoying/Disliking for opinion-led game titles. A search for a friend, date or travel companion can stay Looking for without implying an Offering. Learning provides corroborating evidence for Answers/Expertise decisions within selected knowledge branches. It introduces no network pair.

Enjoying and Disliking are 20-role vocabulary additions in the recommendation data. The optional stance values HOT, NOT, FOR and AGAINST are separate and have no hints in this release. All prior recommendations keep their order, and all 15 prior skips are retained.

## Results


**1,049 additions on 793 MASTER Topics.**

MASTER counts for all roles. MAINSTREAM counts and full pair statistics are in [statistics.json](statistics.json).

| Role | Before | After |
| --- | ---: | ---: |
| answers | 2,107 | 2,211 |
| collaborating | 723 | 723 |
| companionship | 1,078 | 1,078 |
| connecting | 2,269 | 2,269 |
| creating | 1,030 | 1,030 |
| debating | 858 | 858 |
| disliking | 0 | 239 |
| enjoying | 0 | 637 |
| experiences | 2,644 | 2,644 |
| expertise | 3,020 | 3,028 |
| exploring | 1,393 | 1,393 |
| expressing | 1,006 | 1,006 |
| learning | 2,433 | 2,433 |
| looking-for | 1,387 | 1,392 |
| networking | 299 | 299 |
| offer-help | 657 | 686 |
| offering | 747 | 765 |
| opinions | 1,869 | 1,869 |
| organizing | 470 | 470 |
| seek-help | 1,129 | 1,138 |

| Facing pair | Demand only | Supply only | Shared | Union |
| --- | ---: | ---: | ---: | ---: |
| looking-for / offering | 680 → 662 | 40 → 35 | 707 → 730 | 1,427 → 1,427 |
| seek-help / offer-help | 661 → 632 | 189 → 180 | 468 → 506 | 1,318 → 1,318 |
| answers / expertise | 616 → 608 | 1,529 → 1,425 | 1,491 → 1,603 | 3,636 → 3,636 |

MASTER Topics with both preferences number 238. Networking, Organizing and Debating keep their prior coverage.

## Consumer handoff


**oz-www.** The pinned `482975e29ccecc5c8ebe8b57d872f2c8234db834` importer projects only the six existing paired roles. The schema `oz.homepage-machine.topics/1` uses bits 0–5 for those roles, bit 6 for adult content and bit 7 for MAINSTREAM. Extending the role array at bit 6 would corrupt selection flags. A versioned compact projection can reserve bits 6–7 and use bits 8–21 for the remaining roles. Consumers should read an explicit role-to-bit map rather than reusing role-array position. The [projection check](website-projection.json) verified the proposed assignment over all 5,077 shipped rows and preserved both flag positions. The WWW importer should join the canonical decisions by ID after normal selectable-inventory checks. Existing website data has its own release pins and must not be replaced wholesale with source MASTER.

**oz-client.** The pinned `dab111285cfd1667ae5d9571184aafe9e8b1d9b2` protocol already declares the 20 regular roles. The staging tool pins taxonomy commit, bundle, mapping digest and every locale descriptor. Update those pins and staging destinations together after the candidate is approved. Consumers that enforce the 001 maximum of six need a 002 profile of eight. Catalog IDs, eligibility, locale schema and ordered role IDs are preserved. Preserve the unrelated legacy Agent pin and treat all recommendations as advisory.

## Rebuild and validation


Run from the repository root. Output belongs in a fresh directory. The builder verifies every indexed 001 input, strips and reconstructs the previous payload exactly, then inserts the new ordered hints and produces byte-addressed JSON and gzip for all 36 editions. Candidate indexes can be read relative to the artifact directory or rebuilt with an explicit `--raw-base` for later staging.

```sh
python3 tools/extend_role_hints.py /tmp/oz-role-hints-002-worklist.tsv
python3 tools/build_role_hints_002.py /tmp/OZ-ROLE-HINTS-002
python3 tools/check_role_hints_002_website.py /path/to/pinned/oz-www/data/homepage-machine/topics/core.json
```

The role-hints repository validator runs C1–C11 and extension gates against the 002 parameters. The additional WWW projection check is independent of that catalog validation. No consumer code or production index is part of this candidate.
