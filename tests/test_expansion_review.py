"""Boundaries for evidence availability versus reviewed vulnerability proposals."""
from pathlib import Path
import copy
import importlib.util
import json
import unittest

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("expansion_review", ROOT / "_tools/build_expansion_review.py")
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)


class ExpansionReviewTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.ledger = json.loads((ROOT / module.DECISIONS).read_text())
        cls.outputs, cls.summary = module.build(ROOT)

    def changed(self, project):
        ledger = copy.deepcopy(self.ledger)
        return ledger, next(c for c in ledger["cases"] if c["project"] == project)

    def test_population_is_partitioned_without_promoting_availability(self):
        inventory = json.loads(self.outputs[module.REPORT / "inventory.json"])["cases"]
        ids = {c["sample_id"] for c in inventory}
        self.assertEqual(len(ids), 313)
        self.assertEqual(sum(self.summary["sections"].values()), 313)
        self.assertEqual(sum(c["bucket"] not in {"01_verified", "05_excluded_reference"} for c in inventory), 251)
        self.assertEqual(sum(c["semantic_reviewed_in_this_batch"] for c in inventory), len(self.ledger["cases"]))
        self.assertLess(self.summary["semantically_reviewed_additional"], self.summary["poc_snapshots_available"])

    def test_only_supported_reviewed_cases_are_exported(self):
        gt = json.loads(self.outputs[module.GT])
        accepted = [c for c in self.ledger["cases"] if c["disposition"] == "proposed"]
        self.assertEqual(len(gt), len(accepted))
        for entry in gt:
            self.assertEqual(set(entry), {"name", "path", "pragma", "source", "vulnerabilities"})
            self.assertTrue((ROOT / module.BUNDLES / entry["path"]).is_file())
        held, case = self.changed("H2O")
        case["proposed_lines"] = [567]
        with self.assertRaisesRegex(ValueError, "Held cases cannot export"):
            module.build(ROOT, held)

    def test_header_and_comment_cannot_replace_reviewed_statement(self):
        for invalid in [130, 131]:  # ATM: documentation and settle function header
            ledger, case = self.changed("ATMBlindBox")
            case["proposed_lines"] = [invalid]
            with self.assertRaisesRegex(ValueError, "not executable body"):
                module.build(ROOT, ledger)

    def test_missing_poc_anchor_is_not_treated_as_evidence(self):
        ledger, case = self.changed("RedKeysCoin")
        case["poc_markers"].append("missing_poc_anchor_regression")
        with self.assertRaisesRegex(ValueError, "PoC marker missing"):
            module.build(ROOT, ledger)

    def test_unresolved_binding_cannot_be_exported(self):
        ledger, case = self.changed("SpankChain")
        case["source_binding"]["status"] = "unresolved_historical_relation"
        with self.assertRaisesRegex(ValueError, "Unresolved source binding"):
            module.build(ROOT, ledger)

    def test_duplicate_review_identity_is_rejected(self):
        ledger = copy.deepcopy(self.ledger)
        ledger["cases"].append(copy.deepcopy(ledger["cases"][0]))
        with self.assertRaisesRegex(ValueError, "Duplicate review decision"):
            module.build(ROOT, ledger)

    def test_snapshot_changes_are_rejected(self):
        ledger = copy.deepcopy(self.ledger)
        ledger["inputs_sha256"] = "0" * 64
        with self.assertRaisesRegex(ValueError, "Captured evidence changed"):
            module.build(ROOT, ledger)

    def test_airdrop_kind_requires_selection_and_balance_overwrite_evidence(self):
        for project in ("FFIST", "Utopia"):
            with self.subTest(project=project):
                ledger, case = self.changed(project)
                case["randomness_instance"]["balance_overwrite_lines"] = []
                with self.assertRaisesRegex(ValueError, "both selection and balance-overwrite"):
                    module.build(ROOT, ledger)

    def test_category_correction_and_baseline_separation(self):
        gt = json.loads(self.outputs[module.GT])
        redkeys = next(e for e in gt if "0x71e3056aa4985de9f5441f079e6c74454a3c95f0" in e["path"])
        self.assertEqual([v["category"] for v in redkeys["vulnerabilities"]], ["bad_randomness"])
        self.assertFalse(any(p.name in {"final.json", "manifest.json", "ground_truth_body_only.json", "ground_truth_with_declarations.json"} for p in self.outputs))
        self.assertTrue(all(not p.suffix == ".sol" for p in self.outputs))


if __name__ == "__main__":
    unittest.main()
