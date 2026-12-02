import copy
import hashlib
import io
import json
from pathlib import Path
import stat
import sys
import unittest
import warnings
import zipfile

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
import check_catalog as c


class CatalogTests(unittest.TestCase):
    def setUp(self):
        self.row = dict(id='fixture-theme', version='1.0.0', themeApi=1,
                        coreTag='v1.1.0', sourceRevision='a'*40,
                        archiveSha256='b'*64, license='MIT', locales=['en', 'ar'], rtl=True, status='candidate')
        self.manifest = dict(id='fixture-theme', version='1.0.0', themeApi=1, name='Fixture only',
                             localization=dict(supportsLocales=['en', 'ar'], rtl=True))
        self.entries = [('theme.json', json.dumps(self.manifest)), ('templates/home.liquid','<main>Home</main>'),
                        ('templates/post.liquid','<article>Post</article>'), ('templates/page.liquid','<main>Page</main>'),
                        ('locales/en.json','{"title":"Title"}'), ('locales/ar.json','{"title":"العنوان"}')]

    def archive(self, entries=None):
        out = io.BytesIO()
        with warnings.catch_warnings(), zipfile.ZipFile(out, 'w') as z:
            warnings.simplefilter('ignore', UserWarning)
            for name, content in self.entries if entries is None else entries:
                z.writestr(name, content)
        data = out.getvalue()
        self.row['archiveSha256'] = hashlib.sha256(data).hexdigest()
        return data

    def reject(self, entries, message):
        with self.assertRaisesRegex(ValueError, message):
            c.screen(self.archive(entries), self.row)

    def test_catalog_reference_only(self):
        data = c.catalog(c.parse((c.ROOT/'catalog/themes.json').read_bytes()))
        self.assertTrue(all(row['status'] == 'candidate' for row in data['candidates']))
        self.assertTrue(all(row['status'] == 'upstream-reference-only' for row in data['referenceArtifacts']))

    def test_valid_catalog_candidate(self):
        data = dict(schemaVersion=1, referenceArtifacts=[], candidates=[self.row])
        self.assertEqual(c.catalog(data), data)

    def test_duplicate_catalog_identity(self):
        with self.assertRaisesRegex(ValueError, 'Duplicate candidate'):
            c.catalog(dict(schemaVersion=1, referenceArtifacts=[], candidates=[self.row, copy.deepcopy(self.row)]))

    def test_unapproved_only(self):
        self.row['status'] = 'certified'
        with self.assertRaisesRegex(ValueError, 'unapproved'):
            c.candidate(self.row)

    def test_duplicate_json_fields(self):
        with self.assertRaisesRegex(ValueError, 'Duplicate JSON'):
            c.parse(b'{"schemaVersion":1,"schemaVersion":2}')

    def test_localization_duplicates(self):
        self.row['locales'] = ['en-US', 'en-us']
        with self.assertRaisesRegex(ValueError, 'Duplicate locale'):
            c.candidate(self.row)

    def test_structural_pass_is_not_certification(self):
        data = self.archive()
        result = c.screen(data, self.row)
        self.assertEqual(result['result'], 'structural-screen-only')
        self.assertFalse(result['certified'])

    def test_digest_mismatch(self):
        data = self.archive()
        with self.assertRaisesRegex(ValueError, 'digest mismatch'):
            c.screen(data + b'x', self.row)

    def test_traversal_and_absolute_path(self):
        for name in ('../outside.css', '/outside.css', 'assets\\outside.css', 'C:/outside.css', 'assets/./x.css'):
            with self.subTest(name=name):
                self.reject(self.entries + [(name, 'x')], 'Unsafe archive path')

    def test_case_and_duplicate_entries(self):
        for name in ('theme.json', 'Theme.json'):
            self.reject(self.entries + [(name, '{}')], 'Duplicate or case-colliding')

    def test_symlink(self):
        info = zipfile.ZipInfo('assets/link.css')
        info.create_system = 3
        info.external_attr = (stat.S_IFLNK | 0o777) << 16
        self.reject(self.entries + [(info, 'target')], 'Non-regular')

    def test_javascript_rejected(self):
        for name in ('assets/theme.js', 'assets/theme.mjs', 'secret.env', 'server.php'):
            self.reject(self.entries + [(name, 'x')], 'Unsupported presentation')

    def test_file_directory_conflict(self):
        self.reject(self.entries + [('assets.txt','x'), ('assets.txt/image.png','x')], 'File/directory conflict')

    def test_required_templates(self):
        self.reject([e for e in self.entries if e[0] != 'templates/page.liquid'], 'Missing required')

    def test_missing_locale(self):
        self.reject([e for e in self.entries if e[0] != 'locales/ar.json'], 'Claimed locale file missing')

    def test_wrong_manifest_identity(self):
        self.manifest['version'] = '2.0.0'
        self.reject([('theme.json', json.dumps(self.manifest)), *self.entries[1:]], 'Manifest identity')

    def test_wrong_rtl_claim(self):
        self.manifest['localization']['rtl'] = False
        self.reject([('theme.json', json.dumps(self.manifest)), *self.entries[1:]], 'Localization claims mismatch')

    def test_missing_preview(self):
        self.manifest['previewImage'] = 'preview.webp'
        self.reject([('theme.json', json.dumps(self.manifest)), *self.entries[1:]], 'Invalid preview')

    def test_metadata_bound(self):
        self.reject([('theme.json', 'x'*(1024*1024+1)), *self.entries[1:]], 'Metadata size limit')

    def test_entry_count_limit(self):
        self.reject(self.entries + [(f'assets/{i}.css','x') for i in range(c.MAX_ENTRIES)], 'Archive entry limit')

    def test_case_colliding_implicit_directories(self):
        self.reject(self.entries + [('assets/a.css','x'), ('Assets/b.css','x')], 'Case-colliding directory')

    def test_nonstandard_json(self):
        with self.assertRaisesRegex(ValueError, 'Non-standard JSON'):
            c.parse(b'{"x":NaN}')

    def test_archive_expansion(self):
        info = zipfile.ZipInfo('assets/large.css')
        info.compress_type = zipfile.ZIP_DEFLATED
        self.reject(self.entries + [(info, 'x'*2000000)], 'Archive expansion limit')

    def test_no_wrapped_catalog_package(self):
        self.reject([('wrapper/'+name, value) for name, value in self.entries], 'Root theme.json')


if __name__ == '__main__':
    unittest.main()
