#!/usr/bin/env python3
"""Build the 002 candidate mapping and review evidence from the indexed English MASTER."""

from collections import Counter
import csv
import json
from pathlib import Path
import sys

from manufacture_role_hints import EXCLUDED, require, sha256

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / 'role-hints/OZ-ROLE-HINTS-001/decisions.json'
OUTPUT = ROOT / 'role-hints/OZ-ROLE-HINTS-002'
PAIRS = (('looking-for', 'offering'), ('seek-help', 'offer-help'), ('answers', 'expertise'))
NEW = ('enjoying', 'disliking')
ADDITIONS = {role for pair in PAIRS for role in pair} | set(NEW)


def read(path):
    return json.loads(path.read_bytes())


def write(path, value):
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')


def english(index_name):
    descriptor = read(ROOT / index_name)['locales']['en']
    raw = (ROOT / descriptor['url'].split('/main/', 1)[1]).read_bytes()
    require(sha256(raw) == descriptor['sha256'], f'{index_name}: invalid payload digest')
    return read_items(raw)


def read_items(raw):
    items = json.loads(raw)['items']
    by_id = {item['id']: item for item in items}
    require(len(by_id) == len(items), 'Duplicate catalog ID')
    return by_id


def path_parts(value):
    parts = tuple(value.replace(' → ', ' > ').split(' > '))
    return parts[1:] if parts[0] == 'All topics' else parts


def under(parts, paths):
    return any(parts[:len(prefix)] == prefix for prefix in paths)


def review(item, hints, policy, explicit):
    """Evaluate the missing roles once using the source editorial roles and reviewed path families."""
    parts = path_parts(item['p'])
    current = set(hints)
    proposed = {}

    def facing(pair, reason):
        left, right = pair
        if (left in current) != (right in current):
            proposed[right if left in current else left] = reason

    # A transaction lane requires evidence of an exchange in both the path and
    # the original editorial ordering, including professional advice as a service.
    if under(parts, policy['transactions']) and current & {'expertise', 'creating', 'offer-help', 'seek-help'}:
        facing(PAIRS[0], 'transaction with an existing service, craft or help signal')
    if under(parts, policy['practicalSupport']):
        facing(PAIRS[1], 'practical or professional assistance')

    # Learning corroborates a knowledge exchange. An abstract subject with
    # Expertise alone does not get Answers merely by being explainable.
    if 'learning' in current and under(parts, policy['knowledge']):
        facing(PAIRS[2], 'learning in an applied or established field of knowledge')

    preferences = policy['preferences']
    if under(parts, preferences['worksAndGenres']) and 'opinions' in current:
        proposed.update(enjoying='taste in a work, genre or game',
                        disliking='critique or aversion to a work, genre or game')
    elif under(parts, preferences['fandom']) and {'experiences', 'opinions'} <= current:
        proposed['enjoying'] = 'fan participation in music or spectator sport'
    elif under(parts, preferences['voluntaryPractices']) and 'experiences' in current:
        proposed['enjoying'] = 'enjoyment in a voluntary recreation or taste-led activity'

    if explicit:
        for role in explicit.get('exclude', ()):
            proposed.pop(role, None)
        proposed.update({role: explicit['reason'] for role in explicit.get('add', ())})
    for role in current:
        proposed.pop(role, None)
    require(proposed.keys() <= ADDITIONS, f'Unexpected addition on {item["id"]}')
    require(all(role in NEW or any(role in pair and (set(pair) - {role}) <= current for pair in PAIRS)
                for role in proposed), f'Complement lacks its source role on {item["id"]}')
    return proposed


def summarize(rows, ids):
    hints = [set(row.get('roleHints', ())) for row in rows if row['id'] in ids]
    counts = Counter(role for roles in hints for role in roles)
    return {
        'roleCounts': dict(sorted(counts.items())),
        'pairs': {
            f'{left}/{right}': {
                'demandOnly': sum(left in roles and right not in roles for roles in hints),
                'supplyOnly': sum(right in roles and left not in roles for roles in hints),
                'shared': sum({left, right} <= roles for roles in hints),
                'union': sum(bool({left, right} & roles) for roles in hints),
            }
            for left, right in PAIRS
        },
        'bothPreferences': sum(set(NEW) <= roles for roles in hints),
    }


def main():
    # Match and validate the review inventory before applying any rule.
    source = read(BASE)
    master = english('master-index.json')
    mainstream = english('index.json')
    eligible = {key for key, item in master.items() if item.get('disposition') not in EXCLUDED}
    require(len(source) == len(eligible) and {row['id'] for row in source} == eligible,
            'MASTER decisions must cover eligible IDs exactly once')
    policy = read(OUTPUT / 'editorial.json')
    explicit = policy.pop('explicit')
    require(explicit.keys() <= eligible, 'An explicit decision has an unknown ID')
    for group in ('transactions', 'practicalSupport', 'knowledge'):
        policy[group] = [path_parts(path) for path in policy[group]]
    for group, paths in policy['preferences'].items():
        policy['preferences'][group] = [path_parts(path) for path in paths]
    after, changes = [], []
    stats = Counter()
    path = Path(sys.argv[1]) if len(sys.argv) > 1 else None
    worklist = []
    for row in source:
        key = row['id']
        item = master[key]
        hints = row.get('roleHints', [])
        require(item.get('roleHints', []) == hints, f'Indexed MASTER baseline differs on {key}')
        if key in mainstream:
            require(mainstream[key].get('roleHints', []) == hints, f'MAINSTREAM differs on {key}')
        candidates = [next(iter(set(pair) - set(hints))) for pair in PAIRS
                      if len(set(pair) & set(hints)) == 1]
        stats['originalPairAsymmetries'] += len(candidates)
        proposed = review(item, hints, policy, explicit.get(key)) if hints else {}
        require(not (key in explicit and not hints), f'Explicit decision changes a prior skip {key}')
        after.append({'id': key, 'roleHints': hints + list(proposed)} if proposed else row)
        if proposed:
            changes.append({'id': key, 'add': list(proposed)})
        if path is not None:
            worklist.append((key, item['n'], item['p'], item.get('d', ''), ','.join(hints),
                             ','.join(candidates), '; '.join(f'{role}: {reason}' for role, reason in proposed.items())))
    if path is not None:
        with path.open('w', encoding='utf-8', newline='') as output:
            writer = csv.writer(output, delimiter='\t')
            writer.writerow(('id', 'name', 'path', 'description', 'prior', 'facingCandidates', 'additions'))
            writer.writerows(worklist)
    roles = sorted({role for row in source for role in row.get('roleHints', [])} | set(NEW))
    stats.update(eligibleTopics=len(after), uniqueTopicsChanged=len(changes),
                 recommendationsAdded=sum(len(row['add']) for row in changes),
                 priorSkipsPreserved=sum('skipReason' in row for row in after),
                 maximumHints=max(len(row.get('roleHints', ())) for row in after))
    report = {'editorial': dict(stats)}
    for label, items in (('MASTER', master), ('MAINSTREAM', mainstream)):
        report[label] = {}
        for stage, rows in (('before', source), ('after', after)):
            summary = summarize(rows, items)
            summary['roleCounts'] = {role: summary['roleCounts'].get(role, 0) for role in roles}
            report[label][stage] = summary
    write(OUTPUT / 'decisions.json', after)
    write(OUTPUT / 'statistics.json', report)
    print(json.dumps(stats, sort_keys=True))


if __name__ == '__main__':
    main()
