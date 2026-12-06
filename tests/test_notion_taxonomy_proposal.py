"""Integrity boundaries for the 265-case Notion-taxonomy review/proposal."""
from pathlib import Path
import copy
import importlib.util
import json
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("notion_proposal", ROOT / "_tools/build_notion_taxonomy_proposal.py")
proposal = importlib.util.module_from_spec(spec)
spec.loader.exec_module(proposal)

sys.path.insert(0, str(ROOT / "_tools"))
import evaluation_identity as ei  # noqa: E402


class NotionTaxonomyProposalTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.ledger = proposal.load(ROOT / proposal.DECISIONS)
        cls.policy = proposal.load(ROOT / proposal.POLICY)
        cls.bindings = proposal.load(ROOT / proposal.BINDINGS)
        cls.outputs, cls.summary = proposal.build(ROOT)

    def changed_ledger(self, project):
        ledger = copy.deepcopy(self.ledger)
        return ledger, next(c for c in ledger["cases"] if c["project"] == project)

    def test_complete_265_partition_and_160_proposals(self):
        gt = json.loads(self.outputs[proposal.GT_OUT])
        review = json.loads(self.outputs[proposal.REPORT / "review.json"])["cases"]
        proposed_ids = {proposal.identity(e) for e in gt}
        rejected_ids = {c["sample_id"] for c in review if c["status"] == "reject_code_contradicts_notion"}
        held_ids = {c["sample_id"] for c in review if c["status"] == "hold_compile"}
        non_exported = {c["sample_id"] for c in review if c["status"] != "proposed"}

        self.assertEqual((len(proposed_ids), len(rejected_ids), len(held_ids), len(review)), (160, 2, 43, 265))
        self.assertEqual(len(proposed_ids | non_exported), 265)
        self.assertEqual(len(non_exported), 105)
        self.assertFalse(proposed_ids & non_exported)
        self.assertEqual({c["project"] for c in review if c["status"] == "reject_code_contradicts_notion"}, {"BIGFI", "SATX"})
        self.assertTrue({"Bizness", "Game", "H2O", "Premia"} <= {c["project"] for c in review if c["status"] == "hold_compile"})
        cat = ei.Catalog(gt)
        self.assertEqual(len(cat.entries), 160)
        self.assertEqual(len({c["source_sha256"] for c in review if c["status"] == "proposed"}), 160)

    def test_schema_paths_and_no_domain_tags_in_categories(self):
        gt = json.loads(self.outputs[proposal.GT_OUT])
        domain_lower = {t.casefold() for t in self.policy["domain_tags_filtered"]}
        allowed = set(self.policy["allowed_notion_categories"])
        for entry in gt:
            self.assertEqual(set(entry), {"name", "path", "pragma", "source", "vulnerabilities"})
            self.assertTrue((ROOT / proposal.BUNDLES / entry["path"]).is_file())
            self.assertEqual(len(entry["vulnerabilities"]), 1)
            cat = entry["vulnerabilities"][0]["category"]
            self.assertIn(cat, allowed)
            self.assertNotIn(cat.casefold(), domain_lower)

    def test_rejected_and_compile_held_cannot_export_lines(self):
        for proj in ("BIGFI", "SATX", "Bizness", "Game", "H2O", "Premia"):
            with self.subTest(project=proj):
                ledger, case = self.changed_ledger(proj)
                case["proposed_lines"] = case["root_lines"][:1] or [1]
                with self.assertRaisesRegex(ValueError, "Only proposed cases can export lines"):
                    proposal.build(ROOT, ledger)

    def test_header_and_comment_lines_are_rejected(self):
        for proj, bad_line in [("Parity", 220), ("MetaDragon", 1116), ("ATMBlindBox", 130)]:
            with self.subTest(project=proj):
                ledger, case = self.changed_ledger(proj)
                case["proposed_lines"] = [bad_line]
                with self.assertRaisesRegex(ValueError, "not an executable body statement"):
                    proposal.build(ROOT, ledger)

    def test_missing_poc_marker_is_rejected(self):
        ledger, case = self.changed_ledger("PancakeHunny")
        case["poc_markers"].append("nonexistent_poc_marker_xyz")
        with self.assertRaisesRegex(ValueError, "PoC marker missing"):
            proposal.build(ROOT, ledger)

    def test_duplicate_or_missing_identity_is_rejected(self):
        ledger = copy.deepcopy(self.ledger)
        ledger["cases"][-1] = copy.deepcopy(ledger["cases"][0])
        with self.assertRaisesRegex(ValueError, "cover all 265 reviewed identities"):
            proposal.build(ROOT, ledger)

    def test_raw_rpc_bindings_block_hex_and_all_19_targets(self):
        by_id = proposal.validate_bindings(self.bindings)
        self.assertEqual(len(by_id), 19)
        for rec in by_id.values():
            self.assertTrue(rec["binding_match"])
            self.assertEqual(int(rec["block_hex"], 16), rec["block_number"])
            self.assertGreater(len(rec["envelopes"]), 0)
            self.assertEqual(rec["resolved_address"].lower(), rec["expected_source_address"].lower())
        hpay = next(r for r in by_id.values() if r["project"] == "HPAY")
        self.assertEqual(hpay["block_number"], 22280853)
        self.assertEqual(hpay["block_hex"], "0x153fa95")

    def test_raw_rpc_result_and_request_are_checked_beyond_match_flag(self):
        for change in ("result", "block", "method"):
            with self.subTest(change=change):
                bindings = copy.deepcopy(self.bindings)
                record = next(r for r in bindings["records"] if r["project"] == "HPAY")
                envelope = record["envelopes"][0]
                if change == "result":
                    envelope["response"]["result"] = "0x" + "0" * 64
                elif change == "block":
                    envelope["request"]["params"][-1] = "0x153fcf5"
                else:
                    envelope["request"]["method"] = "eth_sendRawTransaction"
                self.assertTrue(record["binding_match"])
                with self.assertRaises(ValueError):
                    proposal.validate_bindings(bindings)

    def test_imported_audit_and_held_identity_cannot_be_silently_replaced(self):
        ledger = copy.deepcopy(self.ledger)
        ledger["audit_inputs"][next(iter(ledger["audit_inputs"]))] = "0" * 64
        with self.assertRaisesRegex(ValueError, "Imported audit changed"):
            proposal.build(ROOT, ledger)

    def test_previous_47_cases_are_included_not_added_twice(self):
        previous = proposal.load(ROOT / proposal.B01 / "ground_truth_proposed_36.json")
        previous += proposal.load(ROOT / proposal.BUNDLES / "ground_truth_expansion_proposed.json")
        prior_ids = {proposal.identity(e) for e in previous}
        current_ids = {proposal.identity(e) for e in json.loads(self.outputs[proposal.GT_OUT])}
        self.assertEqual(len(prior_ids), 47)
        self.assertTrue(prior_ids <= current_ids)

    def test_unproven_indirect_callers_cannot_return_to_export(self):
        for project in ("SumerMoney", "XocolatlLiquidator", "SubQuerySettings", "WaleCoin", "ArcadiaFi", "SMOOFSStaking"):
            with self.subTest(project=project):
                ledger = copy.deepcopy(self.ledger)
                case = next(c for c in ledger["cases"] if c["project"] == project and "reaudit_previous_proposal" in c)
                self.assertEqual(case["status"], "hold_binding")
                prior = case["reaudit_previous_proposal"]
                case.update(status="proposed", notion_category=prior["category"], proposed_lines=prior["lines"])
                with self.assertRaisesRegex(ValueError, "Indirect PoC caller requires retained historical relation"):
                    proposal.build(ROOT, ledger)

    def test_legacy_relation_result_is_validated(self):
        data = proposal.load(ROOT / proposal.LEGACY_BINDINGS)
        self.assertEqual(len(proposal.validate_legacy(data)), 10)
        data["records"][0]["envelopes"][0]["response"]["result"] = "0x" + "0" * 64
        with self.assertRaisesRegex(ValueError, "resolved source mismatch"):
            proposal.validate_legacy(data)

    def test_comments_and_padded_integer_addresses(self):
        from validate_proposal_binding import live_addresses
        addr = "1234567890123456789012345678901234567890"
        self.assertFalse(live_addresses('// 0x' + addr + '\nstring s = "0x' + addr + '";'))
        self.assertIn("0x" + addr, live_addresses("address(uint160(0x00" + addr + "));"))

    def test_locked_baselines_untouched_and_unapproved_flags(self):
        self.assertTrue(all(
            p.is_relative_to(proposal.REPORT) or p == proposal.GT_OUT
            for p in self.outputs
        ))
        for rel, digest in self.ledger["locked_inputs"].items():
            self.assertEqual(proposal.sha((ROOT / rel).read_bytes()), digest)
        manifest = json.loads(self.outputs[proposal.REPORT / "proposal_manifest.json"])
        self.assertFalse(manifest["human_approved"])
        self.assertFalse(manifest["promotion_performed"])
        self.assertFalse(manifest["compile_rerun"])
        self.assertFalse(manifest["exploit_replayed"])


if __name__ == "__main__":
    unittest.main()
