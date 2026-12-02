import copy
import unittest

import test_catalog as fixtures
import check_reviews as r


class ReviewTests(unittest.TestCase):
    def setUp(self):
        fixture = fixtures.CatalogTests()
        fixture.setUp()
        self.catalog = dict(schemaVersion=1, referenceArtifacts=[], candidates=[fixture.row])
        self.row = {k: fixture.row[k] for k in r.IDENTITY}
        self.row.update(coreRevision='c'*40, status='review-only',
                        gates={k: {'result': 'not-run', 'evidence': []} for k in r.GATES})
        self.data = dict(schemaVersion=1, reviews=[self.row])

    def reject(self, message):
        with self.assertRaisesRegex(ValueError, message):
            r.lint(self.data, self.catalog)

    def test_empty_ledger(self):
        self.assertEqual(r.lint(dict(schemaVersion=1, reviews=[]), self.catalog), {'reviews': 0, 'certified': 0})

    def test_matching_review(self):
        self.assertEqual(r.lint(self.data, self.catalog), {'reviews': 1, 'certified': 0})

    def test_stale_archive_or_source(self):
        for field in ('archiveSha256', 'sourceRevision', 'coreTag'):
            with self.subTest(field=field):
                original = self.row[field]
                self.row[field] = 'different'
                self.reject('does not match candidate')
                self.row[field] = original

    def test_unknown_candidate(self):
        self.catalog['candidates'] = []
        self.reject('does not match candidate')

    def test_duplicate_review(self):
        self.data['reviews'].append(copy.deepcopy(self.row))
        self.reject('Duplicate review')

    def test_incomplete_gates(self):
        del self.row['gates']['isolation']
        self.reject('Incomplete review gates')

    def test_invalid_core_revision(self):
        self.row['coreRevision'] = 'main'
        self.reject('Invalid Core revision')

    def test_no_certification_status(self):
        self.row['status'] = 'certified'
        self.reject('review status')

    def test_reported_pass_requires_evidence(self):
        self.row['gates']['rendering']['result'] = 'reported-pass'
        self.reject('Executed gates require evidence')

    def test_bad_evidence(self):
        self.row['gates']['rendering'] = {'result': 'reported-fail', 'evidence': [{'description': 'QA log', 'sha256': 'bad'}]}
        self.reject('Invalid evidence reference')

    def test_all_reported_passes_still_not_certification(self):
        for gate in self.row['gates'].values():
            gate.update(result='reported-pass', evidence=[{'description': 'Unverified fixture report', 'sha256': 'd'*64}])
        self.assertEqual(r.lint(self.data, self.catalog), {'reviews': 1, 'certified': 0})

    def test_not_run_with_evidence_rejected(self):
        self.row['gates']['rendering']['evidence'] = [{'description': 'Log', 'sha256': 'd'*64}]
        self.reject('not-run gates must be empty')


if __name__ == '__main__':
    unittest.main()
