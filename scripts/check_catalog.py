#!/usr/bin/env python3
"""Editorial catalog lint and non-extracting ZIP screening; not Core certification."""
import argparse
import hashlib
import io
import json
import os
from pathlib import Path, PurePosixPath
import re
import stat
import sys
import zipfile

ROOT = Path(__file__).resolve().parents[1]
MAX_ZIP = 20 * 1024 * 1024
MAX_FILE = 10 * 1024 * 1024
MAX_TOTAL = 100 * 1024 * 1024
MAX_ENTRIES = 500
MAX_RATIO = 20
VERSION = re.compile(r'(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)', re.ASCII)
IDENT = re.compile(r'[a-z0-9]+(?:-[a-z0-9]+)*', re.ASCII)
SHA = re.compile(r'[0-9a-f]{64}', re.ASCII)
REV = re.compile(r'[0-9a-f]{40}', re.ASCII)
LOCALE = re.compile(r'[a-z]{2,3}(?:-[A-Za-z0-9]{2,8})*', re.ASCII)
ASSET = re.compile(r'[a-zA-Z0-9][a-zA-Z0-9._-]*\.zip', re.ASCII)
EXTENSIONS = {'.liquid', '.html', '.css', '.json', '.svg', '.png', '.jpg', '.jpeg', '.webp', '.gif', '.woff', '.woff2', '.ttf', '.eot', '.ico', '.txt', '.md'}
FIELDS = {'id', 'version', 'themeApi', 'coreTag', 'sourceRevision', 'archiveSha256', 'license', 'locales', 'rtl', 'status'}


def require(ok, message):
    if not ok:
        raise ValueError(message)


def matches(pattern, value):
    return isinstance(value, str) and len(value) <= 255 and pattern.fullmatch(value) is not None


def tag(value):
    return isinstance(value, str) and (value == 'main' or (value.startswith('v') and matches(VERSION, value[1:])))


def unique(pairs):
    obj = {}
    for key, value in pairs:
        require(key not in obj, 'Duplicate JSON key')
        obj[key] = value
    return obj


def invalid_constant(value):
    raise ValueError('Non-standard JSON constant')


def parse(data):
    return json.loads(data.decode('utf-8'), object_pairs_hook=unique, parse_constant=invalid_constant)


def read_file(path, limit):
    fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
    with os.fdopen(fd, 'rb') as stream:
        require(stat.S_ISREG(os.fstat(stream.fileno()).st_mode), 'Expected a regular file')
        data = stream.read(limit + 1)
    require(0 < len(data) <= limit, 'Empty or oversized input')
    return data


def candidate(row):
    require(isinstance(row, dict) and set(row) == FIELDS, 'Invalid candidate fields')
    require(matches(IDENT, row['id']) and matches(VERSION, row['version']), 'Invalid theme identity')
    require(type(row['themeApi']) is int and row['themeApi'] == 1 and tag(row['coreTag']), 'Unsupported catalog contract')
    require(matches(REV, row['sourceRevision']) and matches(SHA, row['archiveSha256']), 'Missing source revision or archive digest')
    require(isinstance(row['license'], str) and 0 < len(row['license'].strip()) <= 100 and row['license'] == row['license'].strip(), 'License declaration required')
    locales = row['locales']
    require(isinstance(locales, list) and 0 < len(locales) <= 50 and all(matches(LOCALE, x) for x in locales), 'Invalid locale declarations')
    require(len({x.casefold() for x in locales}) == len(locales), 'Duplicate locale declarations')
    require(type(row['rtl']) is bool and row['status'] == 'candidate', 'Only unapproved candidates are supported')


def catalog(data):
    require(isinstance(data, dict) and set(data) == {'schemaVersion', 'referenceArtifacts', 'candidates'}, 'Invalid catalog fields')
    require(type(data['schemaVersion']) is int and data['schemaVersion'] == 1, 'Unsupported catalog schema')
    require(isinstance(data['referenceArtifacts'], list) and isinstance(data['candidates'], list), 'Invalid catalog lists')
    seen = set()
    for row in data['referenceArtifacts']:
        require(isinstance(row, dict) and set(row) == {'coreTag', 'asset', 'sha256', 'sizeBytes', 'status'}, 'Invalid reference fields')
        require(tag(row['coreTag']) and matches(ASSET, row['asset']) and matches(SHA, row['sha256']), 'Invalid upstream reference')
        require(type(row['sizeBytes']) is int and 0 < row['sizeBytes'] <= MAX_ZIP and row['status'] == 'upstream-reference-only', 'Invalid reference status or size')
        key = (row['coreTag'], row['asset'])
        require(key not in seen, 'Duplicate reference')
        seen.add(key)
    seen.clear()
    for row in data['candidates']:
        candidate(row)
        key = (row['id'], row['version'])
        require(key not in seen, 'Duplicate candidate identity')
        seen.add(key)
    return data


def path_ok(name):
    parts = name.split('/')
    return (0 < len(name) <= 255 and all(p and p != '.' and not p.startswith('.') for p in parts)
            and '..' not in name and not any(c in name for c in '\\:')
            and not any(ord(c) < 32 or ord(c) == 127 for c in name))


def screen(data, row):
    """Check catalog admission metadata and archive structure only; never extract."""
    candidate(row)
    require(0 < len(data) <= MAX_ZIP, 'Archive size limit')
    require(hashlib.sha256(data).hexdigest() == row['archiveSha256'], 'Archive digest mismatch')
    require(data.startswith(b'PK\x03\x04'), 'Expected ZIP archive')
    with zipfile.ZipFile(io.BytesIO(data)) as archive:
        entries = archive.infolist()
        require(0 < len(entries) <= MAX_ENTRIES, 'Archive entry limit')
        seen = set()
        files = {}
        directories = set()
        total = 0
        for info in entries:
            name = info.filename[:-1] if info.is_dir() else info.filename
            require(info.orig_filename == info.filename and path_ok(name), 'Unsafe archive path')
            key = name.casefold()
            require(key not in seen, 'Duplicate or case-colliding entry')
            seen.add(key)
            kind = stat.S_IFMT(info.external_attr >> 16) if info.create_system == 3 else 0
            require(not info.flag_bits & 1 and info.compress_type in (zipfile.ZIP_STORED, zipfile.ZIP_DEFLATED), 'Unsupported ZIP encoding')
            if info.is_dir():
                require(kind in (0, stat.S_IFDIR) and info.file_size == 0, 'Invalid directory entry')
                directories.add(name)
                continue
            require(kind in (0, stat.S_IFREG), 'Non-regular archive entry')
            require(PurePosixPath(name).suffix.lower() in EXTENSIONS or name in {'LICENSE', 'NOTICE'}, 'Unsupported presentation file type')
            require(0 <= info.file_size <= MAX_FILE, 'Archive member size limit')
            total += info.file_size
            require(total <= MAX_TOTAL and total <= len(data) * MAX_RATIO, 'Archive expansion limit')
            files[name] = info
        # Reject file/directory conflicts, including implicit parent directories.
        file_keys = {name.casefold() for name in files}
        implicit_dirs = {}
        for name in (*files, *directories):
            parents = list(PurePosixPath(name).parents)
            if name in directories:
                parents.append(PurePosixPath(name))
            for parent in parents:
                key = str(parent).casefold()
                require(key not in file_keys, 'File/directory conflict')
                require(implicit_dirs.setdefault(key, str(parent)) == str(parent), 'Case-colliding directory')
        require('theme.json' in files, 'Root theme.json required by catalog convention')
        for names in (('templates/home.liquid', 'templates/index.liquid'), ('templates/post.liquid',), ('templates/page.liquid',)):
            require(any(name in files and files[name].file_size > 0 for name in names), 'Missing required Liquid template')
        def metadata(name):
            info = files[name]
            require(0 < info.file_size <= 1024 * 1024, 'Metadata size limit')
            with archive.open(info) as stream:
                content = stream.read(1024 * 1024 + 1)
            require(len(content) == info.file_size, 'Metadata size mismatch')
            result = parse(content)
            require(isinstance(result, dict), 'Expected metadata object')
            return result
        manifest = metadata('theme.json')
        require(manifest.get('id') == row['id'] and manifest.get('version') == row['version'] and type(manifest.get('themeApi')) is int and manifest['themeApi'] == 1, 'Manifest identity mismatch')
        require(isinstance(manifest.get('name'), str) and manifest['name'].strip(), 'Theme name required')
        localization = manifest.get('localization')
        require(isinstance(localization, dict) and isinstance(localization.get('supportsLocales'), list) and all(matches(LOCALE, x) for x in localization['supportsLocales']), 'Missing locale declarations')
        require(sorted(localization['supportsLocales']) == sorted(row['locales']) and localization.get('rtl') is row['rtl'], 'Localization claims mismatch')
        for locale in row['locales']:
            name = f'locales/{locale}.json'
            require(name in files, 'Claimed locale file missing')
            require(metadata(name), 'Empty locale dictionary')
        if 'previewImage' in manifest:
            preview = manifest['previewImage']
            require(isinstance(preview, str) and preview in files and PurePosixPath(preview).suffix.lower() in {'.png', '.jpg', '.jpeg', '.webp'}, 'Invalid preview reference')
    return {'id': row['id'], 'version': row['version'], 'result': 'structural-screen-only', 'certified': False}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--catalog', type=Path, default=ROOT / 'catalog/themes.json')
    commands = parser.add_subparsers(dest='command', required=True)
    commands.add_parser('lint')
    check = commands.add_parser('screen')
    check.add_argument('--id', required=True)
    check.add_argument('--version', required=True)
    check.add_argument('--archive', required=True, type=Path)
    args = parser.parse_args()
    try:
        data = catalog(parse(read_file(args.catalog, 1024 * 1024)))
        if args.command == 'lint':
            print(json.dumps({'references': len(data['referenceArtifacts']), 'candidates': len(data['candidates']), 'certified': 0}))
        else:
            rows = [r for r in data['candidates'] if (r['id'], r['version']) == (args.id, args.version)]
            require(len(rows) == 1, 'Unknown candidate identity')
            print(json.dumps(screen(read_file(args.archive, MAX_ZIP), rows[0])))
    except (ValueError, OSError, UnicodeError, RuntimeError, zipfile.BadZipFile, NotImplementedError) as error:
        print(f'Theme catalog check failed: {error}', file=sys.stderr)
        return 1
    return 0


if __name__ == '__main__':
    sys.exit(main())
