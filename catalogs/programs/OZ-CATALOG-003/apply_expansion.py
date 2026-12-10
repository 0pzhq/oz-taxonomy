#!/usr/bin/env python3
"""Append centrally reviewed research without rewriting earlier contributions.

The default operation is a read-only plan. Decisions must already have been
reviewed; this importer does not infer semantic equivalence or approve new IDs.
It validates every selected country before writing any normalized input.
"""
from __future__ import annotations

import argparse
from collections import Counter
import copy
import hashlib
import json
from pathlib import Path
import re
from urllib.parse import urlparse

HERE = Path(__file__).resolve().parent
BASELINE_COMMIT = '1bc217f998c96738829e67a88eded90098b1a333'
LOCALES = {'KR':'ko', 'JP':'ja', 'IN':'hi', 'IL':'he', 'DE':'de', 'FR':'fr',
           'IT':'it', 'BR':'pt-br', 'AR':'es', 'MX':'es', 'CO':'es', 'PE':'es'}
DISPOSITIONS = {'REUSE', 'ALIAS', 'PLACEMENT', 'NEW', 'RELATED', 'DEFER', 'REJECT'}
NOTE_DISPOSITIONS = {'MERGED_NOT_COUNTED', 'ALIAS_NOT_COUNTED', 'DEFER_SOURCE_EXAMINATION',
                     'REJECTED_INTERPRETATION', 'DUPLICATE_NOT_COUNTED',
                     'BASELINE_DUPLICATE_NOT_COUNTED', 'NOT_PROMOTED_TO_TOPICS',
                     'CLAIM_NOT_IMPORTED', 'NOT_PROMOTED_TO_PERSON_LABELS', 'DEFER_SEMANTIC_SCOPE'}


def load(path):
    return json.loads(path.read_text(encoding='utf-8'))


def dump(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')


def digest(value):
    raw = json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(',', ':')).encode()
    return hashlib.sha256(raw).hexdigest()


def require(condition, message):
    if not condition:
        raise ValueError(message)


def normalized(value):
    return re.sub(r'\s+', ' ', value.strip()).casefold()


def merge_country(base, additions, reviewed, decisions):
    code = base['country']
    locale = LOCALES[code]
    require(additions['country'] == code, 'Country input mismatch')
    merged = copy.deepcopy(base)
    by_source = {s['id']: s for s in base['sources']}
    by_candidate = {r['candidateId']: r for r in base['candidates']}
    labels = {(normalized(r['localized']['en']['name']), normalized(r['localized'][locale]['name']))
              for r in base['candidates']}
    added_sources, added_candidates, added_excluded, added_notes = [], [], [], []
    for source in additions.get('sources', []):
        sid = source['id']
        if sid in by_source:
            require(source == by_source[sid], f'{code}: existing source changed: {sid}')
            continue
        require(source.get('country') == code, f'{sid}: country missing or mismatched')
        require(urlparse(source.get('url', '')).scheme in {'http', 'https'}, f'{sid}: public URL required')
        for key in ('title', 'publisher', 'language', 'retrieved', 'actualCoverage', 'limitations'):
            require(source.get(key), f'{sid}: missing {key}')
        require(source.get('examined') is True, f'{sid}: unexamined source belongs in coverage backlog')
        require(source.get('retrievalRefs') or source.get('retrievalRef'), f'{sid}: retrieval evidence required')
        require(not source.get('copiedSourceText') and not source.get('copiedMedia'), f'{sid}: raw source content is excluded')
        merged['sources'].append(copy.deepcopy(source))
        by_source[sid] = source
        added_sources.append(sid)
    for row in additions.get('candidates', []):
        cid = row['candidateId']
        if cid in by_candidate:
            require(row == by_candidate[cid], f'{code}: existing candidate changed: {cid}')
            continue
        require(cid.startswith(code + '-E2-'), f'{cid}: new contribution must use edition-specific ID')
        require(row.get('country') == code and row.get('nativeLocale') == locale, f'{cid}: country/locale mismatch')
        require(row.get('semanticKey') and row.get('evidenceScope'), f'{cid}: meaning/evidence scope required')
        require(row.get('usageContext'), f'{cid}: contextual evidence required')
        require(row.get('sourceIds') and set(row['sourceIds']) <= by_source.keys(), f'{cid}: unknown/missing sources')
        require(row.get('dimensions') and all(isinstance(x, int) and 1 <= x <= 24 for x in row['dimensions']),
                f'{cid}: invalid research dimension')
        require(row.get('nativeHumanReview') == 'NOT_PERFORMED', f'{cid}: no human approval can be inferred')
        for lang in ('en', locale):
            loc = row.get('localized', {}).get(lang, {})
            require(loc.get('name') and loc.get('description'), f'{cid}: incomplete {lang} editorial copy')
            require(isinstance(loc.get('aliases', []), list), f'{cid}: invalid aliases')
        label = (normalized(row['localized']['en']['name']), normalized(row['localized'][locale]['name']))
        require(label not in labels, f'{cid}: duplicate bilingual label; reconcile instead of inflating contributions')
        decision = reviewed.get(cid)
        require(decision and decision.get('disposition') in DISPOSITIONS, f'{cid}: central review missing')
        require(decision.get('reason'), f'{cid}: semantic reason missing')
        if decision['disposition'] in {'REUSE', 'ALIAS', 'PLACEMENT'}:
            require(decision.get('id'), f'{cid}: reused identity missing')
        elif decision['disposition'] == 'NEW':
            for key in ('id', 'definition', 'groupId', 'existingIdsReviewed'):
                require(decision.get(key), f'{cid}: central NEW decision lacks {key}')
        decision = copy.deepcopy(decision)
        decision['overrideSharedSemantics'] = True
        require(cid not in decisions.get('candidates', {}), f'{cid}: conflicting existing decision')
        decisions.setdefault('candidates', {})[cid] = decision
        merged['candidates'].append(copy.deepcopy(row))
        by_candidate[cid] = row
        labels.add(label)
        added_candidates.append(cid)
    for row in additions.get('rejectedDeferred', []):
        require(row.get('reason') and set(row.get('sourceIds', [])) <= by_source.keys(),
                f'{code}: nonselectable evidence missing')
        cid = row.get('candidateId')
        if cid in by_candidate or row.get('disposition') in NOTE_DISPOSITIONS:
            if cid in by_candidate:
                require(row.get('disposition') == reviewed[cid]['disposition'] and
                        row.get('disposition') in {'RELATED', 'DEFER', 'REJECT'},
                        f'{cid}: contradictory nonselectable cross-reference')
            note = {'country':code, **copy.deepcopy(row), 'countedContribution':False}
            if note not in merged.get('expansionNotes', []):
                merged.setdefault('expansionNotes', []).append(note)
                added_notes.append(digest(note))
            continue
        require(row.get('country') == code and row.get('disposition') in {'REJECT', 'DEFER', 'RELATED'},
                f'{code}: invalid nonselectable observation')
        if row not in merged.get('rejectedDeferred', []):
            merged.setdefault('rejectedDeferred', []).append(copy.deepcopy(row))
            added_excluded.append(digest(row))
    if not (added_sources or added_candidates or added_excluded or added_notes):
        return merged, {'country':code, 'changed':False, 'sourcesAdded':0, 'contributionsAdded':0}
    coverage = copy.deepcopy(base.get('coverage', {}))
    if 'edition1Assessment' not in coverage:
        coverage = {'edition1Assessment':coverage}
    totals = Counter(dim for r in merged['candidates'] for dim in set(r['dimensions']))
    count = len(merged['candidates']) + len(merged.get('rejectedDeferred', []))
    coverage.update({
        'sourcesIdentified':len(merged['sources']),
        'sourcesExamined':sum(s.get('examined') is not False and s.get('researchStatus') != 'IDENTIFIED_UNAVAILABLE'
                              for s in merged['sources']),
        'candidates':len(merged['candidates']), 'rejectedDeferred':len(merged.get('rejectedDeferred', [])),
        'uncountedResearchNotes':len(merged.get('expansionNotes', [])),
        'contributions':count, 'ambitionNotMet':count < 500, 'gapTo500':max(0, 500-count),
        'researchAmbition':'500–1,000 meaningful contributions per country; not a production quota.',
        'dimensionsWithContributions':sorted(totals),
        'dimensionsWithoutContributions':[d for d in range(1,25) if d not in totals],
        'dimensionContributionCounts':dict(sorted(totals.items())),
        'nativeHumanReview':'NOT_PERFORMED',
        'coverageQualification':'Bounded inspected-source coverage; no exhaustive or nationally representative claim.',
        'expansionAssessment':copy.deepcopy(additions.get('coverage', {})),
    })
    merged['coverage'] = coverage
    receipt = {'country':code, 'changed':True, 'baseResearchSha256':digest(base),
               'mergedResearchSha256':digest(merged), 'sourcesAdded':len(added_sources),
               'contributionsAdded':len(added_candidates)+len(added_excluded),
               'uncountedResearchNotesAdded':len(added_notes),
               'candidateIdsAdded':added_candidates, 'sourceIdsAdded':added_sources,
               'totalContributions':count, 'remainingTo500':max(0,500-count),
               'baselineCandidatesPreserved':all(by_candidate[r['candidateId']] == r for r in base['candidates'])}
    return merged, receipt


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--additions', type=Path, default=HERE/'expansion')
    parser.add_argument('--reviewed-decisions', type=Path, required=True)
    parser.add_argument('--report', type=Path, required=True)
    parser.add_argument('--write', action='store_true')
    args = parser.parse_args()
    reviewed = load(args.reviewed_decisions)['candidates']
    decisions = load(HERE/'decisions.json')
    pending, receipts, seen = [], [], set()
    for path in sorted(args.additions.glob('*/*.json')):
        if path.stem not in LOCALES:
            continue
        require(path.stem not in seen, f'Duplicate country expansion: {path.stem}')
        seen.add(path.stem)
        basepath = HERE/'research'/path.name
        merged, receipt = merge_country(load(basepath), load(path), reviewed, decisions)
        pending.append((basepath, merged, receipt['changed']))
        receipts.append(receipt)
    require(seen, 'No country additions found')
    report = {'program':'OZ-CATALOG-003', 'edition':'E2', 'baselineCommit':BASELINE_COMMIT,
              'operation':'WRITE' if args.write else 'PLAN', 'status':'PASS', 'countries':receipts,
              'semanticDecisionsSource':args.reviewed_decisions.name,
              'semanticDecisionsSha256':digest(reviewed)}
    if args.write:
        for path, data, changed in pending:
            if changed:
                dump(path, data)
        dump(HERE/'decisions.json', decisions)
    dump(args.report, report)
    print(json.dumps({'status':'PASS', 'operation':report['operation'],
                      'countries':len(receipts), 'contributionsAdded':sum(r['contributionsAdded'] for r in receipts)}, indent=2))


if __name__ == '__main__':
    main()
