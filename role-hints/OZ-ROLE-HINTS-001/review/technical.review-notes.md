> First-pass review record. Final decisions include the independent QA corrections recorded in `../semantic-qa.json`; current counts are in the release reports.

# Technical shard semantic review

All 1,295 assigned MASTER IDs were inspected individually from the input's name, description, full path, group and disposition. All descriptions in this shard are empty; names and paths supply the semantic evidence. The explicit assignment file records a decision for every row, and the renderer binds each row to its canonical ID. It contains no keyword matcher or inherited group default.

## Coverage

| Disposition | Reviewed | Hints | Skips |
| --- | ---: | ---: | ---: |
| BROWSE | 1,199 | 1,187 | 12 |
| REFERENCE | 58 | 57 | 1 |
| SPECIALIST_REFERENCE | 38 | 37 | 1 |
| Total | 1,295 | 1,281 | 14 |

Each skip is a directory-only heading with its own reason in the decisions. Broad but meaningful subjects were retained. For example, an academic field, an industry or a service can support participation even when it has children; a heading such as `Genres`, `Subjects`, `Palmtop Models` or `Miscellaneous Homepages` only indexes more specific entries.

## Context-sensitive choices

- Commercial manufacturing topics emphasize finding/offering products, professional expertise and contacts; the corresponding scientific disciplines emphasize learning, research collaboration and knowledge.
- Job-search branches prioritize looking for and offering opportunities, including when their names overlap academic disciplines.
- Medical conditions emphasize lived experience, practical support and questions. Long-term isolation and recovery can justify companionship; neurodiversity/disability topics can also justify connecting and expression. Clinical academic specialties instead emphasize learning and expertise.
- Named games distinguish shared or competitive play from discussion of stories and experiences. Game development, emulation, modification and software tooling have separate meanings.
- Software and hardware entries prioritize practical answers and expertise where appropriate; programming languages and construction activities also support creating and collaborating.
- Historic products still have owners and enthusiasts: experience, questions, restoration assistance and community remain plausible. Their age alone is not a reason to skip them.
- Context disambiguates names such as `NLP` (psychology), `Libraries` (code versus academic resources), `Mac vs. Windows` (debate), and `Indoors`/`Outdoors` (webcam-directory groupings).
- The supplied Venture Capital, Day Trading and Sleep Apnea examples match exactly.

## Local checks

The final decisions contain all 1,295 unique assigned IDs and no extras. Every hint list has 1–6 unique canonical Role IDs. There are 579 distinct ordered combinations. The most common combination occurs in 49 of 1,199 BROWSE entries; the highest-frequency combination in REFERENCE is 15 of 58, and in SPECIALIST_REFERENCE 7 of 38. Thus no combination covers half of any of this shard's classes. Shared lists reflect comparable participation meanings; no artificial frequency target was used.

`technical.assignments.tsv` is the explicit editorial decision source, using the compact alphabet documented in `activities-and-situations.md`. The final `../decisions.json` file is the authoritative canonical-ID output. `row-ids.json` preserves the exact ordinal-to-ID mapping used by every review shard.
