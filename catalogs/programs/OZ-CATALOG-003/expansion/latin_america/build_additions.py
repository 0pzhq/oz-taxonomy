#!/usr/bin/env python3
"""Normalize explicitly authored E2 research rows; never discover or infer evidence."""
import argparse
import json
from pathlib import Path
from collections import Counter

HERE = Path(__file__).resolve().parent
PROGRAM = HERE.parents[1]
ROOT = PROGRAM.parents[2]
LOCALES = {'BR':'pt-br','AR':'es','MX':'es','CO':'es','PE':'es'}
GROUPS = {
 'visual':'l2:arts-culture:visual-arts-making',
 'music':'l2:arts-culture:music-performance',
 'stories':'l2:arts-culture:film-books-stories',
 'games':'l2:games-hobbies:games-play',
 'making':'l2:making-repair:make-build',
 'nature':'l2:nature-outdoors:nature-wildlife',
 'outdoors':'l2:nature-outdoors:outdoor-activities',
 'garden':'l2:home-living:garden-daily-living',
 'community':'l2:community-causes:community-belonging',
 'causes':'l2:community-causes:causes-public-life',
 'software':'l2:technology:software-internet',
 'devices':'l2:technology:devices-emerging-tech',
 'friends':'l2:people-relationships:connections-friendship',
 'feelings':'l2:people-relationships:human-interaction-emotions',
 'work':'l2:work-money:careers-work-life',
 'enterprise':'l2:work-money:business-enterprise',
 'food':'l2:food-drink:cooking-food',
 'dining':'l2:food-drink:dining-drinks',
 'travel':'l2:travel-places:stay-explore',
 'sports':'l2:sports-fitness:sports-teams',
 'learning':'l2:learning-ideas:languages-knowledge',
 'ideas':'l2:learning-ideas:philosophy-big-questions',
}
# These are manually inspected selectable MASTER subjects, used as related
# comparisons only. A broader related subject does not establish equivalence.
COMPARISONS = {
 'visual':['oz:od:50011004000000000','oz:od:50010700000000000','oz:od:90030000000000000'],
 'music':['oz:od:50080800000000000','oz:od:40070000000000000'],
 'stories':['oz:od:50070302000000000','oz:od:50070000000000000'],
 'games':['oz:od:40040100000000000','oz:od:20070000000000000'],
 'making':['oz:od:90030000000000000','oz:od:90031000000000000'],
 'garden':['oz:od:70050000000000000','oz:od:60080300000000000'],
 'nature':['oz:od:60080300000000000','oz:od:70050000000000000'],
 'software':['oz:od:20070000000000000','oz:od:20060402000000000'],
 'devices':['oz:od:20070000000000000','oz:od:20060402000000000'],
}

def write(path,obj):
    path.write_text(json.dumps(obj,ensure_ascii=False,indent=2)+'\n')

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--master-lookup',type=Path,required=True,
                        help='Verified English MASTER lookup JSON exported for this revision.')
    args=parser.parse_args()
    master=json.loads(args.master_lookup.read_text())
    master_by_id={r['id']:r for r in master}
    regional=json.loads((ROOT/'catalogs/governance/canonical-additions.json').read_text())['concepts']
    regional_by_id={r['id']:r for r in regional}
    known={**master_by_id,**regional_by_id}
    shared=json.loads((PROGRAM/'decisions.json').read_text())['semantics']
    decisions={}
    summary={}
    for country,locale in LOCALES.items():
        rawpath=HERE/(country+'.authored.json')
        if not rawpath.exists():continue
        authored=json.loads(rawpath.read_text())
        base=json.loads((PROGRAM/'research'/f'{country}.json').read_text())
        base_keys={x['semanticKey'] for x in base['candidates']}
        sources=[]
        for s in authored['sources']:
            sources.append({
                'id':s['id'],'country':country,'title':s['title'],'url':s['url'],
                'publisher':s['publisher'],'language':locale,'retrieved':'2026-12-10',
                'publicationDate':s.get('date'),'retrievalRefs':s['refs'],
                'activityStartDate':s.get('activityStartDate'),
                'actualCoverage':s['coverage'],'availableInventory':s.get('inventory','Not exhaustively counted.'),
                'accessMethod':'Public primary-source page or explicitly identified search extract.',
                'examined':True,'researchStatus':'SELECTED_CONTENT_EXAMINED',
                'reuseMode':'FACT_RESEARCH_ONLY','copiedSourceText':False,'copiedMedia':False,
                'reuseAssessment':'Original functional descriptions; factual practice names and source references only.',
                'rightsQualification':'ORIGINAL_EDITORIAL_FACT_RESEARCH; final publication review pending',
                'limitations':s.get('limits','Documents this provider, community or cohort; does not establish nationwide prevalence or completed participation.'),
                'evidenceSummary':s['evidence'],
            })
        sm={s['id']:s for s in sources}
        candidates=[]
        seen=set()
        for row in authored['rows']:
            key,en,native,de,dn,group,dims,sids,target,reason=row
            assert key not in base_keys,('BASELINE_DUPLICATE',country,key)
            assert key not in seen,('BATCH_DUPLICATE',country,key)
            seen.add(key)
            assert all(s in sm for s in sids),(key,sids)
            cid=f'{country}-E2-{len(candidates)+1:04}'
            group_id=GROUPS[group]
            concept_type=authored.get('typeOverrides',{}).get(key,'A')
            assert concept_type in ('I','A'),(key,concept_type)
            c={
                'candidateId':cid,'country':country,'nativeLocale':locale,'semanticKey':key,
                'conceptType':concept_type,'sourceIds':sids,
                'localized':{'en':{'name':en,'description':de,'aliases':[]},locale:{'name':native,'description':dn,'aliases':[]}},
                'dimensions':dims,'usageContext':'; '.join(sm[s]['evidenceSummary'] for s in sids),
                'register':'Contemporary public community/practice vocabulary; provider and cohort scope is retained.',
                'geographicRelevance':[country],'nativeHumanReview':'NOT_PERFORMED',
                'editorialReview':'AI_ASSISTED_CANDIDATE','rightsDisposition':'ORIGINAL_COPY_FACT_RESEARCH',
                'evidenceScope':'; '.join(sm[s]['actualCoverage'] for s in sids),
                'proposedGroupId':group_id,'groupReview':'Country researcher proposal for central governance.',
                'proposedRoleHints':['connecting','learning','collaborating'],
                'mappingRationale':reason,'newIdentityApproved':False,
            }
            if target.startswith('oz:'):
                assert target in known,(key,target)
                disposition=authored.get('dispositionOverrides',{}).get(key,'REUSE')
                assert disposition in ('REUSE','PLACEMENT','ALIAS'),(key,disposition)
                c['proposedDisposition']=disposition
                c['proposedExistingId']=target
                decisions[cid]={'disposition':disposition,'id':target,'reason':reason}
            elif target=='SHARED':
                assert key in shared,(key,'missing shared decision')
                d=dict(shared[key]);c['proposedDisposition']=d['disposition']
                c['proposedExistingId']=d.get('id')
                d['reason']=reason+' '+d['reason']
                decisions[cid]=d
            elif target in ('RELATED','DEFER'):
                c['proposedDisposition']=target;c['proposedExistingId']=None
                decisions[cid]={'disposition':target,'reason':reason}
            else:
                comparisons=authored.get('comparisonsByKey',{}).get(key,COMPARISONS.get(group,[]))
                if not comparisons:
                    comparisons=authored.get('comparisons',{}).get(group,[])
                assert comparisons,(group,'no verified MASTER comparison')
                assert all(i in master_by_id for i in comparisons),(key,'unknown MASTER comparison')
                c['proposedDisposition']='NEW';c['proposedExistingId']=None
                c['relatedExistingIds']=comparisons
                decisions[cid]={'disposition':'NEW','semanticKey':key,'englishName':en,
                    'definition':de,'type':concept_type,'groupId':group_id,'existingIdsReviewed':comparisons,
                    'reason':reason,'roleHints':['connecting','learning','collaborating']}
                regional_comparisons=authored.get('relatedRegionalIdsByKey',{}).get(key,[])
                if regional_comparisons:
                    assert all(i in regional_by_id for i in regional_comparisons),(key,'unknown regional comparison')
                    decisions[cid]['relatedRegionalIdsReviewed']=regional_comparisons
            candidates.append(c)
        for s in sources:s['candidateConceptsDiscovered']=sum(s['id'] in r['sourceIds'] for r in candidates)
        count=len(base['candidates'])+len(base.get('rejectedDeferred',[]))+len(candidates)
        result={'schema':'oz.catalog003.research-ledger.v1','country':country,'nativeLocale':locale,
            'researchDate':'2026-12-10','masterRevision':base['masterRevision'],
            'masterSourceRevision':base['masterSourceRevision'],'sources':sources,'candidates':candidates,
            'rejectedDeferred':[], 'coverage':{
                'sourcesIdentified':len(sources),'sourcesExamined':len(sources),'candidates':len(candidates),
                'dimensionsWithContributions':sorted({x for r in candidates for x in r['dimensions']}),
                'baselineContributions':len(base['candidates'])+len(base.get('rejectedDeferred',[])),
                'combinedContributions':count,'gapTo500':max(0,500-count),'ambitionNotMet':count<500,
                'nativeHumanReview':'NOT_PERFORMED','coverageQualification':'Bounded verified expansion, with actual source and cultural scope retained. No claim of source exhaustion or national representativeness.',
                'unexaminedMaterial':authored.get('backlog',[]),
                'researchAmbition':'500–1,000 meaningful contributions per country; not a production quota.',
            }}
        write(HERE/(country+'.json'),result)
        summary[country]={'sources':len(sources),'newContributions':len(candidates),'combinedContributions':count,
                          'dispositions':dict(Counter(decisions[r['candidateId']]['disposition'] for r in candidates))}
    write(HERE/'decisions-proposed.json',{'schema':'oz.catalog003.expansion-decisions.v1','candidates':decisions})
    write(HERE/'progress.json',summary)
    print(json.dumps(summary,ensure_ascii=False))

if __name__=='__main__':main()
