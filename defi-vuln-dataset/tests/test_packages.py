import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from tools import build_receipt, release, restore_packages, review


class PackageTests(unittest.TestCase):
    def test_recovered_inventory(self):
        index = release.keyed(release.table(release.ROOT / 'csv/index_all.csv'), 'sample_id')
        packages = release.restored_packages(index)
        self.assertEqual(sum(len(p['files']) for p in packages.values()), 85)
        with patch.object(release, 'read', return_value={'packages': packages}):
            next(iter(packages.values()))['files'].clear()
            with self.assertRaises(ValueError):
                release.restored_packages(index)

    def test_path_escape(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            (root / 'link').symlink_to(root.parent)
            for name in ('../a.sol', 'link/a.sol', '/a.sol', 'a.txt', 'nested/../a.sol'):
                with self.subTest(name=name), self.assertRaises(ValueError):
                    restore_packages.child(root, name)

    def test_receipt(self):
        data = build_receipt.verify()
        self.assertEqual(data['implementation_units'], 119)
        self.assertEqual(data['flat_pass'], 264)
        self.assertEqual(data['any_layout_pass'], 265)
        with self.assertRaises(ValueError):
            build_receipt.verify(write=True)
        with self.assertRaises(ValueError):
            build_receipt.verify(build_receipt.REPORT)

    def test_original_and_flat_separate(self):
        records = release.table(release.ROOT / 'metadata/contracts_enriched.csv')
        self.assertTrue(all(r['original_available'] == 'True' for r in records))
        self.assertEqual([(r['project'], r['build_layout']) for r in records
                          if r['compile_pass'] == 'False'], [('Premia', 'implementation')])
        self.assertEqual(sum(r['build_layout'] == 'labeled' for r in records), 264)

    def test_unmarked_text_hints_are_not_declarations(self):
        for text, hint in [('MIT License. Permission is hereby granted', 'mit_grant_text'),
                           ('original credit under MIT license', 'credit_reference'),
                           ('SPDX-Licence-Identifier: MIT', 'nonstandard_marker'),
                           ('no declaration', 'no_pattern_match')]:
            row = review.license_row('a', 'source', 'a.sol', text.encode())
            self.assertEqual(row['marker_status'], 'missing')
            self.assertEqual(row['notice_hint'], hint)
            self.assertEqual(row['declarations'], '[]')
            self.assertEqual(row['redistribution'], 'pending_review')

    def test_mixed_bundle_retains_all_markers(self):
        files = [review.license_row('x', kind, name, text.encode()) for kind, name, text in (
            ('labeled', 'flat', 'SPDX-License-Identifier: MIT'),
            ('source', 'first', 'SPDX-License-Identifier: MIT'),
            ('source', 'second', 'SPDX-License-Identifier: UNLICENSED'),
            ('source', 'third', 'MIT License'))]
        bundle = dict(sample_id='x', packaged_files=3, explorer_license='MIT',
                      implementation_license='')
        result, = review.package_notices(files, [bundle])
        self.assertEqual(result['source_tag_count'], 2)
        self.assertEqual(result['missing_markers'], 1)
        self.assertEqual(result['restricted_or_unknown'], 1)
        self.assertIn('layout_difference', result['review_items'])
        self.assertEqual(result['redistribution'], 'pending_review')
        with self.assertRaises(ValueError):
            review.package_notices(files[:-1], [bundle])

    def test_spdx_is_not_a_license_grant(self):
        for tag, status in [('Unlicense', 'present'), ('UNLICENSED', 'explicit_restriction_or_unknown'),
                            ('MIT', 'present'), ('', 'missing')]:
            record = review.license_row('a', 'source', 'a.sol',
                                        ('// SPDX-License-Identifier: ' + tag).encode())
            self.assertEqual(record['marker_status'], status)
            self.assertEqual(record['redistribution'], 'pending_review')
