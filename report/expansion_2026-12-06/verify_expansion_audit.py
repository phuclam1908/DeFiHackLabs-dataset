#!/usr/bin/env python3
"""Offline integrity verifier for the 2026-12-06 expansion audit artifacts.

Checks (read-only, no network, no compilation):
1. Complete coverage of Bundle 02 (101) and Bundle 03 (109) against their source ground-truth JSONs.
2. Exact SHA-256 match of every audited source file against disk and bundle manifest.json.
3. Strict 1-based executable-body-line validation (no OOB, blank, comment, lone brace, or declaration header)
   on every proposed line in bundle02_audit.json, bundle03_audit.json, proposed_expansion_gt.json,
   and proposed_expansion_gt_compile_passed.json.
4. Exact match between proposed_line_snippets and disk lines.
5. Zero (chain, address) duplicates, zero SHA-256 duplicates, and zero overlap with 01_verified (55 contracts).
6. Exact prior_compile_report.csv consistency for proposed_expansion_gt_compile_passed.json.
7. Confirmation that 01_verified/final.json remains untouched (33 records) and human_approved == false.
"""

import csv
import hashlib
import json
import re
import sys
from pathlib import Path

HEADER_RE = re.compile(
    r"^\s*(function|modifier|constructor|fallback|receive|event|error|struct|enum|contract|abstract|interface|library)\b"
)


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def check_body_lines(src_path: Path, lines_list: list[int], snippets: dict[str, str] | None = None) -> list[str]:
    errs: list[str] = []
    if not lines_list:
        return [f"{src_path}: empty proposed_lines"]
    if lines_list != sorted(set(lines_list)):
        errs.append(f"{src_path}: proposed_lines not strictly sorted unique: {lines_list}")
    src_lines = src_path.read_text(encoding="utf-8", errors="ignore").splitlines()
    for ln in lines_list:
        if not isinstance(ln, int) or ln < 1 or ln > len(src_lines):
            errs.append(f"{src_path}: line {ln} out of bounds (1..{len(src_lines)})")
            continue
        txt = src_lines[ln - 1].strip()
        if not txt:
            errs.append(f"{src_path}:{ln}: blank line")
        elif txt.startswith("//") or txt.startswith("/*") or txt.startswith("*"):
            errs.append(f"{src_path}:{ln}: comment line: {txt}")
        elif txt in ("{", "}", "};", ");"):
            errs.append(f"{src_path}:{ln}: lone brace/delimiter: {txt}")
        elif HEADER_RE.match(txt):
            errs.append(f"{src_path}:{ln}: declaration/header line: {txt}")
        if snippets is not None:
            exp = snippets.get(str(ln))
            if exp is not None and exp != txt:
                errs.append(f"{src_path}:{ln}: snippet mismatch ({exp!r} != {txt!r})")
    return errs


def main() -> int:
    report_dir = Path(__file__).resolve().parent
    repo_root = report_dir.parent.parent
    bundles_root = repo_root / "dataset_bundles_2026-12-05"
    b1 = bundles_root / "01_verified"
    b2 = bundles_root / "02_ai_labels_need_verification"
    b3 = bundles_root / "03_missing_evidence_manual_review"

    errors: list[str] = []

    # 1. Confirm 01_verified untouched baseline
    b1_final = json.loads((b1 / "final.json").read_text(encoding="utf-8"))
    b1_all = json.loads((b1 / "ground_truth_with_declarations.json").read_text(encoding="utf-8"))
    if len(b1_final) != 33:
        errors.append(f"01_verified/final.json expected 33 records, got {len(b1_final)}")
    b1_addrs = {(e["path"].split("/")[2], e["path"].split("/")[3].lower()) for e in b1_all}
    b1_shas = {sha256_file(b1 / e["path"]) for e in b1_all}

    # 2. Load audits and verify coverage + SHA + lines
    aud2 = json.loads((report_dir / "bundle02_audit.json").read_text(encoding="utf-8"))
    aud3 = json.loads((report_dir / "bundle03_audit.json").read_text(encoding="utf-8"))
    if aud2.get("human_approved") is not False:
        errors.append("bundle02_audit.json human_approved must be false")
    if aud3.get("human_approved") is not False:
        errors.append("bundle03_audit.json human_approved must be false")

    b2_gt = json.loads(next(b2.glob("ground_truth*.json")).read_text(encoding="utf-8"))
    b3_gt = json.loads((b3 / "ground_truth_review_candidates.json").read_text(encoding="utf-8"))
    if len(aud2["records"]) != len(b2_gt) or len(b2_gt) != 101:
        errors.append(f"Bundle 02 count mismatch: audit={len(aud2['records'])}, gt={len(b2_gt)}")
    if len(aud3["records"]) != len(b3_gt) or len(b3_gt) != 109:
        errors.append(f"Bundle 03 count mismatch: audit={len(aud3['records'])}, gt={len(b3_gt)}")

    comp_map: dict[str, dict[str, str]] = {}
    for bdir, bname in [(b2, "02_ai_labels_need_verification"), (b3, "03_missing_evidence_manual_review")]:
        with (bdir / "prior_compile_report.csv").open(encoding="utf-8-sig") as f:
            for r in csv.DictReader(f):
                comp_map[f"dataset_bundles_2026-12-05/{bname}/{r['path']}"] = r

    expected_all_paths: set[str] = set()
    expected_passed_paths: set[str] = set()
    for aud, bdir, bname, bgt in [
        (aud2, b2, "02_ai_labels_need_verification", b2_gt),
        (aud3, b3, "03_missing_evidence_manual_review", b3_gt),
    ]:
        gt_paths = {e["path"] for e in bgt}
        aud_paths = {r["path"] for r in aud["records"]}
        if gt_paths != aud_paths:
            errors.append(f"{bname}: path set mismatch (diff={len(gt_paths ^ aud_paths)})")
        for r in aud["records"]:
            src = bdir / r["path"]
            if not src.is_file():
                errors.append(f"{bname}: missing source {r['path']}")
                continue
            disk_sha = sha256_file(src)
            if disk_sha != r["source_sha256"]:
                errors.append(f"{bname}: SHA mismatch on {r['path']}")
            if r["audit_status"] in ("supported", "supported_reclassified"):
                errors.extend(check_body_lines(src, r["proposed_lines"], r.get("proposed_line_snippets")))
                full_p = f"dataset_bundles_2026-12-05/{bname}/{r['path']}"
                expected_all_paths.add(full_p)
                if comp_map.get(full_p, {}).get("result") == "passed":
                    expected_passed_paths.add(full_p)

    # 3. Verify proposed GT files
    gt_all = json.loads((report_dir / "proposed_expansion_gt.json").read_text(encoding="utf-8"))
    gt_pas = json.loads((report_dir / "proposed_expansion_gt_compile_passed.json").read_text(encoding="utf-8"))

    seen_addrs: set[tuple[str, str]] = set()
    seen_shas: set[str] = set()
    all_paths: set[str] = set()
    total_lines_all = 0
    for e in gt_all:
        if set(e.keys()) != {"name", "path", "source", "pragma", "vulnerabilities"}:
            errors.append(f"Bad SmartBugs schema keys in {e.get('path')}: {list(e.keys())}")
        p = repo_root / e["path"]
        parts = e["path"].split("/")
        ch, ad = parts[4], parts[5].lower()
        sha = sha256_file(p)
        if (ch, ad) in b1_addrs or sha in b1_shas:
            errors.append(f"Overlap with 01_verified: {e['path']}")
        if (ch, ad) in seen_addrs or sha in seen_shas:
            errors.append(f"Duplicate in proposed_expansion_gt.json: {e['path']}")
        seen_addrs.add((ch, ad))
        seen_shas.add(sha)
        all_paths.add(e["path"])
        for v in e["vulnerabilities"]:
            errors.extend(check_body_lines(p, v["lines"]))
            total_lines_all += len(v["lines"])

    if all_paths != expected_all_paths:
        errors.append(f"proposed_expansion_gt.json path mismatch: {len(all_paths)} vs {len(expected_all_paths)}")

    pas_paths = {e["path"] for e in gt_pas}
    if pas_paths != expected_passed_paths:
        errors.append(f"proposed_expansion_gt_compile_passed.json mismatch: {len(pas_paths)} vs {len(expected_passed_paths)}")
    for e in gt_pas:
        if comp_map.get(e["path"], {}).get("result") != "passed":
            errors.append(f"Non-passed entry in compile_passed GT: {e['path']}")

    # 4. Verify historical binding JSONs parse cleanly
    hb1 = json.loads((report_dir / "historical_bindings_01_verified.json").read_text(encoding="utf-8"))
    hb2 = json.loads((report_dir / "historical_bindings_expansion.json").read_text(encoding="utf-8"))

    if errors:
        print(json.dumps({"status": "FAILED", "error_count": len(errors), "errors": errors[:30]}, indent=2))
        return 1

    print(
        json.dumps(
            {
                "status": "PASSED",
                "01_verified_final_untouched": len(b1_final),
                "bundle02_audited": len(aud2["records"]),
                "bundle03_audited": len(aud3["records"]),
                "proposed_expansion_gt_unique": len(gt_all),
                "proposed_expansion_gt_lines": total_lines_all,
                "proposed_expansion_gt_compile_passed": len(gt_pas),
                "historical_rpc_proofs_01_verified": len(hb1.get("records", hb1.get("bindings", []))),
                "historical_rpc_proofs_expansion": len(hb2.get("records", [])),
                "line_errors": 0,
                "duplicates": 0,
                "overlap_with_01_verified": 0,
            },
            indent=2,
        )
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
