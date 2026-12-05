import copy
import json
from pathlib import Path
import re
import sys
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "_tools"))
import clean_notion_marked as cleaner


def marker(text):
    return list(cleaner.explicit_markers({"id": "saved-block-id", "text": text, "type": "code"}))


class AnnotationMappingTests(unittest.TestCase):
    def test_body_annotation_is_not_mapped_to_function_declaration(self):
        code = "contract Target {\nfunction run() public {\nfoo();\n}\n}"
        point = marker("function run() public {\nfoo(); // vulnerable point\n}")[0]
        matches, method = cleaner.find_marker(point, {"Target.sol": cleaner.scopes(code)}, {"Target"})
        self.assertEqual(method, "exact_tokens")
        self.assertEqual(matches[0]["source_line"], 3)
        self.assertEqual(matches[0]["function_line"], 2)

    def test_attack_flow_arrows_do_not_become_annotations(self):
        self.assertEqual(marker("function run() public {\n// lock->mint->call->burn->unlock\nfoo();\n}"), [])
        self.assertEqual(marker("function run() public {\nfoo(); // price -> high\n}"), [])

    def test_this_breaks_source_comment_is_not_an_annotation(self):
        self.assertEqual(marker("function run() public {\nfoo(); // <- this breaks the ETH -> HATE swap\n}"), [])

    def test_copied_source_annotations_cannot_supply_notion_evidence(self):
        for comment in ["// vulnerable point", "// @audit no guard", "// <- never checks caller",
                        "// <- no reentrancy guard", "// rounded down; should be rounded up",
                        "/* vulnerable point */", "/* vulnerable point */ foo();",
                        "/* explanation\n * vulnerable point\n */"]:
            with self.subTest(comment=comment):
                source = "contract Target {\nfunction run() public {\nfoo(); " + comment + "\n}\n}"
                points = list(cleaner.explicit_markers(
                    {"id": "copied", "text": source}, cleaner.source_comments({"T.sol": source})))
                self.assertEqual(len(points), 1)
                self.assertEqual(points[0]["error"], "annotation_already_present_in_source_comment")
                self.assertEqual(points[0]["original_source_comments"][0]["source_file"], "T.sol")
                self.assertFalse(cleaner.find_marker(points[0], {"T.sol": cleaner.scopes(source)}, {"Target"})[0])

    def test_standalone_source_comment_is_not_a_notion_annotation(self):
        source = "contract Target {\nfunction run() public {\n// vulnerable   point\nfoo();\n}\n}"
        snippet = "function run() public {\n// VULNERABLE point\nfoo();\n}"
        points = list(cleaner.explicit_markers({"id": "copied", "text": snippet},
                                               cleaner.source_comments({"T.sol": source})))
        self.assertEqual(points[0]["error"], "annotation_already_present_in_source_comment")
        self.assertEqual(points[0]["original_source_comments"][0]["source_line"], 3)

    def test_source_strings_and_unrelated_comments_do_not_suppress_new_annotation(self):
        source = 'contract Target {\nfunction run() public {\nstring memory s = "// vulnerable point";\nfoo(); // original explanation\n}\n}'
        points = list(cleaner.explicit_markers({"id": "added", "text":
            "function run() public {\nfoo(); // original explanation <-- vulnerable point\n}"},
            cleaner.source_comments({"T.sol": source})))
        matches, method = cleaner.find_marker(points[0], {"T.sol": cleaner.scopes(source)}, {"Target"})
        self.assertEqual(method, "exact_tokens")
        self.assertEqual(matches[0]["source_line"], 4)

    def test_annotation_inside_a_string_is_ignored(self):
        self.assertEqual(marker('function run() public {\nrequire(ok, "vulnerable point");\n}'), [])

    def test_interface_and_attack_steps_do_not_identify_source(self):
        points = marker("function run() external;\nTarget.run(); // vulnerable point")
        self.assertEqual(points[0]["error"], "snippet_has_no_function_body")

    def test_standalone_annotation_maps_to_next_statement(self):
        point = marker("function run() public {\n// vulnerable point\n\n// explanation\nfoo();\n}")[0]
        self.assertEqual(point["target_snippet_line"], 5)
        self.assertEqual(point["target_tokens"], ["foo", "(", ")", ";"])

    def test_multiline_signature_preserves_annotated_parameter_line(self):
        source = "contract Target {\nfunction run(\naddress caller\n) public {\nfoo();\n}\n}"
        point = marker("function run(\naddress caller, <-- vulnerable point\n) public {\nfoo();\n}")[0]
        matches, _ = cleaner.find_marker(point, {"T.sol": cleaner.scopes(source)}, {"Target"})
        self.assertFalse(matches)  # A comma absent from source must not be silently repaired.
        point = marker("function run(\naddress caller <-- vulnerable point\n) public {\nfoo();\n}")[0]
        matches, _ = cleaner.find_marker(point, {"T.sol": cleaner.scopes(source)}, {"Target"})
        self.assertEqual(matches[0]["source_line"], 3)

    def test_fixed_modifier_cannot_match_vulnerable_signature(self):
        point = marker("function run() external { // vulnerable point\nfoo();\n}")[0]
        fixed = "contract Target { function run() external onlyBank { foo(); } }"
        self.assertEqual(cleaner.find_marker(point, {"T.sol": cleaner.scopes(fixed)}, {"Target"})[0], [])

    def test_unrelated_contract_with_matching_code_is_rejected(self):
        source = "contract Target {} contract Other { function run() public { foo(); } }"
        point = marker("function run() public {\nfoo(); // vulnerable point\n}")[0]
        parsed = {"T.sol": cleaner.scopes(source)}
        self.assertFalse(cleaner.find_marker(point, parsed, {"Target"})[0])
        self.assertEqual(cleaner.find_marker(point, parsed, None)[0][0]["owner"], "Other")

    def test_repeated_statement_is_not_resolved_by_first_match(self):
        source = "contract Target { function run() public { foo(); foo(); } }"
        point = marker("function run() public {\nfoo(); // vulnerable point\n}")[0]
        matches, reason = cleaner.find_marker(point, {"T.sol": cleaner.scopes(source)}, {"Target"})
        self.assertEqual(len(matches), 2)
        self.assertEqual(reason, "ambiguous_marked_statement")

    def test_fixed_version_context_and_encoded_explorer_anchor(self):
        page = {"blocks": [{"text": "Bug fixed", "links": []},
                           {"text": "", "links": ["https://bscscan.com/address/0x" + "a" * 40 + "#code%23F2%23L42"]}]}
        self.assertIn("0x" + "a" * 40, cleaner.fixed_addresses(page))
        ref = cleaner.reference_targets(page)[0]
        self.assertEqual((ref["reported_file_index"], ref["reported_line"]), (2, 42))


class DatasetEvidenceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.inputs = cleaner.load(ROOT / "smartbugs_format" / cleaner.EVIDENCE_DIR / "inputs.json")
        cls.entries, cls.reports = cleaner.build_strict(ROOT, cls.inputs)

    def test_original_input_is_preserved_byte_for_byte(self):
        original = ROOT / "smartbugs_format" / cleaner.EVIDENCE_DIR / "original.json"
        self.assertEqual(cleaner.sha(original.read_bytes()), self.inputs["original_sha256"])
        self.assertEqual(len(self.inputs["original_entries"]), 72)

    def test_all_candidates_have_an_explicit_disposition(self):
        cleaner.validate_entries(ROOT, self.entries, self.reports)
        self.assertEqual(len(self.reports), 72)
        self.assertTrue(all(r["status"] == "accepted" or r["issues"] for r in self.reports))
        self.assertTrue(all(len(r["markers"]) > 0 and all(len(m["matches"]) == 1 for m in r["markers"])
                            for r in self.reports if r["status"] == "accepted"))

    def test_known_foreign_contracts_are_not_labeled_as_targets(self):
        expected = {"Uranium": "UraniumPair", "PancakeBunny": "PriceCalculatorBSC",
                    "RL Token": "LpIncentive", "Rari Capital": "CToken"}
        for project, owner in expected.items():
            report = next(r for r in self.reports if r["project"] == project)
            self.assertEqual(report["status"], "excluded")
            foreign = {m["owner"] for point in report["markers"] for m in point.get("matches_outside_deployed_contract", [])}
            self.assertIn(owner, foreign)

    def test_gym_fixed_version_is_excluded(self):
        report = next(r for r in self.reports if r["address"].lower() == "0xb131c1cc89d209fb5c7250f68d31eff0fb5640d3")
        self.assertIn("notion_identifies_this_address_as_bug_fixed", report["issues"])

    def test_babydoge_is_excluded_without_discarding_healths_real_annotation(self):
        baby = next(r for r in self.reports if r["project"] == "BabyDogeCoin02")
        self.assertEqual(baby["status"], "excluded")
        self.assertEqual(baby["markers"], [])
        self.assertIn("no_explicit_source_annotation", baby["issues"])
        self.assertNotIn(baby["name"], {e["name"] for e in self.entries})
        health = next(r for r in self.reports if r["project"] == "HEALTH")
        self.assertEqual(health["status"], "accepted")
        self.assertTrue(health["markers"])
        self.assertTrue(all("this breaks" not in m["annotation"] for m in health["markers"]))

    def test_source_comment_guard_blocks_babydoge_even_with_the_old_regex(self):
        legacy_pattern = re.compile(cleaner.ANNOTATION.pattern + r"|this\s+breaks", re.I)
        with patch.object(cleaner, "ANNOTATION", legacy_pattern):
            entries, reports = cleaner.build_strict(ROOT, self.inputs)
        baby = next(r for r in reports if r["project"] == "BabyDogeCoin02")
        self.assertEqual(baby["status"], "excluded")
        self.assertNotIn(baby["name"], {e["name"] for e in entries})
        self.assertEqual(baby["markers"][0]["match_status"], "annotation_already_present_in_source_comment")
        original = baby["markers"][0]["original_source_comments"][0]
        self.assertEqual((original["source_file"], original["source_line"]), ("CoinToken.sol", 1060))

    def test_safemoon_does_not_claim_current_implementation_is_historical_source(self):
        report = next(r for r in self.reports if r["project"] == "SafeMoon")
        self.assertEqual(report["status"], "excluded")
        self.assertEqual(report["source_address"], "0xa35aae8d40da30bd4b524ae105c27430340b3618")
        self.assertIn("implementation_not_bound_to_notion_source_link", report["issues"])

    def test_satx_and_hundred_match_concrete_statements_not_overloads(self):
        satx = next(r for r in self.reports if r["project"] == "SATX")
        self.assertEqual([m["matches"][0]["source_line"] for m in satx["markers"]], [985])
        hundred = next(r for r in self.reports if r["project"] == "Hundred Finance")
        self.assertEqual([m["matches"][0]["source_line"] for m in hundred["markers"]], [723, 729])

    def test_etherscan_source_and_github_poc_are_content_bound(self):
        self.assertTrue(all(r["etherscan_cache_sha256"] and r["config_sha256"] for r in self.reports))
        self.assertTrue(all(r["poc_tree_blob_matches"] for r in self.reports))
        changed = copy.deepcopy(self.inputs)
        next(iter(changed["pocs"].values()))["text"] += "// tampered"
        with self.assertRaisesRegex(ValueError, "PoC content differs"):
            cleaner.validate_inputs(changed)

    def test_source_link_cannot_be_replaced_with_poc_link(self):
        changed = copy.deepcopy(self.entries)
        changed[0]["source"] = self.reports[0]["poc"]
        with self.assertRaisesRegex(ValueError, "source does not identify"):
            cleaner.validate_entries(ROOT, changed, self.reports)

    def test_invented_line_is_rejected(self):
        changed = copy.deepcopy(self.entries)
        changed[0]["vulnerabilities"][0]["lines"] = [1]
        with self.assertRaisesRegex(ValueError, "backed by annotations"):
            cleaner.validate_entries(ROOT, changed, self.reports)

    def test_new_category_is_rejected(self):
        changed = copy.deepcopy(self.entries)
        changed[0]["vulnerabilities"][0]["category"] = "short_addresses"
        with self.assertRaisesRegex(ValueError, "category assignment differs"):
            cleaner.validate_entries(ROOT, changed, self.reports)

    def test_original_categories_cannot_be_edited_inside_the_input_snapshot(self):
        changed = copy.deepcopy(self.inputs)
        changed["original_entries"][0]["vulnerabilities"][0]["category"] = "short_addresses"
        with self.assertRaisesRegex(ValueError, "Original candidate snapshot has changed"):
            cleaner.build_strict(ROOT, changed)

    def test_missing_accepted_entry_and_path_escape_are_rejected(self):
        with self.assertRaisesRegex(ValueError, "exactly the accepted"):
            cleaner.validate_entries(ROOT, self.entries[1:], self.reports)
        changed = copy.deepcopy(self.entries)
        changed[0]["path"] = "../summary.csv"
        with self.assertRaisesRegex(ValueError, "original relative path"):
            cleaner.validate_entries(ROOT, changed, self.reports)

    def test_export_and_root_alias_have_resolvable_paths(self):
        for path in [ROOT / "smartbugs_format" / cleaner.GT_NAME, ROOT / cleaner.GT_NAME]:
            if not path.exists():
                continue
            exported = cleaner.load(path)
            restored, _ = cleaner.build(ROOT, self.inputs)
            self.assertEqual({e["name"] for e in exported}, {e["name"] for e in restored})
            self.assertTrue(all((path.parent / e["path"]).is_file() for e in exported))


if __name__ == "__main__":
    unittest.main()
