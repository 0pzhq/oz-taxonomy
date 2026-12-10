# OZ-CATALOG-003 · Contemporary country catalog release report

**Twelve country catalog candidates have been manufactured from 1,220 governed research contributions.** They contain **933 selected country-topic placements**, representing **551 distinct canonical identities**, with **1,866 native/English localized records**. Each catalog is independently versioned. The expanded KOREA catalog preserves its predecessor’s 24 Topics. All countries remain review candidates. [Recorded totals](technical-summary.json)

The shared identities comprise **257 existing MASTER IDs**, **282 new governed regional IDs** and **12 preserved regional IDs**. Equivalent meanings reuse identities across countries while retaining regional expressions, descriptions and aliases. Distinct cultural meanings are not collapsed merely because English glosses overlap. Regional additions do not automatically enter MAINSTREAM or ANYTHING; the global catalogs and their partition remain unchanged. [Identity reconciliation](identity-reconciliation.json) · [Cross-country equivalence](cross-country-equivalence.json)

## Country results

| Country | Governed contributions | Selected Topics | Registered / examined sources | Localized records |
|---|---:|---:|---:|---:|
| KOREA | 108 | 101 | 51 / 50 | 202 |
| ISRAEL | 98 | 83 | 31 / 30 | 166 |
| JAPAN | 105 | 76 | 31 / 31 | 152 |
| INDIA | 108 | 91 | 28 / 28 | 182 |
| GERMANY | 110 | 87 | 25 / 25 | 174 |
| FRANCE | 98 | 69 | 30 / 30 | 138 |
| BRAZIL | 99 | 66 | 18 / 18 | 132 |
| ARGENTINA | 95 | 66 | 14 / 14 | 132 |
| MEXICO | 95 | 62 | 18 / 18 | 124 |
| ITALY | 104 | 81 | 34 / 34 | 162 |
| COLOMBIA | 101 | 74 | 18 / 18 | 148 |
| PERU | 99 | 77 | 22 / 22 | 154 |

There are **300 newly registered source records, 298 examined**, plus **20 preserved KOREA source records**: **320 registered and 318 examined including predecessor evidence**. These are source records, not distinct publishers. A source may support several concepts, and several contributions may reconcile to one Topic. [Country dashboard](dashboard.json)

## Research coverage and ambition

**The 500–1,000-contribution-per-country ambition has not been achieved.** Actual country contributions range from 95 to 110. The combined 1,220 are **4,780 below the lower 6,000-contribution program ambition**. This is a bounded first candidate edition, not exhaustive national coverage or evidence that available source material has been exhausted.

Registers distinguish the source’s advertised inventory from the portion actually examined. Larger youth, linguistic, university, community and event inventories remain only partly investigated. Public summaries, access failures, rights uncertainty and regional/language gaps constrain coverage. Unverified discovery leads remain in separate backlogs and do not count as examined evidence.

India includes Hindi/Hinglish and specific Tamil, Marathi, Bengali and Gujarati contexts; many other language communities remain underexamined. Israel includes Hebrew, Arabic, Russian and bilingual evidence with bounded community/cohort coverage. The other countries likewise retain regional, demographic and source-specific limitations. No national prevalence follows simply from a club listing, event announcement or narrow survey. [Complete country dossiers and backlogs](../research)

Governance records **117 REUSE, 5 ALIAS, 482 PLACEMENT and 417 NEW contribution decisions**, alongside **148 RELATED, 36 DEFER and 15 REJECT decisions**. NEW is a contribution disposition, not necessarily a new distinct canonical ID. Related, deferred and rejected material remains visible for review. [Full governed ledger](candidate-ledger.json)

## Editorial and rights qualification

**Native human review has not been performed. Final rights and editorial publication review remain pending.** Current editorial review is AI-assisted; human reviewer/date fields remain blank. Native reviewers must assess idiom, register, ambiguity, regional applicability, transliteration, search aliases and meaning fidelity.

Public accessibility is not treated as unrestricted permission to reuse source content. The delivery contains original OZ editorial copy, bounded factual concepts and bibliographic references. Publisher article bodies, copied media, private profiles and wholesale dictionary exports are excluded. Source-specific restrictions and unresolved issues remain recorded. Technical qualification does not confer native approval, rights clearance or production approval. [Review boundaries](../README.md)

<!-- BEGIN TECHNICAL QUALIFICATION -->
## Technical qualification

**Technical qualification: PASS for all twelve country candidates.** The corrected full [publication CI run](https://github.com/ulaf/oz-www/actions/runs/48631138626) and the [taxonomy CI run](https://github.com/0pzhq/oz-taxonomy/actions/runs/48631080097) both completed successfully. The publication run reproduced all **94 committed public files and the publication receipt byte for byte**.

The tested taxonomy source commit is [c6e42264302870476aa2acfbd8a5981bb747cebb](https://github.com/0pzhq/oz-taxonomy/commit/c6e42264302870476aa2acfbd8a5981bb747cebb); the WWW candidate commit is [6e430630ebdcafdb77441ee70cb03d0a41444301](https://github.com/ulaf/oz-www/commit/6e430630ebdcafdb77441ee70cb03d0a41444301). The unchanged Client is pinned to `ab26e9db9a3cdcc16591e5715adbd573418967ee`.

Evidence covers serialized schema/integrity; actual Client engine, graph, locale and aliases; GeoIP/manual acquisition; deactivation and persisted preferences; WWW candidate admission/staging; independent updates; and country reproduction matching the combined publication. It includes **15 factory acceptance tests**, **25 existing Client tests**, and **12 independent-country update probes**, with **132 unchanged-country comparisons** and **918 immutable-preservation comparisons**. These are distinct program tests and comparisons, not counts inflated by repeated runs. [Technical summary](technical-summary.json) · [Country reproduction](country-reproduction.json) · [Independent updates](independent-country-update.json)

Native Chromium **151.0.7922.34** passed all twelve country cases: native fetch and verification, geographic selection, IndexedDB restart, explicit OFF after travel, offline reactivation, retained metadata and an unchanged unrelated participation-state sentinel. The first browser attempt exposed a missing production Web Locks adapter in the harness; the fixture was corrected without changing Client or catalog code. Live broker traffic, a complete HUD interaction and a real JOIN transaction were not exercised. [Exact browser report](ci-browser-acceptance.json)

GitHub's artifact storage quota prevented its optional artifact upload. All **seven machine-readable CI reports were recovered from the job log and verified against their original SHA-256 values**, then retained with this source/evidence package. This retention issue did not alter the acceptance result. [CI evidence](ci-publication.json) · [Report recovery](ci-report-recovery.json)
<!-- END TECHNICAL QUALIFICATION -->

## Distribution and reproduction

Catalog deployment uses an additive overlay rooted at **`catalogs/**`**, with **no `public/` wrapper**, merged into the existing website output root. Existing immutable resources and unrelated website files are preserved. No Client overlay, new protocol or Persona mechanism is required. Production deployment remains founder-owned.

Each country’s manufacturing output includes its public payloads, manifest, decoded inspection editions, registry-entry fragment and source/review material. Country resources are independently inspectable; reproduction uses the common factory and pinned global inputs supplied with the offline materials. Small country bundles are not self-contained factory distributions. A country `registry-entry.json` is an integration fragment, not a replacement combined registry.

Generated country reports, full localized inventories, source-register exports and native-review worksheets belong to the offline materials; they are deliberately not duplicated under GitHub `reports/countries/**`. Committed normalized research, compiled sources, governance, central evidence and generators provide the authoritative inputs.

Manufacture works offline with Python 3.10+ and its standard library. Schema validation needs the existing `jsonschema` dependency installed. Client/browser replay additionally requires the pinned Client and corresponding runtimes. [Reproduction wrapper](../reproduce_country.py) · [Report generator](../generate_reports.py) · [Release packager](../package_release.py)

## Founder-controlled review installation

Run from the final `ulaf/oz-www` checkout root. Replace the paths below with the exact deployed website **directory** and new output locations. The staging destination must not already exist; keep the ZIP outside both website trees. The default production source remains `data/catalogs/OZ-CATALOG-002`, so candidate selection is explicit.

```bash
oz003_baseline='../exact-deployed-website'
oz003_staged='../new-oz003-review-staging'
oz003_overlay='../review-artifacts/OZ-CATALOG-003-CATALOGS-OVERLAY.zip'

python3 tools/catalog_publication.py \
  --source data/catalogs/OZ-CATALOG-003-CANDIDATE \
  --allow-candidates

python3 tools/catalog_publication.py \
  --source data/catalogs/OZ-CATALOG-003-CANDIDATE \
  --allow-candidates \
  --baseline "$oz003_baseline" \
  --destination "$oz003_staged" \
  --overlay "$oz003_overlay"
```

The first command validates the candidate receipt and resources. The second copies the complete baseline, stages only receipt-listed catalog files, rejects immutable collisions before changing selectors, writes the registry pointer last and checks hosting limits. Its optional ZIP contains `catalogs/**` relative to the website root. [Existing staging implementation](https://github.com/ulaf/oz-www/blob/main/tools/catalog_publication.py)

The staging tree retains the complete website and existing Client. An overlay alone is not a complete website: use additive merges without deletion or directory replacement. The existing staging tool’s ZIP timestamp can differ from the program packager’s timestamp, so archive hashes can differ while their catalog bytes remain receipt-pinned.

These commands perform local validation and staging only. Review the staged tree and final qualification; any upload or production activation remains the founder’s action through the existing hosting process.
