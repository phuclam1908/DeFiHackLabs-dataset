import io
import json
import unittest
from zipfile import ZipFile

from tools import package_preview as package


class ArchiveTests(unittest.TestCase):
    def test_reproducible_and_complete(self):
        members = package.payload()
        data = package.archive(members)
        self.assertEqual(data, package.archive(dict(reversed(list(members.items())))))
        with ZipFile(io.BytesIO(data)) as archive:
            self.assertIsNone(archive.testzip())
            self.assertEqual(sorted(archive.namelist()), sorted([*package.CONTENTS, 'SHA256SUMS']))
            self.assertEqual(archive.read('SHA256SUMS'), package.LOCK.read_bytes())
            for name, expected in members.items():
                self.assertEqual(archive.read(name), expected)
            info = json.loads(archive.read('statistics.json'))
            self.assertEqual(info['counts']['ids'], 265)
            self.assertEqual(info['counts']['formally_confirmed'], 0)
            self.assertEqual(sum(p['ids'] for p in info['draft_partitions'].values()), 265)

    def test_no_extra_files(self):
        for name in ('metadata/contracts.csv', '../hidden', 'source.sol'):
            with self.subTest(name=name), self.assertRaises(ValueError):
                package.archive({**package.payload(), name: b'private'})

    def test_reject_content_change(self):
        for content in (b'\nnew paragraph', b'0x' + b'a'*40, b'<script>', b'/home/example'):
            members = package.payload()
            members['DATASET_CARD.md'] += content
            with self.subTest(content=content), self.assertRaises(ValueError):
                package.archive(members)
