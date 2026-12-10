# OZ-CATALOG-003 — contemporary country catalog candidates

This program adds independently versioned candidates for Korea, Israel, Japan,
India, Germany, France, Brazil, Argentina, Mexico, Italy, Colombia and Peru.
It uses the existing OZ-CATALOG-002 factory and Client catalog API.

**Candidate status is deliberate.** Native human review has not been performed.
Final rights and editorial publication review remain outstanding. Technical
qualification does not promote a candidate to approved production content.
Production deployment remains founder-owned.

## Authoritative inputs

- Taxonomy repository baseline: `74f42ce2ff915eeffe782070abf348aedc0a596c`.
- MASTER source revision: `b0565c10c6e01b90f489562c39e9084b6e61ee2b`.
- MASTER: 5,093 selectable identities; MAINSTREAM: 4,578; ANYTHING: 515.
- All eighteen global locale commitments remain unchanged.
- Regional source files are in `catalogs/sources/`; shared regional identities
  are in `catalogs/governance/canonical-additions.json`.
- The original Korea source and governance are preserved in `baseline/`.

`research/<ISO>.json` contains the normalized country evidence, source register,
original bilingual editorial content and coverage limitations. `decisions.json`
records the central semantic decisions. `reports/candidate-ledger.json` records
the resulting disposition of every researched contribution. Related, deferred
and rejected expressions remain in that ledger and do not become selectable
Topics.

`reports/dashboard.json`, `reports/identity-reconciliation.json` and
`reports/cross-country-equivalence.json` provide exact counts and mappings.
Counts of contributions, unique Topics within a country, and unique shared
canonical identities are different measures. A concept reused across countries
does not acquire a separate identity merely because its local wording differs.
Shared regional governance does not add it to either global catalog.

## Research scope and limits

The program examined public native-language reports, community listings,
university material, contemporary lifestyle publications and cultural platforms.
All twenty-four research dimensions were investigated. Actual source coverage,
source inventories, dates, access limits and unexamined material are recorded
per country. Available inventory is never presented as examined inventory.

No country reached the working ambition of 500–1,000 contributions. The present
release is a bounded candidate edition, not an exhaustive national vocabulary.
Source-specific backlogs remain part of the deliverable. Unverified link leads
are separate from examined research sources. No private communications or
personal profiles were collected. Publisher articles, media and database dumps
are not redistributed; catalog descriptions are original editorial prose.

Country research and central semantic review were AI-assisted. Native human
review worksheets contain blank reviewer and approval fields for actual review.
Regional, generational and multilingual contexts are retained without inferring
national prevalence from a community listing or small study.

## Manufacture and validate

From the repository root, with Python 3:

```bash
python catalogs/programs/OZ-CATALOG-003/compile_sources.py
python tools/manufacture_catalogs.py --output-dir /tmp/oz003-candidate --include-candidates
python tools/validate_catalogs.py /tmp/oz003-candidate --allow-candidates --report /tmp/oz003-validation.json
```

Schema validation requires `jsonschema`. Manufacturing uses the standard library
and the exact committed source inputs; it does not download vocabulary.
Production and candidate output directories must remain separate.

The downloadable combined overlay additionally preserves previous immutable
resources. To reproduce that preservation, seed the candidate output's `public/`
with the supplied baseline public tree before manufacturing. Do not seed the
production output with candidate files.

To manufacture one country without replacing a combined registry:

```bash
python catalogs/programs/OZ-CATALOG-003/reproduce_country.py IL --output-dir /tmp/oz003-il --include-candidates
```

The country wrapper calls the same factory. Its `registry-entry.json` is an
individual entry; it is not a replacement registry. Countries have their own
release and publication time. `qualify_independent_update.py` mutates isolated
copies to verify that an update changes only the selected country and retains
all previously emitted immutable objects.

## Acceptance and offline review

The existing release tests remain in `tests/test_catalogs.py`. The additional
program acceptance scripts load the actual pinned Client engine and browser
modules; they do not substitute a new Client implementation. Node execution
uses `--experimental-transform-types`. The browser script requires Playwright
and a working Chromium installation; `OZ_CHROMIUM_PATH` is an optional override.
Environment failures are reported as blocked, separately from application
assertion failures. No missing check is treated as a pass.

```bash
python catalogs/programs/OZ-CATALOG-003/generate_reports.py
```

This creates the searchable offline index, complete country reports, source
registers, disposition inventories, localization files and native review
worksheets under `reports/`. Generated country reports are distributed in the
offline archive rather than duplicated in Git. The generator reads explicit
technical evidence from `reports/technical-summary.json`; it cannot infer a
pass from the existence of payloads.

The offline archive includes the pinned factory inputs and all research and
manufacturing evidence. Individual country ZIPs include their artifacts and
review package; reproduction uses the common factory included in the complete
offline archive. SHA-256 inventories accompany the packages.

The website repository retains the current production default and stores this
release under a separate candidate directory. The deployment overlay contains
only paths under `catalogs/`. It requires no Client overlay and does not change
website layout, network protocols, Persona mechanics or participation behavior.
