"""Regression checks for invalid exports and accidental promotion of unverified labels."""
import copy
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "_tools"))
import bundle_runtime as runtime
import promote_final


class PortableBundleTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix="defi-bundle-tests-")
        self.root = Path(self.temp.name)
        self.name = "Example.sol"
        self.sample = "eth_0x" + "2" * 40 + ".sol"
        self.new_sample = "eth_0x" + "3" * 40 + ".sol"
        self.source = "pragma solidity ^0.8.20;\ncontract Example {\nfunction run() public pure returns (uint) {\nreturn 42;\n}\n}\n"
        self.settings = {"version": "0.8.20", "optimize": False, "runs": 200, "via_ir": False, "evm": None}
        self.entry = {"name": self.name, "path": "contracts/access_control/eth/0x" + "2" * 40 + "/" + self.name,
                      "pragma": "0.8.20", "source": "https://etherscan.io/address/0x" + "2" * 40 + "#code",
                      "vulnerabilities": [{"lines": [4], "category": "access_control"}]}
        path = self.root / self.entry["path"]
        path.parent.mkdir(parents=True)
        path.write_text(self.source)
        self.metadata = {"source_sha256": runtime.sha(path.read_bytes()), "expected_source": self.entry["source"],
                         "compiler": self.settings, "original_source_filename": self.name}
        specs = []
        for filename in ["ground_truth_body_only.json", "ground_truth_with_declarations.json", "final.json"]:
            self.dump(filename, [self.entry])
            specs.append({"path": filename, "count": 1, "sha256": runtime.sha((self.root / filename).read_bytes()),
                          "mutable": filename == "final.json", "body_only": filename != "ground_truth_with_declarations.json"})
        self.dump("manifest.json", {"role": "test fixture", "ground_truth_files": specs,
                                  "cases": {self.sample: self.metadata}, "source_files": {self.entry["path"]: self.metadata["source_sha256"]}})
        self.dump("final_reviews.json", {"contracts": {self.sample: {"source_sha256": self.metadata["source_sha256"],
                                                                  "label_sha256": runtime.label_hash(self.entry)}}})
        self.dump("excluded_ids.json", [])

    def tearDown(self):
        self.temp.cleanup()

    def dump(self, filename, value):
        (self.root / filename).write_text(json.dumps(value, indent=2) + "\n")

    def receipt(self):
        source = self.root / "reviewed" / self.name
        source.parent.mkdir(exist_ok=True)
        source.write_text(self.source)
        entry = {**copy.deepcopy(self.entry),
                 "source": "https://etherscan.io/address/0x" + "3" * 40 + "#code"}
        return {"entry": entry, "chain": "eth", "address": "0x" + "3" * 40,
                "source_file": str(source), "source_sha256": runtime.sha(source.read_bytes()),
                "source_address": "0x" + "3" * 40, "compiler": self.settings,
                "reviewer": "automated synthetic fixture", "evidence": ["synthetic test only"],
                "checks": {"source_verified": True, "target_binding_verified": True,
                           "statement_lines_verified": True, "category_verified": True}}

    def test_valid_package_and_header_classification(self):
        _, entries, counts = runtime.validate(self.root)
        self.assertEqual(len(entries), 1)
        self.assertEqual(counts["final.json"], 1)
        self.assertIn(3, runtime.header_lines(self.source))
        self.assertNotIn(4, runtime.header_lines(self.source))

    def test_folder_absolute_and_escape_paths_are_rejected(self):
        for path in ["contracts", str(self.root / self.entry["path"]), "contracts/../reviewed.sol"]:
            with self.subTest(path=path):
                with self.assertRaises(ValueError):
                    runtime.validate_entry(self.root, {**self.entry, "path": path}, self.metadata)

    def test_poc_url_and_wrong_implementation_source_are_rejected(self):
        for source in ["https://github.com/example/poc.sol", "https://etherscan.io/address/0x" + "4" * 40 + "#code"]:
            with self.subTest(source=source):
                with self.assertRaises(ValueError):
                    runtime.validate_entry(self.root, {**self.entry, "source": source}, self.metadata)

    def test_invalid_line_positions_and_source_changes_are_rejected(self):
        for line in [0, 9999, True]:
            entry = {**self.entry, "vulnerabilities": [{"category": "access_control", "lines": [line]}]}
            with self.assertRaises(ValueError):
                runtime.validate_entry(self.root, entry, self.metadata)
        (self.root / self.entry["path"]).write_text("// modified source\n")
        with self.assertRaises(ValueError):
            runtime.validate(self.root)

    def test_renaming_both_file_and_name_cannot_discard_original_filename(self):
        entry = {**self.entry, "name": "WrongName.sol", "path": self.entry["path"].replace(self.name, "WrongName.sol")}
        (self.root / entry["path"]).write_text(self.source)
        with self.assertRaisesRegex(ValueError, "original verified source filename"):
            runtime.validate_entry(self.root, entry, self.metadata)

    def test_missing_review_checks_cannot_change_final(self):
        receipt = self.receipt()
        receipt["checks"]["category_verified"] = False
        self.dump("review.json", receipt)
        before = (self.root / "final.json").read_bytes()
        with self.assertRaises(ValueError):
            promote_final.promote(self.root, self.root / "review.json")
        self.assertEqual((self.root / "final.json").read_bytes(), before)
        self.assertFalse((self.root / "history").exists())

    def test_headers_and_excluded_targets_cannot_be_promoted(self):
        receipt = self.receipt()
        receipt["entry"]["vulnerabilities"][0]["lines"] = [3]
        self.dump("review.json", receipt)
        with self.assertRaisesRegex(ValueError, "header"):
            promote_final.promote(self.root, self.root / "review.json")
        self.dump("excluded_ids.json", [self.new_sample])
        with self.assertRaisesRegex(ValueError, "excluded"):
            promote_final.promote(self.root, self.root / "review.json")

    def test_missing_compiler_cannot_publish_a_reviewed_candidate(self):
        receipt = self.receipt()
        receipt["entry"]["pragma"] = "0.9.99"
        receipt["compiler"] = {**self.settings, "version": "0.9.99"}
        self.dump("review.json", receipt)
        before = (self.root / "final.json").read_bytes()
        with self.assertRaisesRegex(ValueError, "compile"):
            promote_final.promote(self.root, self.root / "review.json")
        self.assertEqual((self.root / "final.json").read_bytes(), before)

    @unittest.skipUnless(runtime.solc_path("0.8.20"), "local solc 0.8.20 required")
    def test_successful_promotion_preserves_old_entries_and_both_snapshots(self):
        self.dump("review.json", self.receipt())
        snapshots = {f: (self.root / f).read_bytes() for f in ["final.json", "ground_truth_body_only.json", "ground_truth_with_declarations.json"]}
        result = promote_final.promote(self.root, self.root / "review.json", dry_run=True)
        self.assertEqual(result["final_count_after"], 2)
        self.assertEqual((self.root / "final.json").read_bytes(), snapshots["final.json"])
        result = promote_final.promote(self.root, self.root / "review.json")
        self.assertEqual(result["final_count"], 2)
        final = runtime.load(self.root / "final.json")
        self.assertEqual(next(e for e in final if runtime.sample_id(e) == self.sample), self.entry)
        self.assertEqual([e["name"] for e in final], [self.name, self.name])
        self.assertEqual(len({runtime.sample_id(e) for e in final}), 2)
        for filename in ["ground_truth_body_only.json", "ground_truth_with_declarations.json"]:
            self.assertEqual((self.root / filename).read_bytes(), snapshots[filename])
        self.assertTrue((Path(result["backup"]) / "final.json").is_file())
        runtime.validate(self.root)
        with self.assertRaisesRegex(ValueError, "already final"):
            promote_final.promote(self.root, self.root / "review.json")

    @unittest.skipUnless(runtime.solc_path("0.8.20"), "local solc 0.8.20 required")
    def test_replacing_category_retires_unreferenced_source_and_inventory(self):
        receipt = self.receipt()
        self.dump("review.json", receipt)
        promote_final.promote(self.root, self.root / "review.json")
        old = next(e for e in runtime.load(self.root / "final.json") if runtime.sample_id(e) == self.new_sample)["path"]
        receipt["entry"]["vulnerabilities"][0]["category"] = "arithmetic"
        self.dump("review.json", receipt)
        before = {p.relative_to(self.root): p.read_bytes() for p in self.root.rglob("*") if p.is_file()}
        promote_final.promote(self.root, self.root / "review.json", dry_run=True, replace_existing=True)
        self.assertEqual(before, {p.relative_to(self.root): p.read_bytes() for p in self.root.rglob("*") if p.is_file()})
        result = promote_final.promote(self.root, self.root / "review.json", replace_existing=True)
        manifest, _, _ = runtime.validate(self.root)
        current = manifest["cases"][self.new_sample]["contract_path"]
        self.assertIn("/arithmetic/", current)
        self.assertFalse((self.root / old).exists())
        self.assertNotIn(old, manifest["source_files"])
        self.assertNotIn(old, manifest["cases"][self.new_sample]["source_files"])
        self.assertTrue((Path(result["backup"]) / old).is_file())
        final_paths = {e["path"] for e in runtime.load(self.root / "final.json")}
        self.assertEqual(final_paths, {p.relative_to(self.root).as_posix() for p in (self.root / "contracts").rglob("*.sol")})

    @unittest.skipUnless(runtime.solc_path("0.8.20"), "local solc 0.8.20 required")
    def test_replacing_category_preserves_source_referenced_by_frozen_snapshot(self):
        receipt = self.receipt()
        receipt.update(address="0x" + "2" * 40, source_address="0x" + "2" * 40)
        receipt["entry"]["source"] = self.entry["source"]
        receipt["entry"]["vulnerabilities"][0]["category"] = "arithmetic"
        self.dump("review.json", receipt)
        snapshots = {f: (self.root / f).read_bytes() for f in ["ground_truth_body_only.json", "ground_truth_with_declarations.json"]}
        promote_final.promote(self.root, self.root / "review.json", replace_existing=True)
        self.assertTrue((self.root / self.entry["path"]).is_file())
        self.assertIn(self.entry["path"], runtime.load(self.root / "manifest.json")["source_files"])
        self.assertTrue(runtime.load(self.root / "manifest.json")["cases"][self.sample]["label_verified"])
        for filename, data in snapshots.items():
            self.assertEqual((self.root / filename).read_bytes(), data)
        runtime.validate(self.root)

    @unittest.skipUnless(runtime.solc_path("0.8.20"), "local solc 0.8.20 required")
    def test_failed_replacement_restores_json_and_retired_source(self):
        receipt = self.receipt()
        self.dump("review.json", receipt)
        promote_final.promote(self.root, self.root / "review.json")
        before = {f: (self.root / f).read_bytes() for f in ["final.json", "manifest.json", "final_reviews.json"]}
        old = next(e for e in runtime.load(self.root / "final.json") if runtime.sample_id(e) == self.new_sample)["path"]
        receipt["entry"]["vulnerabilities"][0]["category"] = "arithmetic"
        self.dump("review.json", receipt)
        validate = runtime.validate
        calls = []
        def fail_after_write(*args, **kwargs):
            calls.append(1)
            if len(calls) == 2:
                raise ValueError("synthetic post-write validation failure")
            return validate(*args, **kwargs)
        with patch.object(promote_final.runtime, "validate", side_effect=fail_after_write):
            with self.assertRaisesRegex(ValueError, "post-write"):
                promote_final.promote(self.root, self.root / "review.json", replace_existing=True)
        for filename, data in before.items():
            self.assertEqual((self.root / filename).read_bytes(), data)
        self.assertTrue((self.root / old).is_file())
        self.assertFalse((self.root / old.replace("/access_control/", "/arithmetic/")).exists())
        runtime.validate(self.root)


if __name__ == "__main__":
    unittest.main()
