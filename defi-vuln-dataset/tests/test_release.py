import csv
import io
import unittest

from tools import release


class CatalogTests(unittest.TestCase):
    def setUp(self):
        self.doc = release.read(release.CAT)
        self.rows = self.doc['records']

    def test_reproducible(self):
        release.validate(self.doc)
        files, _ = release.export(self.doc)
        for name, content in files.items():
            self.assertEqual((release.ROOT/name).read_bytes(), content, name)

    def test_duplicate_id(self):
        self.rows[0]['sample_id'] = self.rows[1]['sample_id']
        with self.assertRaisesRegex(ValueError, 'Duplicate'):
            release.validate(self.doc)

    def test_compile_drift(self):
        r = self.rows[0]
        r['compile_pass'] = not r['compile_pass']
        with self.assertRaises(ValueError):
            release.validate(self.doc)

    def test_scope_promotion(self):
        next(r for r in self.rows if r['scope'] == 'unresolved')['scope'] = 'single_contract'
        with self.assertRaises(ValueError):
            release.validate(self.doc)

    def test_wrong_pointer(self):
        next(r for r in self.rows if r['statements'])['label_refs']['05'] = 'other'
        with self.assertRaisesRegex(ValueError, 'Broken label'):
            release.validate(self.doc)

    def test_transitive_group(self):
        a, b, c = self.rows[:3]
        b['case_id'] = a['case_id']
        c['sha256'] = b['sha256']
        files, _ = release.export(self.doc)
        rows = list(csv.DictReader(io.StringIO(files['metadata/contracts.csv'].decode())))
        self.assertEqual(len({r['group_id'] for r in rows[:3]}), 1)
