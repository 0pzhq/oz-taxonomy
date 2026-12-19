#!/usr/bin/env python3
"""Materialize the 002 candidate against the currently indexed 001 catalog bytes."""

import argparse
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
from urllib.parse import urlsplit

from extend_role_hints import BASE, OUTPUT, ROOT, read, write
from manufacture_role_hints import (
    PAYLOAD_SCHEMA, SOURCE_MASTER_SHA256, deterministic_gzip, enrich, require,
    sha256, write_immutable,
)
from validate_role_hints import APPENDED_HINT, ROLES, validate

RELEASE = 'OZ-ROLE-HINTS-002'
RELEASES = {'MASTER': 'OZ-MASTER-ROLES-002', 'MAINSTREAM': 'OZ-MAINSTREAM-005'}
ROLE_IDS = (*ROLES, 'enjoying', 'disliking')
MAX_HINTS = 8


def artifact_source(url):
    parsed = urlsplit(url)
    prefix = '/0pzhq/oz-taxonomy/main/'
    require(parsed.netloc == 'raw.githubusercontent.com' and parsed.path.startswith(prefix),
            f'Unexpected source URL: {url}')
    path = ROOT / parsed.path.removeprefix(prefix)
    require(path.is_relative_to(ROOT / 'releases/OZ-ROLE-HINTS-001'), f'Unexpected source: {path}')
    return path


def editions(output, baseline_dir, previous, decisions):
    baselines = {'schema': 'oz.role-hints.baselines.v1', 'sourceMasterSha256': SOURCE_MASTER_SHA256,
                 'catalogs': {}}
    manifest = {'schema': 'oz.role-hints.release.v1', 'release': RELEASE,
                'payloadSchema': PAYLOAD_SCHEMA, 'sourceMasterSha256': SOURCE_MASTER_SHA256,
                'mappingSha256': sha256((OUTPUT / 'decisions.json').read_bytes()), 'catalogs': {}}
    pins = {}
    for catalog, name in (('MASTER', 'master-index.json'), ('MAINSTREAM', 'index.json')):
        index = read(ROOT / name)
        require(index['distributionRevision'] == 'OZ-ROLE-HINTS-001', 'Candidate build requires 001 indexes')
        directory = catalog.lower()
        published = {}
        manifest['catalogs'][catalog] = {'release': RELEASES[catalog], 'catalogId': index['catalogId'],
                                        'locales': published}
        baselines['catalogs'][catalog] = {}
        for locale, source in index['locales'].items():
            source_path = artifact_source(source['url'])
            raw = source_path.read_bytes()
            require((len(raw), sha256(raw)) == (source['bytes'], source['sha256']),
                    f'{catalog}/{locale}: published input checksum mismatch')
            baseline, stripped_count = APPENDED_HINT.subn(b'', raw)
            # Re-inserting the prior canonical decisions must reconstruct the
            # exact published bytes before any new decisions are inserted.
            require(stripped_count and enrich(baseline, previous) == raw,
                    f'{catalog}/{locale}: prior decisions do not reconstruct the published payload')
            data = enrich(baseline, decisions)
            packed = deterministic_gzip(data)
            digest = sha256(data)
            full = f'{directory}/full/{locale}.{digest}.json'
            gzip = f'{directory}/bootstrap/{locale}.{digest}.json.gz'
            baseline_name = f'{directory}/{locale}.json'
            write_immutable(baseline_dir / baseline_name, baseline)
            write_immutable(output / full, data)
            write_immutable(output / gzip, packed)
            stripped_digest = sha256(baseline)
            original = {'path': baseline_name, 'sourceUrl': source['url'], 'sha256': stripped_digest,
                        'bytes': len(baseline)}
            if locale == 'en':
                pins[catalog] = (len(baseline), stripped_digest)
            baselines['catalogs'][catalog][locale] = original
            published[locale] = {
                'fullFile': full, 'fullBytes': len(data), 'fullSha256': digest,
                'bootstrapFile': gzip, 'bootstrapBytes': len(packed), 'bootstrapSha256': sha256(packed),
                'sourceSha256': stripped_digest, 'sourceBytes': len(baseline), 'sourceUrl': source['url'],
                'priorPayloadSha256': source['sha256'],
            }
    write(output / 'MANIFEST.json', manifest)
    baseline_path = baseline_dir / 'manifest.json'
    write(baseline_path, baselines)
    return manifest, baseline_path, pins


def write_indexes(output, manifest, report, raw_base):
    nested_base = '../' if raw_base == './' else raw_base
    bundle = {'schema': 'oz.catalog.role-hints.bundle-index.v1', 'release': RELEASE,
              'catalogs': {}, 'manifestUrl': raw_base + 'MANIFEST.json',
              'mappingSha256': manifest['mappingSha256'],
              'validationUrl': raw_base + 'reports/validation.json'}
    for catalog, previous_index in (('MASTER', 'master-index.json'), ('MAINSTREAM', 'index.json')):
        index = read(ROOT / previous_index)
        directory = catalog.lower()
        index.update(release=RELEASES[catalog], distributionRevision=RELEASE, status='CANDIDATE',
                     releaseManifest=nested_base + 'MANIFEST.json',
                     validationReport=nested_base + 'reports/validation.json')
        index['qualification'] = {'structuralValidation': report['status'],
                                  'roleHintSemanticReview': 'PATH_FAMILIES_AND_EXPLICIT_OVERRIDES'}
        index['roleHints'].update(maximumLength=MAX_HINTS, mappingSha256=manifest['mappingSha256'],
                                  mappingUrl=nested_base + 'decisions.json')
        for locale, entry in manifest['catalogs'][catalog]['locales'].items():
            index['locales'][locale].update(url=nested_base + entry['fullFile'],
                                            bytes=entry['fullBytes'], sha256=entry['fullSha256'],
                                            gzipUrl=nested_base + entry['bootstrapFile'],
                                            gzipBytes=entry['bootstrapBytes'],
                                            gzipSha256=entry['bootstrapSha256'])
        write(output / directory / 'index.json', index)
        bundle['catalogs'][catalog] = {'release': index['release'],
                                        'indexUrl': raw_base + directory + '/index.json'}
    write(output / 'index.json', bundle)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output', type=Path)
    parser.add_argument('--raw-base', default='./', help='URL prefix of a future staged artifact directory')
    args = parser.parse_args()
    require(args.raw_base.endswith('/'), '--raw-base must end in /')
    output = args.output.resolve()
    output.mkdir(parents=True, exist_ok=True)
    previous = {row['id']: row for row in read(BASE)}
    candidate_rows = read(OUTPUT / 'decisions.json')
    decisions = {row['id']: row for row in candidate_rows}
    require(len(decisions) == len(candidate_rows) and decisions.keys() == previous.keys(),
            'Canonical decisions must have identical unique IDs')
    for key, old in previous.items():
        hints = old.get('roleHints')
        if hints is None:
            require(decisions[key] == old, f'Prior skip changed for {key}')
        else:
            require(decisions[key]['roleHints'][:len(hints)] == hints, f'Prior role order changed for {key}')
    with TemporaryDirectory(prefix='oz-role-hints-baseline-') as work:
        manifest, baseline_manifest, pins = editions(output, Path(work), previous, decisions)
        validation = validate(SimpleNamespace(baseline_manifest=baseline_manifest, release_dir=output,
                                              decisions=OUTPUT / 'decisions.json'),
                              release=RELEASE, catalog_releases=RELEASES, english_pins=pins,
                              allowed_roles=ROLE_IDS, max_hints=MAX_HINTS, reference_prefix=True)
    reports = output / 'reports'
    reports.mkdir(exist_ok=True)
    write(reports / 'validation.json', validation)
    print(validation['status'], 'editions:', len(validation['files']), 'errors:', validation['errorCount'])
    require(validation['status'] == 'PASS', f'Validation failed, see {reports / "validation.json"}')
    write_indexes(output, manifest, validation, args.raw_base)
    write_immutable(output / 'decisions.json', (OUTPUT / 'decisions.json').read_bytes())


if __name__ == '__main__':
    main()
