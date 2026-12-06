#!/usr/bin/env python3
"""Build evidence inventory and manually reviewed proposals from frozen inputs.

This does not infer vulnerability correctness from cache/compile availability.
No network, compilation, exploit replay, promotion or original GT mutation.
"""
from pathlib import Path
from collections import Counter
import argparse
import copy
import csv
import gzip
import hashlib
import io
import json
import re
import runpy

REPORT = Path("report/evidence_expansion_2026-12-06")
INPUTS = REPORT / "inputs.json.gz"
DECISIONS = Path("labels/expansion_review_2026-12-06.json")
POLICY = Path("labels/expansion_taxonomy_policy_2026-12-06.json")
BUNDLES = Path("dataset_bundles_2026-12-05")
GT = BUNDLES / "ground_truth_expansion_proposed.json"
DISPOSITIONS = {"proposed", "hold_binding", "hold_category", "hold_source", "hold_compile", "hold_poc_path", "reject_current_claim"}


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def encoded(value):
    return (json.dumps(value, ensure_ascii=False, indent=2) + "\n").encode()


def require(condition, message):
    if not condition:
        raise ValueError(message)


def executable_lines(text):
    tokens = re.compile(r'"(?:\\.|[^"\\])*"|\'(?:\\.|[^\'\\])*\'|//[^\n]*|/\*[\s\S]*?\*/')
    masked = tokens.sub(lambda m: re.sub(r"[^\n]", " ", m[0]) if m[0].startswith(("//", "/*")) else m[0], text)
    return {n for n, line in enumerate(masked.splitlines(), 1) if line.strip()}


def load_inputs(root):
    return json.loads(gzip.decompress((root / INPUTS).read_bytes()))


def build(root, ledger=None):
    root = Path(root).resolve()
    snapshot = load_inputs(root)
    ledger = copy.deepcopy(ledger) if ledger is not None else json.loads((root / DECISIONS).read_text())
    policy = json.loads((root / POLICY).read_text())
    require(ledger["human_approved"] is False, "Proposal must not claim human approval")
    require(policy["human_approved"] is False, "Taxonomy convention is a proposal, not inferred approval")
    require(ledger["inputs_sha256"] == sha((root / INPUTS).read_bytes()), "Captured evidence changed")
    for relative, digest in snapshot["locked_baseline_inputs"].items():
        require(sha((root / relative).read_bytes()) == digest, "Baseline input changed: " + relative)
    runtime = runpy.run_path(str(root / BUNDLES / "01_verified/verify.py"))
    cases = snapshot["cases"]
    require(len(cases) == 313, "Unexpected baseline population")
    decisions = ledger["cases"]
    require(len({d["sample_id"] for d in decisions}) == len(decisions), "Duplicate review decision")
    by_id = {d["sample_id"]: d for d in decisions}
    require(set(by_id) <= set(cases), "Review decision identity outside baseline")
    inventory, reviewed, proposed = [], [], []
    compile_rows, header_cache = {}, {}
    for bucket in sorted({c["bucket"] for c in cases.values()}):
        path = root / BUNDLES / bucket
        compile_path = path / ("compile_report.csv" if bucket == "01_verified" else "prior_compile_report.csv")
        compile_rows[bucket] = []
        if compile_path.exists():
            with compile_path.open(encoding="utf-8", newline="") as stream:
                compile_rows[bucket] = list(csv.DictReader(stream))
    for key, captured in sorted(cases.items()):
        meta = captured["metadata"]
        bucket = captured["bucket"]
        require(key == meta["chain"] + "_" + meta["address"] + ".sol", "Identity mismatch: " + key)
        manifest = json.loads((root / BUNDLES / bucket / "manifest.json").read_text())
        sources = []
        for rel in meta["source_files"]:
            path = root / BUNDLES / bucket / rel
            require(path.is_file(), "Source file missing: " + str(path))
            digest = sha(path.read_bytes())
            require(digest == manifest["source_files"][rel], "Source hash changed: " + str(path))
            sources.append({"path": str(path.relative_to(root)), "sha256": digest})
        primary = root / BUNDLES / bucket / meta["contract_path"] if meta.get("contract_path") else None
        poc = snapshot["pocs"].get(captured["poc_key"])
        poc_integrity = False
        if poc:
            raw = poc["text"].encode()
            blob = hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest()
            require(sha(raw) == poc["sha256"] and blob == poc["git_blob_sha"], "PoC bytes changed: " + key)
            poc_integrity = blob == poc["tree_blob_sha"]
        page = snapshot["pages"].get(captured["page_id"])
        pairs = meta.get("input_label_pairs", [])
        texts, original_locations, saved_compile = [], [], None
        if primary:
            raw = primary.read_bytes()
            digest = sha(raw)
            require(digest == meta["source_sha256"], "Primary source binding changed: " + key)
            text = raw.decode()
            texts = text.splitlines()
            if digest not in header_cache:
                header_cache[digest] = runtime["header_lines"](text)
            for category, line in pairs:
                require(type(line) is int and 1 <= line <= len(texts), "Original label outside source: " + key)
                original_locations.append({"category": category, "line": line, "text": texts[line-1],
                                           "in_function_header": line in header_cache[digest]})
            saved_compile = next((r for r in compile_rows[bucket] if r.get("sample_id") == key and
                                  r.get("source_sha256") == digest), None)
        compile_state = "not_recorded_for_exact_source"
        if saved_compile:
            version = saved_compile.get("version", saved_compile.get("compiler_version"))
            flags = " ".join(runtime["compiler_args"](meta["compiler"]))
            passed = saved_compile.get("solc_ok") == "1" or saved_compile.get("result") == "passed"
            compile_state = "saved_passed" if passed else "saved_failed_or_unavailable"
            require(version == meta["compiler"]["version"] and flags == saved_compile["compiler_flags"],
                    "Saved compiler settings differ: " + key)
        section = ("prior_55_in_PR2" if bucket == "01_verified" else
                   "excluded_reference" if bucket == "05_excluded_reference" else
                   "needs_target_or_flattened_labels" if not primary or not pairs else "awaiting_static_review")
        gaps = []
        if not page:
            gaps.append("no_cached_notion_page; static PoC evidence can still support a claim")
        if not primary:
            gaps.append("no_bound_flattened_primary_source_or_statement_labels")
        if not poc_integrity:
            gaps.append("PoC Git blob not bound to cached tree")
        if compile_state != "saved_passed":
            gaps.append(compile_state)
        if any(x["in_function_header"] for x in original_locations):
            gaps.append("original_labels_include_function_header_or_parameters")
        if bucket not in {"01_verified", "05_excluded_reference"}:
            gaps += ["static source-line-PoC/category review not yet performed", "historical deployment/source equality not newly checked"]
        rec = {"sample_id": key, "project": meta["project"], "bucket": bucket, "section": section,
               "source_files": sources, "primary_source_path": str(primary.relative_to(root)) if primary else None,
               "source_snapshot_hashes_match": True, "original_label_origin": meta.get("label_origin"),
               "original_locations": original_locations, "saved_compile_status": compile_state,
               "saved_compile": saved_compile, "poc_url": meta.get("poc"), "poc_key": captured["poc_key"],
               "poc_snapshot_available": bool(poc), "poc_git_blob_matches_cached_tree": poc_integrity,
               "poc_sha256": poc["sha256"] if poc else None, "poc_git_blob_sha": poc["git_blob_sha"] if poc else None,
               "source_address_literal_in_poc": bool(poc and meta.get("source_address") and meta["source_address"].lower() in poc["text"].lower()),
               "notion_url": meta.get("notion"), "cached_notion_page_available": bool(page), "notion_page_id": captured["page_id"],
               "source_binding_status": "not_assessed_in_this_batch", "category_status": "not_assessed_in_this_batch",
               "semantic_reviewed_in_this_batch": False, "evidence_gaps": gaps,
               "human_approved": False, "compile_rerun": False, "exploit_replayed": False, "promoted": False}
        if key in by_id:
            decision = copy.deepcopy(by_id[key])
            require(bucket not in {"01_verified", "05_excluded_reference"}, "Do not duplicate prior or excluded identities")
            require(decision["project"] == meta["project"], "Review project mismatch")
            require(decision["disposition"] in DISPOSITIONS, "Unknown review disposition")
            for field in ["root_cause", "static_poc_path", "counterevidence", "missing_evidence", "next_action", "review_request"]:
                require(isinstance(decision[field], str) and bool(decision[field].strip()), "Missing review field: " + field)
            require(primary is not None and bool(poc) and poc_integrity, "Review needs bound source and cached PoC")
            selected = decision["proposed_lines"]
            require(selected == sorted(set(selected)), "Duplicate/unsorted proposed lines")
            require(bool(selected) == (decision["disposition"] == "proposed"), "Held cases cannot export lines")
            positions = sorted(set(selected + decision["root_lines"] + decision["sink_lines"]))
            executable = executable_lines(text)
            for n in positions:
                require(type(n) is int and n in executable and n not in header_cache[digest], "Review line is not executable body: " + key + ":" + str(n))
            anchors = []
            for marker in decision["poc_markers"]:
                matches = [{"line": n, "text": line.strip()} for n, line in enumerate(poc["text"].splitlines(), 1) if marker in line]
                require(bool(matches), "PoC marker missing: " + meta["project"] + ":" + marker)
                anchors.append({"marker": marker, "matches": matches})
            require(bool(anchors), "Missing PoC call-path anchors")
            if selected:
                require(compile_state == "saved_passed", "Proposal requires exact-source saved compile")
                require(decision["source_binding"]["status"] in {"direct_static", "saved_historical_relation"}, "Unresolved source binding cannot export")
                require(decision["category_status"] == "supported", "Unsettled category cannot export")
                require(decision["category"] in runtime["CATEGORIES"], "Unknown proposed category")
                if decision["category"] == "bad_randomness":
                    instance = decision.get("randomness_instance", {})
                    kind = instance.get("kind")
                    require(kind in policy["bad_randomness"]["included_kinds"], "Missing/unsupported randomness instance kind")
                    require(bool(instance.get("attacker_control")) and bool(instance.get("security_impact")), "Missing randomness control/impact evidence")
                    selection = instance.get("selection_lines", [])
                    require(bool(selection) and set(selection) <= set(selected), "Randomness selection lines must be exported")
                    if kind == "predictable_airdrop_recipient_with_balance_overwrite":
                        overwrite = instance.get("balance_overwrite_lines", [])
                        require(bool(overwrite) and set(overwrite) <= set(selected) and instance.get("joint_root_cause") is True,
                                "Airdrop proposal needs both selection and balance-overwrite evidence")
                entry = {"name": meta["original_source_filename"],
                         "path": bucket + "/" + meta["contract_path"], "pragma": meta["compiler"]["version"],
                         "source": meta["expected_source"], "vulnerabilities": [{"category": decision["category"], "lines": selected}]}
                require((root / BUNDLES / entry["path"]).is_file(), "Proposed path does not resolve")
                proposed.append(entry)
            rec.update(section=decision["disposition"], semantic_reviewed_in_this_batch=True,
                       source_binding_status=decision["source_binding"]["status"], category_status=decision["category_status"],
                       evidence_gaps=[decision["missing_evidence"]])
            decision.update(source_path=str(primary.relative_to(root)), source_sha256=digest,
                            original_locations=original_locations, source_evidence=[{"line": n, "text": texts[n-1]} for n in positions],
                            poc_key=captured["poc_key"], poc_url=meta["poc"], poc_sha256=poc["sha256"],
                            poc_evidence=anchors, notion_page_id=captured["page_id"],
                            poc_fork_anchors=[{"line": n, "text": line.strip()} for n, line in enumerate(poc["text"].splitlines(), 1)
                                              if "createSelectFork" in line or "rollFork" in line],
                            human_approved=False, exploit_replayed=False, compile_rerun=False, promoted=False)
            reviewed.append(decision)
        inventory.append(rec)
    gt_bytes = encoded(proposed)
    summary = {"all_package_identities": len(inventory), "additional_scope": 251,
               "prior_55_separate_PR2": 55, "excluded_reference": 7,
               "poc_snapshots_available": sum(r["poc_snapshot_available"] for r in inventory),
               "poc_git_blob_matches_cached_tree": sum(r["poc_git_blob_matches_cached_tree"] for r in inventory),
               "cached_notion_pages_by_identity": sum(r["cached_notion_page_available"] for r in inventory),
               "source_snapshot_integrity_checked": len(inventory),
               "semantically_reviewed_additional": len(reviewed), "additional_proposed": len(proposed),
               "proposed_label_positions": sum(len(v["lines"]) for e in proposed for v in e["vulnerabilities"]),
               "sections": dict(sorted(Counter(r["section"] for r in inventory).items())),
               "saved_compile_statuses": dict(sorted(Counter(r["saved_compile_status"] for r in inventory).items()))}
    common = {"schema_version": 1, "baseline_commit": snapshot["baseline_commit"], "human_approved": False,
              "inputs_file": str(INPUTS), "inputs_sha256": sha((root / INPUTS).read_bytes()),
              "decisions_file": str(DECISIONS), "decisions_sha256": sha((root / DECISIONS).read_bytes()),
              "taxonomy_policy_file": str(POLICY), "taxonomy_policy_sha256": sha((root / POLICY).read_bytes()),
              "summary": summary, "compile_rerun": False, "exploit_replayed": False, "promoted": False}
    out = io.StringIO(newline="")
    fields = ["sample_id", "project", "bucket", "section", "primary_source_path", "source_snapshot_hashes_match",
              "saved_compile_status", "poc_snapshot_available", "poc_git_blob_matches_cached_tree", "cached_notion_page_available",
              "source_address_literal_in_poc", "semantic_reviewed_in_this_batch", "source_binding_status", "category_status", "evidence_gaps"]
    writer = csv.DictWriter(out, fields, lineterminator="\n"); writer.writeheader()
    for rec in inventory:
        writer.writerow({k: "; ".join(rec[k]) if isinstance(rec[k], list) else rec[k] for k in fields})
    return {REPORT / "inventory.json": encoded({**common, "cases": inventory}),
            REPORT / "inventory.csv": out.getvalue().encode(),
            REPORT / "reviewed_cases.json": encoded({**common, "cases": reviewed}),
            REPORT / "summary.json": encoded(common), GT: gt_bytes,
            REPORT / "proposal_manifest.json": encoded({**common, "role": "Unapproved expansion proposal; no final GT promotion",
                                                         "ground_truth_file": str(GT), "ground_truth_sha256": sha(gt_bytes)})}, summary


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    outputs, summary = build(args.root)
    for relative, raw in outputs.items():
        path = args.root / relative
        if args.check:
            require(path.is_file() and path.read_bytes() == raw, "Missing/stale export: " + str(relative))
        else:
            path.parent.mkdir(parents=True, exist_ok=True); path.write_bytes(raw)
    print(json.dumps({"result": "passed" if args.check else "exported", **summary}))


if __name__ == "__main__":
    main()
