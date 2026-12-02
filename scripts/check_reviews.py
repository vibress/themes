#!/usr/bin/env python3
"""Lint editorial review records; never grant certification or publication."""
import json
import sys

import check_catalog as c

GATES = ('source-rights', 'runtime-validation', 'localization', 'rendering',
         'accessibility', 'seo-performance', 'lifecycle', 'isolation')
IDENTITY = ('id', 'version', 'coreTag', 'sourceRevision', 'archiveSha256')


def nonempty(value):
    return isinstance(value, str) and 0 < len(value.strip()) <= 1000 and value == value.strip()


def lint(data, catalog):
    c.require(isinstance(data, dict) and set(data) == {'schemaVersion', 'reviews'} and
              type(data['schemaVersion']) is int and data['schemaVersion'] == 1 and
              isinstance(data['reviews'], list), 'Invalid review ledger')
    candidates = {(r['id'], r['version']): r for r in c.catalog(catalog)['candidates']}
    seen = set()
    for row in data['reviews']:
        c.require(isinstance(row, dict) and set(row) == set(IDENTITY) | {'coreRevision', 'gates', 'status'}, 'Invalid review fields')
        c.require(all(isinstance(row[k], str) for k in IDENTITY), 'Invalid review identity')
        key = (row['id'], row['version'])
        candidate = candidates.get(key)
        c.require(candidate is not None and all(row[k] == candidate[k] for k in IDENTITY), 'Review does not match candidate')
        c.require(c.matches(c.REV, row['coreRevision']) and row['status'] == 'review-only', 'Invalid Core revision or review status')
        identity = (*key, row['coreRevision'])
        c.require(identity not in seen, 'Duplicate review')
        seen.add(identity)
        gates = row['gates']
        c.require(isinstance(gates, dict) and set(gates) == set(GATES), 'Incomplete review gates')
        for gate in gates.values():
            c.require(isinstance(gate, dict) and set(gate) == {'result', 'evidence'}, 'Invalid gate fields')
            result, evidence = gate['result'], gate['evidence']
            c.require(result in ('not-run', 'reported-pass', 'reported-fail') and isinstance(evidence, list) and len(evidence) <= 20, 'Invalid gate result')
            c.require(bool(evidence) == (result != 'not-run'), 'Executed gates require evidence; not-run gates must be empty')
            for item in evidence:
                c.require(isinstance(item, dict) and set(item) == {'description', 'sha256'} and
                          nonempty(item['description']) and c.matches(c.SHA, item['sha256']), 'Invalid evidence reference')
    return {'reviews': len(data['reviews']), 'certified': 0}


def main():
    try:
        catalog = c.parse(c.read_file(c.ROOT / 'catalog/themes.json', 1024 * 1024))
        reviews = c.parse(c.read_file(c.ROOT / 'catalog/reviews.json', 1024 * 1024))
        print(json.dumps(lint(reviews, catalog)))
    except (ValueError, OSError, UnicodeError) as error:
        print(f'Theme review check failed: {error}', file=sys.stderr)
        return 1
    return 0


if __name__ == '__main__':
    sys.exit(main())
