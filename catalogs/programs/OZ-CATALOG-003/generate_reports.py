#!/usr/bin/env python3
"""Deterministic, offline editorial release documents for OZ-CATALOG-003.

Reads governed program reports and country catalog sources. This script does not
manufacture catalogs, alter governance, infer technical passes, or approve prose.
"""
from __future__ import annotations
import argparse
import csv
import hashlib
import html
import io
import json
from collections import Counter, defaultdict
from pathlib import Path
from urllib.parse import urlparse

COUNTRIES = [
    ("KR", "KOREA", "ko"), ("IL", "ISRAEL", "he"), ("JP", "JAPAN", "ja"),
    ("IN", "INDIA", "hi"), ("DE", "GERMANY", "de"), ("FR", "FRANCE", "fr"),
    ("BR", "BRAZIL", "pt-br"), ("AR", "ARGENTINA", "es"), ("MX", "MEXICO", "es"),
    ("IT", "ITALY", "it"), ("CO", "COLOMBIA", "es"), ("PE", "PERU", "es"),
]
ACCEPTED = {"REUSE", "ALIAS", "PLACEMENT", "NEW"}
DISPOSITIONS = ["REUSE", "ALIAS", "PLACEMENT", "NEW", "RELATED", "DEFER", "REJECT"]
DASHBOARD_COLUMNS = [
    "country", "name", "sourcesIdentified", "sourcesExamined", "rawCandidates",
    "semanticallyReviewed", "preservedBaselineTopics", "existingMasterIdsReused",
    "newRegionalIdsApproved", "existingRegionalIdsPreservedOrReused",
    "aliasContributions", "rejectedCandidates", "deferredCandidates",
    "relatedCandidates", "finalSelectableTopics", "localizedRecords",
    "rightsQualification", "nativeEditorialQualification", "manufacturingStatus",
    "technicalQualification", "publicationReadiness", "inputConsistency",
]
SOURCE_COLUMNS = [
    "id", "title", "url", "publisher", "language", "publicationDate", "dateKind",
    "evidenceDate", "retrieved", "availableInventory", "actualCoverage",
    "accessMethod", "accessStatus", "examinedUnits", "examinedUnitType",
    "reuseMode", "reuseAssessment", "rightsQualification",
    "candidateConceptsDiscovered", "governedCandidateReferences",
    "publishedCatalogReferences", "limitations",
]
NATIVE_COLUMNS = [
    "recordKind", "candidateId", "canonicalId", "disposition", "nativeLocale",
    "nativeLabel", "englishLabel", "nativeDescription", "englishDescription",
    "nativeAliases", "englishAliases", "sourceIds", "sourceUrls", "usageContext",
    "register", "recordedNativeReview", "humanReviewerName", "humanReviewDate",
    "labelDecision", "meaningDecision", "aliasDecision", "registerDecision",
    "regionalApplicabilityDecision", "rightsDecision", "publicationDecision",
    "reviewNotes",
]
CSS = """
:root{color-scheme:light;--ink:#172a2b;--muted:#526568;--line:#d8e2e0;--paper:#f4f7f5;--green:#0b625b;--sand:#fbf5df}
*{box-sizing:border-box}body{margin:0;background:var(--paper);color:var(--ink);font:16px/1.55 system-ui,-apple-system,Segoe UI,sans-serif}
a{color:#075e77;text-decoration-thickness:1px;text-underline-offset:3px}a:hover{color:#073c49}
main{max-width:1240px;margin:auto;padding:32px 24px 72px}header{border-bottom:1px solid var(--line);padding-bottom:24px;margin-bottom:24px}
h1{font-size:clamp(28px,4vw,44px);line-height:1.15;margin:12px 0}h2{margin:30px 0 12px;font-size:24px}h3{margin:0 0 8px;font-size:20px}
p{margin:8px 0 14px}.eyebrow{font-size:12px;letter-spacing:.14em;text-transform:uppercase;color:var(--green);font-weight:750}
.muted,.small{color:var(--muted)}.small{font-size:13px}.notice{border-left:4px solid #ba8b15;background:var(--sand);padding:14px 18px;border-radius:6px}
.metrics{display:flex;flex-wrap:wrap;gap:12px;margin:20px 0}.metric{background:#fff;border:1px solid var(--line);border-radius:10px;padding:14px 18px;min-width:148px}
.metric strong{display:block;font-size:28px;line-height:1.2}.metric span{font-size:13px;color:var(--muted)}
.country-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(265px,1fr));gap:16px}.country-card,.concept{background:#fff;border:1px solid var(--line);border-radius:12px;padding:20px}
.country-card .meta{display:flex;gap:18px;margin:14px 0}.meta strong{font-size:21px;display:block}.meta span{font-size:12px;color:var(--muted)}
.toolbar{display:flex;flex-wrap:wrap;gap:12px;background:#e9f0ed;padding:16px;border-radius:10px;position:sticky;top:0;z-index:2}
label{font-size:13px;font-weight:650}input,select{display:block;margin-top:5px;padding:10px 12px;border:1px solid #b7c9c5;border-radius:6px;background:white;color:var(--ink);font:inherit}
input{width:min(560px,75vw)}select{min-width:175px}.count{padding:12px 2px;color:var(--muted);font-size:14px}
.concepts{display:grid;gap:14px}.concept-head{display:flex;justify-content:space-between;align-items:flex-start;gap:16px}
.badge{display:inline-block;font-size:11px;font-weight:750;letter-spacing:.04em;padding:4px 8px;border-radius:5px;background:#e7efed;color:#31524e;white-space:nowrap}
.badge.NEW{background:#ddede8;color:#115545}.badge.DEFER{background:#fff1c7;color:#735410}.badge.REJECT{background:#f7e5e1;color:#893e32}.badge.RELATED{background:#e8e9f4;color:#414d80}
.copy{display:grid;grid-template-columns:1fr 1fr;gap:20px;margin:12px 0}.copy p{margin:5px 0}.lang{font-size:11px;color:var(--muted);font-weight:700;text-transform:uppercase}
.aliases{font-size:13px;color:var(--muted);overflow-wrap:anywhere}.id{font:12px/1.5 ui-monospace,monospace;color:var(--muted);overflow-wrap:anywhere}
details{margin:12px 0}summary{cursor:pointer;font-weight:650}details p{font-size:14px}.links{display:flex;flex-wrap:wrap;gap:8px 18px;font-size:14px;margin:14px 0}
.table-wrap{overflow:auto;border:1px solid var(--line);border-radius:8px;background:white}table{width:100%;border-collapse:collapse;font-size:13px}th,td{text-align:start;padding:10px 12px;border-bottom:1px solid var(--line);vertical-align:top}
th{background:#e9f0ed;font-size:12px}tr:last-child td{border-bottom:0}.source{padding:12px 0;border-bottom:1px solid var(--line)}.source p{max-width:100ch}
pre{white-space:pre-wrap;overflow-wrap:anywhere;background:#edf2f0;padding:14px;border-radius:8px;font-size:12px}
[hidden]{display:none!important}footer{border-top:1px solid var(--line);margin-top:32px;padding-top:18px;font-size:13px;color:var(--muted)}
@media(max-width:680px){main{padding:24px 14px 50px}.copy{grid-template-columns:1fr;gap:10px}.concept-head{display:block}.badge{margin-bottom:8px}.toolbar{position:static}input{width:100%}.toolbar label{width:100%}}
@media print{.toolbar,.links,.count{display:none}body{background:white}.concept{break-inside:avoid}main{max-width:none}.country-grid{grid-template-columns:1fr 1fr}}
"""
JS = """
(function(){
  const query=document.getElementById('concept-search');
  if(!query)return;
  const filter=document.getElementById('disposition-filter');
  const cards=Array.from(document.querySelectorAll('[data-concept]'));
  const count=document.getElementById('visible-count');
  const normalize=function(s){return s.normalize('NFKD').replace(/[\\u0300-\\u036f]/g,'').toLocaleLowerCase();};
  cards.forEach(function(card){card.searchText=normalize(card.getAttribute('data-search')||'');});
  function update(){
    const terms=normalize(query.value.trim()).split(/\\s+/).filter(Boolean);
    const status=filter.value;let shown=0;
    cards.forEach(function(card){
      const disposition=card.getAttribute('data-disposition');
      const allowed=status==='ALL'||status===disposition||(status==='SELECTABLE'&&card.getAttribute('data-selectable')==='true');
      const match=allowed&&terms.every(function(term){return card.searchText.includes(term);});
      card.hidden=!match;if(match)shown++;
    });
    count.textContent=shown+' of '+cards.length+' records shown';
  }
  query.addEventListener('input',update);filter.addEventListener('change',update);update();
})();
"""

def scalar(value):
    if value is None: return ""
    if isinstance(value, (dict, list)): return json.dumps(value, ensure_ascii=False, sort_keys=True)
    return str(value)

def e(value): return html.escape(scalar(value), quote=True)

def pick(mapping, *keys, default=None):
    for key in keys:
        if key in mapping and mapping[key] is not None: return mapping[key]
    return default

def strings(value):
    if value is None: return []
    if isinstance(value, str): return [value]
    return list(value) if isinstance(value, (list, tuple)) else [scalar(value)]

def json_bytes(value):
    return (json.dumps(value, ensure_ascii=False, indent=2, sort_keys=True) + "\n").encode("utf-8")

def write_json(path, value): path.write_bytes(json_bytes(value))

def write_csv(path, columns, records):
    stream=io.StringIO(newline="")
    writer=csv.DictWriter(stream,fieldnames=columns,lineterminator="\n",extrasaction="ignore")
    writer.writeheader()
    for row in records: writer.writerow({key:scalar(row.get(key)) for key in columns})
    path.write_text(stream.getvalue(),encoding="utf-8")

def safe_url(url):
    value=scalar(url)
    return value if urlparse(value).scheme in {"https","http"} else ""

def external(url, label):
    valid=safe_url(url)
    return '<a href="'+e(valid)+'" target="_blank" rel="noopener noreferrer">'+e(label)+'</a>' if valid else e(label)

def document(title, body, script=""):
    return '<!doctype html>\n<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>'+e(title)+'</title><style>'+CSS+'</style></head><body><main>'+body+'</main>'+('<script>'+script+'</script>' if script else '')+'</body></html>\n'

def locale_record(record, locale):
    loc=record.get("localized") or {}
    value=loc.get(locale)
    if value is None:
        value=next((v for k,v in loc.items() if k.lower()==locale.lower()),None)
    return value or {}

def display(record, native_locale):
    native=locale_record(record,native_locale); english=locale_record(record,"en")
    return {
        "nativeLabel":pick(native,"name","label",default=pick(record,"term","native_label",default="")),
        "englishLabel":pick(english,"name","label",default=pick(record,"english_label",default="")),
        "nativeDescription":pick(native,"description",default=""),
        "englishDescription":pick(english,"description",default=""),
        "nativeAliases":strings(native.get("aliases")),
        "englishAliases":strings(english.get("aliases")),
    }

def status_of(row): return str(row.get("disposition") or "UNRESOLVED").upper()

def technical_record(summary, country, catalog_id, summary_path):
    if summary is None:
        return {"status":"PENDING","reason":"technical-summary.json is absent; no technical result inferred.","source":str(summary_path)}
    selected=None
    if isinstance(summary,dict):
        for key in ["countries","byCountry","catalogs"]:
            container=summary.get(key)
            if isinstance(container,dict):
                selected=container.get(country,container.get(catalog_id))
            elif isinstance(container,list):
                selected=next((r for r in container if isinstance(r,dict) and (r.get("country")==country or r.get("catalogId")==catalog_id)),None)
            if selected is not None:break
        if selected is None and country in summary: selected=summary[country]
        if selected is None and summary.get("scope") in ["ALL_COUNTRIES","ALL_CATALOGS", "PROGRAM"]:
            selected=summary
    elif isinstance(summary,list):
        selected=next((r for r in summary if isinstance(r,dict) and (r.get("country")==country or r.get("catalogId")==catalog_id)),None)
    if isinstance(selected,str):selected={"status":selected}
    if not isinstance(selected,dict):
        return {"status":"PENDING","reason":"No applicable country result or explicit program-wide scope in technical summary.","source":str(summary_path)}
    status=pick(selected,"status","technicalQualification","overallStatus",default="PENDING")
    return {"status":scalar(status),"source":str(summary_path),"reportedEvidence":selected,
            "interpretation":"Reported technical evidence only; this document generator performs no catalog qualification."}

def normalize_source(raw):
    out=dict(raw)
    out.update({
        "id":pick(raw,"id","sourceId",default=""),
        "title":pick(raw,"title","name",default="Untitled source"),
        "language":pick(raw,"language","languages",default=[]),
        "publicationDate":pick(raw,"publicationDate","publication_date","date"),
        "dateKind":pick(raw,"dateKind","date_kind",default=""),
        "evidenceDate":pick(raw,"evidenceDate","event_period","event_date","recruitment_start_date","fieldwork_period","programme_year",default=""),
        "availableInventory":pick(raw,"availableInventory","available_inventory",default="Not recorded"),
        "actualCoverage":pick(raw,"actualCoverage","examined","supports",default="Not recorded"),
        "accessMethod":pick(raw,"accessMethod","method",default="Not recorded"),
        "accessStatus":pick(raw,"accessStatus","access_status",default="NOT_RECORDED"),
        "reuseAssessment":pick(raw,"reuseAssessment","rights",default="No reuse assessment recorded"),
        "rightsQualification":pick(raw,"rightsQualification","rights_qualification",default="PENDING_PUBLICATION_REVIEW"),
        "candidateConceptsDiscovered":pick(raw,"candidateConceptsDiscovered","candidates_discovered"),
    })
    return out

def source_link_list(ids, source_map):
    return " · ".join(external(source_map.get(sid,{}).get("url"),sid) for sid in ids) or "No source reference recorded"

def concept_html(row, locale, source_map, selectable):
    info=display(row,locale); disposition=status_of(row)
    source_ids=strings(row.get("sourceIds")); canonical=pick(row,"canonicalId","id",default="")
    search=" ".join([scalar(v) for v in info.values()]+[scalar(canonical),scalar(row.get("candidateId")),scalar(row.get("usageContext"))," ".join(source_ids),disposition])
    head=info["nativeLabel"] or info["englishLabel"] or row.get("candidateId") or canonical
    details=[]
    for title,key in [("Governance reason","decisionReason"),("Mapping reason","mappingReason"),("Usage context","usageContext"),("Register","register"),("Evidence scope","evidenceScope")]:
        if row.get(key): details.append("<p><strong>"+e(title)+":</strong> "+e(row[key])+"</p>")
    details.append("<p><strong>Sources:</strong> "+source_link_list(source_ids,source_map)+"</p>")
    details.append("<p><strong>Native review:</strong> "+e(row.get("nativeHumanReview","NOT_RECORDED"))+"</p>")
    return '<article class="concept" data-concept data-disposition="'+e(disposition)+'" data-selectable="'+str(selectable).lower()+'" data-search="'+e(search)+'"><div class="concept-head"><h3 dir="auto">'+e(head)+'</h3><span class="badge '+e(disposition)+'">'+e(disposition)+'</span></div><div class="id">'+e(row.get("candidateId",""))+(' → '+e(canonical) if canonical else '')+'</div><div class="copy"><div><span class="lang">'+e(locale)+'</span><p dir="auto">'+e(info["nativeDescription"])+'</p><p class="aliases" dir="auto">'+e(" · ".join(info["nativeAliases"]))+'</p></div><div><span class="lang">English</span><p><strong>'+e(info["englishLabel"])+'</strong></p><p>'+e(info["englishDescription"])+'</p><p class="aliases">'+e(" · ".join(info["englishAliases"]))+'</p></div></div><details><summary>Meaning, governance and provenance</summary>'+"".join(details)+'</details></article>'

def sources_html(sources):
    blocks=[]
    for source in sources:
        body=[]
        for title,key in [("Publisher","publisher"),("Language","language"),("Publication / update date","publicationDate"),("Date type","dateKind"),("Event / fieldwork / programme evidence","evidenceDate"),("Available inventory","availableInventory"),("Actually examined","actualCoverage"),("Access","accessMethod"),("Access status","accessStatus"),("Reuse assessment","reuseAssessment"),("Rights qualification","rightsQualification"),("Limitations","limitations")]:
            if source.get(key) not in [None,"",[]]:body.append("<p><strong>"+e(title)+":</strong> "+e(source[key])+"</p>")
        body.append("<p><strong>Recorded discoveries:</strong> "+e(source.get("candidateConceptsDiscovered"))+" · <strong>Governed candidate references:</strong> "+e(source.get("governedCandidateReferences",0))+" · <strong>Catalog item references:</strong> "+e(source.get("publishedCatalogReferences",0))+"</p>")
        blocks.append('<details class="source" id="source-'+e(source["id"])+'"><summary>'+e(source["id"])+" — "+e(source["title"])+'</summary><p>'+external(source.get("url"),source.get("url","Source URL not recorded"))+'</p>'+"".join(body)+'</details>')
    return "".join(blocks)

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo-root",type=Path,default=Path(__file__).resolve().parents[3])
    args=parser.parse_args()
    repo=args.repo_root.resolve()
    program=repo/"catalogs/programs/OZ-CATALOG-003"
    reports=program/"reports"; output=reports/"countries"; output.mkdir(parents=True,exist_ok=True)
    hashes={}
    def read(path, required=True):
        if not path.exists():
            if required:raise FileNotFoundError(path)
            return None
        raw=path.read_bytes();hashes[str(path.relative_to(repo))]=hashlib.sha256(raw).hexdigest()
        return json.loads(raw)
    ledger=read(reports/"candidate-ledger.json")
    dashboard=read(reports/"dashboard.json")
    cross=read(reports/"cross-country-equivalence.json")
    identity=read(reports/"identity-reconciliation.json")
    technical=read(reports/"technical-summary.json",False)
    baseline=read(program/"baseline/korea.v1.json",False) or {}
    baseline_ids={r["id"] for r in baseline.get("items",[])}
    dashboard_rows=dashboard.get("countries",[]) if isinstance(dashboard,dict) else dashboard
    dashboard_map={r["country"]:r for r in dashboard_rows}
    governed=ledger.get("candidates",ledger if isinstance(ledger,list) else [])
    all_catalogs={}
    source_names={}
    for path in sorted((repo/"catalogs/sources").glob("*.json")):
        data=read(path)
        if not isinstance(data,dict):continue
        for country in data.get("countryCodes",[]):
            if country not in {c[0] for c in COUNTRIES}:continue
            expected="oz.catalog.region."+country.lower()
            if data.get("catalogId")!=expected:continue
            if country in all_catalogs:raise ValueError("Multiple country source files for "+country)
            all_catalogs[country]=data;source_names[country]=str(path.relative_to(repo))
    research={co:read(program/"research"/(co+".json"),False) or {} for co,_,_ in COUNTRIES}
    summaries=[]; warnings=[]; country_records={}
    for co,name,fallback_locale in COUNTRIES:
        if co not in all_catalogs:raise ValueError("Missing catalog source for "+co)
        catalog=all_catalogs[co]; dossier=research[co]; original_dashboard=dashboard_map.get(co,{})
        locale=dossier.get("nativeLocale") or next((x for x in catalog.get("languages",[]) if x!="en"),fallback_locale)
        contributions=sorted([r for r in governed if r.get("country")==co],key=lambda r:scalar(r.get("candidateId")))
        items=sorted(catalog.get("items",[]),key=lambda r:r["id"]); item_ids={r["id"] for r in items}
        catalog_by_id={r["id"]:r for r in items}
        source_map={}
        for source in catalog.get("sources",[])+dossier.get("sources",[]):
            normalized=normalize_source(source); sid=normalized["id"]
            if not sid:raise ValueError("Source without ID in "+co)
            source_map[sid]={**source_map.get(sid,{}),**normalized}
        for sid,source in source_map.items():
            source["governedCandidateReferences"]=sum(sid in r.get("sourceIds",[]) for r in contributions)
            source["publishedCatalogReferences"]=sum(sid in r.get("sourceIds",[]) for r in items)
        sources=[source_map[sid] for sid in sorted(source_map)]
        dispositions=Counter(status_of(r) for r in contributions)
        accepted=[r for r in contributions if status_of(r) in ACCEPTED]
        candidate_canonical={r.get("canonicalId") for r in accepted if r.get("canonicalId")}
        unrepresented=[r for r in items if r["id"] not in candidate_canonical]
        preserved=[r for r in items if co=="KR" and r["id"] in baseline_ids]
        technical_result=technical_record(technical,co,catalog["catalogId"],"reports/technical-summary.json")
        consistency=[]
        for key,actual in [("rawCandidates",len(contributions)),("finalSelectableTopics",len(items)),("localizedRecords",sum(len(r.get("localized",{})) for r in items)),("sourcesIdentified",len(sources))]:
            if key in original_dashboard and original_dashboard[key]!=actual:
                consistency.append({"field":key,"dashboard":original_dashboard[key],"observed":actual})
        missing_source_ids=sorted({sid for r in contributions+items for sid in r.get("sourceIds",[])}-set(source_map))
        missing_canonical_ids=sorted({r["canonicalId"] for r in accepted if r.get("canonicalId")} -item_ids)
        research_ids={r["candidateId"] for r in dossier.get("candidates",[]) if r.get("candidateId")}
        governed_ids={r["candidateId"] for r in contributions if r.get("candidateId")}
        ungoverned_research_ids=sorted(research_ids-governed_ids)
        accepted_without_id=[r.get("candidateId") for r in accepted if not r.get("canonicalId")]
        if missing_source_ids:consistency.append({"field":"missingSourceIds","observed":missing_source_ids})
        if missing_canonical_ids:consistency.append({"field":"acceptedIdsAbsentFromCatalog","observed":missing_canonical_ids})
        if ungoverned_research_ids:consistency.append({"field":"researchCandidateIdsAbsentFromGovernedLedger","observed":ungoverned_research_ids})
        if accepted_without_id:consistency.append({"field":"acceptedContributionsWithoutCanonicalId","observed":accepted_without_id})
        if len(item_ids)!=len(items):consistency.append({"field":"duplicateCatalogIds","observed":len(items)-len(item_ids)})
        summary=dict(original_dashboard)
        summary.update({"country":co,"name":name,"catalogId":catalog["catalogId"],"release":catalog.get("release"),
            "languages":catalog.get("languages",[]),"sourcesIdentified":len(sources),
            "rawCandidates":len(contributions),"finalSelectableTopics":len(items),
            "localizedRecords":sum(len(r.get("localized",{})) for r in items),
            "preservedBaselineTopics":len(preserved),"dispositions":dict(sorted(dispositions.items())),
            "rejectedCandidates":dispositions["REJECT"],"deferredCandidates":dispositions["DEFER"],
            "relatedCandidates":dispositions["RELATED"],"acceptedContributions":len(accepted),
            "nativeEditorialQualification":catalog.get("review",{}).get("nativeHumanReview",original_dashboard.get("nativeEditorialQualification","NOT_RECORDED")),
            "rightsQualification":original_dashboard.get("rightsQualification","FINAL_PUBLICATION_REVIEW_PENDING"),
            "technicalQualification":technical_result["status"],"publicationReadiness":"REVIEW_CANDIDATE_ONLY",
            "inputConsistency":"MATCH" if not consistency else "REVIEW_REQUIRED","inputConsistencyDetails":consistency})
        summaries.append(summary)
        if consistency:warnings.append({"country":co,"differences":consistency})
        folder=output/co;folder.mkdir(parents=True,exist_ok=True)
        local_cross=[r for r in cross.get("concepts",[]) if co in r.get("countries",[])]
        reconciliation={"country":co,"masterRevision":ledger.get("masterRevision"),"catalogMasterBaseline":catalog.get("masterBaseline"),
            "programIdentitySummary":identity,"countrySummary":summary,"sourceDashboard":original_dashboard,
            "preservedBaselineIds":[r["id"] for r in preserved],
            "canonicalMappings":[{k:r.get(k) for k in ["candidateId","semanticKey","disposition","canonicalId","decisionReason","proposedExistingId","existingPathReviewed","decision"]} for r in contributions],
            "crossCountryEquivalence":local_cross,"crossCountryBasis":cross.get("basis"),
            "inputConsistency":consistency}
        write_json(folder/"source-register.json",sources)
        write_csv(folder/"source-register.csv",SOURCE_COLUMNS,sources)
        write_json(folder/"governed-concept-ledger.json",{"country":co,"masterRevision":ledger.get("masterRevision"),"contributions":contributions,"catalogItemsWithoutContribution":unrepresented})
        write_json(folder/"accepted-inventory.json",{"country":co,"acceptanceMeaning":"Central semantic acceptance into a candidate; not native, rights or production approval.","contributions":accepted,"selectableCatalogItems":items})
        for status in ["REJECT","DEFER","RELATED"]:
            filename={"REJECT":"rejected","DEFER":"deferred","RELATED":"related"}[status]+"-inventory.json"
            write_json(folder/filename,[r for r in contributions if status_of(r)==status])
        write_json(folder/"unresolved-inventory.json",[r for r in contributions if status_of(r) not in set(DISPOSITIONS)])
        write_json(folder/"localization-source.json",{"country":co,"languages":catalog.get("languages",[]),
            "catalogLocalizedByCanonicalId":{r["id"]:r.get("localized",{}) for r in items},
            "researchLocalizedByCandidateId":{r.get("candidateId",""):r.get("localized",{}) for r in contributions},
            "editorialQualification":catalog.get("review",{})})
        write_json(folder/"reconciliation-report.json",reconciliation)
        write_json(folder/"cross-country-equivalence.json",{"country":co,"basis":cross.get("basis"),"concepts":local_cross})
        write_json(folder/"coverage-report.json",{"country":co,"coverage":dossier.get("coverage",{}),"sourceInventoryAndExaminedPortionAreDistinct":True,"sourceRegisterCount":len(sources),"recordedSourceLimits":[{"id":r["id"],"availableInventory":r.get("availableInventory"),"actualCoverage":r.get("actualCoverage"),"limitations":r.get("limitations",[])} for r in sources]})
        review_rows=[]
        for kind,records in [("GOVERNED_CONTRIBUTION",contributions),("CATALOG_ITEM_WITHOUT_CONTRIBUTION",unrepresented)]:
            for row in records:
                info=display(row,locale);sid=strings(row.get("sourceIds"))
                review_rows.append({"recordKind":kind,"candidateId":row.get("candidateId",""),"canonicalId":pick(row,"canonicalId","id",default=""),
                    "disposition":status_of(row) if kind=="GOVERNED_CONTRIBUTION" else ("PRESERVED_BASELINE" if row["id"] in baseline_ids else "CATALOG_ITEM"),
                    "nativeLocale":locale,**info,"sourceIds":sid,"sourceUrls":[source_map[x].get("url") for x in sid if x in source_map],
                    "usageContext":row.get("usageContext",""),"register":row.get("register",""),
                    "recordedNativeReview":row.get("nativeHumanReview","NOT_RECORDED")})
        write_csv(folder/"native-review-worksheet.csv",NATIVE_COLUMNS,review_rows)
        q={"country":co,"catalogReleaseStatus":catalog.get("releaseStatus"),"technical":technical_result,
           "nativeEditorial":catalog.get("review",{}),"rights":catalog.get("rights",{}),
           "publicationReadiness":"REVIEW_CANDIDATE_ONLY","summary":summary,"coverage":dossier.get("coverage",{}),
           "technicalChecksExecutedByReportGenerator":False}
        write_json(folder/"qualification.json",q)
        qmd="# "+name+" — catalog candidate qualification\n\n## Actual release inventory\n\n"
        qmd+="| Measure | Actual value |\n|---|---:|\n"
        for label,value in [("Governed contribution records",len(contributions)),("Accepted contributions",len(accepted)),("Selectable catalog Topics",len(items)),("Preserved baseline Topics",len(preserved)),("Localized catalog records",summary["localizedRecords"]),("Registered sources / availability checks",len(sources)),("Rejected",dispositions["REJECT"]),("Deferred",dispositions["DEFER"]),("Related only",dispositions["RELATED"])]:
            qmd+="| "+label+" | "+str(value)+" |\n"
        qmd+="\nContribution counts and unique selectable Topics are distinct. Multiple regional expressions may map to one canonical identity. Preserved baseline entries may have no new contribution record.\n\n## Technical qualification\n\nReported status: **"+technical_result["status"]+"**.\n\n"
        qmd+=technical_result.get("reason","The applicable technical-summary.json entry is included in qualification.json. This report reproduces that evidence and does not run or infer acceptance checks.")+"\n\n"
        qmd+="No missing technical evidence is treated as a pass. Schema, identity, graph, manifests, payload checksums, deterministic manufacturing, loader compatibility, country eligibility, manual acquisition, deactivation, independent updates and preservation must be established by the existing qualification evidence.\n\n## Native and editorial qualification\n\nRecorded native human status: **"+scalar(summary["nativeEditorialQualification"])+"**. Semantic/editorial agent review does not imply native-speaker approval. Human reviewer, date, decision and notes columns in native-review-worksheet.csv are blank for actual reviewers to complete.\n\n"
        qmd+="## Rights qualification\n\n"+scalar(summary["rightsQualification"])+".\n\n"
        qmd+="\n\n".join(scalar(v) for v in catalog.get("rights",{}).values())+"\n\nSource-specific access, reuse conditions, limits and actual examined portions remain in source-register.json and source-register.csv. Public availability does not establish a blanket reuse grant. This package contains original catalog/research copy and bibliographic evidence; it does not embed publisher articles or media.\n\n"
        qmd+="## Coverage and outstanding review\n\n"
        for text in catalog.get("review",{}).get("outstandingItems",[]):qmd+="- "+text+"\n"
        fence=chr(96)*3
        qmd+="\nRecorded research coverage:\n\n"+fence+"json\n"+json.dumps(dossier.get("coverage",{}),ensure_ascii=False,indent=2)+"\n"+fence+"\n\n"
        qmd+="## Reconciliation\n\nPinned MASTER: "+scalar(ledger.get("masterRevision"))+". "+str(len(local_cross))+" cross-country canonical groups involve this country. Full candidate decisions, preserved identities and source-dashboard values are in reconciliation-report.json.\n\n"
        if consistency:qmd+="**Input consistency requires review:** "+json.dumps(consistency,ensure_ascii=False)+". Rerun the factory/report pipeline on frozen source data.\n\n"
        else:qmd+="Observed inventory counts agree with the corresponding supplied dashboard fields checked by the generator.\n\n"
        qmd+="## Publication status\n\n**Candidate only. Production deployment remains founder-owned.** Technical qualification, native editorial qualification and rights review are separate. A technical pass does not promote editorial content to approved production status.\n"
        (folder/"QUALIFICATION.md").write_text(qmd,encoding="utf-8")
        downloads=[("source-register.csv","Source register CSV"),("governed-concept-ledger.json","Governed ledger"),("accepted-inventory.json","Accepted inventory"),("rejected-inventory.json","Rejected"),("deferred-inventory.json","Deferred"),("related-inventory.json","Related"),("localization-source.json","Localization source"),("native-review-worksheet.csv","Native review worksheet"),("reconciliation-report.json","Reconciliation"),("QUALIFICATION.md","Qualification report")]
        body='<header><a href="../../index.html">← All country candidates</a><p class="eyebrow">OZ-CATALOG-003 · '+e(co)+'</p><h1>'+e(name)+'</h1><p>'+e(catalog.get("description",{}).get("en",""))+'</p><p class="small">'+e(catalog.get("catalogId"))+' · '+e(catalog.get("release"))+' · '+e(" / ".join(catalog.get("languages",[])))+'</p></header>'
        body+='<div class="notice"><strong>Review candidate.</strong> Technical: '+e(technical_result["status"])+'. Native human review: '+e(summary["nativeEditorialQualification"])+'. Rights/publication review remains separate. Production deployment is founder-owned.</div>'
        if consistency:body+='<p class="notice"><strong>Input snapshot requires review.</strong> Dashboard or source/catalog records differ. See reconciliation-report.json and regenerate after the final factory run.</p>'
        body+='<div class="metrics">'+''.join('<div class="metric"><strong>'+str(value)+'</strong><span>'+label+'</span></div>' for value,label in [(len(items),"selectable Topics"),(len(contributions),"governed contributions"),(len(sources),"registered sources"),(summary["localizedRecords"],"localized catalog records")])+'</div>'
        body+='<div class="links">'+''.join('<a href="'+path+'" download>'+label+'</a>' for path,label in downloads)+'</div>'
        body+='<h2>Original concepts and governed meanings</h2><p class="muted">Search native labels, English glosses, aliases, canonical IDs and source IDs. Accepted contributions may share a canonical Topic. Preserved catalog entries are shown separately when no new contribution exists.</p><div class="toolbar"><label>Search concepts<input id="concept-search" type="search" placeholder="A term, interest, alias or canonical ID" autocomplete="off"></label><label>Disposition<select id="disposition-filter"><option value="ALL">All records</option><option value="SELECTABLE">In selectable catalog</option>'+''.join('<option value="'+x+'">'+x+'</option>' for x in DISPOSITIONS)+('<option value="PRESERVED_BASELINE">Preserved baseline</option>' if preserved else '')+'<option value="CATALOG_ITEM">Other catalog items</option></select></label></div><div class="count" id="visible-count" aria-live="polite"></div><div class="concepts">'
        body+=''.join(concept_html(r,locale,source_map,r.get("canonicalId") in item_ids and status_of(r) in ACCEPTED) for r in contributions)
        for row in unrepresented:
            wrapper={**row,"canonicalId":row["id"],"disposition":"PRESERVED_BASELINE" if co=="KR" and row["id"] in baseline_ids else "CATALOG_ITEM"}
            body+=concept_html(wrapper,locale,source_map,True)
        body+='</div><h2>Research scope</h2><pre>'+e(json.dumps(dossier.get("coverage",{}),ensure_ascii=False,indent=2))+'</pre><h2>Source register</h2><p class="muted">Available inventory, examined material and reuse conditions are separate. Following an external source link requires an internet connection; all report content and search work offline.</p>'+sources_html(sources)
        body+='<footer>Original OZ editorial copy · No publisher articles or media embedded · Pinned MASTER '+e(ledger.get("masterRevision"))+'<br>Technical evidence is reported from its source file. Human review fields remain blank.</footer>'
        (folder/"index.html").write_text(document(name+" · OZ-CATALOG-003",body,JS),encoding="utf-8")
        country_records[co]={"summary":summary,"folder":folder,"sourceFile":source_names[co]}
    write_csv(reports/"dashboard.csv",DASHBOARD_COLUMNS,summaries)
    body='<header><p class="eyebrow">Opportunity Zone · OZ-CATALOG-003</p><h1>Contemporary country catalog candidates</h1><p>Twelve independently governed country catalogs, with original bilingual concepts, source evidence and review worksheets.</p></header><div class="notice"><strong>Candidate release package.</strong> Technical qualification, native editorial review and rights review are separate. Production deployment remains founder-owned.</div>'
    if warnings:body+='<p class="notice"><strong>Snapshot consistency requires review.</strong> '+str(len(warnings))+' country reports contain mismatches with supplied dashboard or catalog data. Rebuild reports after the final manufacturing pass.</p>'
    body+='<div class="metrics">'+''.join('<div class="metric"><strong>'+str(value)+'</strong><span>'+label+'</span></div>' for value,label in [(len(summaries),"country catalogs"),(sum(r["finalSelectableTopics"] for r in summaries),"country-topic placements"),(sum(r["rawCandidates"] for r in summaries),"governed contributions"),(sum(r["localizedRecords"] for r in summaries),"localized catalog records")])+'</div><p class="small">Country-topic placements are summed country inventories, not globally unique identities. Counts are derived from the governed ledger and catalog source files; supplied dashboard values remain available in reconciliation reports.</p><div class="links"><a href="dashboard.csv" download>Download dashboard CSV</a><a href="candidate-ledger.json" download>Combined governed ledger</a><a href="cross-country-equivalence.json" download>Cross-country equivalence</a><a href="identity-reconciliation.json" download>Identity reconciliation</a></div><div class="country-grid">'
    for row in summaries:
        body+='<section class="country-card"><p class="eyebrow">'+e(row["country"])+' · '+e(" / ".join(row["languages"]))+'</p><h2 style="margin:0"><a href="countries/'+row["country"]+'/index.html">'+e(row["name"])+'</a></h2><div class="meta"><div><strong>'+str(row["finalSelectableTopics"])+'</strong><span>Topics</span></div><div><strong>'+str(row["rawCandidates"])+'</strong><span>contributions</span></div><div><strong>'+str(row["sourcesIdentified"])+'</strong><span>sources</span></div></div><p class="small">Technical: '+e(row["technicalQualification"])+'<br>Native review: '+e(row["nativeEditorialQualification"])+'<br>Publication: candidate</p></section>'
    body+='</div><h2>Qualification dashboard</h2><div class="table-wrap"><table><thead><tr><th>Country</th><th>Sources</th><th>Contributions</th><th>Topics</th><th>Localized</th><th>Rejected / Deferred / Related</th><th>Technical</th><th>Native review</th></tr></thead><tbody>'
    for row in summaries:
        body+='<tr><td><a href="countries/'+row["country"]+'/index.html">'+e(row["name"])+'</a></td><td>'+str(row["sourcesIdentified"])+'</td><td>'+str(row["rawCandidates"])+'</td><td>'+str(row["finalSelectableTopics"])+'</td><td>'+str(row["localizedRecords"])+'</td><td>'+str(row["rejectedCandidates"])+' / '+str(row["deferredCandidates"])+' / '+str(row["relatedCandidates"])+'</td><td>'+e(row["technicalQualification"])+'</td><td>'+e(row["nativeEditorialQualification"])+'</td></tr>'
    body+='</tbody></table></div><h2>How to review</h2><p>Open a country to search original native and English concepts, inspect canonical decisions and follow the recorded sources. Download its native-review worksheet to record a real reviewer, date and decisions. The source register distinguishes source inventory from the material actually examined; a small examined sample does not establish nationwide prevalence.</p><p>REUSE, ALIAS and PLACEMENT preserve canonical identities. NEW means governed regional identity, not automatic global distribution. RELATED, DEFER and REJECT remain visible for review and are not silently promoted to selectable Topics.</p><footer>Offline package · Pinned MASTER '+e(ledger.get("masterRevision"))+' · Deterministic reports generated from recorded release data. No network dependencies are required to read or search this archive.</footer>'
    (reports/"index.html").write_text(document("OZ-CATALOG-003 · Country catalog candidates",body),encoding="utf-8")
    for co,record in country_records.items():
        folder=record["folder"]
        provenance={"country":co,"generator":"catalogs/programs/OZ-CATALOG-003/generate_reports.py",
                    "generatorSha256":hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
                    "catalogSource":record["sourceFile"],"inputSha256":dict(sorted(hashes.items())),
                    "generatedFiles":{}}
        for path in sorted(folder.iterdir()):
            if path.is_file() and path.name!="report-manifest.json":
                provenance["generatedFiles"][path.name]=hashlib.sha256(path.read_bytes()).hexdigest()
        write_json(folder/"report-manifest.json",provenance)
    changed=[name for name,digest in hashes.items() if hashlib.sha256((repo/name).read_bytes()).hexdigest()!=digest]
    print(json.dumps({"countries":len(summaries),"governedContributions":sum(r["rawCandidates"] for r in summaries),
        "selectableCountryTopics":sum(r["finalSelectableTopics"] for r in summaries),
        "technicalSummaryPresent":technical is not None,"consistencyWarnings":warnings,
        "inputsChangedDuringGeneration":changed},ensure_ascii=False,indent=2))
    if changed:raise SystemExit("Inputs changed during generation; rerun after source freeze.")

if __name__=="__main__": main()

