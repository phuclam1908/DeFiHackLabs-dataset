#!/usr/bin/env python3
"""Build the 265-case Notion-taxonomy review and separate proposed ground truth.

python3 _tools/build_notion_taxonomy_proposal.py
python3 _tools/build_notion_taxonomy_proposal.py --check
"""
from collections import Counter
from pathlib import Path
import argparse
import copy
import csv
import gzip
import hashlib
import io
import json
import re
import runpy
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from validate_historical_bindings import validate as validate_raw_bindings
from validate_proposal_binding import source_binding_scope, validate_legacy

BUNDLES = Path("dataset_bundles_2026-12-05")
B01 = BUNDLES / "01_verified"
REPORT = Path("report/notion_taxonomy_2026-12-06")
POLICY = Path("labels/notion_taxonomy_policy_2026-12-06.json")
DECISIONS = Path("labels/notion_taxonomy_review_2026-12-06.json")
BINDINGS = REPORT / "historical_bindings_raw.json"
LEGACY_BINDINGS = REPORT / "legacy_binding_relations.json"
GT_OUT = BUNDLES / "ground_truth_notion_taxonomy_proposed.json"
STATUSES = {"proposed", "reject_code_contradicts_notion", "hold_compile", "hold_scope", "hold_binding",
            "hold_taxonomy", "reject_wrong_target", "reject_proxy_stub", "reject_patched_source",
            "reject_offchain_key_compromise", "excluded_duplicate_incident", "excluded_duplicate_source"}
REQUIRED_INDIRECT_IDS = {
    "eth_0xb92336759618f55bd0f8313bd843604592e27bd8.sol",  # Nomad Bridge
    "eth_0xeac2a259f3ebb8fd1097aeccaa62e73b6e43d5bf.sol",  # SNOOD
    "eth_0x4e21f48add00e579b774cdad1656c6625c280381.sol",  # Omni NFT
    "eth_0x420a50a62b17c18b36c64478784536ba980feac8.sol",  # Orion Protocol
    "bsc_0xe9bc03ef08e991a99f1bd095a8590499931dcc30.sol",  # HPAY
    "eth_0x354cca2f55dde182d36fe34d673430e226a3cb8c.sol",  # XBridge
    "eth_0xbec591de75b8699a3ba52f073428822d0bfc0d7e.sol",  # Parity Multisig Jul 2017
    "arb_0x598c6c1cd9459f882530fc9d7da438cb74c6cb3b.sol",
    "avax_0xc007f27b757a782c833c568f5851ae1dfe0e6ec7.sol",
    "bsc_0x7bacb1c805cbbf7c4f74556a4b34fde7793d0887.sol",
    "bsc_0xa386f30853a7eb7e6a25ec8389337a5c6973421d.sol",
    "bsc_0xd511096a73292a7419a94354d4c1c73e8a3cd851.sol",
    "eth_0x1ee09a2caa0813a5183f90f5a6d0e4871f4c6002.sol",
    "eth_0x2a2b195558cf89aa617979ce28880bbf7e17bc45.sol",
    "eth_0x2c7112245fc4af701ebf90399264a7e89205dad4.sol",
    "eth_0x33e690aea97e4ef25f0d140f1bf044d663091daf.sol",
    "eth_0x3541499cda8ca51b24724bb8e7ce569727406e04.sol",
    "eth_0xff1f2b4adb9df6fc8eafecdcbf96a2b351680455.sol",
    "poly_0x5d53c9f5017198333c625840306d7544516618e4.sol",
}


def load(path):
    return json.loads(path.read_text(encoding="utf-8"))


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def encoded(value):
    return (json.dumps(value, ensure_ascii=False, indent=2) + "\n").encode("utf-8")


def require(condition, message):
    if not condition:
        raise ValueError(message)


def identity(entry):
    parts = Path(entry["path"]).parts
    require(len(parts) >= 4 and re.fullmatch(r"0x[0-9a-f]{40}", parts[-2]), "Missing chain/address identity")
    return parts[-3] + "_" + parts[-2] + ".sol"


def executable_lines(text):
    tokens = re.compile(r'"(?:\\.|[^"\\])*"|\'(?:\\.|[^\'\\])*\'|//[^\n]*|/\*[\s\S]*?\*/')
    masked = tokens.sub(lambda m: re.sub(r"[^\n]", " ", m[0]) if m[0].startswith(("//", "/*")) else m[0], text)
    return {i for i, line in enumerate(masked.splitlines(), 1) if line.strip() and line.strip() not in {"{", "}"}}


def validate_bindings(bindings_data):
    return validate_raw_bindings(bindings_data, REQUIRED_INDIRECT_IDS)


def build(root, decisions=None):
    root = Path(root).resolve()
    ledger = copy.deepcopy(decisions) if decisions is not None else load(root / DECISIONS)
    policy = load(root / POLICY)
    require(ledger["human_approved"] is False and policy["human_approved"] is False,
            "Proposal must not claim human approval")

    for relative, digest in ledger["locked_inputs"].items():
        require(sha((root / relative).read_bytes()) == digest, "Locked baseline input changed: " + relative)
    for relative, digest in ledger["audit_inputs"].items():
        require(sha((root / relative).read_bytes()) == digest, "Imported audit changed: " + relative)

    bindings_data = load(root / BINDINGS)
    bindings_by_id = validate_bindings(bindings_data)
    legacy_by_id = validate_legacy(load(root / LEGACY_BINDINGS))

    runtime = runpy.run_path(str(root / B01 / "verify.py"))
    manifest01, _, _ = runtime["validate"](root / B01)
    decl01 = load(root / B01 / "ground_truth_with_declarations.json")
    decl_by_id = {identity(e): e for e in decl01}
    inputs01 = load(root / "smartbugs_format/notion_marked_evidence/inputs.json")

    snap3 = json.loads(gzip.decompress((root / "report/evidence_expansion_2026-12-06/inputs.json.gz").read_bytes()))
    exp_ledger = load(root / "labels/expansion_review_2026-12-06.json")
    exp_by_id = {c["sample_id"]: c for c in exp_ledger["cases"]}
    sem_ledger = load(root / "labels/semantic_review_2026-12-06.json")
    sem_by_id = {c["sample_id"]: c for c in sem_ledger["cases"]}

    old_ids = set(sem_by_id) | set(exp_by_id)
    expected_ids = {sid for sid, cap in snap3["cases"].items()
                    if cap["bucket"] in {"01_verified", "02_ai_labels_need_verification", "03_missing_evidence_manual_review"}}
    require(len(old_ids) == 70 and len(expected_ids) == 265 and old_ids <= expected_ids and
            not (set(sem_by_id) & set(exp_by_id)), "Expected 265 identities including 70 prior reviewed IDs")

    cases = ledger["cases"]
    require(len(cases) == 265 and len({c["sample_id"] for c in cases}) == 265 and
            {c["sample_id"] for c in cases} == expected_ids,
            "Decisions must cover all 265 reviewed identities exactly once")

    compile_rows = {}
    for bucket in sorted({c["bucket"] for c in snap3["cases"].values()}):
        cpath = root / BUNDLES / bucket / ("compile_report.csv" if bucket == "01_verified" else "prior_compile_report.csv")
        if cpath.exists():
            with cpath.open(encoding="utf-8", newline="") as stream:
                compile_rows[bucket] = list(csv.DictReader(stream))
        else:
            compile_rows[bucket] = []

    manifests_cache = {}
    domain_tags_lower = {t.casefold() for t in policy["domain_tags_filtered"]}
    allowed_cats = set(policy["allowed_notion_categories"])

    proposed = []
    reviews = []
    for decision in sorted(cases, key=lambda c: c["sample_id"]):
        sid = decision["sample_id"]
        require(decision["status"] in STATUSES, "Unknown status: " + str(decision["status"]))
        cap_page = snap3["cases"][sid]
        page = snap3["pages"].get(cap_page["page_id"])
        raw_notion = page["collection"] if page else {}
        require(decision["notion_type_raw"] == raw_notion.get("Type", "") and
                decision["notion_root_cause_raw"] == raw_notion.get("Root cause", ""),
                "Raw Notion metadata changed: " + sid)
        batch = decision["source_batch"]
        selected = decision["proposed_lines"]
        require(selected == sorted(set(selected)), "Unsorted/duplicate proposed lines: " + sid)
        require(bool(selected) == (decision["status"] == "proposed"),
                "Only proposed cases can export lines: " + sid)

        if batch == "01_verified_55":
            require(sid in decl_by_id and sid in sem_by_id, "Missing 01_verified baseline case: " + sid)
            bucket = "01_verified"
            old = decl_by_id[sid]
            meta = manifest01["cases"][sid]
            rel_from_bundles = "01_verified/" + old["path"]
            poc_key = meta["poc"].split("/main/", 1)[1]
            poc = inputs01["pocs"][poc_key]
            notion_url = meta.get("notion")
        else:
            require((batch == "expansion_15" and sid in exp_by_id) or
                    (batch == "remaining_195" and sid not in old_ids), "Missing expansion case: " + sid)
            cap = snap3["cases"][sid]
            bucket = cap["bucket"]
            if bucket not in manifests_cache:
                manifests_cache[bucket] = load(root / BUNDLES / bucket / "manifest.json")
            meta = cap["metadata"]
            require(meta["source_sha256"] == manifests_cache[bucket]["source_files"][meta["contract_path"]],
                    "Manifest source SHA mismatch: " + sid)
            rel_from_bundles = bucket + "/" + meta["contract_path"]
            poc_key = cap["poc_key"]
            poc = snap3["pocs"][poc_key]
            notion_url = meta.get("notion")

        require(decision["project"] == meta["project"], "Project mismatch: " + sid)
        src_path = root / BUNDLES / rel_from_bundles
        require(src_path.is_file(), "Missing source file: " + str(src_path))
        raw = src_path.read_bytes()
        digest = sha(raw)
        require(digest == meta["source_sha256"], "Source SHA mismatch: " + sid)

        text = raw.decode("utf-8")
        lines = text.splitlines()
        executable = executable_lines(text)
        headers = runtime["header_lines"](text)

        positions = sorted(set(selected + decision["root_lines"] + decision["sink_lines"] + decision.get("context_lines", [])))
        for n in positions:
            require(type(n) is int and 1 <= n <= len(lines) and n in executable and n not in headers,
                    f"Line is not an executable body statement: {sid}:{n}")

        poc_bytes = poc["text"].encode("utf-8")
        git_blob = hashlib.sha1(b"blob " + str(len(poc_bytes)).encode() + b"\0" + poc_bytes).hexdigest()
        require(sha(poc_bytes) == poc["sha256"] and git_blob == poc["git_blob_sha"] == poc["tree_blob_sha"],
                "PoC snapshot mismatch: " + sid)
        poc_lines = poc["text"].splitlines()
        poc_anchors = []
        for marker in decision["poc_markers"]:
            matched = [{"line": n, "text": line.strip()} for n, line in enumerate(poc_lines, 1) if marker in line]
            require(bool(matched), f"PoC marker missing: {decision['project']}: {marker}")
            poc_anchors.append({"marker": marker, "matches": matched})
        if selected:
            require(bool(poc_anchors), "Missing PoC anchors: " + sid)
            require(all(isinstance(decision.get(k), str) and decision[k].strip()
                        for k in ["root_cause", "static_call_path", "counterevidence"]), "Incomplete static assessment: " + sid)

        compiled = next((r for r in compile_rows[bucket]
                         if r.get("sample_id") == sid and r.get("source_sha256") == digest), None)
        compile_ok = bool(compiled and (compiled.get("solc_ok") == "1" or compiled.get("result") == "passed"))
        if compile_ok:
            cver = compiled.get("version", compiled.get("compiler_version"))
            cflags = " ".join(runtime["compiler_args"](meta["compiler"]))
            require(cver == meta["compiler"]["version"] and cflags == compiled["compiler_flags"],
                    "Saved compiler flags differ: " + sid)

        binding_rec = bindings_by_id.get(sid)
        if sid in REQUIRED_INDIRECT_IDS:
            require(binding_rec is not None and binding_rec["binding_match"] is True,
                    "Missing raw archive RPC binding: " + sid)
            require(binding_rec["expected_source_address"].lower() == meta["source_address"].lower(),
                    "Historical relation differs from selected source: " + sid)

        cat = decision["notion_category"]
        legacy_rec = legacy_by_id.get(sid)
        if legacy_rec:
            require(legacy_rec["poc_sha256"] == poc["sha256"], "Legacy binding PoC changed: " + sid)
        binding_scope = source_binding_scope(meta, poc["text"], binding_rec, legacy_rec)
        if selected:
            require(binding_scope != "unresolved_historical_relation",
                    "Indirect PoC caller requires retained historical relation: " + sid)
            require(compile_ok, "Proposed case requires saved exact-source compile pass: " + sid)
            require(cat in allowed_cats and cat.casefold() not in domain_tags_lower,
                    f"Invalid Notion category for {sid}: {cat}")
            require(re.fullmatch(r"[a-z][a-z0-9_]*", cat), "Category must be snake_case")
            entry = {
                "name": meta["original_source_filename"],
                "path": rel_from_bundles,
                "pragma": meta["compiler"]["version"],
                "source": meta["expected_source"],
                "vulnerabilities": [{"category": cat, "lines": selected}],
            }
            require(set(entry) == {"name", "path", "pragma", "source", "vulnerabilities"}, "Schema mismatch")
            proposed.append(entry)
        else:
            require(cat is None, "Held/rejected case must not have exported category: " + sid)

        rec = copy.deepcopy(decision)
        rec.update(
            bucket=bucket,
            source_path=(BUNDLES / rel_from_bundles).as_posix(),
            source_sha256=digest,
            saved_compile_passed=compile_ok,
            saved_compile=compiled,
            poc_url=meta["poc"],
            poc_snapshot_key=poc_key,
            poc_sha256=poc["sha256"],
            poc_git_blob_sha=git_blob,
            poc_evidence=poc_anchors,
            notion_url=notion_url,
            historical_binding=binding_rec,
            legacy_historical_binding=legacy_rec,
            source_binding_scope=binding_scope,
            historical_binding_scope=("Retained relation responses validated offline; code presence may be summarized. Not source/runtime equality."
                                      if binding_rec else "No new archive relation in this proposal; see saved source/PoC provenance."),
            runtime_source_equality_verified=False,
            poc_anchor_scope="static_call_path" if poc_anchors else "snapshot_integrity_only; no reconstructed path claimed",
            review_request="Reviewer: check primary category, source/line/PoC path, controls and evidence gaps; no promotion approval inferred.",
            source_evidence=[
                {
                    "line": n,
                    "text": lines[n - 1],
                    "roles": [r for r, pos in [
                        ("label", selected),
                        ("root", decision["root_lines"]),
                        ("sink", decision["sink_lines"]),
                        ("context", decision.get("context_lines", [])),
                    ] if n in pos],
                }
                for n in positions
            ],
            human_approved=False,
            compile_rerun=False,
            exploit_replayed=False,
            promoted=False,
        )
        reviews.append(rec)

    # Verify generated GT entries resolve cleanly with evaluation_identity.Catalog
    sys.path.insert(0, str(root / "_tools"))
    import evaluation_identity as ei  # noqa: E402
    cat_check = ei.Catalog(proposed)
    require(len(cat_check.entries) == len(proposed), "Catalog identity collision")

    accepted = [r for r in reviews if r["status"] == "proposed"]
    rejected = [r for r in reviews if r["status"] == "reject_code_contradicts_notion"]
    held = [r for r in reviews if r["status"] == "hold_compile"]
    non_exported = [r for r in reviews if r["status"] != "proposed"]
    require(len({r["source_sha256"] for r in accepted}) == len(accepted), "Duplicate proposed source SHA-256")
    counts = {
        "total": len(reviews),
        "proposed": len(accepted),
        "non_exported": len(non_exported),
        "reject_code_contradicts_notion": len(rejected),
        "hold_compile": len(held),
        "proposed_from_01_verified_55": sum(r["source_batch"] == "01_verified_55" for r in accepted),
        "proposed_from_expansion_15": sum(r["source_batch"] == "expansion_15" for r in accepted),
        "proposed_from_remaining_195": sum(r["source_batch"] == "remaining_195" for r in accepted),
    }
    require(counts == ledger["expected_counts"], f"Count mismatch: {counts} != {ledger['expected_counts']}")
    require({identity(e) for e in proposed}.isdisjoint({r["sample_id"] for r in non_exported}),
            "Non-proposed case leaked into GT")

    summary = {
        **counts,
        "proposed_label_positions": sum(len(r["proposed_lines"]) for r in accepted),
        "categories": dict(sorted(Counter(r["notion_category"] for r in accepted).items())),
        "statuses": dict(sorted(Counter(r["status"] for r in reviews).items())),
        "historical_rpc_address_relations_validated": len(bindings_by_id),
        "legacy_address_relations_validated": len(legacy_by_id),
        "proposed_source_binding_scopes": dict(sorted(Counter(r["source_binding_scope"] for r in accepted).items())),
        "proposed_label_origins": dict(sorted(Counter(r["label_source_origin"] for r in accepted).items())),
    }

    gt_bytes = encoded(proposed)
    common = {
        "schema_version": 1,
        "profile": policy["profile"],
        "baseline_commit": ledger["baseline_commit"],
        "review_date": ledger["review_date"],
        "human_approved": False,
        "compile_rerun": False,
        "exploit_replayed": False,
        "promotion_performed": False,
        "policy_file": str(POLICY),
        "policy_sha256": sha((root / POLICY).read_bytes()),
        "decisions_file": str(DECISIONS),
        "decisions_sha256": sha((root / DECISIONS).read_bytes()),
        "historical_bindings_file": str(BINDINGS),
        "historical_bindings_sha256": sha((root / BINDINGS).read_bytes()),
        "legacy_bindings_file": str(LEGACY_BINDINGS),
        "legacy_bindings_sha256": sha((root / LEGACY_BINDINGS).read_bytes()),
        "locked_baseline_inputs": ledger["locked_inputs"],
        "imported_audit_sha256": ledger["audit_inputs"],
        "method": ledger["method"],
        "historical_binding_evidence_scope": policy["binding_evidence_scope"],
        "summary": summary,
    }
    manifest_out = {
        **common,
        "role": "Unapproved Notion-taxonomy proposal; separate from final.json and DASP proposals",
        "ground_truth_file": str(GT_OUT),
        "ground_truth_sha256": sha(gt_bytes),
        "source_files": {r["source_path"]: r["source_sha256"] for r in accepted},
    }

    csv_buf = io.StringIO(newline="")
    fields = [
        "sample_id", "project", "source_batch", "prior_cohort", "status", "notion_category",
        "notion_type_raw", "notion_root_cause_raw", "label_source_origin",
        "proposed_lines", "root_lines", "sink_lines", "saved_compile_passed",
        "historical_binding_ref", "source_path", "source_sha256", "poc_url", "notion_url", "note",
        "source_binding_scope", "evidence_gap",
    ]
    writer = csv.DictWriter(csv_buf, fieldnames=fields, lineterminator="\n")
    writer.writeheader()
    for r in reviews:
        writer.writerow({k: ";".join(map(str, r[k])) if isinstance(r.get(k), list) else ("" if r.get(k) is None else r[k]) for k in fields})

    readme_txt = (
        "Notion-Taxonomy Proposed Ground Truth (2026-12-06)\n"
        "==================================================\n\n"
        f"- Profile: {policy['profile']} (1 primary vulnerability label per case from Notion Type/Root cause; domain tags stripped from category and preserved in notion_type_raw).\n"
        "- Baseline commit: b81fcc10e3f701aad15f717969d294e0df536444 (review/dataset-bundles-2026-12-05).\n"
        f"- Total reviewed dispositions: {counts['total']} -> {counts['proposed']} proposed ({summary['proposed_label_positions']} statement positions), "
        f"{counts['non_exported']} non-exported, including {counts['hold_compile']} hold_compile.\n"
        f"- Status counts: {json.dumps(summary['statuses'], sort_keys=True)}\n"
        f"- {len(bindings_by_id)} current and {len(legacy_by_id)} selected legacy historical relations validated offline (28 distinct proposed IDs; Rico overlaps). Raw relation responses are retained; large runtime code and the Orion receipt are summaries, not compiled-runtime equality proofs. Legacy Rico evidence additionally covers flash selector routing.\n"
        f"- Label origins: {json.dumps(summary['proposed_label_origins'], sort_keys=True)}. PoC/README fallback is explicitly labeled when Notion content is unavailable.\n"
        "- Imported audit records are retained under imported_audits/. All 265 case IDs are preserved; excluded duplicate/secondary contracts are not safe/negative labels.\n"
        "- Scope excludes the 41 raw/no-GT IDs and 7 old/reference IDs. This extends the prior 70-case Notion profile, not the narrower 47-case DASP proposals.\n"
        "- Baseline files final.json (33), ground_truth_body_only.json (33), ground_truth_with_declarations.json (55), ground_truth_proposed_36.json (36), ground_truth_expansion_proposed.json (11), .sol files, and manifest.json are UNTOUCHED.\n"
        "- human_approved=false, compile_rerun=false, exploit_replayed=false, promotion_performed=false.\n"
    ).encode("utf-8")

    return {
        GT_OUT: gt_bytes,
        REPORT / "proposal_manifest.json": encoded(manifest_out),
        REPORT / "review.json": encoded({**common, "cases": reviews}),
        REPORT / "review.csv": csv_buf.getvalue().encode("utf-8"),
        REPORT / "summary.json": encoded(common),
        REPORT / "non_exported.json": encoded({**common, "cases": non_exported}),
        REPORT / "README.txt": readme_txt,
    }, summary


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument("--check", action="store_true", help="Verify generated files match disk without writing")
    args = parser.parse_args()
    outputs, summary = build(args.root)
    for rel, raw in outputs.items():
        path = args.root / rel
        if args.check:
            require(path.is_file() and path.read_bytes() == raw, "Missing/stale output: " + str(rel))
        else:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(raw)
    print(json.dumps({"result": "passed" if args.check else "exported", **summary}, ensure_ascii=False))


if __name__ == "__main__":
    main()
