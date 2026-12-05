import copy
import gzip
import json
from pathlib import Path
import shutil
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "_tools"))
import verify_excluded_external as verifier


class VerifierFailureHandlingTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.excluded = json.loads(verifier.EXCLUDED_PATH.read_text(encoding="utf-8"))
        cls.inputs = json.loads(verifier.INPUTS_PATH.read_text(encoding="utf-8"))

    def test_api_outage_forces_unresolved_for_all_20_samples(self):
        outage_resp = {"_error": "deliberate API outage during unit test", "_status": None}
        with patch.object(verifier, "http_json", return_value=outage_resp):
            for item in self.excluded:
                with self.subTest(name=item["name"]):
                    rec = verifier.verify_sample(item, self.inputs, root=ROOT)
                    self.assertEqual(rec["verdict"], "unresolved_verification_failed")
                    self.assertEqual(rec["verified_flatten_lines"], [])
                    self.assertIsNone(rec["recommended_target_address"])
                    self.assertFalse(rec["verification_checks"]["all_external_queries_succeeded"])
                    self.assertTrue(rec["external_queries"])
                    self.assertTrue(all(not q["ok"] and q["error"] for q in rec["external_queries"]))

    def test_json_rpc_error_and_null_result_fail_closed(self):
        rpc_err = {"jsonrpc": "2.0", "id": 1, "error": {"code": -32000, "message": "missing trie node"}}
        item = next(x for x in self.excluded if x["project"] == "Templedao")
        with patch.object(verifier, "http_json", return_value=rpc_err):
            rec = verifier.verify_sample(item, self.inputs, root=ROOT)
        self.assertEqual(rec["verdict"], "unresolved_verification_failed")
        rpc_q = [q for q in rec["external_queries"] if q["kind"] == "rpc"]
        self.assertTrue(rpc_q)
        self.assertFalse(rpc_q[0]["ok"])
        self.assertIn("missing trie node", rpc_q[0]["error"])

        queries = []
        resp, ok = None, None
        with patch.object(verifier, "http_json", return_value={"jsonrpc": "2.0", "id": 1, "result": None}):
            resp, ok = verifier.record_rpc_call(queries, "null_probe", "eth", "eth_call", [{"to": "0x" + "1" * 40, "data": "0x"}, "0x10"], archive=True)
        self.assertFalse(ok)
        self.assertFalse(queries[0]["ok"])
        self.assertIn("null", queries[0]["error"])
        self.assertIsNone(queries[0]["response_sha256"])
        self.assertIsNone(resp["result"])

    def test_negative_or_mismatched_evidence_returns_unresolved(self):
        saved = json.loads(verifier.OUT_JSON_PATH.read_text(encoding="utf-8"))
        by_name = {r["name"]: r for r in saved["records"]}
        item_by_name = {e["name"]: e for e in self.excluded}

        mutations = [
            ("arb_0x7b8b944ab2f24c829504a7a6d70fce5298f2147c.sol", lambda r: r["onchain_evidence"].__setitem__("tradelogic_linked_in_bytecode_at_fork", False)),
            ("arb_0x7b8b944ab2f24c829504a7a6d70fce5298f2147c.sol", lambda r: r["onchain_evidence"].__setitem__("poc_proxy_impl_at_fork", "0x" + "0" * 40)),
            ("arb_0x598c6c1cd9459f882530fc9d7da438cb74c6cb3b.sol", lambda r: r["onchain_evidence"].__setitem__("facetAddress_for_flash_at_fork", None)),
            ("arb_0x598c6c1cd9459f882530fc9d7da438cb74c6cb3b.sol", lambda r: r["onchain_evidence"].__setitem__("vat_facet_has_flash_at_fork", False)),
            ("eth_0x33e690aea97e4ef25f0d140f1bf044d663091daf.sol", lambda r: r["onchain_evidence"].__setitem__("attack_tx_proxy_delegatecall_trace_addresses", [])),
            ("eth_0x33e690aea97e4ef25f0d140f1bf044d663091daf.sol", lambda r: r["onchain_evidence"].__setitem__("proxy_logic_at_fork", "0x" + "1" * 40)),
            ("bsc_0x42981d0bfbaf196529376ee702f2a9eb9092fcb5.sol", lambda r: r["explorer_evidence"].__setitem__("sourcify_hits", [])),
            ("eth_0x0c6c80d2061afa35e160f3799411d83bdeea0a5a.sol", lambda r: r["explorer_evidence"].__setitem__("historical_collectInterest_lines_221_224", ["224: ) external nonReentrant {"])),
            ("bsc_0x819eea71d3f93bb604816f1797d4828c90219b5d.sol", lambda r: r["onchain_evidence"].__setitem__("price_calc_proxy_impl_at_fork", "0x" + "2" * 40)),
        ]
        for name, mutate in mutations:
            with self.subTest(name=name):
                rec = copy.deepcopy(by_name[name])
                mutate(rec)
                verdict, lines, target, _ = verifier.evaluate_sample_predicates(
                    name,
                    item_by_name[name],
                    rec["poc_evidence"],
                    rec["onchain_evidence"],
                    rec["explorer_evidence"],
                    rec["local_flatten_checks"],
                    rec["external_queries"],
                )
                self.assertEqual(verdict, "unresolved_verification_failed")
                self.assertEqual(lines, [])
                self.assertIsNone(target)

    def test_live_build_refuses_to_overwrite_good_report_on_api_outage(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp_root = Path(tmp)
            ev_dir = tmp_root / "smartbugs_format" / "notion_marked_evidence"
            ev_dir.mkdir(parents=True)
            for fname in (
                verifier.INITIAL_EXCLUDED_NAME,
                "inputs.json",
                "external_verification_20.json",
                verifier.OUT_CACHE_NAME,
                "EXTERNAL_VERIFICATION_20.md",
            ):
                shutil.copy2(verifier.EVIDENCE_DIR / fname, ev_dir / fname)
            for item in self.excluded:
                src = ROOT / "smartbugs_format" / item["original_path"]
                dst = tmp_root / "smartbugs_format" / item["original_path"]
                dst.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(src, dst)

            before_json = (ev_dir / "external_verification_20.json").read_bytes()
            before_cache = (ev_dir / verifier.OUT_CACHE_NAME).read_bytes()
            before_md = (ev_dir / "EXTERNAL_VERIFICATION_20.md").read_bytes()

            with patch.object(verifier, "http_json", return_value={"_error": "outage", "_status": 503}):
                with self.assertRaisesRegex(RuntimeError, "Refusing to overwrite"):
                    verifier.build_and_write_report(tmp_root)

            self.assertEqual((ev_dir / "external_verification_20.json").read_bytes(), before_json)
            self.assertEqual((ev_dir / verifier.OUT_CACHE_NAME).read_bytes(), before_cache)
            self.assertEqual((ev_dir / "EXTERNAL_VERIFICATION_20.md").read_bytes(), before_md)


class OfflineCheckAndTamperTests(unittest.TestCase):
    def _make_temp_workspace(self, tmp_dir: str) -> Path:
        tmp_root = Path(tmp_dir)
        ev_dir = tmp_root / "smartbugs_format" / "notion_marked_evidence"
        ev_dir.mkdir(parents=True)
        for fname in (
            verifier.INITIAL_EXCLUDED_NAME,
            "inputs.json",
            "external_verification_20.json",
            verifier.OUT_CACHE_NAME,
            "EXTERNAL_VERIFICATION_20.md",
        ):
            shutil.copy2(verifier.EVIDENCE_DIR / fname, ev_dir / fname)
        excluded = json.loads((ev_dir / verifier.INITIAL_EXCLUDED_NAME).read_text(encoding="utf-8"))
        for item in excluded:
            src = ROOT / "smartbugs_format" / item["original_path"]
            dst = tmp_root / "smartbugs_format" / item["original_path"]
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src, dst)
        return tmp_root

    def test_saved_artifacts_pass_check_and_historical_assertions(self):
        verifier.check_existing(ROOT)
        report = json.loads(verifier.OUT_JSON_PATH.read_text(encoding="utf-8"))
        self.assertEqual(report["schema_version"], 3)
        self.assertEqual(report["responses_cache_path"], verifier.OUT_CACHE_NAME)
        self.assertEqual(len(report["responses_cache_sha256"]), 64)
        self.assertEqual(report["total"], 20)
        self.assertEqual(
            report["counts"],
            {
                "verified_on_saved_source_with_line": 11,
                "confirmed_fixed_not_vulnerable": 1,
                "wrong_contract_or_impl_saved": 6,
                "verified_vulnerable_no_notion_inline_marker": 2,
            },
        )
        by_name = {r["name"]: r for r in report["records"]}

        dexible = by_name["eth_0x33e690aea97e4ef25f0d140f1bf044d663091daf.sol"]
        self.assertEqual(dexible["onchain_evidence"]["attack_tx_block"], 16646023)
        self.assertEqual(dexible["onchain_evidence"]["attack_tx_status"], "ok")
        self.assertIn([3, 0], dexible["onchain_evidence"]["attack_tx_proxy_delegatecall_trace_addresses"])
        self.assertIn([3, 0, 0, 0], dexible["onchain_evidence"]["attack_tx_proxy_delegatecall_trace_addresses"])
        self.assertEqual(len(dexible["onchain_evidence"]["attack_tx_raw_trace_sha256"]), 64)

        rico = by_name["arb_0x598c6c1cd9459f882530fc9d7da438cb74c6cb3b.sol"]
        self.assertEqual(
            rico["onchain_evidence"]["facetAddress_for_flash_at_fork"],
            "0xc6d7b37fe18a3dd007f9b1c3b339b8c6043b3ccf",
        )
        self.assertTrue(rico["onchain_evidence"]["vat_facet_has_flash_at_fork"])
        self.assertEqual(rico["onchain_evidence"]["attack_tx_receipt_status"], "0x1")
        self.assertEqual(rico["onchain_evidence"]["attack_tx_receipt_block"], 202973713)

        for rec in report["records"]:
            self.assertTrue(isinstance(rec["evidence_scope"]["historical_block"], int))
            self.assertTrue(any(q["kind"] == "rpc" and q["block_tag"] not in ("latest", "receipt") for q in rec["external_queries"]))

    def test_check_rejects_tampered_hashes_counts_lines_sources_queries_and_markdown(self):
        cases = [
            "bad_excluded_sha",
            "bad_inputs_sha",
            "bad_counts",
            "bad_total",
            "bad_local_lines",
            "bad_verified_lines",
            "bad_sol_file",
            "bad_poc_text",
            "bad_onchain_predicate",
            "bad_query_failed",
            "bad_markdown",
            "bad_path_escape",
        ]
        for case in cases:
            with self.subTest(case=case):
                with tempfile.TemporaryDirectory() as tmp:
                    tmp_root = self._make_temp_workspace(tmp)
                    ev_dir = tmp_root / "smartbugs_format" / "notion_marked_evidence"
                    json_path = ev_dir / "external_verification_20.json"
                    md_path = ev_dir / "EXTERNAL_VERIFICATION_20.md"
                    report = json.loads(json_path.read_text(encoding="utf-8"))

                    if case == "bad_excluded_sha":
                        report["excluded_sha256"] = "0" * 64
                    elif case == "bad_inputs_sha":
                        report["inputs_sha256"] = "0" * 64
                    elif case == "bad_counts":
                        report["counts"] = {"invented_verdict": 999}
                    elif case == "bad_total":
                        report["total"] = 19
                    elif case == "bad_local_lines":
                        report["records"][0]["local_flatten_checks"][0] = {
                            "line": 99999999,
                            "expected_substring": "invented",
                            "matched": True,
                            "actual": "invented",
                        }
                    elif case == "bad_verified_lines":
                        report["records"][2]["verified_flatten_lines"] = [1]
                    elif case == "bad_sol_file":
                        sol = tmp_root / "smartbugs_format" / report["records"][0]["original_path"]
                        sol.write_text("// tampered\n", encoding="utf-8")
                    elif case == "bad_poc_text":
                        inputs_path = ev_dir / "inputs.json"
                        inputs = json.loads(inputs_path.read_text(encoding="utf-8"))
                        k = report["records"][0]["poc_evidence"]["poc_key"]
                        inputs["pocs"][k]["text"] += "// tampered"
                        inputs_path.write_text(json.dumps(inputs), encoding="utf-8")
                    elif case == "bad_onchain_predicate":
                        report["records"][18]["onchain_evidence"]["facetAddress_for_flash_at_fork"] = None
                    elif case == "bad_query_failed":
                        report["records"][0]["external_queries"][0]["ok"] = False
                    elif case == "bad_markdown":
                        md_path.write_text("# truncated\n", encoding="utf-8")
                    elif case == "bad_path_escape":
                        ex_path = ev_dir / verifier.INITIAL_EXCLUDED_NAME
                        ex = json.loads(ex_path.read_text(encoding="utf-8"))
                        ex[0]["original_path"] = "../inputs.json"
                        ex_bytes = json.dumps(ex).encode("utf-8")
                        ex_path.write_bytes(ex_bytes)
                        report["excluded_sha256"] = verifier.sha256_bytes(ex_bytes)
                        report["records"][0]["original_path"] = "../inputs.json"

                    json_path.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
                    with self.assertRaises(ValueError):
                        verifier.check_existing(tmp_root)

    def test_check_rejects_all_round2_query_provenance_and_cache_tamper_probes(self):
        saved = json.loads(verifier.OUT_JSON_PATH.read_text(encoding="utf-8"))
        saved_md = verifier.OUT_MD_PATH.read_text(encoding="utf-8")

        # 1-5: Exact five probes from round-2 review (first 3 preserve original Markdown bytes; last 2 re-render Markdown).
        for case in (
            "wrong_response_hash",
            "rpc_params_latest_but_claim_historical",
            "wrong_query_chain_and_address",
            "missing_required_facet_queries",
            "wrong_scope_block",
        ):
            with self.subTest(probe=case):
                report = copy.deepcopy(saved)
                rico = next(r for r in report["records"] if r["project"] == "Rico")
                q = next(q for q in rico["external_queries"] if q["label"] == "diamond_facetAddress_flash_at_fork")
                if case == "wrong_response_hash":
                    q["response_sha256"] = "0" * 64
                elif case == "rpc_params_latest_but_claim_historical":
                    q["params"][-1] = "latest"
                elif case == "wrong_query_chain_and_address":
                    q["chain"] = "eth"
                    q["url"] = "https://eth.drpc.org"
                    q["params"][0]["to"] = "0x0000000000000000000000000000000000000001"
                elif case == "missing_required_facet_queries":
                    rico["external_queries"] = [copy.deepcopy(report["records"][2]["external_queries"][0])]
                else:
                    rico["evidence_scope"]["historical_block"] = 1

                rendered = (
                    saved_md
                    if case in ("wrong_response_hash", "rpc_params_latest_but_claim_historical", "wrong_query_chain_and_address")
                    else verifier.render_markdown(report)
                )
                with self.assertRaises(ValueError):
                    verifier.validate_report(ROOT, report, rendered)

        # 6: Cache file hash mismatch & tampered raw response/request even if cache/query hashes are recomputed.
        for cache_case in ("bad_cache_sha", "tampered_raw_response_even_with_updated_hashes", "tampered_raw_request_even_with_updated_hashes"):
            with self.subTest(cache_case=cache_case):
                with tempfile.TemporaryDirectory() as tmp:
                    tmp_root = self._make_temp_workspace(tmp)
                    ev_dir = tmp_root / "smartbugs_format" / "notion_marked_evidence"
                    json_path = ev_dir / "external_verification_20.json"
                    cache_path = ev_dir / verifier.OUT_CACHE_NAME
                    md_path = ev_dir / "EXTERNAL_VERIFICATION_20.md"

                    report = json.loads(json_path.read_text(encoding="utf-8"))
                    cache_obj = json.loads(gzip.decompress(cache_path.read_bytes()).decode("utf-8"))
                    entries = cache_obj["entries"]

                    if cache_case == "bad_cache_sha":
                        report["responses_cache_sha256"] = "0" * 64
                    elif cache_case == "tampered_raw_response_even_with_updated_hashes":
                        ce = next(e for e in entries if e["sample"] == "arb_0x598c6c1cd9459f882530fc9d7da438cb74c6cb3b.sol" and e["label"] == "diamond_facetAddress_flash_at_fork")
                        ce["response"]["result"] = "0x" + "0" * 64
                        ce["response_sha256"] = verifier.canonical_sha256(ce["response"])
                        new_gz = verifier.serialize_response_cache(entries)
                        cache_path.write_bytes(new_gz)
                        report["responses_cache_sha256"] = verifier.sha256_bytes(new_gz)
                        rico = next(r for r in report["records"] if r["project"] == "Rico")
                        q = next(q for q in rico["external_queries"] if q["label"] == "diamond_facetAddress_flash_at_fork")
                        q["response_sha256"] = ce["response_sha256"]
                        md_path.write_text(verifier.render_markdown(report), encoding="utf-8")
                    else:
                        ce = next(e for e in entries if e["sample"] == "arb_0x598c6c1cd9459f882530fc9d7da438cb74c6cb3b.sol" and e["label"] == "diamond_facetAddress_flash_at_fork")
                        ce["request"]["params"][-1] = "latest"
                        ce["request_sha256"] = verifier.request_sha256(ce["url"], ce["method"], ce["request"])
                        new_gz = verifier.serialize_response_cache(entries)
                        cache_path.write_bytes(new_gz)
                        report["responses_cache_sha256"] = verifier.sha256_bytes(new_gz)
                        md_path.write_text(verifier.render_markdown(report), encoding="utf-8")

                    json_path.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
                    with self.assertRaises(ValueError):
                        verifier.check_existing(tmp_root)


if __name__ == "__main__":
    unittest.main()
