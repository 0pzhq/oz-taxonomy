// Qualify real candidate bytes with the existing Client catalog implementation.
// Usage: node --experimental-transform-types qualify_client.mjs PUBLIC CLIENT_ROOT REPORT
import assert from 'node:assert/strict';
import { readFile, writeFile, mkdir } from 'node:fs/promises';
import { resolve, dirname } from 'node:path';
import { pathToFileURL } from 'node:url';
import { gunzipSync } from 'node:zlib';
import { createHash } from 'node:crypto';

const [publicArg, clientArg, reportArg] = process.argv.slice(2);
if (!publicArg || !clientArg || !reportArg) throw Error('PUBLIC CLIENT_ROOT REPORT required');
const publicRoot = resolve(publicArg), clientRoot = resolve(clientArg);
const { CatalogEngine } = await import(pathToFileURL(resolve(clientRoot, 'src/catalog/registry-engine.js')));
const { NavigatorGraph, validateGraph } = await import(pathToFileURL(resolve(clientRoot, 'src/navigator/graph.ts')));
const { projectReview } = await import(pathToFileURL(resolve(clientRoot, 'src/catalog/expanded.js')));
const { composeCatalogs } = await import(pathToFileURL(resolve(clientRoot, 'src/catalog/composition.js')));
const registry = JSON.parse(await readFile(resolve(publicRoot, 'catalogs/catalogs.json')));
const origin = 'http://127.0.0.1:9898';
const bytes = new Map(), manifests = new Map(), payloads = new Map();
const hash = (b) => createHash('sha256').update(b).digest('hex');
const jsonBytes = (x) => Buffer.from(JSON.stringify(x));
for (const entry of registry.catalogs) {
  const raw = await readFile(resolve(publicRoot, '.' + entry.manifest.path));
  bytes.set(entry.manifest.path, raw);
  const manifest = JSON.parse(raw);
  manifests.set(entry.id, manifest);
  for (const [locale, resource] of Object.entries(manifest.locales)) {
    const path = resource.representations.gzip.path;
    const wire = await readFile(resolve(publicRoot, '.' + path));
    bytes.set(path, wire);
    payloads.set(entry.id + ':' + locale, JSON.parse(gunzipSync(wire)));
  }
}
const countries = registry.catalogs.filter((entry) => entry.type === 'regional');
const main = registry.catalogs.find((entry) => entry.type === 'mainstream');
const anything = registry.catalogs.find((entry) => entry.type === 'anything');
assert.equal(countries.length, 12);
assert.equal(registry.catalogs.length, 14);
const report = { status: 'RUNNING', clientRevision: 'ab26e9db9a3cdcc16591e5715adbd573418967ee',
  registryGeneration: registry.generation, countries: [], checks: [],
  scope: 'Unmodified catalog engine, integrity contract, graph projection, navigation and search; no broker or live participation test.' };
function fixture(localRegistry = registry) {
  const saved = new Map(), requests = [];
  const storage = {
    get: async (key) => structuredClone(saved.get(key)),
    put: async (key, value) => saved.set(key, structuredClone(value)),
    atomic: async (rows) => { for (const [key, value] of rows) saved.set(key, structuredClone(value)); },
    list: async (prefix) => [...saved].filter(([key]) => key.startsWith(prefix)).map(([, value]) => structuredClone(value)),
  };
  const f = { localRegistry: structuredClone(localRegistry), requests, saved, storage };
  f.fetcher = async (url) => {
    const path = new URL(url).pathname;
    requests.push(path);
    const raw = path === '/catalogs/catalogs.json' ? jsonBytes(f.localRegistry) : bytes.get(path);
    return raw ? new Response(raw) : new Response('Missing', { status: 404 });
  };
  f.engine = (options = {}) => new CatalogEngine({ storage, origin, fetcher: f.fetcher, validateGraph, ...options });
  return f;
}
for (const entry of countries) {
  let searched = 0, localized = 0;
  for (const locale of entry.languages) {
    const payload = payloads.get(entry.id + ':' + locale);
    const graph = projectReview(payload, locale);
    graph.selectableTopicIds = payload.selectableTopicIds;
    validateGraph(graph);
    const nav = new NavigatorGraph(graph);
    const selected = new Set(payload.selectableTopicIds);
    for (const row of payload.items.filter((row) => selected.has(row.id))) {
      assert.ok(nav.search(row.n).some((hit) => hit.concept.conceptId === row.id), entry.id + '/' + locale + ': label ' + row.n);
      localized++;
      for (const alias of (row.sourceAliases || []).filter((alias) => alias.source === entry.id && alias.language === locale)) {
        assert.ok(nav.search(alias.value).some((hit) => hit.concept.conceptId === row.id), entry.id + ': alias ' + alias.value);
        searched++;
      }
    }
  }
  const f = fixture(), engine = f.engine();
  await engine.setCountry(entry.countries[0]);
  await engine.setPersona('geo-' + entry.id);
  const expected = [...new Set([...payloads.get(main.id + ':en').selectableTopicIds,
    ...payloads.get(entry.id + ':en').selectableTopicIds])].sort();
  assert.deepEqual(engine.graph.selectableTopicIds, expected);
  const selectedRegional = engine.activeRecords().filter((record) => record.entry.type === 'regional');
  assert.deepEqual(selectedRegional.map((record) => record.entry.id), [entry.id]);
  assert.ok(!f.requests.some((path) => path.includes('/anything/')));
  const beforeOff = new Set(engine.graph.concepts.map((row) => row.conceptId));
  await engine.setEnabled(entry.id, false);
  await engine.setEnabled(main.id, false);
  assert.deepEqual(engine.graph.selectableTopicIds, []);
  assert.ok([...beforeOff].every((id) => engine.graph.concepts.some((row) => row.conceptId === id)));
  assert.equal(engine.graph.entrances.length, 0);
  await engine.setCountry('US');
  assert.deepEqual(engine.graph.selectableTopicIds, []);
  const offline = f.engine({ fetcher: async () => { throw Error('offline fixture'); } });
  await offline.setPersona('geo-' + entry.id);
  assert.deepEqual(offline.graph.selectableTopicIds, []);
  await engine.setEnabled(entry.id, true);
  assert.deepEqual(engine.graph.selectableTopicIds, payloads.get(entry.id + ':en').selectableTopicIds);
  const native = entry.languages.find((language) => language !== 'en');
  await engine.setLanguage(native);
  assert.equal(engine.selectedRecord(entry).locale, native);
  assert.equal(engine.graph.locale, native);
  const foreign = fixture(), manual = foreign.engine();
  await manual.setCountry('US');
  await manual.setPersona('manual-' + entry.id);
  assert.equal(manual.activeRecords().filter((record) => record.entry.type === 'regional').length, 0);
  await manual.setEnabled(entry.id, true);
  assert.deepEqual(manual.graph.selectableTopicIds, expected);
  report.countries.push({ country: entry.countries[0], catalogId: entry.id, release: entry.release,
    selectableTopics: payloads.get(entry.id + ':en').selectableTopicIds.length,
    localizedRecordsTested: localized, aliasesTested: searched, geoIp: 'PASS', manualOutsideCountry: 'PASS',
    allOffMetadataRetention: 'PASS', explicitOffAcrossTravelAndRestart: 'PASS', nativeAcquisition: 'PASS' });
}
// A single country can move forward while every other manifest stays pinned.
const f = fixture(), engine = f.engine();
await engine.setPersona('independent-update');
for (const entry of countries) await engine.setEnabled(entry.id, true);
const target = countries.find((entry) => entry.countries[0] === 'JP');
const oldRecords = new Map(engine.activeRecords().map((record) => [record.entry.id, record.entry.manifest.sha256]));
const manifest = structuredClone(manifests.get(target.id));
manifest.release += '-qualification-probe';
const raw = jsonBytes(manifest), digest = hash(raw);
const path = '/catalogs/countries/jp/releases/' + manifest.release + '/manifest.' + digest + '.json';
bytes.set(path, raw);
const next = f.localRegistry.catalogs.find((entry) => entry.id === target.id);
next.release = manifest.release;
next.manifest = { path, bytes: raw.length, sha256: digest };
f.localRegistry.generation++;
await engine.refresh();
assert.equal(engine.selectedRecord(next).entry.release, manifest.release);
for (const record of engine.activeRecords())
  if (record.entry.id !== target.id) assert.equal(record.entry.manifest.sha256, oldRecords.get(record.entry.id));
report.checks.push('One-country update leaves other active manifest identities unchanged');
const active = engine.activeRecords();
const combined = composeCatalogs(active, [], 'en');
validateGraph(combined);
assert.equal(combined.selectableTopicIds.length, new Set(combined.selectableTopicIds).size);
report.checks.push('Combined catalog composition deduplicates canonical identities');
for (const channel of ['extension', 'agent', 'chrome-store', 'google-play']) {
  const restricted = fixture().engine({ channel });
  await restricted.setPersona('restricted-' + channel);
  assert.deepEqual(restricted.entries().map((entry) => entry.id), [main.id]);
}
report.checks.push('Existing restricted-channel eligibility remains MAINSTREAM only');
report.status = 'PASS';
await mkdir(dirname(resolve(reportArg)), { recursive: true });
await writeFile(reportArg, JSON.stringify(report, null, 2) + '\n');
console.log(JSON.stringify(report, null, 2));
