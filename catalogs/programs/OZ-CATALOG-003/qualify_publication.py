#!/usr/bin/env python3
"""Exercise unchanged WWW catalog intake on the actual candidate publication."""
import hashlib
import json
from pathlib import Path
import shutil
import sys
import tempfile


def main(candidate, baseline, www, report_path):
    sys.path.insert(0, str(www / 'tools'))
    from catalog_publication import validate_publication, stage_catalogs
    candidate = candidate.resolve()
    baseline = baseline.resolve()
    result = {'status': 'RUNNING', 'scope': 'Existing WWW catalog validation and staging; no deployment.', 'checks': []}
    try:
        try:
            validate_publication(candidate)
        except ValueError as exc:
            assert 'explicit' in str(exc)
        else:
            raise AssertionError('Candidate was accepted without explicit opt-in')
        result['checks'].append('candidate-requires-explicit-opt-in')
        inspected = validate_publication(candidate, allow_candidates=True)
        before = json.loads((baseline / 'public/catalogs/catalogs.json').read_text())
        after = json.loads((candidate / 'public/catalogs/catalogs.json').read_text())
        previous_entries = {x['id']: x for x in before['catalogs']}
        current_entries = {x['id']: x for x in after['catalogs']}
        assert previous_entries.keys() <= current_entries.keys()
        for cid, entry in previous_entries.items():
            if entry.get('scope') == 'global':
                assert current_entries[cid] == entry
        result['checks'].append('previous-registry-identities-and-global-entries-preserved')
        preserved = []
        for path in sorted((baseline / 'public/catalogs').rglob('*')):
            if not path.is_file():
                continue
            relative = path.relative_to(baseline / 'public')
            if any(part in relative.as_posix() for part in ('/objects/', '/manifests/', '/releases/')):
                assert (candidate / 'public' / relative).read_bytes() == path.read_bytes(), str(relative)
                preserved.append(relative.as_posix())
        result['preservedImmutableFiles'] = preserved
        with tempfile.TemporaryDirectory() as directory:
            target = Path(directory)
            shutil.copytree(baseline / 'public', target, dirs_exist_ok=True)
            sentinels = {'index.html': b'existing website', 'app/index.html': b'existing client',
                         'app/catalog/bootstrap/pinned.json.gz': b'prior client data',
                         'geo/releases/pinned/data.json': b'independent geography'}
            for name, raw in sentinels.items():
                path = target / name
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_bytes(raw)
            stage_catalogs(target, candidate, allow_candidates=True)
            for name, raw in sentinels.items():
                assert (target / name).read_bytes() == raw
            for record in inspected['receipt']['files']:
                assert (target / record['path']).read_bytes() == (candidate / 'public' / record['path']).read_bytes()
            result['checks'].append('catalog-only-stage-preserves-website-client-geography-and-legacy-bytes')
        with tempfile.TemporaryDirectory() as directory:
            target = Path(directory)
            row = next(x for x in inspected['receipt']['files'] if '/objects/' in x['path'])
            path = target / row['path']
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(b'conflicting immutable bytes')
            registry = target / 'catalogs/catalogs.json'
            registry.write_bytes(b'previous registry')
            try:
                stage_catalogs(target, candidate, allow_candidates=True)
            except ValueError as exc:
                assert 'immutable' in str(exc)
            else:
                raise AssertionError('Immutable collision accepted')
            assert registry.read_bytes() == b'previous registry'
            result['checks'].append('immutable-collision-rejects-before-registry-move')
        result.update(status='PASS', currentCatalogs=len(current_entries),
                      publicFiles=inspected['receipt']['fileCount'],
                      publicationSha256=hashlib.sha256((candidate / 'PUBLICATION.json').read_bytes()).hexdigest())
    except Exception as exc:
        result.update(status='FAIL', error=f'{type(exc).__name__}: {exc}')
        raise
    finally:
        report_path.parent.mkdir(parents=True, exist_ok=True)
        report_path.write_text(json.dumps(result, indent=2) + '\n')
        print(json.dumps(result, indent=2))


if __name__ == '__main__':
    if len(sys.argv) != 5:
        raise SystemExit('Usage: qualify_publication.py CANDIDATE BASELINE WWW REPORT')
    main(*(Path(arg) for arg in sys.argv[1:]))
