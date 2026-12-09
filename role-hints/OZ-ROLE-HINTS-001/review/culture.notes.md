> First-pass review record. Final decisions include the independent QA corrections recorded in `../semantic-qa.json`; current counts are in the release reports.

# Culture semantic review

Reviewed all 1,395 entries supplied in `culture.input.json` by name, full path, group and disposition. All descriptions in this shard are empty. The manual assignment file records an explicit decision for each input row; the expanded output uses canonical IDs and full Role strings.

## Coverage

- 1,377 entries receive hints.
- 18 directory-only or catch-all labels are skipped with individual reasons.
- All optional REFERENCE entries in the shard were reviewed and receive hints where their music-industry or listening meaning is clear.
- No STRUCTURE or CONTEXT entries were included.
- Largest identical list: 89 entries, `opinions`, `connecting`, `experiences`, primarily named performers. This is 6.4% of the reviewed shard; repeated meaning was kept consistent instead of manufacturing arbitrary variation.

## Semantic distinctions

- A specific musician, actor, author or artwork normally leads with discussion or connection; a musical instrument, creative medium, performance technique or writing practice leads with learning, creation or expertise according to its meaning.
- Commerce paths put finding and offering actual goods/services together. Shopping for musical instruments differs from practicing an instrument; shopping for photography differs from photography as an art.
- Fan-fiction genres lead with creating and expressing. The corresponding film and television genres lead with opinions, connecting and companionship.
- Classical performers grouped by instrument are distinguished from the practice of playing that instrument.
- Game titles with multiplayer/shared play emphasize finding players and company. Single-player stories also support questions, expertise and fandom. Emulation and software emphasize technical questions and help.
- Named philosophers and intellectual movements are grounded in learning, exploration and debate. Historical atrocities are treated as historical subjects for learning, accounts and discussion, with no supply/demand roles.
- Same-name records remain separately classified: literary versus philosophical Camus; Tolkien's constructed languages versus the author; art-history Impressionism versus the practice of painting in that style; music supplies versus the listening/practice Topic.

## Existing source anomalies preserved

- `oz:od:50050401000000000`, “27th Century,” appears under History → Historical Periods. It is retained unchanged. Its hints describe exploration, debate, learning, creation and opinions appropriate to a speculative future-century Topic; no claim is made that it is an actual historical period.
- “Otros Pintores” is a Spanish catch-all label in the English painters directory. The record remains unchanged and is skipped as “Other Painters.”
- The source places several string instruments under “Electronic Instruments.” Instrument-specific hints follow their actual musical meaning without editing the existing path.

## Validation performed

Every input ID has exactly one decision. All hinted lists contain 1–6 unique canonical Role IDs. Skip reasons are present and nonempty. There are no missing, duplicated or extra input rows. Original catalog data was not edited.
