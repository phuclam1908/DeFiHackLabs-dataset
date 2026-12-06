#!/usr/bin/env python3
"""Export reviewed dataset proposals without modifying final, snapshots or source.

python3 _tools/build_semantic_proposal.py
python3 _tools/build_semantic_proposal.py --check
"""
from pathlib import Path
from collections import Counter
import argparse
import copy
import csv
import hashlib
import io
import json
import re
import runpy

BUNDLE = Path("dataset_bundles_2026-12-05/01_verified")
REPORT = Path("report/semantic_review_2026-12-06")
DECISIONS = Path("labels/semantic_review_2026-12-06.json")
POLICY = Path("labels/taxonomy_policy_2026-12-06.json")
GT_NAME = "ground_truth_proposed_36.json"
STATUSES = {"proposed", "hold_binding", "hold_taxonomy", "hold_lines_and_taxonomy", "reject_current_category"}
RELATIONS = {
    "HPAY": ("0xf8bc1434f3c5a7af0be18c00c675f7b034a002f0", 22280853, "EIP-1967 implementation slot"),
    "XBridge": ("0x47ddb6a433b76117a98fbeab5320d8b67d468e31", 19723700, "implementation() getter; zero EIP-1967 slot does not defeat this relation"),
    "Orion Protocol": ("0xb5599f568d3f3e6113b286d010d2bca40a7745aa", 16542147, "Exchange to PoolFunctionality module relation"),
    "Omni NFT": ("0xebe72cdafebc1abf26517dd64b28762df77912a9", 15114361, "Pool reserve nToken and nToken implementation relation"),
    "Nomad Bridge": ("0x5d94309e5a0090b165fa4181519701637b6daeba", 15259100, "Inspect proxy/beacon layout and historical implementation/root state"),
    "SNOOD": ("0xd45740ab9ec920bedbd9bab2e863519e59731941", 14983660, "Historical proxy implementation and source relation"),
}
SAVED_BINDINGS = {"GYMNetwork", "PredyFinance", "SafeMoon", "GoodDollar", "PancakeBunny", "Uranium", "Rari Capital", "HundredFinance"}


def load(path):
    return json.loads(path.read_text(encoding="utf-8"))


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def encoded(value):
    return (json.dumps(value, ensure_ascii=False, indent=2) + "\n").encode()


def require(condition, message):
    if not condition:
        raise ValueError(message)


def identity(entry):
    parts = Path(entry["path"]).parts
    require(len(parts) >= 4 and re.fullmatch(r"0x[0-9a-f]{40}", parts[-2]), "Missing chain/address identity")
    return parts[-3] + "_" + parts[-2] + ".sol"


def executable_lines(text):
    # Preserve line positions while masking comments; string literals remain code.
    tokens = re.compile(r'"(?:\\.|[^"\\])*"|\'(?:\\.|[^\'\\])*\'|//[^\n]*|/\*[\s\S]*?\*/')
    masked = tokens.sub(lambda m: re.sub(r"[^\n]", " ", m[0]) if m[0].startswith(("//", "/*")) else m[0], text)
    return {i for i, line in enumerate(masked.splitlines(), 1) if line.strip()}


def binding(project, meta, poc_text, external_records):
    result = {
        "source_address": meta["source_address"],
        "source_address_literal_in_saved_poc": meta["source_address"].lower() in poc_text.lower(),
        "source_selection_uses_implementation": meta.get("uses_implementation", False),
        "manifest_historical_block": meta.get("historical_block"),
        "status": "direct_address_and_static_call_path; no new historical runtime equality check",
    }
    if project in SAVED_BINDINGS:
        matches = [r for r in external_records if r.get("project") == project and
                   (r.get("recommended_target_address") == meta["source_address"] or r.get("source_address") == meta["source_address"])]
        require(bool(matches), "Missing saved historical binding: " + project)
        rec = matches[0]
        result.update(status="historical_relation_in_saved_ext20_report", evidence_scope=rec["evidence_scope"],
                      saved_verification_checks=rec.get("verification_checks", {}),
                      saved_onchain_observations=rec.get("onchain_evidence", {}),
                      evidence_file="smartbugs_format/notion_marked_evidence/external_verification_20.json",
                      record_name=rec["name"])
    if project in RELATIONS:
        caller, block, method = RELATIONS[project]
        result.update(caller_address=caller, historical_block=block, relation_method=method)
        if project in {"HPAY", "XBridge"}:
            result.update(status="historical_relation_observed_in_resume_notes_only", raw_response_retained=False,
                          evidence_file="RESUME.md", evidence_limitation="Prior read-only observations are notes, not retained raw RPC responses or new execution.")
        else:
            result.update(status="unresolved_historical_relation", raw_response_retained=False,
                          evidence_file=str(REPORT / "binding_attempts.json"))
    return result


def build(root, decisions=None):
    root = Path(root).resolve()
    ledger = copy.deepcopy(decisions) if decisions is not None else load(root / DECISIONS)
    policy = load(root / POLICY)
    require(ledger["human_approved"] is False and policy["human_approved"] is False, "A proposal must not claim human approval")
    evidence_files = [REPORT / "binding_attempts.json", Path("RESUME.md"),
                      REPORT / "peer_historical_bindings.json", REPORT / "peer_binding_assessment.json",
                      REPORT / "PR_REVIEW.md"]
    evidence_digests = {str(p): sha((root / p).read_bytes()) for p in evidence_files}
    attempts = load(root / REPORT / "binding_attempts.json")
    require(set(attempts["unresolved"]) == {"Orion Protocol", "Omni NFT", "Nomad Bridge", "SNOOD"},
            "Unexpected unresolved historical bindings")
    for relative, digest in ledger["locked_inputs"].items():
        require(sha((root / relative).read_bytes()) == digest, "Reviewed input changed: " + relative)
    runtime = runpy.run_path(str(root / BUNDLE / "verify.py"))
    manifest, _, baseline_counts = runtime["validate"](root / BUNDLE)
    full = load(root / BUNDLE / "ground_truth_with_declarations.json")
    final = load(root / BUNDLE / "final.json")
    entries = {identity(e): e for e in full}
    final_by_id = {identity(e): e for e in final}
    require(len(entries) == len(full) == 55 and len(final_by_id) == 33, "Unexpected baseline population")
    cases = ledger["cases"]
    require(len(cases) == 55 and len({c["sample_id"] for c in cases}) == 55 and
            {c["sample_id"] for c in cases} == set(entries), "Decisions must cover all 55 identities exactly once")
    inputs_path = root / "smartbugs_format/notion_marked_evidence/inputs.json"
    inputs = load(inputs_path)
    provenance = load(root / "smartbugs_format/notion_marked_evidence/provenance.json")
    provenance = {c["name"]: c for c in provenance["candidates"]}
    external = load(root / "smartbugs_format/notion_marked_evidence/external_verification_20.json")
    with (root / BUNDLE / "compile_report.csv").open(encoding="utf-8", newline="") as stream:
        compiles = list(csv.DictReader(stream))
    proposed, reviews = [], []
    for decision in sorted(cases, key=lambda c: c["sample_id"]):
        key = decision["sample_id"]
        old = entries[key]
        meta = manifest["cases"][key]
        require(decision["project"] == meta["project"], "Project/identity mismatch: " + key)
        require(decision["status"] in STATUSES, "Unknown decision status")
        expected_cohort = "final_33" if key in final_by_id else "difference_22"
        require(decision["cohort"] == expected_cohort, "Incorrect cohort: " + key)
        raw = (root / BUNDLE / old["path"]).read_bytes()
        text = raw.decode("utf-8")
        lines = text.splitlines()
        digest = sha(raw)
        require(digest == meta["source_sha256"] == manifest["source_files"][old["path"]] == provenance[key]["flatten_sha256"], "Source binding mismatch: " + key)
        compiled = next((r for r in compiles if r["sample_id"] == key and r["source_sha256"] == digest and r["solc_ok"] == "1"), None)
        require(compiled is not None and compiled["version"] == old["pragma"], "Missing hash-matched saved compile: " + key)
        expected_flags = " ".join(runtime["compiler_args"](meta["compiler"]))
        require(compiled["compiler_flags"] == expected_flags, "Saved compiler flags differ: " + key)
        executable = executable_lines(text)
        headers = runtime["header_lines"](text)
        selected = decision["proposed_lines"]
        require(selected == sorted(set(selected)), "Unsorted/duplicate proposed lines: " + key)
        require(bool(selected) == (decision["status"] == "proposed"), "Only accepted proposals can export labels: " + key)
        reviewed_positions = set(selected + decision["root_lines"] + decision["sink_lines"] + decision.get("context_lines", []))
        for n in reviewed_positions:
            require(type(n) is int and 1 <= n <= len(lines) and n in executable and n not in headers,
                    "Review location is not an executable body line: " + key + ":" + str(n))
        poc_key = meta["poc"].split("/main/", 1)[1]
        poc = inputs["pocs"][poc_key]
        poc_bytes = poc["text"].encode()
        git_blob = hashlib.sha1(b"blob " + str(len(poc_bytes)).encode() + b"\0" + poc_bytes).hexdigest()
        require(sha(poc_bytes) == poc["sha256"] and git_blob == poc["git_blob_sha"] == poc["tree_blob_sha"], "Saved PoC snapshot mismatch: " + key)
        poc_lines = poc["text"].splitlines()
        poc_anchors = []
        for marker in decision["poc_markers"]:
            matched = [{"line": n, "text": line.strip()} for n, line in enumerate(poc_lines, 1) if marker in line]
            require(bool(matched), "PoC marker missing: " + decision["project"] + ": " + marker)
            poc_anchors.append({"marker": marker, "matches": matched})
        require(bool(poc_anchors), "Missing PoC call-path evidence: " + key)
        categories = sorted({v["category"] for v in old["vulnerabilities"]})
        require(len(categories) == 1, "Expected one reviewed category per case")
        rec = copy.deepcopy(decision)
        rec.update(current_category=categories[0], proposed_category=categories[0] if selected else None,
                   original_label_lines=sorted({n for v in old["vulnerabilities"] for n in v["lines"]}),
                   baseline_final_lines=sorted({n for v in final_by_id[key]["vulnerabilities"] for n in v["lines"]}) if key in final_by_id else None,
                   source_path=(BUNDLE / old["path"]).as_posix(), source_sha256=digest,
                   original_source_filename=old["name"], source_url=old["source"],
                   source_evidence=[{"line": n, "text": lines[n-1], "roles": [role for role, positions in
                       [("label", selected), ("root", decision["root_lines"]), ("sink", decision["sink_lines"]), ("context", decision.get("context_lines", []))] if n in positions]}
                       for n in sorted(reviewed_positions)],
                   original_annotation_evidence=provenance[key].get("markers", []),
                   notion_url=meta.get("notion"), poc_url=meta["poc"], poc_snapshot_key=poc_key,
                   poc_sha256=poc["sha256"], poc_git_blob_sha=git_blob, poc_evidence=poc_anchors,
                   poc_fork_anchors=[{"line": n, "text": line.strip()} for n, line in enumerate(poc_lines, 1) if "createSelectFork" in line or "rollFork" in line],
                   source_binding=binding(decision["project"], meta, poc["text"], external["records"]),
                   compiler=meta["compiler"], saved_compile=compiled,
                   checks={"source_hashes_match": True, "saved_compile_matches_source_and_flags": True,
                           "poc_hash_and_git_blob_match": True, "review_lines_in_exact_body": True},
                   label_origin="assistant_static_review_proposal" if selected else "not_exported_pending_review",
                   human_approved=False, compile_rerun=False, exploit_replayed=False, promoted=False)
        reviews.append(rec)
        if selected:
            proposal = copy.deepcopy(old)
            proposal["vulnerabilities"] = [{"category": categories[0], "lines": selected}]
            runtime["validate_entry"](root / BUNDLE, proposal, meta)
            proposed.append(proposal)
    pending = [r for r in reviews if r["status"] != "proposed"]
    accepted = [r for r in reviews if r["status"] == "proposed"]
    counts = {"total": len(reviews), "proposed": len(proposed), "pending": len(pending),
              "proposed_from_final_33": sum(r["cohort"] == "final_33" for r in accepted),
              "proposed_from_difference_22": sum(r["cohort"] == "difference_22" for r in accepted)}
    require(counts == ledger["expected_counts"], "Population differs from reviewed release counts")
    require({identity(e) for e in proposed}.isdisjoint({r["sample_id"] for r in pending}), "Held case leaked into GT")
    summary = {**counts, "statuses": dict(sorted(Counter(r["status"] for r in reviews).items())),
               "categories": dict(sorted(Counter(r["current_category"] for r in accepted).items())),
               "proposed_label_positions": sum(len(r["proposed_lines"]) for r in accepted)}
    report = {"schema_version": 1, "baseline_commit": ledger["baseline_commit"], "review_date": ledger["review_date"],
              "method": ledger["review_method"], "reviewer": "Codex assistant; user-supplied independent feedback checked against source and cached PoCs",
              "human_approved": False, "policy_file": str(POLICY), "summary": summary,
              "supplementary_evidence_sha256": evidence_digests,
              "baseline_validation": baseline_counts, "compile_rerun": False, "exploit_replayed": False,
              "final_and_snapshots_changed": False, "cases": reviews}
    proposal_bytes = encoded(proposed)
    proposal_manifest = {"schema_version": 1, "role": "Unapproved static-review proposal; not final ground truth or a promotion receipt",
                         "baseline_commit": ledger["baseline_commit"], "human_approved": False,
                         "ground_truth_file": GT_NAME, "ground_truth_sha256": sha(proposal_bytes), "summary": summary,
                         "decisions_file": str(DECISIONS), "decisions_sha256": sha((root / DECISIONS).read_bytes()),
                         "policy_file": str(POLICY), "policy_sha256": sha((root / POLICY).read_bytes()),
                         "locked_baseline_inputs": ledger["locked_inputs"],
                         "supplementary_evidence_sha256": evidence_digests,
                         "source_files": {entries[r["sample_id"]]["path"]: r["source_sha256"] for r in accepted},
                         "compile_rerun": False, "exploit_replayed": False, "promotion_performed": False}
    stream = io.StringIO(newline="")
    fields = ["sample_id", "project", "cohort", "status", "current_category", "proposed_category", "original_label_lines",
              "proposed_lines", "root_lines", "sink_lines", "source_path", "source_sha256", "poc_url", "poc_sha256",
              "confidence", "root_cause", "static_call_path", "counterevidence", "proof_gap", "next_action"]
    writer = csv.DictWriter(stream, fieldnames=fields, lineterminator="\n")
    writer.writeheader()
    for rec in reviews:
        writer.writerow({field: ";".join(map(str, rec[field])) if isinstance(rec.get(field), list) else rec.get(field, "") for field in fields})
    verification = {"schema_version": 1, "baseline_schema_path_source_hash_checks": "passed", "source_and_poc_snapshots_checked": 55,
                    "saved_compile_rows_checked": 55, "proposed_body_labels_checked": summary["proposed_label_positions"],
                    "proposal_schema": "exact five-field SmartBugs schema", "identity": "chain/address, never basename",
                    "compile_rerun": False, "exploit_replayed": False, "final_and_snapshots_changed": False,
                    "commands": ["python3 -B _tools/build_semantic_proposal.py --check", "python3 -B dataset_bundles_2026-12-05/01_verified/verify.py"],
                    "binding_limitations": str(REPORT / "binding_attempts.json")}
    return {BUNDLE / GT_NAME: proposal_bytes, BUNDLE / "proposal_manifest_2026-12-06.json": encoded(proposal_manifest),
            REPORT / "review.json": encoded(report), REPORT / "pending_review.json": encoded({"schema_version": 1, "human_approved": False, "count": len(pending), "cases": pending}),
            REPORT / "review.csv": stream.getvalue().encode(), REPORT / "verification.json": encoded(verification)}, summary


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument("--check", action="store_true", help="Compare regenerated bytes without writing files")
    args = parser.parse_args()
    outputs, summary = build(args.root)
    for relative, raw in outputs.items():
        path = args.root / relative
        if args.check:
            require(path.is_file() and path.read_bytes() == raw, "Missing/stale generated proposal file: " + str(relative))
        else:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(raw)
    print(json.dumps({"result": "passed" if args.check else "exported", **summary}, ensure_ascii=False))


if __name__ == "__main__":
    main()
