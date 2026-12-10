# Browser qualification fixture: missing preference serialization

**Status:** harness correction applied; native-browser retest pending.

## Observed failure

[CI run 48627660909](https://github.com/ulaf/oz-www/actions/runs/48627660909) reached Chromium 151. Its browser report completed Argentina (66 selectable Topics, Spanish) and Brazil (66, Brazilian Portuguese), then failed during the next country, Colombia. The fixture attempted to read `selected.locale` when `engine.selectedRecord(entry)` had returned `undefined`. The report contained the resulting TypeError, rather than the engine's acquisition diagnostics.

The `selectedRecord(entry)` call has the correct API shape. The pinned engine returns the active record for the supplied entry, including `locale` and `payload`, or returns no record when that catalog is not active. The error therefore did not establish a locale-resource or catalog-data defect.

## Concrete fixture mismatch

The production Client at revision `ab26e9db9a3cdcc16591e5715adbd573418967ee` supplies this adapter when constructing its engine:

```javascript
lock: (name, action) => navigator.locks.request(name, action)
```

The qualification fixture had omitted it. The engine's fallback invokes the action without mutual exclusion. Meanwhile, `acquireEnabled()` starts enabled catalog acquisitions concurrently, and `editPreferences()` performs an asynchronous read, modifies the preferences, then writes them. The fixture consequently allowed overlapping activation updates to read the same earlier preferences and overwrite one another.

Primary code evidence: [production construction](https://github.com/ulaf/oz-client/blob/ab26e9db9a3cdcc16591e5715adbd573418967ee/src/catalog/registry-runtime.js), [engine locking and acquisition](https://github.com/ulaf/oz-client/blob/ab26e9db9a3cdcc16591e5715adbd573418967ee/src/catalog/registry-engine.js), and the [existing engine test fixture](https://github.com/ulaf/oz-client/blob/ab26e9db9a3cdcc16591e5715adbd573418967ee/tests/catalog-registry-002.test.mjs), which also supplies a lock provider.

## Focused reproduction

A Node scheduling probe imported the unchanged pinned `CatalogEngine`. Its asynchronous storage fixture deliberately allowed two preference reads to overlap. Concurrent `editPreferences()` calls enabled a MAINSTREAM selection and a regional selection.

| Lock behavior | MAINSTREAM enabled afterward | Regional enabled afterward |
|---|---|---|
| Engine's omitted-lock fallback | No | Yes |
| Serialized per-key lock provider | Yes | Yes |

Assertions confirmed both results. This demonstrates a lost update under the omitted-lock fixture. Different completion order can lose the regional activation instead. It is consistent with the intermittent CI failure, although the earlier report lacks the engine state needed to prove that it was the sole cause of that particular failure. This probe used asynchronous simulated storage; it is not a native-browser PASS.

## Correction and adjacent checks

`catalogs/programs/OZ-CATALOG-003/qualify_browser.mjs` now supplies the exact production Web Locks adapter. Its shared fixture constructor covers both initial acquisition and the offline restart. The fixture also checks for a missing selected record before dereferencing it and includes country, locale, engine state, registry error, preference selections, catalog states, active IDs and installed-record identities in the error.

The existing acquisition calls already await their work; adding sleeps or retries would not repair the missing mutual exclusion. Country database names are distinct, and each country uses a fresh browser context. The offline restart intentionally reuses that country's database.

No Client code, taxonomy source, decisions, payloads or manifests were changed. Existing browser assertions remain in place. A new browser run must confirm the correction against the real IndexedDB and network scheduling.

## Completed retest

The full publication CI run [48631138626](https://github.com/ulaf/oz-www/actions/runs/48631138626) passed with all twelve native Chromium cases. The pinned Client and catalog resources remained unchanged. Exact browser report SHA-256: `090eaab4bf33bb0f4997638b5e3de062609a5fd0df831ee4ae4145f0d3996853`. The missing production lock adapter was corrected in taxonomy commit `c6e42264302870476aa2acfbd8a5981bb747cebb`.
