# Understanding OZ Taxonomy

OZ Taxonomy is a vocabulary of human interests, activities, subjects, needs and possible contributions. It helps translate an everyday objective into a shared discovery context. It describes reasons people might meet, not the people themselves.

## Structure

MAINSTREAM-003 contains 7,625 canonical records. Its English navigation graph has 17 entrances, 40 groups and 345 branches:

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

Navigation identifiers and canonical item identifiers occupy related but distinct namespaces: a branch may share an ID with an item or point to one via its `topic` index. A navigation-only ID is not a canonical Topic ID. For participation, resolve a real item and choose a concept appropriate to the intended interaction; the runtime's catalog membership check is not a judgment of semantic suitability.

The graph is richer than a flat list of keywords: it retains ancestry, paths, aliases, related source records and, where supplied, facets and interest keywords. A geographic facet or a place record is not a live geographic discovery route.

## Canonical identity

Each item has a case-sensitive canonical identifier in `items[].id`. The nine language editions share the same identifier set.

Names, display labels and paths help people interpret a record. They are not identifiers. Two records may have the same name but represent different concepts, for example:

| Name or display label | Path | Canonical ID |
| --- | --- | --- |
| Chess · Board Games | All topics > Media and Entertainment > Games and Humor > Board Games > Chess | `oz:od:40040103000000000` |
| Chess · Sports | All topics > Computers and Internet > Computer and Online Games > Genres > Sports > Chess | `oz:od:20020405009000000` |
| Play Chess | Games & Hobbies → Games & Play → Play Chess | `oz:activity:play-chess` |

These three records occur in the English release. The first two both have the name `Chess`, but distinct `displayLabel` values and source paths. `Play Chess` is an activity record related to those two source records. A related record is not an alias or an interchangeable identifier. Choose the concept that actually expresses the intended reason to meet.

Use the exact canonical ID after resolving context and declared aliases. An item index is local to one snapshot; never treat it as a permanent identifier. Preserve identifiers across translations. If a later version no longer contains an identifier, do not substitute a similarly named concept or silently create a new identity.

## Topic, Role and context

A Topic expresses the subject or reason for discovery. A Role describes what a participant seeks, offers or wants to contribute in relation to it.

For example, people interested in the same subject may want to learn, teach, collaborate, find company or exchange help. Their objectives may complement rather than duplicate one another.

A Persona represents the participant in the discovery context. Geography, IRL or Virtual mode, Moods and Intentions are distinct from the Topic. They must not be encoded into invented canonical IDs.

A catalog record alone does not imply a person, an offer, a request, a relationship or a permission to contact anyone.

## Further reading

- [Data and schema](DATA.md)
- [Human use](HUMANS.md)
- [Agent use](AGENTS.md)
- [OZ concepts](https://github.com/0pzhq/0pzhq.github.io/tree/main/concepts)
