import unittest

from tools import preview, release


class PreviewTests(unittest.TestCase):
    def setUp(self):
        self.stats = release.read(release.ROOT / 'metadata/summary.json')
        self.review = release.read(release.ROOT / 'metadata/review_summary.json')

    def test_offline_preview(self):
        data = preview.render(self.stats, self.review)
        self.assertEqual(data, preview.OUT.read_bytes())
        for marker in (b'https:', b'http:', b'<script', b' src=', b' href=', b'.sol'):
            self.assertNotIn(marker, data.lower())

    def test_counts_only(self):
        self.stats['baseline'] = '<script>'
        with self.assertRaises(ValueError):
            preview.render(self.stats, self.review)

    def test_draft_notice(self):
        self.stats['formally_confirmed'] = 1
        with self.assertRaises(ValueError):
            preview.render(self.stats, self.review)
