"""Integrity boundaries for the separate, unapproved static GT proposal."""
from pathlib import Path
import copy
import importlib.util
import json
import unittest


ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("semantic_proposal", ROOT / "_tools/build_semantic_proposal.py")
proposal = importlib.util.module_from_spec(spec)
spec.loader.exec_module(proposal)


class SemanticProposalTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.ledger = proposal.load(ROOT / proposal.DECISIONS)
        cls.outputs, cls.summary = proposal.build(ROOT)

    def changed_ledger(self, project):
        ledger = copy.deepcopy(self.ledger)
        return ledger, next(c for c in ledger["cases"] if c["project"] == project)

    def test_export_is_disjoint_from_all_held_cases(self):
        gt = json.loads(self.outputs[proposal.BUNDLE / proposal.GT_NAME])
        pending = json.loads(self.outputs[proposal.REPORT / "pending_review.json"])["cases"]
        ids = {proposal.identity(e) for e in gt}
        held = {c["sample_id"] for c in pending}
        self.assertEqual((len(ids), len(held), len(ids | held)), (36, 19, 55))
        self.assertFalse(ids & held)
        self.assertEqual({c["project"] for c in pending if c["status"] == "reject_current_category"}, {"SATX", "BIGFI"})
        self.assertEqual(sum(len(v["lines"]) for e in gt for v in e["vulnerabilities"]), 55)

    def test_held_case_cannot_silently_acquire_export_lines(self):
        ledger, case = self.changed_ledger("BIGFI")
        case["proposed_lines"] = [952, 953]
        with self.assertRaisesRegex(ValueError, "Only accepted proposals"):
            proposal.build(ROOT, ledger)

    def test_duplicate_or_missing_identity_is_rejected(self):
        ledger = copy.deepcopy(self.ledger)
        ledger["cases"][-1] = copy.deepcopy(ledger["cases"][0])
        with self.assertRaisesRegex(ValueError, "all 55 identities exactly once"):
            proposal.build(ROOT, ledger)

    def test_header_and_commented_out_auth_are_never_body_labels(self):
        for project, invalid_line in [("Parity", 220), ("MetaDragon", 1116)]:
            with self.subTest(project=project):
                ledger, case = self.changed_ledger(project)
                case["proposed_lines"] = [invalid_line]
                with self.assertRaisesRegex(ValueError, "not an executable body line"):
                    proposal.build(ROOT, ledger)

    def test_missing_poc_evidence_is_rejected(self):
        ledger, case = self.changed_ledger("AurumNodePool (AUR)")
        case["poc_markers"].append("thisMarkerDoesNotExistInTheSavedPoC")
        with self.assertRaisesRegex(ValueError, "PoC marker missing"):
            proposal.build(ROOT, ledger)

    def test_locked_input_changes_are_rejected_before_export(self):
        ledger = copy.deepcopy(self.ledger)
        ledger["locked_inputs"][str(proposal.BUNDLE / "final.json")] = "0" * 64
        with self.assertRaisesRegex(ValueError, "Reviewed input changed"):
            proposal.build(ROOT, ledger)

    def test_multiple_findings_and_source_only_branches_are_distinguished(self):
        report = json.loads(self.outputs[proposal.REPORT / "review.json"])
        cases = {c["project"]: c for c in report["cases"]}
        self.assertEqual(cases["AurumNodePool (AUR)"]["proposed_lines"], [572, 576])
        self.assertEqual(cases["Akutar NFT"]["proposed_lines"], [602, 603, 617])
        self.assertEqual(cases["XBridge"]["proposed_lines"], [1328])
        self.assertTrue(all(not i["poc_covered"] for i in cases["XBridge"]["source_only_instances"]))
        self.assertTrue(all(not i["poc_covered"] for i in cases["Bancor Protocol"]["source_only_instances"]))
        self.assertFalse(cases["HPAY"]["source_binding"]["raw_response_retained"])
        for project in ("Orion Protocol", "Omni NFT", "Nomad Bridge", "SNOOD"):
            self.assertEqual(cases[project]["source_binding"]["status"], "unresolved_historical_relation")

    def test_reproduction_has_no_promotion_or_baseline_writes(self):
        self.assertTrue(all(p.is_relative_to(proposal.REPORT) or p.name in {
            proposal.GT_NAME, "proposal_manifest_2026-12-06.json"
        } for p in self.outputs))
        for relative, digest in self.ledger["locked_inputs"].items():
            self.assertEqual(proposal.sha((ROOT / relative).read_bytes()), digest)
        manifest = json.loads(self.outputs[proposal.BUNDLE / "proposal_manifest_2026-12-06.json"])
        self.assertFalse(manifest["human_approved"])
        self.assertFalse(manifest["promotion_performed"])
        self.assertFalse(manifest["compile_rerun"])
        self.assertFalse(manifest["exploit_replayed"])


if __name__ == "__main__":
    unittest.main()
