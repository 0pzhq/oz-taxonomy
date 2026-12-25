#!/usr/bin/env python3
"""Verify that a regional expansion preserves the complete first edition.

Existing meaning, placement, eligibility, localized names and descriptions are
immutable. Alias, search and provenance collections may grow. Research evidence
and global inputs must remain byte-equivalent to their recorded baseline.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]


def read(path):
    return json.loads(path.read_text(encoding='utf-8'))


def digest(value):
    return hashlib.sha256(json.dumps(value, ensure_ascii=False, sort_keys=True,
                                    separators=(',', ':')).encode()).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--repo', type=Path, default=ROOT)
    parser.add_argument('--report', type=Path, required=True)
    args = parser.parse_args()
    root = args.repo.resolve()
    program = root/'catalogs/programs/OZ-CATALOG-003'
    baseline = read(program/'baseline/edition1-preservation.json')
    errors, countries = [], []

    def check(ok, explanation):
        if not ok:
            errors.append(explanation)

    for code, previous in baseline['countries'].items():
        current = read(root/previous['sourcePath'])
        topics = {row['id']:row for row in current['items']}
        preserved = 0
        for old in previous['topics']:
            cid = old['id']
            row = topics.get(cid)
            check(row is not None, f'{code}: removed topic {cid}')
            if row is None:
                continue
            protected = {k:v for k,v in row.items() if k not in ('localized', 'sourceIds')}
            check(digest(protected) == old['protectedSha256'], f'{code}: changed meaning or placement for {cid}')
            check(set(old['sourceIds']) <= set(row['sourceIds']), f'{code}: removed topic provenance for {cid}')
            for lang, oldloc in old['localized'].items():
                loc = row.get('localized', {}).get(lang)
                check(loc is not None, f'{code}: removed {lang} localization for {cid}')
                if loc is None:
                    continue
                for field in ('name', 'description'):
                    check(loc.get(field) == oldloc.get(field), f'{code}: changed {lang} {field} for {cid}')
                for field in ('aliases', 'searchKeywords'):
                    check(set(oldloc.get(field, [])) <= set(loc.get(field, [])),
                          f'{code}: removed {lang} {field} for {cid}')
            preserved += 1
        research = read(program/'research'/f'{code}.json')
        for key, field, idkey in (('researchCandidates','candidates','candidateId'),
                                  ('researchSources','sources','id')):
            records = {r[idkey]:r for r in research[field]}
            for rid, sha in previous[key].items():
                check(rid in records and digest(records[rid]) == sha, f'{code}: changed earlier {field} {rid}')
        excluded = {digest(row) for row in research.get('rejectedDeferred', [])}
        check(set(previous['rejectedDeferredSha256']) <= excluded, f'{code}: removed earlier excluded observation')
        countries.append({'country':code, 'previousRelease':previous['release'],
                          'currentRelease':current['release'], 'previousTopicsPreserved':preserved,
                          'currentTopics':len(topics), 'newCountryPlacements':len(topics)-preserved,
                          'previousResearchCandidatesPreserved':len(previous['researchCandidates']),
                          'previousResearchSourcesPreserved':len(previous['researchSources'])})

    concepts = {row['id']:row for row in read(root/'catalogs/governance/canonical-additions.json')['concepts']}
    for cid, old in baseline['governance'].items():
        row = concepts.get(cid)
        check(row is not None, f'Removed regional canonical identity {cid}')
        if row is not None:
            check(digest({k:v for k,v in row.items() if k != 'sourceIds'}) == old['protectedSha256'],
                  f'Changed regional canonical meaning {cid}')
            check(set(old['sourceIds']) <= set(row['sourceIds']), f'Removed canonical provenance {cid}')
    # The top-level indexes advance with each global release. Their original,
    # byte-identical copies belong to the immutable source used by edition 1.
    pinned = root/'releases/OZ-ROLE-HINTS-001'
    indexes = {'index.json': pinned/'mainstream/index.json',
               'master-index.json': pinned/'master/index.json'}
    for rel, sha in baseline['globalInputs'].items():
        path = indexes.get(rel, root/rel)
        check(path.is_file() and hashlib.sha256(path.read_bytes()).hexdigest() == sha,
              f'Changed pinned global input {rel}')
    report = {'schema':'oz.catalog003.previous-edition-check.v1',
              'status':'FAIL' if errors else 'PASS', 'baselineCommit':baseline['taxonomyCommit'],
              'countries':countries, 'previousTopicsPreserved':sum(c['previousTopicsPreserved'] for c in countries),
              'previousCanonicalIdsPreserved':len(baseline['governance']),
              'globalInputsUnchanged':len(baseline['globalInputs']), 'errors':errors}
    args.report.parent.mkdir(parents=True, exist_ok=True)
    args.report.write_text(json.dumps(report, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')
    print(json.dumps({key:report[key] for key in ('status','previousTopicsPreserved',
                     'previousCanonicalIdsPreserved','globalInputsUnchanged','errors')}, indent=2))
    raise SystemExit(bool(errors))


if __name__ == '__main__':
    main()
