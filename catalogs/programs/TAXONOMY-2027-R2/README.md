# January Topics in 18 languages

TAXONOMY-2027-R2 applies a language pass to the 3,618 Activities and 1,185 Interests introduced in [R1](../TAXONOMY-2027-R1/README.md). Each [language table](i18n/) contains the original IDs in their original order. The public edition is OZ-CATALOG-004-R2, generation 2027010202.

## Editorial scope

The review covered 4,803 titles in each of 18 languages. It combines AI-authored wording, machine translation, comparison of drafts with the intended activity or interest, terminology corrections and automated checks. Quality can vary, particularly for specialist vocabulary. Independent human native-speaker review is pending. The language tables are the reproducible editorial inputs.

The English pass revised 675 titles. The language pass distinguishes a request for a service from an offer, keeps named technologies and the 25 currency names recognizable, and uses localized context in short descriptions. The search keywords preserve every prior keyword and earlier English title. Selected local expressions and transliterated coin names provide additional ways to find a Topic.

Each line has four tab-separated fields in UTF-8. The final field contains pipe-separated aliases. Edit the text in the relevant locale and keep the ID fixed. A further publication requires a new release identifier because the existing editions are immutable.

## Reproduce the release

Run from the repository root using the [catalog environment](../../README.md). The first two commands regenerate all 72 source payloads from their verified R1 counterparts. Output folders for the public and candidate releases must be separate.

```sh
python tools/localize_taxonomy_2027.py
python tools/localize_taxonomy_2027.py --client
python tools/manufacture_catalogs.py --output-dir /tmp/oz-public
python tools/validate_catalogs.py /tmp/oz-public --report /tmp/oz-public/reports/validation.json
python tools/manufacture_catalogs.py --include-candidates --output-dir /tmp/oz-review
python tools/validate_catalogs.py /tmp/oz-review --allow-candidates --report /tmp/oz-review/reports/validation.json
```

The builder checks ID alignment, earlier search terms, nonempty fields, title collisions within the expansion, currency names, role-hint mappings, payloads and compressed bytes. It updates the title, the final component of the path, the description and keywords. Earlier records, eligibility, graph edges and artwork stay in place. The Client edition uses the existing web role vocabulary.
