// Native-browser acceptance against an unmodified pinned OZ Client checkout.
// Usage: node qualify_browser.mjs PUBLIC CLIENT_ROOT REPORT
import assert from 'node:assert/strict';
import { createServer } from 'node:http';
import { readFile, writeFile, stat, mkdir } from 'node:fs/promises';
import { resolve, extname, dirname } from 'node:path';
import { stripTypeScriptTypes, createRequire } from 'node:module';
const [publicArg, clientArg, reportArg] = process.argv.slice(2);
assert.ok(publicArg && clientArg && reportArg, 'PUBLIC CLIENT_ROOT REPORT are required');
const publicRoot=resolve(publicArg), clientRoot=resolve(clientArg);
const require=createRequire(import.meta.url);
const html=`<!doctype html><meta charset="utf-8"><title>OZ Catalog qualification</title>
<main>Catalog engine acceptance harness</main><script type="module">
import {CatalogEngine,catalogPersistence} from '/client/src/catalog/registry-engine.js';
import {IndexedFixtureStore} from '/client/src/catalog/store.js';
import {validateGraph} from '/client/src/navigator/graph.ts';
window.createFixture=async(name,locale='en')=>{
 const store=await new IndexedFixtureStore(name).open();
 const storage=catalogPersistence(store);
 const engine=new CatalogEngine({storage,origin:location.origin,locale,validateGraph,
  // Match registry-runtime.js: asynchronous preference edits must be serialized.
  lock:(name,action)=>navigator.locks.request(name,action)});
 return {engine,store,storage};
};
window.harnessReady=true;
</script>`;
const server=createServer(async(req,res)=>{
 try{
  const pathname=new URL(req.url,'http://local').pathname;
  if(pathname==='/'){res.writeHead(200,{'Content-Type':'text/html; charset=utf-8'});res.end(html);return;}
  const isClient=pathname.startsWith('/client/');
  const root=isClient?clientRoot:publicRoot;
  let path=resolve(root,'.'+(isClient?pathname.slice(7):pathname));
  if(!path.startsWith(root+'/'))throw Error('path');
  try{await stat(path);}catch{
   if(!extname(path)){try{await stat(path+'.js');path+='.js';}catch{path+='.ts';}}
  }
  let raw=await readFile(path);
  if(path.endsWith('.ts'))raw=stripTypeScriptTypes(raw.toString(),{mode:'transform'});
  res.writeHead(200,{'Content-Type':/\.(js|ts)$/.test(path)?'text/javascript; charset=utf-8':path.endsWith('.gz')?'application/gzip':'application/json; charset=utf-8'});
  res.end(raw);
 }catch(e){res.writeHead(404);res.end('Resource unavailable');}
});
let browser;
const report={status:'RUNNING',clientRevision:'ab26e9db9a3cdcc16591e5715adbd573418967ee',
 phase:'inputs',browserTestsStarted:false,browserExecutable:process.env.OZ_CHROMIUM_PATH||'playwright-default',
 scope:'Native fetch, gzip streaming, WebCrypto verification and actual IndexedDB persistence using unchanged catalog modules. No live broker, full HUD or real JOIN transaction is exercised.',countries:[]};
try{
 const registry=JSON.parse(await readFile(resolve(publicRoot,'catalogs/catalogs.json')));
 report.phase='playwright-module';
 const {chromium}=require(process.env.CODEX_PRIMARY_RUNTIME_NODE_MODULES
  ? resolve(process.env.CODEX_PRIMARY_RUNTIME_NODE_MODULES,'playwright') : 'playwright');
 report.phase='local-server';
 await new Promise((resolve,reject)=>{
  server.once('error',reject);
  server.listen(0,'127.0.0.1',()=>{server.off('error',reject);resolve();});
 });
 const origin='http://127.0.0.1:'+server.address().port;
 report.phase='browser-launch';
 browser=await chromium.launch({headless:true,args:['--no-sandbox'],
  ...(process.env.OZ_CHROMIUM_PATH?{executablePath:process.env.OZ_CHROMIUM_PATH}:{})});
 report.browser=browser.version();
 report.phase='browser-tests';report.browserTestsStarted=true;
 for(const entry of registry.catalogs.filter(e=>e.type==='regional')){
  const context=await browser.newContext();
  const page=await context.newPage();
  const errors=[];page.on('pageerror',e=>errors.push(e.message));
  await page.goto(origin);await page.waitForFunction(()=>window.harnessReady);
  const native=entry.languages.find(l=>l!=='en');
  const first=await page.evaluate(async({entry,native})=>{
   const fixture=await window.createFixture('oz-003-'+entry.countries[0],native);
   window.fixture=fixture;
   await fixture.storage.put('joined-topics:qualification-sentinel',{ids:['unchanged-joined-topic'],participating:true});
   const engine=fixture.engine;
   await engine.setCountry(entry.countries[0]);await engine.setPersona('persona-'+entry.countries[0]);
   const regional=engine.activeRecords().filter(r=>r.entry.type==='regional');
   const selected=engine.selectedRecord(entry);
   if(!selected)throw Error('Regional acquisition did not activate '+entry.id+': '+JSON.stringify({
    country:engine.country,locale:engine.locale,state:engine.state,registryError:engine.registryError,
    selections:engine.preferences.selections,catalogStates:Object.fromEntries(engine.states),
    activeCatalogIds:engine.activeRecords().map(record=>record.entry.id),
    installed: [...engine.records.values()].map(record=>({id:record.entry.id,locale:record.locale,hash:record.hash}))
   }));
   const before=engine.graph.concepts.map(c=>c.conceptId);
   await engine.setEnabled(entry.id,false);
   await engine.setEnabled('oz.catalog.navigator.mainstream',false);
   return {regional:regional.map(r=>r.entry.id),locale:selected.locale,
    selectedBefore:selected.payload.selectableTopicIds.length,
    allOff:engine.graph.selectableTopicIds.length,
    metadataRetained:before.every(id=>engine.graph.concepts.some(c=>c.conceptId===id)),
    unrelatedState:await fixture.storage.get('joined-topics:qualification-sentinel')};
  },{entry,native});
  assert.deepEqual(first.regional,[entry.id]);assert.equal(first.locale,native);
  assert.equal(first.allOff,0);assert.equal(first.metadataRetained,true);
  assert.deepEqual(first.unrelatedState,{ids:['unchanged-joined-topic'],participating:true});
  // A new document reloads the persisted database, then starts without network.
  await page.reload();await page.waitForFunction(()=>window.harnessReady);
  await context.setOffline(true);
  const restart=await page.evaluate(async({entry,native})=>{
   const f=await window.createFixture('oz-003-'+entry.countries[0],native);
   await f.engine.setCountry('US');await f.engine.setPersona('persona-'+entry.countries[0]);
   const off=f.engine.graph.selectableTopicIds.length;
   await f.engine.setEnabled(entry.id,true);
   return {off,reactivated:f.engine.graph.selectableTopicIds.length,
           unrelatedState:await f.storage.get('joined-topics:qualification-sentinel')};
  },{entry,native});
  assert.equal(restart.off,0);assert.equal(restart.reactivated,first.selectedBefore);
  assert.deepEqual(restart.unrelatedState,first.unrelatedState);assert.deepEqual(errors,[]);
  report.countries.push({country:entry.countries[0],locale:native,selectableTopics:first.selectedBefore,
   nativeFetchAndVerification:'PASS',geoCountrySelection:'PASS',indexedDbRestart:'PASS',
   explicitOffAfterTravel:'PASS',offlineReactivation:'PASS',metadataRetention:'PASS',unrelatedParticipationSentinel:'UNCHANGED'});
  await context.close();
 }
 report.status='PASS';report.phase='complete';
}catch(e){
 const blocked=['playwright-module','local-server','browser-launch'].includes(report.phase);
 report.status=blocked?'BLOCKED_ENVIRONMENT':'FAIL';report.error=e.stack||String(e);
 process.exitCode=blocked?2:1;
}
finally{
 try{if(browser)await browser.close();}catch(e){
  report.cleanupError=e.stack||String(e);
  if(report.status==='PASS'){report.status='FAIL';report.phase='cleanup';process.exitCode=1;}
 }
 if(server.listening)await new Promise(r=>server.close(r));
 await mkdir(dirname(resolve(reportArg)),{recursive:true});
 await writeFile(reportArg,JSON.stringify(report,null,2)+'\n');
 console.log(JSON.stringify(report,null,2));
}
