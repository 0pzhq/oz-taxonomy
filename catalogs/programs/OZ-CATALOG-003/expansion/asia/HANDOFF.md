# Asia second-edition research handoff

Frozen on 10 December 2026 for central reconciliation and manufacture. This directory contains **236 source-bound additions**, not 236 new canonical identities and not completion of the 500-per-country objective.

| Country | Existing research | Additions | Combined research | Remaining to 500 | Sources examined |
| --- | ---: | ---: | ---: | ---: | ---: |
| KR | 108 | 68 | 176 | 324 | 4 |
| JP | 105 | 114 | 219 | 281 | 6 |
| IN | 108 | 54 | 162 | 338 | 18 |

The Korean predecessor's 24-item preservation is managed centrally and is not counted again here. These counts are research contributions, including meaningful RELATED and DEFER records. Factory-produced selectable placements and unique IDs will have different totals.

## Integration files

- `KR.json`, `JP.json`, `IN.json`: normalized additions with bilingual original copy, inspected source registers, precise evidence spans, explicit scope, exclusions and coverage.
- `decisions-proposed.json`: candidate-keyed decisions. Totals are 47 REUSE, 118 PLACEMENT, 39 NEW, 28 RELATED and 4 DEFER. NEW records have no final ID. Their `existingIdsReviewed` lists contain only verified pinned MASTER IDs; regional comparisons are separately retained in `relatedRegionalIdsReviewed`.
- `selected-corpus-evidence.json`: factual metadata for the 54 Korean corpus definitions actually inspected. Definitions themselves are not redistributed.
- `audit-summary.json` and `progress.json`: integrity checks, exact counts and unmet objectives.

All 236 candidate IDs are stable for this handoff. Authoring scripts and intermediate duplicate ledgers were removed; the normalized JSON files are the complete integration input.

## Reconciliation decisions that matter

Football means association football and reuses Sports → Soccer. Futsal and soft volleyball retain narrower local contexts under their reviewed existing sports. Watercolor reuses Watercolors. Composition translates 作曲 as music composition, not necessarily songwriting. 紅茶 retains black-tea scope. Duplicate Japanese playing-card/card-game categories were merged.

The generic Japanese guitar entry is **DEFER** because its source does not specify the subtype required to choose between the two pinned Guitar paths. The separately sourced classical-guitar entry explicitly supports the classical path. Decorative bottle herbarium is also **DEFER**: its linked detail is dated 2018, so current participation is not established. Two Indian adult-intimacy terminology records remain **DEFER** pending authoritative adult classification.

Cross-country shared candidates include ocarina (KR/JP), wet felting (IN and the separate European research), and anthotype photography/printing (IN and the separate Latin American research). Central reconciliation may also preserve a shared gospel-singing identity using the independent Japan/Germany evidence. The Japanese source documents group gospel singing; it does not infer participants' religious beliefs.

Metaphorical brainrot/toastout labels, Egen–Teto discourse, Gen-Z-stare language, rizz/aura, delulu, interpersonal gatekeeping and other expressions are qualified as discussions or RELATED research. They do not create diagnoses, personality scores, demographic classifications, or new Persona/Role/Mood/Intention behavior. Gendered Egen/Teto terms are one contribution, and abbreviated dessert names are aliases.

## Evidence and limitations

Korea adds cultural meanings from an actual public KNO corpus subset, plus public 2026 relationship/lifestyle findings and a municipal arts program. The 889-record KNO metadata inventory was parsed for discovery; only the stated 54 definitions count as inspected. First corpus attestations are from 2024–2025. Corpus frequency is not population popularity, and no bulk dataset license was verified.

Japan adds community participation categories, a publisher's 2026 Simeji respondent survey, and cultural-practice directory evidence. The Simeji attribution is retained in source metadata. Japanese course directories have mixed or unverified program dates: their current accessibility is not proof every class currently runs. Benefit, income, qualification and medical claims were excluded.

India combines Jaipur craft education, Delhi museum workshops, Mumbai performance/residency programs, Chennai arts teaching, heritage organizations, the SCREEN report and a Hindi/Hinglish editorial guide. SCREEN is a voluntary online sample recruited through digital-safety networks, heavily concentrated in particular states; its glossary and empirical responses are distinguished. The Hindi copy is original editorial localization and does not imply every source or practice is Hindi-speaking. The adult platform's language guide is vocabulary attestation, not a population survey.

No private profiles or chats, account interactions, registrations, purchases or external messages were used. Publicly accessible material is not represented as a blanket commercial reuse grant. Source text, diagrams, course instructions and complete databases are not copied into this handoff.

## Verification and remaining work

The audit found no duplicated semantic keys, exact baseline English/native-name/native-alias collisions, invalid canonical references, missing source references, or final IDs on NEW proposals. Repeated listings and isolated slang reactions were not counted as separate subjects. PLACEMENT decisions explicitly distinguish broader canonical scope from exact equivalence.

**Native human review remains NOT_PERFORMED.** Central factory validation, shared-ID assignment, rights qualification and publication are outside this handoff. Further research remains necessary in all three countries to reach the minimum, especially native community coverage beyond the institutions and platforms represented here. No deployment or git commit was performed by this workstream.
