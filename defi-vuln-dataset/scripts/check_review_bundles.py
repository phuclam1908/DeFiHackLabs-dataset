#!/usr/bin/env python3
"""Check source links, file paths, copied labels, workbooks and final source isolation."""
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
import argparse
import csv
import json
import re
import subprocess
import sys
import zipfile

import openpyxl
import bundle_runtime as runtime
from evaluation_identity import Catalog


def csv_rows(path):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    ap.add_argument("--packages", type=Path)
    args = ap.parse_args()
    root = args.root.resolve()
    out = args.packages.resolve() if args.packages else root / "dataset_bundles_2026-12-05"
    index = runtime.load(out / "index.json")
    review_path = out / index["semantic_review"]
    assert runtime.sha(review_path.read_bytes()) == index["semantic_review_sha256"]
    quarantine = runtime.load(review_path)["cases"]
    assert len(quarantine) == 8
    assert all(index["assignment"][n] == "03_missing_evidence_manual_review" for n in quarantine)
    sb = root / "smartbugs_format"
    legacy = {e["name"]: e for e in runtime.load(sb / "vulnerabilities.json")}
    current = {e["name"]: e for e in runtime.load(sb / "vulnerabilities_verified_combined.json")}
    pair_set = lambda e: {(v["category"], n) for v in e["vulnerabilities"] for n in v["lines"]}
    checks, frozen_names, identity_audit = {}, set(), []
    corrected, implementation_links = 0, 0
    for role, info in index["packages"].items():
        folder = out / role
        manifest, _, counts = runtime.validate(folder)
        original_members = {name for name, assigned in index["assignment"].items() if assigned == role}
        assert len(original_members) == info["cases"]
        assert original_members.issubset(manifest["cases"])
        assert not frozen_names & original_members
        frozen_names.update(original_members)
        process = subprocess.run([sys.executable, str(folder / "verify.py")], cwd="/tmp", capture_output=True, text=True)
        assert process.returncode == 0, process.stderr
        for spec in manifest["ground_truth_files"]:
            entries = runtime.load(folder / spec["path"])
            assert len(Catalog(entries).entries) == len(entries), "Evaluation must preserve every identity"
            basenames = Counter(e["name"].casefold() for e in entries)
            identity_audit.append({"ground_truth": role + "/" + spec["path"], "records": len(entries),
                                   "chain_address_keys": len(Catalog(entries).entries),
                                   "unsafe_casefold_basename_keys": len(basenames),
                                   "duplicate_basenames": {name: n for name, n in basenames.items() if n > 1}})
            for entry in entries:
                # final may later contain deliberately reviewed new labels; frozen exports must not.
                if spec.get("mutable"):
                    continue
                identity = runtime.sample_id(entry)
                original = current.get(identity) or legacy[identity]
                assert pair_set(entry) == pair_set(original), identity
                assert (folder / entry["path"]).read_bytes() == (sb / original["path"]).read_bytes()
                assert entry["name"] == manifest["cases"][identity]["original_source_filename"]
                assert not re.fullmatch(r"(?:[a-z]+_)?0x[0-9a-f]{40}\.sol", entry["name"])
                if role in {"02_ai_labels_need_verification", "03_missing_evidence_manual_review"} and identity not in current:
                    assert entry["source"] != legacy[identity]["source"]
                    corrected += 1
                    implementation_links += bool(manifest["cases"][identity].get("uses_implementation"))
        workbook = folder / info["excel"]
        with zipfile.ZipFile(workbook) as archive:
            assert archive.testzip() is None
        book = openpyxl.load_workbook(workbook, read_only=True, data_only=True)
        sheet = book["Theo_addr"]
        headers = [c.value for c in sheet[4]]
        rows = [dict(zip(headers, r)) for r in sheet.iter_rows(min_row=5, values_only=True)]
        assert len(rows) == info["cases"]
        assert {r["ID mẫu"] for r in rows} == original_members
        for row in rows:
            if row["Path tới file contract từ thư mục bộ"]:
                assert (folder / row["Path tới file contract từ thư mục bộ"]).is_file()
            assert "github.com" not in row["Source explorer (không phải PoC)"]
            for path in (row["Các file source đi kèm"] or "").splitlines():
                assert (folder / path).is_file()
        if role == "01_verified":
            assert sum(r["Cần xác định dòng trong thân hàm?"] == "Có" for r in rows) == 22
            assert not set(quarantine) & original_members
            assert {n for n, q in quarantine.items() if q["block_same_target_promotion"]}.issubset(runtime.load(folder / "excluded_ids.json"))
        if role == "03_missing_evidence_manual_review":
            assert set(quarantine).issubset(original_members)
            for row in rows:
                if row["ID mẫu"] in quarantine:
                    assert row["Lý do / việc cần làm"] == quarantine[row["ID mẫu"]]["reason"] + "\nCần làm: " + quarantine[row["ID mẫu"]]["required_review"]
        if role == "04_no_ground_truth":
            assert book["Skipped_187"].max_row - 1 == 187
            assert sum(r["Cần tìm source đúng target?"] == "Có" for r in rows) == 25
        book.close()
        checks[role] = {"snapshot_cases": len(original_members), "ground_truth_counts": counts,
                        "schema_paths_sources_hashes_workbooks": "passed"}
    assert len(frozen_names) == 313 and corrected == 194 and implementation_links == 20
    ready = out / "01_verified"
    final = runtime.load(ready / "final.json")
    final_files = {entry["path"] for entry in final}
    actual_final_files = {p.relative_to(ready).as_posix() for p in (ready / "contracts").rglob("*.sol")}
    assert final_files == actual_final_files, "final source tree must not contain extra unlabeled contracts"
    assert len(list((ready / "snapshots/body_only/contracts").rglob("*.sol"))) == 33
    assert len(list((ready / "snapshots/with_declarations/contracts").rglob("*.sol"))) == 55
    assert not any(v["category"] == "unchecked_low_level_calls" for e in runtime.load(ready / "ground_truth_with_declarations.json") for v in e["vulnerabilities"])
    compiled = csv_rows(ready / "compile_report.csv")
    assert len(compiled) == 55 and all(r["solc_ok"] == "1" for r in compiled)
    for row in compiled:
        assert runtime.sha((ready / row["path"]).read_bytes()) == row["source_sha256"]
    report = {"checked_at_utc": datetime.now(timezone.utc).isoformat(), "packages": checks,
              "sample_ids": len(frozen_names), "ground_truth_files": sum(len(p["ground_truths"]) for p in index["packages"].values()),
              "source_urls_corrected_from_poc": corrected, "implementation_sources_bound": implementation_links,
              "fresh_ready_compilation": {"total": len(compiled), "passed": len(compiled), "final_subset_compiled": len(final)},
              "label_pair_sets_preserved_in_frozen_exports": True, "copied_source_bytes_preserved": True,
              "original_source_filenames_preserved": True,
              "evaluation_identity_counts_preserved": True,
              "evaluation_identity_audit": identity_audit,
              "target_category_review_holds": len(quarantine),
              "remaining_cases_semantically_certified": False,
              "final_source_tree_isolated": True,
              "source_workbook_sha256": index["source_workbook_sha256"]}
    log = out / "tests.log"
    if log.exists():
        text = log.read_text()
        match = re.search(r"Ran (\d+) tests", text)
        assert match and text.rstrip().endswith("OK")
        report["unit_tests"] = {"passed": int(match[1]), "failed": 0}
    (out / "validation_report.json").write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
