# Latin America — bounded E2 research handoff

Research date: **10 December 2026**. This folder contributes **146 original bilingual research records from 50 examined public primary sources** for Brazil, Argentina, Mexico, Colombia and Peru. It is a research input to central governance, not an independently approved catalog release.

## Actual extent

| Country | First-edition contributions | E2 contributions | Combined contributions | Examined E2 sources | Remaining to 500 |
| --- | ---: | ---: | ---: | ---: | ---: |
| Brazil | 99 | 21 | 120 | 8 | 380 |
| Argentina | 95 | 34 | 129 | 9 | 371 |
| Mexico | 95 | 33 | 128 | 16 | 372 |
| Colombia | 101 | 29 | 130 | 6 | 370 |
| Peru | 99 | 29 | 128 | 11 | 372 |
| **Total** | **489** | **146** | **635** | **50** | **1,865** |

These are contributions, including related expressions kept in the research ledger. They are not counts of unique selectable Topics or new canonical identities. The working ambition of 500–1,000 meaningful contributions per country remains unmet in every country.

Researcher proposals comprise **73 NEW contributions**, **44 PLACEMENT**, **8 REUSE** and **21 RELATED**. The 73 NEW contributions resolve to **70 distinct proposed semantic keys** within this folder before central review. No canonical IDs have been assigned to those proposals. RELATED records should remain in the ledger without becoming selectable Topics.

| Country | NEW | PLACEMENT | REUSE | RELATED |
| --- | ---: | ---: | ---: | ---: |
| Brazil | 12 | 4 | 2 | 3 |
| Argentina | 19 | 9 | 1 | 5 |
| Mexico | 19 | 8 | 2 | 4 |
| Colombia | 15 | 8 | 1 | 5 |
| Peru | 8 | 15 | 2 | 4 |

## Research content and scope

- **Brazil:** selected Sesc and museum making practices, UFRB Black cultural and educational programming, a Pernambuco maracatu project, and a Natal student cineclub. Sources preserve the different places, age cohorts, women-led workshop context and project dates. Orixá imagery does not establish anyone’s religion. A few primary-page extracts were examined through search indexing after direct-page access failed; those access limits remain attached to their sources.
- **Argentina:** two primary research summaries on young adults’ relationships and work; a UADE relationship survey; current folk performance, murga, tango/milonga, textile and community art programs. The UADE methods specify 1,531 voluntary online respondents aged 16+ resident in Argentina, with September 2026 fieldwork. Those perceptions are not representative national estimates. The Rojas milonga course is for adults aged 60+, explicitly retained rather than described as a youth practice. Gated report content and a failed program ZIP are not counted.
- **Mexico:** selected UNAM Tlatelolco workshops provide unusually specific evidence for alternative photography, creative writing, cartonería, radio, son jarocho and collaborative making. Sixteen examined course pages support 33 selected contributions; this is neither the whole course inventory nor evidence of countrywide popularity. Offering dates are stored as activity dates rather than publication dates. Regional evidence outside Mexico City, contemporary relationship language and work life remain substantial gaps.
- **Colombia:** Bogotá Crea and Cinemateca programs, an experimental mapping laboratory, Idartes’ arts/science overview, the Medellín community organization Platohedro, and eight selected Confiar event practices. The Idartes overview contains earlier 2023–2024 examples; it is not described as entirely 2026 activity. Source cohort restrictions and provider self-report limitations remain explicit. No projected counter is treated as an achieved outcome. The unopened adolescent digital-behavior paper is excluded from counted evidence.
- **Peru:** selected PUCP campus and public cultural programs, Caral community craft descriptions, a FONDEP account of Ucayali ceramic co-creation, and Trujillo municipal summer activities. The record retains campus transitions, digital respect and critical masculinity discussion alongside craft and dance. Present-day heritage activity does not prove uninterrupted ancient continuity. Kené inspiration does not establish every participant’s Shipibo-Konibo affiliation. Sources without dates remain undated.

The strongest new coverage is creative collaboration, learning communities and regional cultural practice. This pass adds no independently evidenced contributions for dimensions 5 (slang/neologisms), 14 (nightlife) or 15 (fitness/wellness/habits). Existing first-edition coverage is separate. More independent regional, Indigenous-led, relationship, leisure, workplace and digital-community sources are required to reduce the remaining gaps.

## Semantic reconciliation

Existing MASTER and established regional identities were checked before proposing new ones. The following placements incorporate central-review feedback:

- Amigurumi uses Crochet; handmade automata use Build a Tiny Machine; shared makerspaces use Share a Workshop; experimental sounding objects use Hack a Musical Instrument.
- New-city connection uses Meet Other Newcomers; campus transition and life-project circles use Find a Peer Support Circle.
- Assertive communication reuses Assertive. Current-affairs discussion is placed under Politics. Dramatic text reading is placed under Theater because the source does not require reading aloud.
- Digital harassment awareness is placed under the verified Sexual harassment subject with explicit prevention and awareness context and the existing help/expertise scope.
- Internet radio and radio scripting reuse the established radio-program identity. Photographic object books reuse Artist books. Personal stand-up, audio interviewing, graphic stickers, electronics repair, baskets and several pottery expressions retain existing identities.

Six semantic keys appear in two countries. Chlorophyll printing (BR/MX), anthotype printing (AR/MX) and plant-based art pigments (MX/CO) propose one shared identity each. Intergenerational apprenticeship (BR/PE), male emotional vulnerability (AR/PE) and internet radio (MX/CO) use consistent existing identities. Local contributions and their evidence remain separate.

Every `existingIdsReviewed` array in a NEW proposal contains MASTER identities only. Comparisons against existing regional additions are recorded separately in `relatedRegionalIdsReviewed`. A proposed new identity is a reasoned research recommendation; central governance may revise its scope or map it to an existing identity.

## Files and checks

`BR.json`, `AR.json`, `MX.json`, `CO.json` and `PE.json` are the normalized country additions. Each contains sources, candidates, an empty `rejectedDeferred` collection, coverage counts, evidence limits and unexamined backlogs. Candidate IDs use `<ISO>-E2-<four digits>`.

`decisions-proposed.json` is candidate-keyed and includes specific semantic rationales. `progress.json` summarizes actual counts. `research-check.json` records the completed structural and editorial consistency check; it does not claim factory qualification or native human approval.

The check confirmed unique candidate IDs, complete decision coverage, resolving source references, bilingual editorial fields, valid dimension numbers, no same-country baseline-key duplicates, verified existing targets, MASTER-only comparisons, consistent shared-key decisions, no assigned IDs for NEW proposals, and reconciled baseline/expansion counts. Dimensions were manually reviewed against the practice and the 24-dimension map, including the corrected food/arts distinction in Mexico.

`<ISO>.authored.json` retains the compact manually authored evidence and row inputs. `build_additions.py` deterministically normalizes those inputs. It requires an explicitly supplied verified English MASTER lookup and contains no host-specific paths:

```bash
python catalogs/programs/OZ-CATALOG-003/expansion/latin_america/build_additions.py \
  --master-lookup /path/to/verified-master-lookup-en.json
```

The normalizer expects the first-edition country research baseline. The normalized additions are durable integration inputs; do not rerun the normalizer against country ledgers after these same additions have already been imported.

## Review state

**Native human review: NOT_PERFORMED.** Research and English/Spanish/Brazilian Portuguese copy are AI-assisted. No credentials, private communications or personal profiles were collected. Descriptions are original functional prose, with source-specific facts and short practice names. Source media, complete proprietary lists and instructional procedures are not redistributed.

Rights and final editorial publication review remain pending. Central governance, factory manufacture, preservation checks, package qualification and any deployment are outside this folder’s research handoff. No first-edition research, governance, global catalog or release file was edited by this research task.
