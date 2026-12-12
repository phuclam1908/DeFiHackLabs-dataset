import unittest
from itertools import combinations

from tools import splits as s


class SplitTests(unittest.TestCase):
    def test_complete_partition(self):
        ids = {r['sample_id'] for r in s.base.read(s.base.CAT)['records']}
        parts = [(s.OUT / (part + '.txt')).read_text().splitlines() for part in s.PARTS]
        self.assertEqual(list(map(len, parts)), [212, 27, 26])
        combined = sum(parts, [])
        self.assertEqual(set(combined), ids)
        self.assertEqual(len(combined), len(ids))
        rows = s.base.keyed(s.base.table(s.OUT / 'assignments.csv'), 'sample_id')
        self.assertEqual(ids, rows.keys())
        for part, members in zip(s.PARTS, parts):
            self.assertEqual(set(members), {k for k, v in rows.items() if v['partition'] == part})
        self.assertEqual(s.allocate({sid: rows[sid]['family_id'] for sid in reversed(rows)}),
                         {sid: r['partition'] for sid, r in rows.items()})

    def test_threshold_and_short_files(self):
        self.assertTrue(s.near(set(range(65)), set(range(100))))
        self.assertFalse(s.near(set(range(64)), set(range(100))))
        self.assertEqual(s.fingerprint(b' a   b\r\n\nc'), s.fingerprint(b'a b\nc\n'))
        with self.assertRaises(ValueError):
            s.fingerprint(b' \t\n')

    def test_transitive_and_cross_address(self):
        rows = {i: dict(case_id=i, group_id=i, sha256=i, source_tree_sha256=i,
                        project=i, address=i, source_address=i, notion_url='') for i in 'abcd'}
        rows['b']['case_id'] = 'a'
        rows['b']['source_address'] = 'C'
        family, links = s.families(rows, {i: {i} for i in rows})
        self.assertEqual(family['a'], family['c'])
        self.assertNotEqual(family['a'], family['d'])
        with self.assertRaises(ValueError):
            s.audit(rows, dict(a='train', b='train', c='test', d='validation'), family, links)

    def test_cross_partition_similarity(self):
        # Independent comparison uses literal windows, without the generator's digests.
        rows = s.base.keyed(s.base.table(s.ROOT / 'metadata/contracts.csv'), 'sample_id')
        parts = s.base.keyed(s.base.table(s.OUT / 'assignments.csv'), 'sample_id')
        windows = {}
        for sid, row in rows.items():
            data = (s.ROOT / row['path']).read_bytes()
            lines = tuple(tuple(line.split()) for line in data.splitlines() if line.strip())
            windows[sid] = {lines[i:i+5] for i in range(max(1, len(lines)-4))}
        for i, j in combinations(rows, 2):
            if parts[i]['partition'] == parts[j]['partition']:
                continue
            for field in ('case_id', 'group_id', 'sha256'):
                self.assertNotEqual(rows[i][field], rows[j][field])
            a, b = windows[i], windows[j]
            if min(len(a), len(b)) * 100 >= max(len(a), len(b)) * 65:
                n = len(a.intersection(b))
                self.assertLess(n * 100, 65 * (len(a) + len(b) - n))

    def test_saved_files(self):
        outputs, _ = s.build()
        for name, data in outputs.items():
            self.assertEqual((s.OUT / name).read_bytes(), data, name)
