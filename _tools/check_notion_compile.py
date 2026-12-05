#!/usr/bin/env python3
"""Compile only the cleaned Notion subset, with captured Etherscan settings.

Does not download compilers, run vulnerability detectors or replay exploits.
"""
import argparse
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
import csv
from pathlib import Path
import subprocess

import check_compile
import clean_notion_marked as cleaner
import restore_notion_marked as restoration


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--root", type=Path, default=cleaner.ROOT)
    ap.add_argument("-j", type=int, default=3)
    args = ap.parse_args()
    root = args.root.resolve()
    sb = root / "smartbugs_format"
    entries = cleaner.load(sb / cleaner.GT_NAME)
    evidence_path = sb / cleaner.EVIDENCE_DIR
    reports = cleaner.load(evidence_path / "provenance.json")["candidates"]
    cleaner.validate(root, entries, reports)
    restoration.check_supplements(root, reports)
    # Compile the two explicitly separate PoC-supported samples as well.
    entries += restoration.supplementary(reports)
    by_name = {r["name"]: r for r in reports}
    check_compile.SB = str(sb)

    def compile_one(entry):
        report = by_name[entry["name"]]
        binary = check_compile.solc_bin(entry["pragma"])
        flags = check_compile.solc_args(report["compiler"])
        result = {"name": entry["name"], "project": report["project"], "compiler_version": entry["pragma"],
                  "compiler_flags": " ".join(flags), "solc_ok": 0, "solc_error": "",
                  "source_sha256": cleaner.sha((sb / entry["path"]).read_bytes()),
                  "solc_binary_sha256": cleaner.sha(Path(binary).read_bytes()) if binary else ""}
        if not binary:
            result["solc_error"] = "Missing solc " + entry["pragma"]
            return result
        try:
            process = subprocess.run([binary, *flags, "--bin", str(sb / entry["path"])],
                                     capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=120)
            result["solc_ok"] = int(process.returncode == 0)
            if process.returncode:
                result["solc_error"] = check_compile.first_error(process.stderr)
        except (OSError, subprocess.TimeoutExpired) as error:
            result["solc_error"] = str(error)
        return result

    with ThreadPoolExecutor(max_workers=args.j) as executor:
        results = list(executor.map(compile_one, entries))
    runtime_binary = check_compile.solc_bin("0.5.16")
    if not runtime_binary:
        raise SystemExit("Missing solc 0.5.16 for the historical UraniumPair runtime check")
    runtime_binding = restoration.verify_uranium_runtime(root, runtime_binary)
    cleaner.dump(evidence_path / "uranium_pair_binding.json", runtime_binding)
    output = evidence_path / "compile_report.csv"
    with output.open("w", encoding="utf-8", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=list(results[0]))
        writer.writeheader()
        writer.writerows(results)
    successes = sum(r["solc_ok"] == 1 for r in results)
    cleaner.dump(evidence_path / "compile_run.json", {
        "checked_at_utc": datetime.now(timezone.utc).isoformat(),
        "ground_truth_sha256": cleaner.sha((sb / cleaner.GT_NAME).read_bytes()),
        "report_sha256": cleaner.sha(output.read_bytes()),
        "combined_ground_truth_sha256": cleaner.sha((sb / restoration.COMBINED_GT).read_bytes()),
        "poc_ground_truth_sha256": cleaner.sha((sb / restoration.POC_GT).read_bytes()),
        "uranium_pair_binding_sha256": cleaner.sha((evidence_path / "uranium_pair_binding.json").read_bytes()),
        "contracts": len(results), "solc_ok": successes, "poc_replayed": False})
    print(f"solc OK: {successes}/{len(results)}; {output}")
    for result in results:
        if result["solc_ok"] != 1:
            print(result["name"], result["solc_error"])
    raise SystemExit(0 if successes == len(results) else 1)


if __name__ == "__main__":
    main()
