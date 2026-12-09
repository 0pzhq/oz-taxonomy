> First-pass review record. Final decisions include the independent QA corrections recorded in `../semantic-qa.json`; current counts are in the release reports.

# Society shard — individual semantic review

Reviewed all 1,370 supplied entry IDs in ordinal order. Every supplied name, full display path, group, and disposition was inspected. All descriptions in this shard were empty; no missing descriptions were invented. Decisions are explicit per ordinal in society.manual.tsv and expanded to exact IDs in society.decisions.json using society.codes.json. There is no keyword classifier, group default, or unreviewed fallback.

## Coverage

- 1,367 BROWSE: 1,363 with hints, four skipped with specific reasons.
- Two REFERENCE: both assigned hints (Cat Breeds and Cruise Lines).
- One SPECIALIST_REFERENCE: Sports Webrings skipped as a legacy website directory.
- Total: 1,365 hinted, five deliberately skipped, zero unreviewed.

## Semantic decisions

Active sports emphasize finding partners, companionship, learning, expertise, and organizing; named professional teams emphasize opinions, connecting, experiences, and debating. The same fandom list for sports teams is intentional because those entries are the same kind of subject. It is not applied to players, coaching, equipment, courses, or active practice.

Travel destination countries share exploring, experiences, answers, connecting: each country is individually reviewed in its destination path, not classified as a location from its name alone. No STRUCTURE or CONTEXT records are in this shard. Named travel infrastructure, rentals, accommodation, tour operators, and equipment instead have advice/exchange/service roles.

Crafts emphasize creating and learning, collecting emphasizes finding/offering collectibles plus expertise/community, pets emphasize lived care experience and advice, identities emphasize community/lived experience/expression, law emphasizes advice/help/expertise, and public debates emphasize opinions/debating. Specific entries depart from these descriptions where their actual meaning calls for it.

Tennis, Tibetan Buddhism, browsable Togo, and St. Louis Cardinals exactly match the reference examples.

## Inherited ambiguities observed, not edited

- oz:od:75120603000000000, Lighting: blank description, Religion and Spirituality path, Spanish source label Iluminación. Assigned broad exploring/learning/experiences/expertise for the spiritual context rather than household lighting. This likely reflects a legacy translation ambiguity.
- Marine Life and Corals appears under Firearms but has Nature & Wildlife group and an unambiguous biological name; assigned exploring/learning/expertise/experiences/connecting, not firearm roles.
- Meals appears under Bondage and Sadomasochism with Spanish Comidas; interpreted as a social meal in that community, assigning organizing/connecting/companionship/looking-for. No explicit sexual details or new content were generated.
- Cat Breeds appears once as REFERENCE under Birds and once as BROWSE under Cats; both receive suitable exploring/answers/expertise/experiences based on their actual shared subject, preserving both original records.
- Several sports-team names/divisions are historical, and two Navy entries share a visible path. IDs, names, paths, and historical content are preserved exactly.
- Aquariums under Water Recreation has freshwater/marine children, supporting aquarium-building/care roles rather than treating it solely as a visitor attraction.

## Checks

Exact input/output ID coverage, unique IDs, 1–6 canonical roles, no duplicate roles, and all four shard reference examples verified. Most-used list appears 203 times (14.82% of the shard), not near the 50% repetition threshold. Country destination list appears 188 times (13.72%). These repeated lists express shared meaning without artificial variety.
