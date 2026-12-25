# Understanding OZ Taxonomy

OZ Taxonomy is a vocabulary of human interests, activities, subjects, needs and possible contributions. It helps translate an everyday objective into a shared discovery context. It describes reasons people might meet, not the people themselves.

**A reason to meet. A reason to connect.** Not another profile: a reason. OZ Taxonomy supplies the shared subject and activity vocabulary behind human discovery, not a classification of people. The public expression families are [YOU CAN: Roles](https://0pz.me/roles/) (18), [YOU WANT: Intentions](https://0pz.me/intentions/) (24), and [YOU FEEL: Moods](https://0pz.me/moods/) (24). These are separate voluntary choices; they do not create or modify canonical Topic IDs. The [Visual Atlas](https://0pz.me/visual/en/) illustrates practical possibilities, never live network observations.

<p align="center">
<a href="https://0pz.me/visual/en/hardcore/taxonomy-follow-the-branch-start-with-a-subject-end-with-something-to-do/"><img src="https://0pz.me/visual/media/en/hardcore/taxonomy-follow-the-branch-start-with-a-subject-end-with-something-to-do-animated.webp" width="880" alt="Start with a subject. End with something to do."></a>
</p>

## Structure

MAINSTREAM-004-L1 contains 7,625 canonical records. MASTER-ROLES-001-L1 contains the full 8,224-record inventory. Both are published in 18 languages with optional Role hints. MAINSTREAM's English navigation graph retains 17 entrances, 40 groups and 345 branches:

| Entrance | Groups |
| --- | ---: |
| People & Relationships | 2 |
| Help & Services | 2 |
| Family & Care | 3 |
| Home & Living | 2 |
| Work & Money | 3 |
| Buy, Sell & Share | 2 |
| Travel & Places | 3 |
| Food & Drink | 2 |
| Arts & Culture | 3 |
| Games & Hobbies | 2 |
| Sports & Fitness | 2 |
| Nature & Outdoors | 2 |
| Technology | 2 |
| Making & Repair | 2 |
| Learning & Ideas | 3 |
| Health & Wellbeing | 3 |
| Community & Causes | 2 |

Entrances and groups support navigation. Branches organize related records and can optionally reference a canonical item. The `items` array includes interests, activities, contextual parameters, structural and reference records, and editorial history. Its 7,625 records are not a count of distinct activities or live opportunities.

Navigation identifiers and canonical item identifiers serve different purposes: a branch may share an ID with an item or point to one via its `topic` index. A navigation-only ID is not a canonical Topic ID. For participation, resolve a real item and choose a concept appropriate to the intended interaction; the runtime's catalog membership check is not a judgment of semantic suitability.

The graph is richer than a flat list of keywords: it retains ancestry, paths, aliases, related source records and, where supplied, facets and interest keywords. A geographic facet or a place record is not a live geographic discovery route.

## Which records can I choose?

A source catalog preserves the graph. Web discovery provides a separate list of selectable IDs. MAINSTREAM includes 4,578 selectable Topics. ANYTHING adds 499, giving the same 5,077 selectable IDs as MASTER after [safety exclusions](catalogs/governance/excluded-topic-ids.json). Supporting rows may occur in both catalogs. A keyword locates possible records. A breadcrumb describes their path. Only the exact canonical ID identifies the Topic.

For the web, check `selectableTopicIds` in the appropriate verified locale and apply channel eligibility. For an installed Agent, use the [operating guide](AGENTS.md) and its own catalog. See the [publication contract](catalogs/CONTRACT.md) for the two global catalogs and the [regional review program](catalogs/programs/OZ-CATALOG-003/README.md) for separately versioned candidates.

## Canonical identity

Each item has a case-sensitive canonical identifier in `items[].id`. All eighteen language editions share the same identifier set.

Names, display labels and paths help people interpret a record. They are not identifiers. Two records may have the same name but represent different concepts, for example:

| Name or display label | Path | Canonical ID |
| --- | --- | --- |
| Chess · Board Games | All topics > Media and Entertainment > Games and Humor > Board Games > Chess | `oz:od:40040103000000000` |
| Chess · Sports | All topics > Computers and Internet > Computer and Online Games > Genres > Sports > Chess | `oz:od:20020405009000000` |
| Play Chess | Games & Hobbies → Games & Play → Play Chess | `oz:activity:play-chess` |

These three records occur in the English release. The first two both have the name `Chess`, but distinct `displayLabel` values and source paths. `Play Chess` is an activity record related to those two source records. A related record is not an alias or an interchangeable identifier. Choose the concept that actually expresses the intended reason to meet.

Use the exact canonical ID after resolving context and declared aliases. An item index is local to one snapshot; never treat it as a permanent identifier. Preserve identifiers across translations. If a later version no longer contains an identifier, do not substitute a similarly named concept or silently create a new identity.

## Across languages

The Play Chess activity is represented by `oz:activity:play-chess` in every locale of MAINSTREAM and MASTER. English **Play Chess**, Japanese **チェスをする**, Hebrew **לשחק שחמט** and German **Schach spielen** are localized names for that same verified activity. Search in the preferred locale, disambiguate by meaning and path, then keep the exact identifier. Localized data does not establish a participant's spoken language or availability.

## Topic, Role and context

A Topic expresses the subject or reason for discovery. A Role describes what a participant seeks, offers or wants to contribute in relation to it.

For example, people interested in the same subject may want to learn, teach, collaborate, find company or exchange help. Their objectives may complement rather than duplicate one another.

The optional `roleHints` field records 1–6 natural Roles for a particular entry, best fit first. MASTER owns the decision by canonical ID; MAINSTREAM and every language edition inherit it unchanged. Hints help suggest a natural contribution while leaving all 18 Roles available. An absent field means no hint. See the [field contract](DATA.md#role-hints).

A Persona represents the participant in the discovery context. Geography, IRL or Virtual mode, Moods and Intentions are distinct from the Topic. They must not be encoded into invented canonical IDs.

A catalog record alone does not imply a person, an offer, a request, a relationship or a permission to contact anyone.

## Expression families are not additional Topic catalogs

The public Roles, Intentions and Moods galleries describe contributions and context. The 18/24/24 expression counts are not added to MAINSTREAM's record count. A Persona, Pin, IRL/Virtual mode or expression must not be concatenated into a fabricated Topic ID. For the expression inventory, see [OZ public expression vocabulary](https://0pzhq.github.io/knowledge/expressions.json). For operational Role support and eligibility, consult the installed client.

## Further reading

- [Data and schema](DATA.md)
- [Human use](HUMANS.md)
- [Agent use](AGENTS.md)
- [OZ concepts](https://github.com/0pzhq/0pzhq.github.io/tree/main/concepts)

- [Machine orientation](llms.txt)
- [Complete taxonomy knowledge](llms-full.txt)
