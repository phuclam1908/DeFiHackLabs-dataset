import copy
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from _tools import clean_notion_marked as cleaner
from _tools import restore_notion_marked as restoration


class RestoredDatasetTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.inputs = cleaner.load(restoration.evidence(ROOT) / "inputs.json")
        cls.entries, cls.reports = cleaner.build(ROOT, cls.inputs)

    def test_counts_evidence_origins_and_fixed_version(self):
        self.assertEqual(len(self.entries), 69)
        self.assertEqual(sum(len({n for v in e["vulnerabilities"] for n in v["lines"]}) for e in self.entries), 91)
        restored = [r for r in self.reports if "original_name" in r]
        self.assertEqual(len(restored), 17)
        self.assertEqual(sum("replacement_metadata" in r for r in restored), 6)
        self.assertTrue(all(r["evidence_origin"] == "notion_with_external_correction" for r in restored))
        fixed = next(r for r in self.reports if r.get("disposition") == "excluded_fixed_version")
        self.assertEqual(fixed["address"].lower(), "0xb131c1cc89d209fb5c7250f68d31eff0fb5640d3")
        self.assertNotIn(fixed["name"], {e["name"] for e in self.entries + restoration.supplementary(self.reports)})

    def test_52_baseline_entries_are_preserved_exactly(self):
        baseline = cleaner.load(restoration.evidence(ROOT) / "strict_baseline_52.json")
        current = {e["name"]: e for e in self.entries}
        self.assertEqual(len(baseline), 52)
        self.assertTrue(all(current[e["name"]] == e for e in baseline))

    def test_replacements_have_correct_identity_version_source_and_raw_mapping(self):
        corrected = {r["project"]: r for r in self.reports if "replacement_metadata" in r}
        self.assertEqual(set(corrected), {"SafeMoon", "GoodDollar", "Uranium", "RL Token", "PancakeBunny", "Rari Capital"})
        self.assertEqual(corrected["Rari Capital"]["compiler"]["version"], "0.5.17")
        self.assertEqual(corrected["GoodDollar"]["compiler"]["runs"], 0)
        self.assertEqual(corrected["SafeMoon"]["compiler"]["runs"], 0)
        for report in corrected.values():
            self.assertIn(report["source_address"], report["name"])
            self.assertIn(report["source_address"], report["path"])
            self.assertIn(report["source_address"], report["source"])
            self.assertNotEqual(report["name"], report["original_name"])
            for marker in report["markers"]:
                match = marker["matches"][0]
                raw_lines = (ROOT / marker["raw_source_path"]).read_text().splitlines()
                flat_lines = (ROOT / "smartbugs_format" / report["path"]).read_text().splitlines()
                self.assertEqual(raw_lines[match["source_line"] - 1], marker["source_code"])
                self.assertEqual(flat_lines[marker["flatten_line"] - 1], marker["flatten_code"])

    def test_ambiguous_mixedswap_fragment_is_not_promoted(self):
        report = next(r for r in self.reports if r["project"] == "MixedSwapRouter")
        self.assertEqual(report["clean_lines"], [2474, 2620])
        self.assertEqual(report["unexported_markers"][0]["snippet_code"], "data.")
        self.assertEqual(len(report["unexported_markers"][0]["matches"]), 8)

    def test_poc_only_labels_do_not_become_notion_annotations(self):
        poc_reports = [r for r in self.reports if r["status"] == "poc_supported"]
        self.assertEqual({r["project"] for r in poc_reports}, {"BYToken", "BabyDogeCoin02"})
        main_names = {e["name"] for e in self.entries}
        for report in poc_reports:
            self.assertEqual(report["evidence_origin"], "poc_supported_statement")
            self.assertFalse(report["poc_replayed"])
            self.assertEqual(report["markers"], [])
            self.assertNotIn(report["name"], main_names)
        combined = cleaner.load(ROOT / "smartbugs_format" / restoration.COMBINED_GT)
        self.assertEqual(len(combined), 71)
        self.assertEqual({e["name"] for e in combined}, main_names | {r["name"] for r in poc_reports})
        restoration.check_supplements(ROOT, self.reports)

    def test_tampered_export_lines_or_target_cannot_validate(self):
        for key, value in [("source", "https://bscscan.com/address/0x" + "0" * 40 + "#code"),
                           ("path", "../outside.sol")]:
            changed = copy.deepcopy(self.entries)
            changed[-1][key] = value
            with self.subTest(key=key), self.assertRaisesRegex(ValueError, "differs from reviewed evidence"):
                cleaner.validate(ROOT, changed, self.reports)
        changed = copy.deepcopy(self.entries)
        changed[-1]["vulnerabilities"][0]["lines"] = [1]
        with self.assertRaisesRegex(ValueError, "differs from reviewed evidence"):
            cleaner.validate(ROOT, changed, self.reports)

    def test_replacement_source_change_is_rejected(self):
        replacement = next(r for r in self.reports if r["project"] == "SafeMoon")
        target_path = ROOT / "smartbugs_format" / replacement["path"]
        original_read = Path.read_text

        def changed_read(path, *args, **kwargs):
            text = original_read(path, *args, **kwargs)
            return text + "\n// tampered\n" if path == target_path else text

        with patch.object(Path, "read_text", changed_read):
            with self.assertRaisesRegex(ValueError, "flattened source differs"):
                cleaner.build(ROOT, self.inputs)

    def test_source_cache_tampering_is_rejected_and_build_is_offline(self):
        original_read = Path.read_bytes

        def changed_read(path, *args, **kwargs):
            value = original_read(path, *args, **kwargs)
            return value + b"x" if path.name == restoration.SOURCE_CACHE else value

        with patch.object(Path, "read_bytes", changed_read):
            with self.assertRaisesRegex(ValueError, "source cache hash mismatch"):
                cleaner.build(ROOT, self.inputs)
        with patch.object(restoration.verifier, "http_json", side_effect=AssertionError("Network must not be used")):
            entries, _ = cleaner.build(ROOT, self.inputs)
        self.assertEqual(entries, self.entries)

    def test_uranium_binding_rejects_a_different_compiled_runtime(self):
        # A successful compiler exit alone must never bind an unrelated Pair.
        output = {"contracts": {"UraniumPair.sol": {"UraniumPair": {
            "evm": {"deployedBytecode": {"object": "00"}}}}}}
        with patch.object(restoration.subprocess, "run") as run:
            import json
            run.return_value.stdout = json.dumps(output)
            with self.assertRaisesRegex(ValueError, "runtime does not match"):
                restoration.verify_uranium_runtime(ROOT, "/compiler/not-executed")


if __name__ == "__main__":
    unittest.main()
