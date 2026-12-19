#!/usr/bin/env python3
"""Check the proposed 20-role projection against a pinned WWW compact table."""

import argparse
import json
from pathlib import Path

from build_role_hints_002 import ROLE_IDS
from extend_role_hints import BASE, OUTPUT, read
from manufacture_role_hints import require


def mask(hints, bits):
    return sum(1 << bits[role] for role in hints if role in bits)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('website_core', type=Path)
    args = parser.parse_args()
    core = read(args.website_core)
    require(core['schema'] == 'oz.homepage-machine.topics/1', 'Unexpected WWW compact schema')
    legacy_bits = {role: bit for bit, role in enumerate(core['roles'])}
    require(len(legacy_bits) == 6 and tuple(legacy_bits) == ROLE_IDS[:6], 'Unexpected legacy roles')
    # Keep old roles in bits 0–5 and flags in 6–7. Proposed role bits begin at 8.
    full_bits = {role: bit + (2 if bit >= 6 else 0) for bit, role in enumerate(ROLE_IDS)}
    before = {row['id']: row.get('roleHints', []) for row in read(BASE)}
    after = {row['id']: row.get('roleHints', []) for row in read(OUTPUT / 'decisions.json')}
    seen = set()
    changed = 0
    for identifier, _level, packed in core['topics']:
        require(identifier in before and identifier in after and identifier not in seen,
                f'Missing or duplicate Website ID: {identifier}')
        seen.add(identifier)
        require(packed & 63 == mask(before[identifier], legacy_bits), f'Baseline role bits differ: {identifier}')
        prospective = (packed & 192) | mask(after[identifier], full_bits)
        require(prospective & 192 == packed & 192, f'Eligibility flags changed: {identifier}')
        require(prospective & 63 == mask(after[identifier], legacy_bits),
                f'Legacy role positions changed: {identifier}')
        roundtrip = {role for role, bit in full_bits.items() if prospective & (1 << bit)}
        require(roundtrip == set(after[identifier]), f'Role projection lost information: {identifier}')
        changed += before[identifier] != after[identifier]
    print(json.dumps({'status': 'PASS', 'topics': len(seen), 'changedTopics': changed,
                      'adultFlagBit': 6, 'mainstreamFlagBit': 7, 'roleBits': full_bits}, indent=2))


if __name__ == '__main__':
    main()
