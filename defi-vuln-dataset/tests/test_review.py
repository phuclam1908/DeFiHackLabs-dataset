import unittest
from unittest.mock import patch
from tempfile import TemporaryDirectory
from pathlib import Path

from tools import review


class ReviewTests(unittest.TestCase):
    def test_pass_preserves_other_gaps(self):
        gaps = ['no_saved_compile_pass', 'other']
        self.assertEqual(review.remaining(gaps, True), ['other'])
        self.assertEqual(review.remaining(gaps, False), gaps)

    def test_conflict_needs_both_records(self):
        row = dict(sample_id='a', category='new', statements=[dict(category='old')],
                   scope='single_contract')
        for prior, static in [('unexpected', 'new'), ('old', 'unexpected')]:
            with self.subTest(prior=prior, static=static), self.assertRaises(ValueError):
                review.reconcile([row], {'a': dict(prior_categories=[prior])},
                                 {'a': dict(category=static)})

    def test_snapshot_queue(self):
        rows = review.base.read(review.base.CAT)['records']
        inputs = review.base.read(review.OUT / review.INPUT)['records']
        static = review.base.read(review.ROOT / 'labels/01_verified_static.json')['entries']
        queue, conflicts = review.reconcile(rows, inputs, review.base.keyed(static, 'sample_id'))
        self.assertEqual(len(review.base.keyed(queue, 'sample_id')), 95)
        self.assertEqual(len(conflicts), 9)
        changed = [q for q in queue if q['reassess_after_compile']]
        self.assertEqual(len(changed), 34)
        self.assertTrue(all('unresolved_source_claim' in q['remaining_gaps'] for q in changed))
        self.assertTrue(all(q['status'] == 'pending' for q in queue))

    def test_metadata_decisions(self):
        rows = review.base.read(review.base.CAT)['records']
        inputs = review.base.read(review.OUT / review.INPUT)['records']
        entries = review.base.read(review.ROOT / 'labels/01_verified_static.json')['entries']
        static = review.base.keyed(entries, 'sample_id')
        result = review.enrich(rows, inputs, static)
        self.assertEqual(len(result), 265)
        overrides = [r for r in result if r['category_status'] == 'reviewed_override']
        self.assertEqual(len(overrides), 9)
        for r in overrides:
            self.assertEqual(r['round1_category'], r['category'])
            self.assertNotEqual(r['prior_category'], r['category'])
            self.assertEqual(r['formally_confirmed'], 'False')
        missing = [r for r in result if not r['category']]
        self.assertEqual(len(missing), 101)
        self.assertEqual(sum(bool(r['notion_type_raw']) for r in missing), 68)
        self.assertEqual(sum(r['conflicting_link_candidate'] for r in result), 1)
        inputs[overrides[0]['sample_id']]['round1_category'] = 'changed'
        with self.assertRaises(ValueError):
            review.enrich(rows, inputs, static)

    def test_archive_metadata_no_promotion(self):
        rows = review.base.read(review.base.CAT)['records']
        inputs = review.base.read(review.OUT / review.INPUT)['records']
        entries = review.base.read(review.ROOT / 'labels/01_verified_static.json')['entries']
        static = review.base.keyed(entries, 'sample_id')
        result = review.enrich(rows, inputs, static)
        missing = [r for r in result if not r['category']]
        self.assertEqual(len(missing), 101)
        self.assertTrue(all(r['bundle_categories'] != '[]' for r in missing))
        self.assertEqual(sum(r['notion_category_codes'] != '[]' for r in missing), 67)
        self.assertEqual(sum(r['v2_statement_entries'] > 0 and r['static_ready'] == 'False'
                             for r in result), 50)
        self.assertEqual(sum(r['v2_function_entries'] for r in result), 209)
        self.assertEqual(sum(r['v2_statement_entries'] for r in result), 328)
        inputs[missing[0]['sample_id']]['bundle_label_verified'] = True
        with self.assertRaises(ValueError):
            review.enrich(rows, inputs, static)

    def test_only_predefined_tags(self):
        table = {'Alpha': 'a', 'Beta': 'b'}
        self.assertEqual(review.notion_codes('Beta, Alpha, Alpha, other', table), ['a', 'b'])
        self.assertEqual(review.notion_codes('unknown', table), [])
        self.assertEqual(review.notion_codes(None, table), [])

    def test_coverage_partition(self):
        rows = review.base.read(review.base.CAT)['records']
        groups = review.coverage(rows)
        self.assertEqual([g['ids'] for g in groups], [101, 9, 4, 50, 101])
        self.assertEqual([g['baseline'] for g in groups], [21, 6, 1, 5, 0])
        for g in groups:
            self.assertEqual(g['ids'], g['single'] + g['multi'] + g['unresolved'])
        for key in ('baseline', 'compile_pass', 'formally_confirmed', 'notion_url'):
            self.assertEqual(sum(g[key] for g in groups), sum(bool(r[key]) for r in rows))
        with self.assertRaises(ValueError):
            review.coverage(rows + rows[:1])

    def test_source_integrity(self):
        with TemporaryDirectory() as tmp, patch.object(review, 'ROOT', Path(tmp)):
            root = Path(tmp)
            (root / 'csv').mkdir()
            (root / 'csv/index_all.csv').write_text('sample_id,original_source_files\na,1\n')
            (root / 'meta.json').write_bytes(review.base.encode(dict(
                sample_id='a', original_source_files_copied=1, original_verified_source_files=1)))
            (root / 'compiler.json').write_text('{}')
            (root / 'source').mkdir()
            file = root / 'source/a.sol'
            file.write_bytes(b'first')
            rows = [dict(sample_id='a', path='labeled/a.sol', original_available=True)]
            first = review.inventory(rows)[0]
            file.write_bytes(b'second')
            self.assertNotEqual(first['source_tree_sha256'],
                                review.inventory(rows)[0]['source_tree_sha256'])
            file.unlink()
            with self.assertRaises(ValueError):
                review.inventory(rows)
