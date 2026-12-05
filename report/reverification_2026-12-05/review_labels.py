#!/usr/bin/env python3
"""Document label-quality findings against the locked local verification results."""
import csv
import hashlib
import json
from pathlib import Path

OUT = Path(__file__).resolve().parent
ROOT = OUT.parents[1]
SB = ROOT / "smartbugs_format"


def load(path):
    return json.loads(path.read_text(encoding="utf-8"))


def main():
    summary = load(OUT / "summary.json")
    entries = load(SB / "vulnerabilities_verified_combined.json")
    provenance = load(SB / "notion_marked_evidence/provenance.json")["candidates"]
    by_name = {r["name"]: r for r in provenance}
    cases = {
        "Auctus": {270: "(bool success,) = _exchange.call", 271: "require(success,"},
        "Dexible": {3806: "(bool s, ) = rr.router.call", 3808: "if(!s)", 3809: "revert("},
        "Rico": {1038: "(ok, result) = code.call(data);", 1039: "if (!ok) bubble(result);",
                 671: "function bubble(bytes memory data)", 674: "revert(add(32, data), size)"},
        "Dough Finance": {2830: "(flashloanVars.sent, ) = flashloanVars.paraSwapContract.call",
                          2831: "if (!flashloanVars.sent) revert"},
    }
    evidence = []
    for entry in entries:
        project = by_name[entry["name"]]["project"]
        if project not in cases:
            continue
        assert any(v["category"] == "unchecked_low_level_calls" for v in entry["vulnerabilities"])
        source = SB / entry["path"]
        text = source.read_text(encoding="utf-8").splitlines()
        for line, expected in cases[project].items():
            assert expected in text[line - 1], (project, line)
        evidence.append({
            "project": project, "name": entry["name"],
            "path_from_root": "smartbugs_format/" + entry["path"],
            "source_sha256": hashlib.sha256(source.read_bytes()).hexdigest(),
            "category": "unchecked_low_level_calls",
            "annotated_lines": sorted({n for v in entry["vulnerabilities"] for n in v["lines"]}),
            "return_value_handling": [{"line": n, "code": text[n - 1].strip()} for n in cases[project]],
        })
    assert len(evidence) == len(cases)

    notion = summary["exports"]["vulnerabilities_notion_marked.json"]
    combined = summary["exports"]["vulnerabilities_verified_combined.json"]
    legacy = summary["compilation"]["legacy"]
    clean_names = {e["name"] for e in entries}
    with (OUT / "audit_issues.csv").open(encoding="utf-8-sig", newline="") as stream:
        audit = list(csv.DictReader(stream))
    expected_historical_source_warnings = [r["key"] for r in audit if r["check"] == "gt_file_thua"]
    assert len(expected_historical_source_warnings) == 6
    assert set(expected_historical_source_warnings).issubset(clean_names)

    findings = [
        {"priority": "P1", "kind": "label_semantics", "id": "arbitrary_call_vs_unchecked_return",
         "affected_count": len(evidence),
         "finding": "At least four of the six unchecked_low_level_calls labels point at calls whose success is explicitly checked.",
         "impact": "These locations do not substantiate unchecked-return-value labels; category scoring can penalize correct detector output.",
         "cause": "crawl.py maps both Call/Delegatecall and Arbitrary call tags to unchecked_low_level_calls; clean exports inherit these categories.",
         "action": "Review the category policy and all six labels against incident root causes before DASP category evaluation. No automatic relabeling was applied.",
         "reference": "https://swcregistry.io/docs/SWC-104/"},
        {"priority": "P2", "kind": "annotation_granularity", "id": "function_headers_in_line_labels",
         "affected_count": notion["line_kinds"]["function_header"],
         "finding": "24 of 91 Notion label locations are in function headers, including multiline parameters/modifiers.",
         "impact": "Annotation matching is valid, but these labels do not all identify individual faulty statements; strict line-level scoring needs a declared policy.",
         "action": "Use notion_locations.csv to distinguish function-header locations from body locations; preserve source annotations."},
        {"priority": "P2", "kind": "legacy_compile", "id": "premia_flatten_compile_error",
         "affected_count": len(legacy["failures"]),
         "finding": "The legacy Premia flattened contract fails compilation: Identifier is not a function name or not unique.",
         "impact": "This sample cannot be used directly by compiler-dependent tools; it is outside the cleaned 71-contract set.",
         "action": "Fix the flattening/import alias handling or explicitly exclude this legacy sample from compiler-dependent evaluation."},
        {"priority": "INFO", "kind": "environment", "id": "legacy_compilers_unavailable",
         "affected_count": len(legacy["unavailable"]),
         "finding": "43 legacy samples require 19 solc versions absent from this environment; downloading was blocked by DNS resolution.",
         "impact": "This run newly compiled 223 of 266 legacy samples: 222 passed and Premia failed. The other 43 remain unverified by compilation in this run.",
         "action": "Install the exact missing compiler versions in an authorized environment and rerun the verification; see summary.json."},
        {"priority": "INFO", "kind": "coverage", "id": "clean_set_covers_seven_categories",
         "affected_count": 2,
         "finding": "The cleaned exports cover seven of the nine requested categories; time_manipulation and short_addresses have no clean examples.",
         "impact": "Coverage of all nine categories cannot be claimed for the clean set.",
         "action": "Report category counts explicitly when evaluating tools."},
    ]
    review = {
        "verdict_vi": "Đạt kiểm tra toàn vẹn và tái lập snapshot; cần review category trước khi coi đây là ground truth DASP đã xác minh toàn bộ.",
        "verification_summary": {
            "notion_contracts": notion["contracts"], "notion_locations": notion["unique_locations_per_contract"],
            "poc_supplement_contracts": 2, "combined_contracts": combined["contracts"],
            "combined_locations": combined["unique_locations_per_contract"],
            "unit_tests": summary["unit_tests"],
            "clean_compilation": {"total": 71, "passed": summary["compilation"]["clean_combined"]["passed"]},
            "clean_snapshot_integrity_passed": summary["clean_snapshot_integrity_passed"],
            "uranium_exact_cached_runtime_match": summary["uranium_runtime"]["exact_match"],
            "raw_data": summary["raw_data"], "cache_checks": summary["cache_checks"],
            "input_files_unchanged": summary["input_files_unchanged"],
        },
        "findings": findings,
        "category_review_evidence": evidence,
        "legacy_audit_interpretation": {
            "six_extra_flatten_warnings_are_expected_restored_sources": expected_historical_source_warnings,
            "slither_warning_count_from_old_report_only": sum(r["check"] == "slither_loi" for r in audit),
            "slither_rerun": False,
            "mirror_extra_ignored_file": summary["mirror"]["ignored_non_dataset_files"],
        },
        "scope_limits": summary["limitations"],
        "dataset_sources_labels_and_old_evidence_modified": False,
        "reproduce": ["python3 report/reverification_2026-12-05/verify.py --root .",
                      "python3 report/reverification_2026-12-05/review_labels.py"],
    }
    assert review["verification_summary"]["clean_snapshot_integrity_passed"]
    (OUT / "review.json").write_text(json.dumps(review, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    with (OUT / "findings.csv").open("w", encoding="utf-8-sig", newline="") as stream:
        fields = ["priority", "kind", "id", "affected_count", "finding", "impact", "action", "reference"]
        writer = csv.DictWriter(stream, fields, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(findings)
    print("Review saved:", OUT / "review.json")


if __name__ == "__main__":
    main()
