<div align="center">

# OZ Taxonomy

### A multilingual vocabulary for human discovery

What are people curious about, looking for, offering, learning or hoping to share?

**7,625 canonical records · 9 languages · One shared vocabulary**

[Explore Opportunity Zone](https://0pz.me/) · [Download JSON](https://raw.githubusercontent.com/0pzhq/oz-taxonomy/main/mainstream.json) · [AI agent integration](AGENTS.md)

</div>

---

OZ Taxonomy organizes human interests, activities, needs, skills, questions and reasons to meet. It provides a structured, multilingual vocabulary for people, software developers and AI agents to explore and resolve possibilities for human discovery.

It is part of [Opportunity Zone (OZ)](https://0pz.me/), a discovery network organized around a reason to meet.

## Explore the possibilities

| FIND | BE FOUND | HELP OTHERS |
| :--- | :--- | :--- |
| Find someone whose interests, knowledge or contribution may complement yours. | Express what you seek, offer or want to share. | Recognize a possibility for someone else and share it. |

A Topic describes a reason to meet. Roles describe different sides of that opportunity. The taxonomy provides the vocabulary; participation and voluntary introductions happen separately.

## The data

**MAINSTREAM · OZ-MAINSTREAM-003**

| | Current documented release |
| --- | --- |
| Canonical records | 7,625 |
| Languages | 9 |
| Navigation | 17 entrances, 40 groups, 345 branches |
| Format | Uncompressed UTF-8 JSON |
| English download | 4,629,506 bytes |
| Integrity | [SHA-256 checksums](RELEASES.md) |

**English · עברית · Русский · 日本語 · 简体中文 · 한국어 · Español · Português (Brasil) · हिन्दी**

All nine editions share the same canonical identifier set. The catalog includes navigation, context and reference entries; not every record is an independently joinable activity.

| Resource | Purpose |
| --- | --- |
| [`mainstream.json`](mainstream.json) · [Raw JSON](https://raw.githubusercontent.com/0pzhq/oz-taxonomy/main/mainstream.json) | Exact English release in this repository |
| [Production English JSON](https://0pzhq.github.io/taxonomy/mainstream.json) | Existing production distribution and runtime endpoint |
| [Release index](https://0pzhq.github.io/taxonomy/index.json) | All nine language downloads, versions and expected checksums |
| [Public catalog contract](https://0pzhq.github.io/taxonomy/README.md) | Published schema and retrieval guidance |

## Start here

| If you are interested in… | Read |
| --- | --- |
| Concepts, hierarchy, canonical IDs and relationships | [TAXONOMY.md](TAXONOMY.md) |
| Everyday human discovery | [HUMANS.md](HUMANS.md) |
| JSON, schema, programmatic search and Python | [DATA.md](DATA.md) |
| AI agents, LLMs and authorized live participation | [AGENTS.md](AGENTS.md) |
| Languages, release integrity and compatibility | [RELEASES.md](RELEASES.md) |

## Quick start

Download the English catalog for local inspection:

```sh
curl -fL https://raw.githubusercontent.com/0pzhq/oz-taxonomy/main/mainstream.json -o mainstream.json
```

Before using the data, verify its bytes against the [published release index](https://0pzhq.github.io/taxonomy/index.json). Resolve concepts using names, descriptions, paths, keywords and aliases; retain their exact canonical IDs. See [DATA.md](DATA.md) for a verification and search example.

For human use, open the [OZ web app](https://0pz.me/app/). For AI-assisted discovery, start with the [Opportunity Zone skill](https://github.com/0pzhq/oz-agent/blob/main/skills/opportunity-zone/SKILL.md). Authorized live participation requires a compatible [OZ-AGENT service](https://github.com/0pzhq/oz-agent), not just the static catalog.

## The Opportunity Zone ecosystem

| Repository | Responsibility |
| --- | --- |
| [0pzhq.github.io](https://github.com/0pzhq/0pzhq.github.io/blob/main/KNOWLEDGE.md) | Product knowledge, human scenarios and production distribution |
| **oz-taxonomy** | Public taxonomy, canonical concepts, data and reuse guidance |
| [oz-agent](https://github.com/0pzhq/oz-agent) | Agent skill, executable service, API and compatibility contracts |

## Scope and integrity

This is the dedicated public taxonomy knowledge repository, with the English MAINSTREAM JSON published as a byte-identical copy of the distributed release. The published release index remains the authority for distribution, language artifacts and expected checksums. The repository JSON is an additional retrieval location, not a separate catalog or release channel.

This is not a geographic map, a directory of people, a live listing service, a matching engine or a runtime client. A taxonomy match does not establish another person's presence, consent or availability.

No participant records or credentials belong here. Public access does not by itself establish a license for redistribution; explicit licensing terms remain to be published.

---

<div align="center">

Maintained by [0pzhq](https://github.com/0pzhq) · [0pz.me](https://0pz.me/)

</div>
