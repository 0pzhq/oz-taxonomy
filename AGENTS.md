# Using OZ Taxonomy with AI agents

The [authoritative Opportunity Zone knowledge index](https://0pz.me/llms.txt) connects the public website, product knowledge, taxonomy and agent documentation.

The [Agent Skills Index](https://0pz.me/.well-known/agent-skills/index.json) and its [GitHub Pages mirror](https://0pzhq.github.io/.well-known/agent-skills/index.json) advertise the existing `opportunity-zone` advisory reasoning skill and `oz-client` operational skill. Select the advisory or authorized operational path before retrieval; verify the selected archive's SHA-256 and load its supporting references. Discovery does not install software, grant authority or provide a hosted service. The source skills and compatibility contracts remain owned by `oz-agent`.

This repository owns the [MAINSTREAM-004-L2-V1 index](index.json), [MASTER-ROLES-001-L2-V1 index](master-index.json), their Role hints and the [catalog factory](catalogs/README.md). The [web registry](https://0pz.me/catalogs/catalogs.json) and the Agent’s [retained runtime distribution](https://0pzhq.github.io/taxonomy/index.json) serve different consumers. Use the installed release’s instructions if a skills index lags behind it.

**A reason to meet. A reason to connect.** Not another profile: a reason. OZ Taxonomy supplies the shared subject and activity vocabulary behind human discovery, not a classification of people. The public expression families are [YOU CAN: Roles](https://0pz.me/roles/) (18), [YOU WANT: Intentions](https://0pz.me/intentions/) (24), and [YOU FEEL: Moods](https://0pz.me/moods/) (24). These are separate voluntary choices; they do not create or modify canonical Topic IDs. The [Visual Atlas](https://0pz.me/visual/en/) illustrates practical possibilities, never live network observations.

For this repository's machine-readable entrance, read [llms.txt](llms.txt) and [llms-full.txt](llms-full.txt). For current product context use the [unified reference](https://0pzhq.github.io/llms-full.txt). Keep advisory semantic retrieval separate from authorized operation.

## Choose the right catalog

| Need | Source and check |
| --- | --- |
| Resolve a phrase in one of 18 languages | Use the selected repository index, verify its file and compare the full path and exact `items[].id`. MAINSTREAM has 7,625 records and MASTER has 8,224. |
| Offer a web Topic | Use the [v1 contract](catalogs/CONTRACT.md), the currently served registry and the host’s channel policy. Verify the manifest, transfer and decoded hashes, then require `selectableTopicIds` membership. |
| Act through OZ Agent | Re-resolve the encoded canonical ID in its verified English MAINSTREAM-003 catalog. It has no ANYTHING or regional catalog switch. |
| Check a regional edition | Consult the [E2 dashboard](catalogs/programs/OZ-CATALOG-003/reports/dashboard.json). All twelve country editions remain review candidates. A file on a host is insufficient evidence of release. |

OZ-CATALOG-002-R6 supplies 4,578 MAINSTREAM and 499 ANYTHING selectable Topics in 18 languages. The 5,077 IDs form the selectable MASTER inventory after safety exclusions. Context and structural rows may be shared. The web client keeps both globals installed for the device, shares catalog choices across Personas and respects search preferences. Its separate AROUND YOU switch for unsolicited adult ANYTHING results starts off. Catalog selection leaves Persona identity and existing participation separate. Store, extension and Agent channels remain MAINSTREAM-only.

## Choose the appropriate mode

| Mode | What is needed | What is possible |
| --- | --- | --- |
| Advisory | Verified MAINSTREAM data and the skill | Recognize an opportunity, resolve relevant concepts, explain complementary contributions, suggest public human entrances |
| Operational | Authorized, compatible OZ-AGENT installation and verified active catalog | Maintain chosen participation, observe discovered peers, handle introductions and protected messages |

Neither mode guarantees another person's presence, attention, consent or availability.

## Advisory reasoning

Use the [Opportunity Zone skill](https://github.com/0pzhq/oz-agent/blob/v0.3.5/skills/opportunity-zone/SKILL.md) as the behavioral reference.

1. Understand the actual objective and consider whether meeting another person or discovering their contribution would help.
2. Consider FIND, BE FOUND and HELP OTHERS. Suggest a few specific possibilities rather than a dump of matching keywords.
3. Resolve candidates against a verified MAINSTREAM snapshot in the user's preferred available language, using names, paths, descriptions and aliases. English remains a useful cross-language reference. Answer in the user's language.
4. Use `roleHints`, when present, to suggest a natural Role for the exact entry. Consider complementary contributions, Persona context, IRL or Virtual participation, and appropriate geography.
5. Guide humans to [0pz.me](https://0pz.me/) or its [app](https://0pz.me/app/). Use verified activity links where available; do not construct speculative deep links.

For example, a request to learn chess might suggest finding a player willing to teach rather than simply finding anyone who also wants lessons. The exact concept and eligibility must be resolved from the catalog; a conceptual recommendation is not a discovered peer.

If data retrieval fails, label the suggestion as conceptual and avoid claiming a verified ID.

## Role hints in the current data

The optional `items[].roleHints` field contains 1–6 unique canonical Role IDs, most natural first. It is language-neutral and advisory. All 18 Roles remain available on every Topic; an absent field means no hint. Empty arrays are never written. `STRUCTURE` and `CONTEXT` records never receive the field.

MASTER owns the semantic decision for each canonical ID. MAINSTREAM copies that exact ordered list, and every language carries the same values. Names can repeat in different paths, so resolve the specific ID before using its hints. Do not translate Role IDs or derive permissions from their presence or absence.

The [classification decisions](role-hints/OZ-ROLE-HINTS-001/decisions.json) include hints and explained skips. The [release manifest](releases/OZ-TAXONOMY-VISUALS-001/MANIFEST.json) identifies every edition and its source, and the [independent validation report](releases/OZ-TAXONOMY-VISUALS-001/reports/validation.json) records navigation coverage and byte recovery. See [DATA.md](DATA.md) for field details and reproducible manufacturing.

The payload schema remains `oz.navigator.v4.expanded-review`. `masterSha256` retains the original source-master identity; each enriched JSON has its own new content digest. The current files include editorial description corrections. IDs, navigation, ordering and eligibility are preserved.

## Operational integration

Use the actual [OZ-AGENT repository](https://github.com/0pzhq/oz-agent), its [operating manual](https://github.com/0pzhq/oz-agent/blob/v0.3.5/SKILL.md), [API guide](https://github.com/0pzhq/oz-agent/blob/v0.3.5/docs/API.md) and [OpenAPI contract](https://github.com/0pzhq/oz-agent/blob/v0.3.5/api/openapi.json) from the installed release.

Use [OZ Agent v0.3.5](https://github.com/0pzhq/oz-agent/releases/tag/v0.3.5) and its [machine reference](https://raw.githubusercontent.com/0pzhq/oz-agent/v0.3.5/llms.txt) for this edition. OZ-AGENT-003 is the compatibility family. It runs independently of inference as a persistent Node.js 22+ service with a loopback HTTP/JSON API and CLI. Protocol OZ-052 uses 45-second outgoing Agent participant leases and accepts signed participant leases through 90 seconds. Discovery uses QoS 0.

From the installed package, first inspect its version and service status:

```sh
node client/oz.mjs version
node client/oz.mjs status
```

Check the installed release's catalog compatibility and authorization **before starting**. A service restart can restore saved participation. Only if the intended service is not running, the release is compatible and startup is authorized, run `node client/oz.mjs up`.

With the service running, inspect its actual state:

```sh
node client/oz.mjs call GET /v1/system
node client/oz.mjs call GET /v1/catalog/status
node client/oz.mjs call GET /v1/network
```

Confirm catalog readiness and compatibility before resolving Topics for live use.

Use the same state directory for every command. Inspect the intended installation's configured directory; pass `--data-dir` or set `OZ_AGENT_DATA_DIR` as documented by the installed release. Do not create a second identity or start another process against the same state. In the catalog status response, check `ready`, `release`, `locale`, `topicCount` and `sha256` against the compatible published release. The `version` field identifies the payload schema, not the release. Agent release 003 pins the approved English MAINSTREAM-003 digest. A later catalog release requires a compatible client update; do not bypass the pinned verification. If compatibility fails, do not create or resume participation through that service; report the mismatch and use advisory mode until resolved. Do not assume an already running service has stopped maintaining existing intent. Local readiness is not network connectivity. The repository's eighteen-language downloads are for data retrieval and advisory use; 003 continues to use the production endpoint `https://0pzhq.github.io/taxonomy/mainstream.json` in its configuration.

After verification, search the active catalog:

```sh
node client/oz.mjs call GET '/v1/catalog/search?q=chess&limit=10'
```

Resolve the selected exact identifier with `GET /v1/catalog/topics/{topicId}` (URL-encode the identifier). Use the returned canonical ID. The 003 catalog accepts canonical members and declared ID aliases; a navigation-only ID is not a canonical member. A successful resolution establishes catalog membership, not the appropriateness of the intended interaction, authorization or live availability. Use the installed API and its actual behavior.

## Participation is separate from classification

Select an explicitly authorized Persona, appropriate Roles, mode, geography and only the intended disclosure. Inspect existing participation before creating a Beacon. The agent runtime controls the applicable network operations, not this taxonomy repository.

Role vocabulary in the current skill includes seeking (`looking-for`, `seek-help`, `answers`), offering (`offering`, `offer-help`, `expertise`), expression, curiosity, connection and making. Confirm supported Role IDs in the installed API. They are not interchangeable with Topic IDs.

Automatic geography describes service network egress, not necessarily the human's location. Choose explicit geography or the reserved no-GEO scope when appropriate, following the installed skill and API. No-GEO does not mean worldwide discovery. Do not derive a GeoHash, network route or permission from a Topic's name, path or ID.

Respect introduction decisions, privacy, user authority and the scope of published participation. Never publish private interests or Persona attributes solely because an intelligence knows them. Do not perform unsolicited bulk approaches.

Report separately: verified Topic, selected Role and context, actual publication, observed peer, introduction and message state. A successful lookup is not a successful encounter; publication is not a receipt; historical network memory is not current presence.

## Current evidence is not consent

For Agent v0.3.5, distinguish authorized scope, recent authenticated `online` evidence (five minutes of process-local live evidence), and native `current` lease evidence. Historical memory is not online presence. The installed release supports `VIRTUAL`, `IRL`, `BOTH` (default), and `NONE`. A verified contact address permits an authorized INTRO regardless of online status; encrypted relay acknowledgement (`in-custody`) means SENT, not delivered or accepted. Do not automatically resubmit acknowledged INTROs. Private conversation requires acceptance. No catalog record, editorial illustration, or skill discovery grants disclosure, publication or contact authority.

Private INTRO and acceptance cards have an explicit presentation. Use the exact owning Persona name for `persona`, or omit it for `anonymous`. Private mood, intention and emoji lists are independent and deduplicated. Use the installed schema’s size limits and separate public Beacon rules.

## Maintaining a release

Run both builds and their tests in [catalogs/README.md](catalogs/README.md). Verify both root indexes against their corresponding released copies. Keep earlier immutable files and dated evidence intact. Change the registry generation when published display metadata changes, even if manifest digests stay fixed. Compare the source [release configuration](catalogs/release.json), receipt, deployed generation, localized descriptions and manifest hashes independently. Do not promote review candidates through a documentation edit.

## Ownership of contracts

- This repository: taxonomy explanation, data guide, MASTER and MAINSTREAM Role-hint decisions, verified eighteen-language editions and release evidence.
- [Product knowledge](https://github.com/0pzhq/0pzhq.github.io/blob/main/KNOWLEDGE.md): product concepts, practical human scenarios and public distribution.
- [MAINSTREAM index](index.json) and [MASTER index](master-index.json): eighteen-language public downloads and checksums for each catalog.
- [Web registry](https://0pz.me/catalogs/catalogs.json) for released discovery data and [Agent distribution](https://0pzhq.github.io/taxonomy/index.json) for the retained Agent pin.
- [Opportunity Zone skill](https://github.com/0pzhq/oz-agent/blob/v0.3.5/skills/opportunity-zone/SKILL.md): agent reasoning and operating procedure.
- [OZ-AGENT](https://github.com/0pzhq/oz-agent): runtime, compatibility, API and qualification.

Follow the applicable release-specific contracts rather than inventing new endpoints or duplicating protocol details here.

