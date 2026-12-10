#!/usr/bin/env python3
"""Normalize the program's inspected research. No scraped publisher text is copied."""
import hashlib
import json
from pathlib import Path
import re
import sys

HERE = Path(__file__).resolve().parent
META = {
    'KR': ('ko', 'KOREA', '한국'), 'IL': ('he', 'ISRAEL', 'ישראל'),
    'JP': ('ja', 'JAPAN', '日本'), 'IN': ('hi', 'INDIA', 'भारत'),
    'DE': ('de', 'GERMANY', 'Deutschland'), 'FR': ('fr', 'FRANCE', 'France'),
    'BR': ('pt-br', 'BRAZIL', 'Brasil'), 'AR': ('es', 'ARGENTINA', 'Argentina'),
    'MX': ('es', 'MEXICO', 'México'), 'IT': ('it', 'ITALY', 'Italia'),
    'CO': ('es', 'COLOMBIA', 'Colombia'), 'PE': ('es', 'PERU', 'Perú'),
}

def slug(value):
    return re.sub('[^a-z0-9]+', '-', value.lower()).strip('-')

def save(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + '\n')

def normalize_candidate(row, country=None):
    country = country or row['country']
    locale = META[country][0]
    if 'localized' in row:
        result = dict(row)
        result['candidateId'] = row['candidateId']
        result.setdefault('proposedDisposition', 'RECONCILE')
        return result
    label = row['native_label']
    key = hashlib.sha256((label + '\0' + row['english_label']).encode()).hexdigest()[:12]
    return {
        'candidateId': country + '-' + key, 'researchCandidateId': row.get('candidate_id'),
        'country': country, 'nativeLocale': locale,
        'semanticKey': row.get('semanticKey') or slug(row['english_label']),
        'conceptType': row.get('conceptType'),
        'proposedDisposition': row.get('proposedDisposition', row['proposed_treatment']),
        'proposedExistingId': row.get('proposedExistingId'),
        'mappingNote': row.get('mappingNote') or row.get('mappingReason') or row.get('mapping_reason') or row.get('reconciliation_note'),
        'existingPathReviewed': row.get('existingPathReviewed'),
        'relatedExistingIds': row.get('relatedExistingIds', []),
        'reconciliationRelation': row.get('reconciliation_relation'),
        'sourceIds': row['source_ids'],
        'localized': {
            'en': {'name': row['english_label'], 'description': row['description_en'],
                   'aliases': row.get('aliases_en', [])},
            locale: {'name': label, 'description': row['description_native'],
                     'aliases': row.get('aliases_native', [])},
        },
        'dimensions': [row['research_dimension']] if isinstance(row['research_dimension'], int) else row['research_dimension'],
        'usageContext': row.get('usage_context', ''),
        'register': row.get('register', 'Public contemporary usage; source and regional context apply.'),
        'nativeHumanReview': 'NOT_PERFORMED', 'editorialReview': 'AI_ASSISTED_CANDIDATE',
        'rightsDisposition': 'ORIGINAL_COPY_FACT_RESEARCH',
        'evidenceScope': row.get('evidence_scope', 'Source documents this expression, activity or community; original OZ copy describes its discovery relevance. No national prevalence inferred.'),
        'geographicRelevance': [country],
    }

def normalize_source(source):
    if 'title' in source:
        return source
    return {
        **source,
        'id': source['id'], 'country': source['country'],
        'title': source.get('name', source['id']), 'url': source['url'],
        'publisher': source['publisher'],
        'language': source.get('languages', source.get('language', [])),
        'retrieved': '2026-12-10', 'publicationDate': source.get('date'),
        'availableInventory': source.get('available_inventory'),
        'actualCoverage': source.get('examined'),
        'accessMethod': source.get('method', 'Public page/search retrieval'),
        'reuseMode': 'FACT_RESEARCH_ONLY', 'reuseAssessment': source.get('rights'),
        'copiedSourceText': False, 'copiedMedia': False,
        'rightsQualification': source.get('rights_qualification', 'Original editorial; final rights/publication review pending'),
        'limitations': source.get('limitations'),
        'retrievalRefs': source.get('web_refs', []),
        'accessStatus': source.get('access_status', 'PUBLIC_RETRIEVAL'),
        'examinedUnits': source.get('examined_units'),
        'examinedUnitType': source.get('examined_unit_type'),
    }

def main(root):
    countries = {c: {'schema':'oz.catalog003.research-ledger.v1', 'country':c,
                    'nativeLocale':m[0], 'researchDate':'2026-12-10',
                    'masterRevision':'74f42ce2ff915eeffe782070abf348aedc0a596c',
                    'masterSourceRevision':'b0565c10c6e01b90f489562c39e9084b6e61ee2b',
                    'sources':[], 'candidates':[], 'rejectedDeferred':[], 'coverage':{}}
                 for c,m in META.items()}
    for group in ('asia','latin_america'):
        for source in json.loads((root/group/'sources.json').read_text()):
            countries[source['country']]['sources'].append(normalize_source(source))
        for row in json.loads((root/group/'candidates.json').read_text()):
            countries[row['country']]['candidates'].append(normalize_candidate(row))
        for code, data in countries.items():
            country_dir = root/group/code
            coverage_path = country_dir/('coverage-report.json' if group == 'asia' else 'coverage.json')
            if coverage_path.exists():
                data['coverage']['countryResearchAssessment'] = json.loads(coverage_path.read_text())
            register_path = country_dir/'source-register.json'
            if register_path.exists():
                registered = json.loads(register_path.read_text())
                known_ids = {s['id'] for s in data['sources']}
                leads = [s for s in registered if s.get('id') not in known_ids]
                if leads:
                    data['coverage']['unexaminedSourceLeads'] = leads
                    data['coverage']['unexaminedSourceLeadCount'] = len(leads)
                    data['coverage']['leadQualification'] = 'Unverified discovery leads, not examined source evidence or concept contributions.'
    for path in (root/'europe_israel').glob('*_ledger.json'):
        obj = json.loads(path.read_text()); countries[obj['country']] = obj
    for code, data in countries.items():
        for source in data['sources']:
            if source.get('accessStatus') == 'UNAVAILABLE_TO_RESEARCH_TOOL':
                source['examined'] = False
                source['researchStatus'] = 'IDENTIFIED_UNAVAILABLE'
        known = {s['id'] for s in data['sources']}
        seen = set()
        for row in data['candidates']:
            assert row['candidateId'] not in seen, row['candidateId']
            seen.add(row['candidateId'])
            assert row['sourceIds'] and set(row['sourceIds']) <= known, (code,row['candidateId'],row['sourceIds'])
            assert set(row['localized']) == {'en',META[code][0]}
        for source in data['sources']:
            source['candidateConceptsDiscovered'] = sum(source['id'] in r['sourceIds'] for r in data['candidates'])
            source['rejectedOrDeferredTerms'] = sum(source['id'] in r.get('sourceIds',[]) for r in data.get('rejectedDeferred',[]))
        data['coverage']['dimensionsWithContributions'] = sorted({n for r in data['candidates'] for n in r['dimensions']})
        data['coverage']['dimensionsWithoutContributions'] = sorted(set(range(1,25)) - set(data['coverage']['dimensionsWithContributions']))
        data['coverage']['researchAmbition'] = '500–1,000 meaningful contributions per country; not a production quota.'
        data['coverage']['coverageQualification'] = 'Partial public-source coverage. Available inventory is not the examined inventory. This candidate does not claim an exhaustive or nationally representative vocabulary.'
        save(HERE/'research'/f'{code}.json', data)
    print(json.dumps({code:{'sources':len(d['sources']),'candidates':len(d['candidates']),
                              'explicitRejectionsDeferrals':len(d.get('rejectedDeferred',[]))}
                      for code,d in countries.items()},indent=2))

if __name__ == '__main__':
    main(Path(sys.argv[1]))
