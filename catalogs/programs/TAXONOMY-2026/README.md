# Taxonomy 2026

The release adds **1,327 Topics** in all 18 languages. It retains the published IDs, item records, catalog assignments, safety exclusions and branch structure. The country candidates keep their original, separately reviewed baseline.

| Catalog | Before | New Activities | New Interests | Added | After |
| --- | ---: | ---: | ---: | ---: | ---: |
| MAINSTREAM | 4,578 | 263 | 935 | 1,198 | 5,776 |
| ANYTHING | 499 | 15 | 114 | 129 | 628 |
| Combined | 5,077 | 278 | 1,049 | 1,327 | 6,404 |

Counts refer to selectable IDs. The 68 new adult Topics belong to ANYTHING and count once in its total. A catalog can also carry nonselectable records to support navigation. ANYTHING remains optional. Adult visibility in unsolicited discovery still requires the existing separate choice.

## Language editions and cards

The [17 translations](i18n/) use the same canonical IDs and order as the English file. Titles and definitions are separate. The search column includes local terms and English names and aliases. The second language pass checked all 23,886 localized records for the additions. Edits cover 403 distinct Topics, including 3,520 definitions, 305 titles and 1,239 search fields. The revisions replace generic descriptions with details about each subject and rephrase literal translations. Previous titles remain searchable. This was an AI-assisted review. Independent native-speaker review is pending.

Each new ID has a symbol, an avatar and a background in the [shared index](../../cards/detail-v1/index.json). The new 4 by 4 sheets begin at a330 and b566. Slot numbers are independent for the two layers. The same ID resolves to the same pair in every locale.

Run `python3 tools/release_taxonomy_2026.py` from the taxonomy root to reproduce the [source release](../../../releases/TAXONOMY-2026-R2/MANIFEST.json) from the frozen visual editions. Then follow the [catalog build](../../README.md). The source Role mapping extends the 001 decisions. The [website mapping](../../../role-hints/OZ-ROLE-HINTS-003-WEB/MANIFEST.json) extends the site's 002 decisions with the same new hints. The existing Parenting & Children group and prior exclusions remain in force.

## Reviewing the additions

[additions.en.tsv](additions.en.tsv) contains the new rows only. Each short title is a Topic. Its description, Role hints and search terms are separate fields. A blank branch ID means a direct placement in the L2 group. A and I stand for Activity and Interest. Pipe characters separate alternatives in the search and Role columns. Read the files as UTF-8 tab-delimited text with literal quotation marks.

[google.en.tsv](google.en.tsv) pairs every new Interest with a Google first-page query where its name appeared. The check included result titles, snippets and overview text, ignoring differences in case, accents and punctuation. Searches included broad category searches, combinations of terms, and direct title checks. Of the 1,049 searches associated with an Interest, 859 included its name in the query. Results can change with time, region and personalization. These checks establish visibility at review time. They do not establish popularity or when a subject first appeared. The selection includes current subjects and established ones that were missing. An example of broader discovery is [Vibe Coding](https://www.google.com/search?q=AI+coding+trends+2026&hl=en&gl=us), an Activity.

The [coverage report](../../../releases/TAXONOMY-2026-EN-REVIEW/reports/coverage.json) compares the same branches across both catalogs. All 17 main areas, 42 eligible groups and 363 eligible L3 branches grew by at least a quarter. Direct L2 lists also meet this threshold separately. Small lists round up to whole Topics. The Parenting & Children group and its children and teen branches were left alone. The baseline uses the repository's existing exclusion ledger.

## Rebuilding

Use Python 3.12 with the repository's jsonschema dependency. Run from the taxonomy root with a fresh output directory.

```sh
python3 tools/build_taxonomy_2026.py --output-dir dist/english-review
```

The builder verifies the original release, applies its existing exclusions, adds English records, checks placement and eligibility, then writes both registry catalogs and the plain JSON projections. The original English review predates these wording changes. Its [review snapshot](../../../releases/TAXONOMY-2026-EN-REVIEW) contains the publication receipt, compressed English payloads, manifests, schemas and reports. The normal production workflow continues to require all languages.

## Search verification

With both repositories on their taxonomy-2026 branches, run the following commands from the website root. The review projection accepts either the snapshot or the rebuilt directory.

```sh
python3 tools/maintenance/taxonomy_2026.py ../oz-taxonomy/releases/TAXONOMY-2026-EN-REVIEW dist/english-search
OZ_TAXONOMY_REVIEW="$(realpath dist/english-search/en.*.json)" node --test --test-name-pattern='English taxonomy review' tests/explorer-search.test.mjs
```

The review search data includes the original inventory plus all 1,327 additions, their 2,794 alternative terms, browse placements and Role masks. The website and standalone Client use the same Explorer search module. The English review is isolated from deployment. The complete release uses the multilingual inputs above.
