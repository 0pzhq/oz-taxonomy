# People and relationships · January 2027

The [source](additions.json) adds 141 Activities and 129 Interests to TAXONOMY-2027-R2.
The source order and IDs are shared across 18 [locale tables](i18n). The global
publication adds 106 MAINSTREAM entries and 164 ANYTHING entries. Thirty of
the latter carry the adult flag. Their visibility stays subject to eligibility.

## Placement and discovery

Each row carries an explicit group and, when applicable, a branch. The collection
uses 37 paths in 15 groups. Of the 270 topics, 181 use a named branch, 60
use a directory branch and 29 sit directly in a group. A topic's editorial
family drives related suggestions independently of the navigation hierarchy.
For example, Tinder and Bumble belong under Relationships and Sexuality.
Bumble BFF belongs under Friendship. Musical and outdoor activities can sit
outside People & Relationships.

The E, F and D sets supply the profile builder with 220 eligible choices.
The P app names remain searchable as interests. The R and X sets stay out
of the rotating profile suggestions. The [detail index](../../cards/detail-v1/index.json)
maps each new topic to a symbol and an existing OZ portrait and background
pair. Reusing approved imagery leaves the image sheet inventory unchanged.

The English entries include short titles and editorial definitions. Other
languages use localized titles and compact category descriptions, plus
local terms and English search aliases. The language review was AI-assisted.
Independent native-speaker review is pending.

## Reproduce the release

Run these steps from the taxonomy root with the same Python and compression
library versions used for R2. Keep the R2 and R2-CLIENT releases in place.

```sh
python3 tools/release_people_2027.py
python3 tools/release_people_2027.py --client
```

Each build verifies the original rows, unique placements, role hints,
membership and gzip round trips. The source release updates the two public
indexes. The Client release supplies separate role hints. Follow the
[catalog instructions](../../README.md#reproduce-and-qualify) to generate
and validate the publication. The global source revision in release.json
points to the source commit, before publication receipts are added.

For the website, run tools/build_people_topics.py with --source pointing
to the previous website's 11,207-topic directory, --additions pointing to
this additions.json, --role-manifest pointing to the OZ-ROLE-HINTS-005-WEB
manifest, --publication pointing to the qualified catalog output, and
--output-dir pointing to a fresh staging directory. The projection verifies
all locale files against the published catalog before writing the new topics.
