"""Evaluation must never merge contracts that share a source filename."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import types
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "_tools"))
from evaluation_identity import Catalog, load_model_results
from evaluate_function import load_gt_ranges, tier2_rows


def entry(digit, name="token.sol", chain="bsc"):
    return {"name": name, "path": f"contracts/reentrancy/{chain}/0x{digit * 40}/{name}",
            "vulnerabilities": [{"category": "reentrancy", "lines": [5]}]}


def lossy_loader(directory, run=None):
    result = {}
    for path in Path(directory).rglob("*.json"):
        data = json.loads(path.read_text())
        if run is not None and data.get("run") != run:
            continue
        result[path.stem.lower()] = {"pred_lines_flat": data["lines"], "pred_types": {"reentrancy"}}
    return result


class IdentityTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.entries = [entry("1"), entry("2", "Token.sol")]
        self.catalog = Catalog(self.entries)

    def tearDown(self):
        self.tmp.cleanup()

    def write(self, relative, data):
        path = self.root / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(data))

    def test_gt_with_case_insensitive_duplicate_names_keeps_both(self):
        self.write("gt.json", self.entries)
        gt = load_gt_ranges(types.SimpleNamespace(normalize_type=lambda s: s), self.root / "gt.json")
        self.assertEqual(len(gt), 2)
        self.assertEqual(set(gt), set(self.catalog.entries))

    def test_same_address_on_different_chains_stays_distinct(self):
        self.assertEqual(len(Catalog([entry("1"), entry("1", chain="eth")]).entries), 2)

    def test_unique_legacy_basename_can_resolve_sol_json_result(self):
        catalog = Catalog([entry("1", "Unique.sol")])
        self.write("Unique.sol.json", {"lines": [5]})
        self.assertEqual(set(load_model_results(lossy_loader, self.root, catalog)), set(catalog.entries))

    def test_function_metrics_match_lines_to_the_correct_colliding_contract(self):
        self.entries[1]["vulnerabilities"][0]["lines"] = [20]
        self.write("gt.json", self.entries)
        ev = types.SimpleNamespace(normalize_type=lambda s: s, LINE_TOLERANCE=1,
                                   _summarise_tier2=lambda rows: {"recall": sum(r["tlr1"] for r in rows) / len(rows) if rows else 0})
        gt = load_gt_ranges(ev, self.root / "gt.json")
        # Both predictions point to line 5; this is right for only one contract.
        predictions = {identity: {"pred_lines_flat": [5], "pred_types": {"reentrancy"}} for identity in gt}
        rows = tier2_rows(ev, "synthetic", predictions, gt)
        self.assertEqual(rows[0]["recall"], 0.5)
        self.assertEqual(rows[0]["N_func"], "1.0000")

    def test_multi_record_json_cannot_be_collapsed_inside_decoder(self):
        self.write("token.json", [self.entries[0], self.entries[1]])
        with self.assertRaisesRegex(ValueError, "one contract per result file"):
            load_model_results(lambda *a, **kw: {"token": {}}, self.root, self.catalog)

    def test_repeated_identity_is_rejected_even_with_another_filename(self):
        with self.assertRaisesRegex(ValueError, "Duplicate GT identity"):
            Catalog([entry("1"), entry("1", "Other.sol")])

    def test_directory_identity_avoids_loader_overwrite_and_preserves_predictions(self):
        for digit, name in [("1", "token"), ("2", "Token")]:
            self.write(f"bsc/0x{digit*40}/{name}.json", {"lines": [5]})
        self.assertEqual(len(lossy_loader(self.root)), 1)
        result = load_model_results(lossy_loader, self.root, self.catalog)
        self.assertEqual(len(result), 2)
        self.assertEqual(set(result), set(self.catalog.entries))
        self.assertTrue(all(r["pred_lines_flat"] == [5] for r in result.values()))

    def test_payload_path_and_explicit_manifest_resolve_duplicate_names(self):
        self.write("first.json", {"contract_path": self.entries[0]["path"], "lines": [5]})
        self.write("second.json", {"lines": [9]})
        self.write("evaluation_manifest.json", {"results": {"first.json": self.entries[0]["path"], "second.json": self.entries[1]["path"]}})
        self.assertEqual(len(load_model_results(lossy_loader, self.root, self.catalog)), 2)

    def test_basename_only_duplicate_is_an_error(self):
        self.write("token.json", {"lines": [5]})
        with self.assertRaisesRegex(ValueError, "Ambiguous"):
            load_model_results(lossy_loader, self.root, self.catalog)

    def test_conflicting_identities_are_an_error(self):
        self.write("bsc/0x" + "1"*40 + "/token.json", {"lines": [5], "contract_path": self.entries[1]["path"]})
        with self.assertRaisesRegex(ValueError, "Conflicting"):
            load_model_results(lossy_loader, self.root, self.catalog)

    def test_run_selection_and_duplicate_selected_outputs(self):
        for run in [1, 2]:
            self.write(f"run{run}/bsc/0x{'1'*40}/token.json", {"lines": [5], "run": run})
        self.assertEqual(len(load_model_results(lossy_loader, self.root, self.catalog, run=1)), 1)
        with self.assertRaisesRegex(ValueError, "Multiple selected"):
            load_model_results(lossy_loader, self.root, self.catalog)

    def test_external_evaluator_wrapper_keeps_both_gt_and_predictions(self):
        gt = self.root / "gt.json"
        gt.write_text(json.dumps(self.entries))
        predictions = self.root / "predictions"
        for digit in ["1", "2"]:
            self.write(f"predictions/bsc/0x{digit*40}/token.json", {"lines": [5]})
        external = self.root / "evaluate.py"
        external.write_text('''import argparse,json
from pathlib import Path
def normalize_stem(value): return Path(value).stem.lower()
def load_model_results(directory, run=None):
    return {p.stem.lower(): json.loads(p.read_text()) for p in Path(directory).rglob('*.json')}
def main():
    p=argparse.ArgumentParser();p.add_argument('--gt');p.add_argument('--model');a=p.parse_args()
    gt={normalize_stem(e['name']):e for e in json.loads(Path(a.gt).read_text())}
    results=load_model_results(a.model)
    assert len(gt)==len(results)==len(set(gt)&set(results))==2
    print('KEPT_BOTH')
''')
        before = gt.read_bytes()
        process = subprocess.run([sys.executable, str(ROOT / "_tools/evaluate_identity_safe.py"), "--evaluate-py", str(external), "--gt", str(gt), "--model", str(predictions)], capture_output=True, text=True)
        self.assertEqual(process.returncode, 0, process.stderr)
        self.assertIn("KEPT_BOTH", process.stdout)
        self.assertEqual(gt.read_bytes(), before)

    def test_manifest_cannot_read_outside_result_directory(self):
        self.write("evaluation_manifest.json", {"results": {"../outside.json": self.entries[0]["path"]}})
        with self.assertRaisesRegex(ValueError, "inside"):
            load_model_results(lossy_loader, self.root, self.catalog)


if __name__ == "__main__":
    unittest.main()
