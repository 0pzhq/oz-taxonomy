#!/usr/bin/env python3
"""Apply recorded editorial decisions, then feed the existing regional factory.

This is a release authoring script. It does not change the Client, catalog API,
network identity, global partition or release approval policy. Unreviewed rows
remain DEFER; they cannot silently become selectable Topics.
"""
from collections import Counter, defaultdict
import copy
import hashlib
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT/'tools'))
from manufacture_catalogs import read_sources, selectable
from import_research import META, save

EDITION_PATH = HERE / 'edition.json'
EDITION = json.loads(EDITION_PATH.read_text()) if EDITION_PATH.exists() else {}
PUBLISHED = EDITION.get('publishedAt', '2026-12-10T18:00:00Z')
COUNTRY_COPY = {
 'KR':'한국의 오늘을 살아가는 관심사, 관계와 함께하는 경험을 발견해 보세요.',
 'IL':'תחומי עניין, קשרים וחוויות משותפות בחיי היום־יום בישראל.',
 'JP':'日本の今を生きる関心、つながり、共に楽しむ体験を見つけましょう。',
 'IN':'भारत के आज के जीवन में रुचियाँ, रिश्ते और साथ अनुभव करने के अवसर खोजें।',
 'DE':'Interessen, Beziehungen und gemeinsame Erlebnisse im heutigen Alltag in Deutschland.',
 'FR':'Des centres d’intérêt, des liens et des expériences à partager dans la France d’aujourd’hui.',
 'BR':'Interesses, relações e experiências para compartilhar na vida contemporânea do Brasil.',
 'AR':'Intereses, vínculos y experiencias para compartir en la Argentina de hoy.',
 'MX':'Intereses, vínculos y experiencias para compartir en el México de hoy.',
 'IT':'Interessi, relazioni ed esperienze da condividere nell’Italia di oggi.',
 'CO':'Intereses, vínculos y experiencias para compartir en la Colombia de hoy.',
 'PE':'Intereses, vínculos y experiencias para compartir en el Perú de hoy.',
}

def unique(values):
    return list(dict.fromkeys(x for x in values if x))

def main():
    sources, indexes, manifest, manifest_sha = read_sources(ROOT)
    master = {lang:{i['id']:i for i in edition['items']} for lang,edition in sources['MASTER'].items()}
    baseline = json.loads((HERE/'baseline/korea.v1.json').read_text())
    governance = json.loads((HERE / EDITION.get('governanceBaseline', 'baseline/canonical-additions.json')).read_text())
    governed = {i['id']:copy.deepcopy(i) for i in governance['concepts']}
    old_governed = set(governed)
    decisions = json.loads((HERE/'decisions.json').read_text())
    source_data = {c:json.loads((HERE/'research'/f'{c}.json').read_text()) for c in META}
    nav = sources['MASTER']['en']['l1']
    groups = {g['id']:(n,e,g) for n,e in enumerate(nav) for g in e['groups']}
    original_positions = {}
    enitems = sources['MASTER']['en']['items']
    for n,e in enumerate(nav):
        for g in e['groups']:
            for pos in g['items']:
                original_positions.setdefault(enitems[pos]['id'],(n,e,g))
    ledger=[]
    unresolved=[]
    approved = defaultdict(list)
    for code,data in source_data.items():
        for row in data['candidates']:
            key = row['semanticKey']
            candidate_decision = decisions.get('candidates',{}).get(row['candidateId'])
            decision = (candidate_decision if candidate_decision and candidate_decision.get('overrideSharedSemantics') else
                        decisions.get('countries',{}).get(code,{}).get(key) or decisions.get('semantics',{}).get(key) or candidate_decision)
            if not decision:
                proposed = row.get('proposedDisposition','')
                if proposed in ('REJECT','DEFER','RELATED'):
                    decision = {'disposition':proposed,'reason':row.get('mappingNote') or row.get('usageContext') or 'Country semantic assessment retained; not a selectable Topic.'}
                elif row.get('proposedExistingId') and row['proposedExistingId'] in decisions.get('reviewedAgentMappings',{}).get(code,[]):
                    decision = {'disposition': 'PLACEMENT' if proposed in ('PLACEMENT','ALIAS_OR_PLACEMENT') else 'REUSE',
                                'id':row['proposedExistingId'], 'reason': row.get('mappingNote') or 'Equivalent meaning and source path reviewed against pinned MASTER.'}
                else:
                    decision = {'disposition':'DEFER','reason':'Central semantic decision not yet recorded.'}
                    unresolved.append({'candidateId':row['candidateId'],'country':code,'semanticKey':key,
                                       'name':row['localized']['en']['name'],'proposedExistingId':row.get('proposedExistingId')})
            decision = copy.deepcopy(decision)
            disposition=decision['disposition']
            assert disposition in ('REUSE','ALIAS','PLACEMENT','NEW','RELATED','DEFER','REJECT')
            result = {**copy.deepcopy(row),'disposition':disposition,'decisionReason':decision['reason'],
                      'reviewer':'Central AI-assisted semantic governance; no native human approval',
                      'canonicalId':decision.get('id'),'decision':decision}
            if disposition in ('REUSE','ALIAS','PLACEMENT','NEW'):
                concept_id = decision.get('id')
                if disposition == 'NEW':
                    concept_id = concept_id or 'oz:concept:' + decision.get('semanticKey',key)
                    result['canonicalId'] = concept_id
                    assert concept_id not in master['en'],concept_id
                    if concept_id not in governed:
                        group_id=decision['groupId']
                        assert group_id in groups,group_id
                        _,entrance,_=groups[group_id]
                        compared=decision.get('existingIdsReviewed',[])
                        assert compared and set(compared)<=master['en'].keys(),concept_id
                        governed[concept_id]={
                            'id':concept_id,'type':decision.get('type','I'),
                            'englishName':decision.get('englishName', row['localized']['en']['name']),
                            'canonicalDefinition':decision.get('definition') or row['localized']['en']['name']+': '+row['localized']['en']['description'],
                            'categoryId':entrance['id'],'groupId':group_id,
                            'existingIdsReviewed':compared,'mappingReason':decision['reason'],
                            'roleHints':decision.get('roleHints',['connecting','companionship','learning']),
                            'eligibility':{'adultRequired':False,'reasonCodes':[]},'sourceIds':[],
                        }
                assert concept_id in master['en'] or concept_id in governed,(key,concept_id)
                if concept_id in master['en']:
                    assert selectable(master['en'][concept_id]),concept_id
                    assert not master['en'][concept_id].get('adult'),('Adult source requires separate eligibility review',concept_id)
                else:
                    governed[concept_id]['sourceIds']=unique([*governed[concept_id]['sourceIds'],*row['sourceIds']])
                approved[code].append(result)
            ledger.append(result)
        for n,row in enumerate(data.get('rejectedDeferred',[])):
            ledger.append({**row,'candidateId':f'{code}-excluded-{n+1:04}',
                           'canonicalId':None,'decisionReason':row['reason'],
                           'reviewer':'Country assessment retained by central governance'})
    # Preserve the established KR identities and valid original editorial copy.
    countries={}
    dashboard=[]
    equivalents=defaultdict(list)
    for code,(locale,name,native_name) in META.items():
        data=source_data[code]
        by_id=defaultdict(list)
        for row in approved[code]: by_id[row['canonicalId']].append(row)
        records={r['id']:copy.deepcopy(r) for r in baseline['items']} if code=='KR' else {}
        for concept_id,contributions in by_id.items():
            exemplar=contributions[0]
            if concept_id in records:
                record=records[concept_id]
                record['sourceIds']=unique([*record['sourceIds'],*(s for r in contributions for s in r['sourceIds'])])
                if concept_id in governed:
                    governed[concept_id]['sourceIds']=unique([*governed[concept_id]['sourceIds'],*record['sourceIds']])
            else:
                if concept_id in master['en']:
                    canonical=master['en'][concept_id]
                    if exemplar['decision'].get('groupId'):
                        index,entrance,group=groups[exemplar['decision']['groupId']]
                    else:
                        assert concept_id in original_positions,('Unplaced existing concept',concept_id)
                        index,entrance,group=original_positions[concept_id]
                    record={'id':concept_id,'canonicalStatus':'EXISTING_MASTER','type':canonical['t'],
                            'canonicalDefinition':canonical.get('d') or canonical['n']+' — '+canonical.get('p',''),
                            'categoryId':entrance['id'],'categoryIndex':index,'group':group['name'],'groupId':group['id'],
                            'existingIdsReviewed':[concept_id],'mappingReason':exemplar['decisionReason'],
                            'roleHints':canonical['roleHints'],
                            'eligibility':{'adultRequired':False,'reasonCodes':[]}}
                else:
                    record=copy.deepcopy(governed[concept_id])
                    index,entrance,group=groups[record['groupId']]
                    record.update({'canonicalStatus':'NEW_REGIONAL_CANONICAL','categoryIndex':index,'group':group['name']})
                record.update({'sourceIds':unique(s for r in contributions for s in r['sourceIds']),
                               'localized':{},'geographicRelevance':[code],'nativeHumanReview':'NOT_PERFORMED'})
                records[concept_id]=record
            for lang in ('en',locale):
                local=record['localized'].get(lang)
                labels=[r['localized'][lang]['name'] for r in contributions]
                aliases=unique(a for r in contributions for a in [r['localized'][lang]['name'],*r['localized'][lang].get('aliases',[])])
                if local:
                    local['aliases']=unique([*local.get('aliases',[]),*aliases])
                else:
                    name_value=(master[lang][concept_id]['n'] if concept_id in master[lang] else
                                governed[concept_id].get('englishName',labels[0]) if lang=='en' else labels[0])
                    local={'name':name_value,'description':exemplar['localized'][lang]['description'],'aliases':aliases}
                    record['localized'][lang]=local
                local['aliases']=[a for a in unique(local.get('aliases',[])) if a != local['name']]
                local['searchKeywords']=unique([*local.get('searchKeywords',[]),*labels,*local['aliases']])
            for row in contributions:
                equivalents[concept_id].append({'country':code,'candidateId':row['candidateId'],
                                                'nativeLabel':row['localized'][locale]['name'],
                                                'englishLabel':row['localized']['en']['name'],
                                                'disposition':row['disposition']})
        source_map={s['id']:copy.deepcopy(s) for s in (baseline['sources'] if code=='KR' else [])}
        for src in data['sources']:
            assert src['id'] not in source_map,src['id']
            source_map[src['id']]=copy.deepcopy(src)
        for record in records.values():
            if record['id'] in governed:
                # Central meaning and local provenance are kept distinct.
                for k,v in governed[record['id']].items():
                    if k!='sourceIds': record[k]=copy.deepcopy(v)
        country={'schema':'oz-regional-source-1','catalogId':'oz.catalog.region.'+code.lower(),
                 'name':{'en':name,locale:native_name},
                 'description':{'en':f'Contemporary interests, relationships and shared experiences in {name.title()}.',locale:COUNTRY_COPY[code]},
                 'countryCodes':[code],'languages':['en',locale],
                 'release':EDITION.get('countryReleases', {}).get(code, 'OZ-CATALOG-003-'+code+'-v'+('2' if code=='KR' else '1')),
                 'publishedAt':PUBLISHED,'releaseStatus':'SOURCE_QUALIFIED_CANDIDATE',
                 'masterBaseline':copy.deepcopy(baseline['masterBaseline']),
                 'review':{'sourceResearch':'COMPLETED_FOR_RECORDED_COVERAGE','canonicalCollisionCheck':'COMPLETED',
                           'editorialSemanticReview':'COMPLETED_BY_AGENT','nativeHumanReview':'NOT_PERFORMED',
                           'outstandingItems':['Native human tone, usage, ambiguity and regional applicability review remains outstanding.',
                                               'Final rights/publication review remains outstanding; only factual labels and original prose are included.',
                                               ('Research coverage remains below the 500–1,000 contribution ambition; see the source register and dimension coverage.'
                                                if len(data['candidates']) + len(data.get('rejectedDeferred', [])) < 500 else
                                                'The recorded contribution count meets the lower research ambition; coverage remains bounded by the examined sources and is not nationally representative.')]},
                 'rights':copy.deepcopy(baseline['rights']),
                 'sources':list(source_map.values()),'items':list(records.values())}
        countries[code]=country
        filename='korea.v1.json' if code=='KR' else name.lower()+'.v1.json'
        save(ROOT/'catalogs/sources'/filename,country)
        rows=[r for r in ledger if r['country']==code]
        counts=Counter(r['disposition'] for r in rows)
        new_ids={r['id'] for r in records.values() if r['id'] in governed and r['id'] not in old_governed}
        dashboard.append({'country':code,'name':name,'sourcesIdentified':len(source_map),
                          'sourcesExamined':sum(s.get('examined') is not False and s.get('researchStatus')!='IDENTIFIED_UNAVAILABLE' for s in source_map.values()),
                          'newSourcesIdentified':len(data['sources']),
                          'newSourcesExamined':sum(s.get('examined') is not False and s.get('researchStatus')!='IDENTIFIED_UNAVAILABLE' for s in data['sources']),
                          'preservedBaselineSources':len(baseline['sources']) if code=='KR' else 0,
                          'rawCandidates':len(rows),
                          'semanticallyReviewed':sum(not (r.get('decisionReason','').startswith('Central semantic decision not yet')) for r in rows),
                          'preservedBaselineTopics':24 if code=='KR' else 0,
                          'existingMasterIdsReused':len(set(records)&master['en'].keys()),
                          'newRegionalIdsApproved':len(new_ids),
                          'existingRegionalIdsPreservedOrReused':len(set(records)&old_governed),
                          'aliasContributions':sum(len(l.get('aliases',[])) for r in records.values() for l in r['localized'].values()),
                          'dispositions':dict(counts),'finalSelectableTopics':len(records),
                          'localizedRecords':len(records)*2,
                          'rightsQualification':'Original factual/editorial candidate; final publication review pending',
                          'nativeEditorialQualification':'NOT_PERFORMED',
                          'manufacturingStatus':'SOURCE_COMPILED','technicalQualification':'PENDING',
                          'publicationReadiness':'REVIEW_CANDIDATE_ONLY'})
    governance.update({'decision':'OZ-CATALOG-003',
                       'scope':'Governed regional concepts remain independently distributed. Entry into shared identity governance does not add a Topic to MASTER, MAINSTREAM or ANYTHING; global distribution requires a separate editorial decision.',
                       'review':{'authorization':'Founder-authorized OZ-CATALOG-003 contemporary culture manufacturing',
                                 'semanticReview':'Parallel country evidence assessment and centralized AI-assisted scope reconciliation against pinned MASTER and established regional identities.',
                                 'nativeHumanReview':'NOT_PERFORMED'},
                       'concepts':list(governed.values())})
    save(ROOT/'catalogs/governance/canonical-additions.json',governance)
    save(HERE/'reports/candidate-ledger.json',{'schema':'oz.catalog003.governed-ledger.v1','masterRevision':source_data['KR']['masterRevision'],'candidates':ledger})
    save(HERE/'reports/dashboard.json',dashboard)
    save(HERE/'reports/unresolved.json',unresolved)
    save(HERE/'reports/cross-country-equivalence.json',{
         'basis':'Reviewed equivalent meanings or explicit placements. English label similarity alone is not an equivalence rule.',
         'concepts':[{'id':key,'countries':sorted({v['country'] for v in values}),'contributions':values}
                     for key,values in sorted(equivalents.items()) if len({v['country'] for v in values})>1]})
    save(HERE/'reports/identity-reconciliation.json',{
         'masterSnapshot':5093,'globalMainstreamUnchanged':4578,'globalAnythingUnchanged':515,
         'preservedRegionalIds':sorted(old_governed),'newRegionalCanonicalIds':sorted(set(governed)-old_governed),
         'globallyDistributedNewIds':0,'unresolvedCentralDecisions':len(unresolved)})
    print(json.dumps({'countries':{r['country']:r['finalSelectableTopics'] for r in dashboard},
                      'contributions':len(ledger),'unresolved':len(unresolved),
                      'newCanonicalIds':len(set(governed)-old_governed)},indent=2))

if __name__=='__main__': main()
