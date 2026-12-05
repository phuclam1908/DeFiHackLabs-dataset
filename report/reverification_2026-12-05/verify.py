#!/usr/bin/env python3
"""Reverify local dataset snapshots without changing sources, labels or old reports.

Run: python3 report/reverification_2026-12-05/verify.py --root .
Only the directory containing this script receives new evidence. No network is used.
"""
import argparse
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor, as_completed
import csv
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys
import time


def sha(data):
    return hashlib.sha256(data).hexdigest()


def load(path):
    return json.loads(path.read_text(encoding="utf-8"))


def csv_rows(path):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def save_json(path, value):
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def portable(value, root):
    """Normalize executor paths in generated reports, preserving source provenance."""
    if isinstance(value, dict):
        return {key: portable(item, root) for key, item in value.items()}
    if isinstance(value, list):
        return [portable(item, root) for item in value]
    if isinstance(value, str):
        return value.replace(str(Path.home() / ".solc-select/artifacts"), "$SOLC_SELECT_ARTIFACTS").replace(str(root), ".")
    return value


def save_csv(path, rows):
    if not rows:
        return
    with path.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[2])
    parser.add_argument("-j", type=int, default=3)
    parser.add_argument("--reuse-results", action="store_true",
                        help="Reuse command logs and compile results only when all locked inputs match")
    args = parser.parse_args()
    root = args.root.resolve()
    out = Path(__file__).resolve().parent
    previous = load(out / "summary.json") if args.reuse_results else {}
    sys.path.insert(0, str(root / "_tools"))
    import check_compile
    import clean_notion_marked as cleaner
    import restore_notion_marked as restoration

    summary = {"started_at_utc": datetime.now(timezone.utc).isoformat(),
               "root": str(root), "scope": "local offline snapshot; no exploit replay or live RPC",
               "integrity_errors": [], "environment_limitations": [], "commands": []}
    errors = summary["integrity_errors"]

    def check(ok, kind, detail):
        if not ok:
            errors.append({"check": kind, "detail": str(detail)})

    # Lock the relevant input files before any verification commands run.
    selections = ["README.md", "PLAN.md", "HANDOFF_README.md", "summary.csv", "skipped.csv",
                  "labels", "smartbugs_format", "_tools", "tests", *cleaner.crawl.CATEGORIES]
    # The crawler's category mapping is authoritative; keys name the source folders.
    selections = list(dict.fromkeys(selections))
    selections += ["vulnerabilities_notion_marked.json", "vulnerabilities_poc_supported.json",
                   "vulnerabilities_verified_combined.json"]
    protected = {}
    for selection in selections:
        path = root / selection
        candidates = [path] if path.is_file() else path.rglob("*") if path.is_dir() else []
        for file in candidates:
            if file.is_file() and "__pycache__" not in file.parts:
                protected[file.relative_to(root).as_posix()] = sha(file.read_bytes())
    if args.reuse_results and protected != load(out / "input_manifest.json"):
        raise ValueError("Cannot reuse results: dataset inputs changed")
    save_json(out / "input_manifest.json", protected)

    def run_command(label, command, cwd=root, timeout=300):
        if args.reuse_results:
            old = next((r for r in previous["commands"] if r["label"] == label), None)
            if old and old["argv"] == portable(command, root) and old["cwd"] == portable(str(cwd), root):
                summary["commands"].append({**old, "reused_unchanged_inputs": True})
                check(old["exit_code"] == 0, "command_failed", old)
                print(label, "reused", old["exit_code"], flush=True)
                return (out / old["log"]).read_text(encoding="utf-8")
        begin = time.monotonic()
        try:
            process = subprocess.run(command, cwd=cwd, capture_output=True, text=True,
                                     errors="replace", timeout=timeout)
            code, log = process.returncode, process.stdout + process.stderr
        except subprocess.TimeoutExpired as error:
            code, log = -1, "Timed out: " + str(error)
        (out / (label + ".log")).write_text(log, encoding="utf-8")
        result = {"label": label, "cwd": str(cwd), "argv": command, "exit_code": code,
                  "duration_seconds": round(time.monotonic() - begin, 3), "log": label + ".log"}
        summary["commands"].append(result)
        print(label, "exit", code, flush=True)
        check(code == 0, "command_failed", result)
        return log

    sb = root / "smartbugs_format"
    ev = sb / "notion_marked_evidence"
    reports = load(ev / "provenance.json")["candidates"]
    by_name = {r["name"]: r for r in reports}
    inputs = load(ev / "inputs.json")
    exports = {}
    location_rows = []
    clean_files = ["vulnerabilities_notion_marked.json", "vulnerabilities_poc_supported.json",
                   "vulnerabilities_verified_combined.json"]
    for filename in [*clean_files, "vulnerabilities.json", "vulnerabilities_high_confidence.json"]:
        entries = load(sb / filename)
        exports[filename] = entries
        names, identities, content_hashes = set(), set(), defaultdict(list)
        categories, line_types = Counter(), Counter()
        locations = 0
        for entry in entries:
            check(entry["name"] not in names, "duplicate_name", (filename, entry["name"]))
            names.add(entry["name"])
            identity = entry["name"].lower()
            check(identity not in identities, "duplicate_chain_address", (filename, identity))
            identities.add(identity)
            path = sb / entry["path"]
            check(path.resolve().is_relative_to((sb / "dataset").resolve()), "path_escape", path)
            check(path.name == entry["name"] and path.is_file(), "missing_or_wrong_source", path)
            raw = path.read_bytes()
            text_lines = raw.decode("utf-8").splitlines()
            if filename in clean_files:
                tokens, _, functions = cleaner.scopes(raw.decode("utf-8"))
            content_hashes[sha(raw)].append(entry["name"])
            positions = set()
            for vuln in entry["vulnerabilities"]:
                categories[vuln["category"]] += 1
                check(vuln["lines"] and vuln["lines"] == sorted(set(vuln["lines"])),
                      "empty_or_duplicate_lines", (filename, entry["name"]))
                for line in vuln["lines"]:
                    check(type(line) is int and 1 <= line <= len(text_lines),
                          "line_out_of_range", (filename, entry["name"], line))
                positions.update(vuln["lines"])
            locations += len(positions)
            for line in sorted(positions):
                code = text_lines[line - 1].strip()
                if filename in clean_files:
                    header = any(tokens[f["start"]][1] <= line <= tokens[f["open"]][1] for f in functions)
                    kind = "function_header" if header else "body"
                else:
                    kind = "declaration" if re.match(r"(?:function|constructor|modifier)\b", code) else "other"
                line_types[kind] += 1
                if filename == clean_files[0]:
                    report = by_name[entry["name"]]
                    markers = [m for m in report["markers"] if m.get("flatten_line") == line]
                    check(bool(markers), "no_marker", (entry["name"], line))
                    for marker in markers:
                        raw_path = root / marker["raw_source_path"]
                        raw_text = raw_path.read_text(encoding="utf-8")
                        raw_line = marker["matches"][0]["source_line"]
                        check(sha(raw_text.encode()) == marker["source_sha256"], "raw_source_hash", raw_path)
                        check(raw_text.splitlines()[raw_line - 1] == marker["source_code"],
                              "raw_line_mismatch", (raw_path, raw_line))
                        check(text_lines[line - 1] == marker["flatten_code"],
                              "flatten_line_mismatch", (entry["name"], line))
                    location_rows.append({"project": report["project"], "name": entry["name"],
                                          "path": entry["path"], "line": line, "kind": kind,
                                          "mapping": markers[0]["match_status"] if markers else "missing",
                                          "code": code})
            if filename in clean_files:
                check(set(entry) == {"name", "path", "pragma", "source", "vulnerabilities"},
                      "invalid_export_schema", (filename, entry["name"]))
                for vuln in entry["vulnerabilities"]:
                    check(set(vuln) == {"lines", "category"}, "invalid_vulnerability_schema", entry["name"])
                check(re.fullmatch(r"\d+\.\d+\.\d+", entry["pragma"]) is not None,
                      "invalid_compiler_version", entry["name"])
                # Filenames can retain the proxy identity (Rico); the source URL must
                # identify the implementation/facet bound in the provenance.
                address = by_name[entry["name"]]["source_address"]
                check(address.lower() in entry["source"].lower(), "source_address_mismatch", entry["name"])
        summary.setdefault("exports", {})[filename] = {
            "contracts": len(entries), "unique_locations_per_contract": locations,
            "category_groups": sum(categories.values()), "categories": dict(categories),
            "line_kinds": dict(line_types),
            "identical_source_groups": [v for v in content_hashes.values() if len(v) > 1]}
        if filename in clean_files:
            alias = load(root / filename)
            check(alias == [{**e, "path": "smartbugs_format/" + e["path"]} for e in entries],
                  "root_alias_mismatch", filename)
    save_csv(out / "notion_locations.csv", location_rows)
    check(exports[clean_files[2]] == [e for r in reports if r["status"] in {"accepted", "poc_supported"}
                                    for e in [restoration.entry_from_report(r)]], "combined_union", "combined")

    # Independent cross-checks against the original local caches.
    def cache_path(key):
        return root / "_cache" / (hashlib.sha1(key.encode()).hexdigest() + ".json")

    for pid, page in inputs["pages"].items():
        path = cache_path("notion:page:" + pid)
        check(sha(path.read_bytes()) == page["cache_sha256"], "notion_cache_hash", pid)
        check(cleaner.ordered_blocks(load(path), pid) == page["blocks"], "notion_blocks_changed", pid)
    tree = load(cache_path("github:tree"))
    tree_blobs = {e["path"]: e["sha"] for e in tree["tree"] if e["type"] == "blob"}
    check(tree["sha"] == inputs["github_tree_sha"], "github_tree_sha", tree["sha"])
    for key, poc in inputs["pocs"].items():
        path = cache_path("github:" + key)
        raw = poc["text"].encode()
        check(sha(path.read_bytes()) == poc["cache_sha256"], "poc_cache_hash", key)
        check(load(path)["t"] == poc["text"], "poc_text_changed", key)
        blob = hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest()
        check(sha(raw) == poc["sha256"] and blob == poc["git_blob_sha"] == tree_blobs.get(key),
              "poc_content_or_blob_sha", key)
    for relative, item in inputs["etherscan"].items():
        config = root / relative
        path = cache_path(f"etherscan:{item['chain_id']}:{item['address']}")
        response = load(path)
        check(sha(path.read_bytes()) == item["cache_sha256"], "etherscan_cache_hash", relative)
        check(sha(config.read_bytes()) == item["config_sha256"], "etherscan_config_hash", relative)
        check(response.get("status") == "1" and response["result"][0] == load(config),
              "etherscan_config_content", relative)
    summary["cache_checks"] = {"notion_pages": len(inputs["pages"]), "pocs": len(inputs["pocs"]),
                               "etherscan_configs": len(inputs["etherscan"])}

    rows = csv_rows(root / "summary.csv")
    keys = [(r["vuln_type"], r["chain"], r["address"].lower()) for r in rows]
    check(len(keys) == len(set(keys)), "summary_duplicate_rows", len(keys))
    for category in sorted({r["vuln_type"] for r in rows}):
        subset = [r for r in rows if r["vuln_type"] == category]
        actual = csv_rows(root / category / "summary.csv")
        canon = lambda items: Counter(json.dumps(x, sort_keys=True) for x in items)
        check(canon(subset) == canon(actual), "category_summary_content_mismatch", category)
    source_files = configs = 0
    for folder in sorted({r["folder"] for r in rows}):
        for config in (root / folder).rglob("config.json"):
            configs += 1
            for name, content in cleaner.crawl.split_sources(load(config)).items():
                path = config.parent / cleaner.crawl.safe_rel(name)
                source_files += 1
                check(path.is_file(), "raw_source_missing", path)
                if path.is_file():
                    normalized = content.replace("\r\n", "\n").replace("\r", "\n")
                    check(path.read_text(encoding="utf-8") == normalized, "raw_source_config_mismatch", path)
    summary["raw_data"] = {"rows": len(rows), "chain_address_contracts": len({k[1:] for k in keys}),
                           "projects_by_date_name": len({(r["date"], r["project"]) for r in rows}),
                           "category_counts": dict(Counter(r["vuln_type"] for r in rows)),
                           "rows_without_vuln_lines": sum(not r["vuln_lines"] for r in rows),
                           "source_files_checked": source_files, "configs_checked": configs,
                           "skipped_rows": len(csv_rows(root / "skipped.csv"))}

    mirror = root / "DeFiHackLabs-dataset"
    same, root_only, different, mirror_only = [], [], [], []
    for relative, digest in protected.items():
        target = mirror / relative
        if not target.is_file():
            root_only.append(relative)
        elif sha(target.read_bytes()) != digest:
            different.append(relative)
        else:
            same.append(relative)
    for selection in selections:
        path = mirror / selection
        candidates = [path] if path.is_file() else path.rglob("*") if path.is_dir() else []
        for file in candidates:
            if file.is_file() and "__pycache__" not in file.parts:
                relative = file.relative_to(mirror).as_posix()
                if relative not in protected:
                    mirror_only.append(relative)
    summary["mirror"] = {"identical_files": len(same), "different_files": different,
                         "root_only_files": sorted(root_only), "mirror_only_files": sorted(mirror_only)}
    check(not different, "mirror_content_mismatch", different)
    check(all(p.startswith("_tools/") for p in root_only), "mirror_missing_data", root_only)
    participating_extras = [p for p in mirror_only if Path(p).suffix in {".sol", ".vy", ".json", ".csv", ".py", ".md"}]
    check(not participating_extras, "mirror_extra_data", participating_extras)
    summary["mirror"]["ignored_non_dataset_files"] = sorted(set(mirror_only) - set(participating_extras))

    # Re-run repository checks with complete logs in this new audit directory.
    run_command("clean_check", [sys.executable, "_tools/clean_notion_marked.py", "--check"])
    run_command("external_snapshot_check", [sys.executable, "_tools/verify_excluded_external.py", "--check"])
    test_log = run_command("unit_tests", [sys.executable, "-m", "unittest", "discover", "-s", "tests", "-v"])
    match = re.search(r"Ran (\d+) tests", test_log)
    summary["unit_tests"] = {"count": int(match[1]) if match else None,
                             "passed": summary["commands"][-1]["exit_code"] == 0}
    run_command("mirror_clean_check", [sys.executable, "_tools/clean_notion_marked.py", "--check"], mirror)
    run_command("mirror_external_snapshot_check", [sys.executable, "_tools/verify_excluded_external.py", "--check"], mirror)

    # Redirect just the legacy audit's output CSV; preserve the old audit report.
    audit_code = (
        "import builtins,pathlib,runpy,sys; from unittest.mock import patch\n"
        "root=pathlib.Path(sys.argv[1]); target=pathlib.Path(sys.argv[2]); original=builtins.open\n"
        "sys.path.insert(0,str(root/'_tools'))\n"
        "def audit_open(file,*args,**kwargs):\n"
        "    if isinstance(file,(str,pathlib.Path)) and pathlib.Path(file).resolve()==(root/'report/audit_issues.csv').resolve():\n"
        "        return original(target,*args,**kwargs)\n"
        "    return original(file,*args,**kwargs)\n"
        "sys.argv=[str(root/'_tools/audit_dataset.py'),str(root)]\n"
        "with patch('builtins.open',audit_open): runpy.run_path(str(root/'_tools/audit_dataset.py'),run_name='__main__')\n")
    run_command("full_audit", [sys.executable, "-c", audit_code, str(root), str(out / "audit_issues.csv")])
    audit_issues = csv_rows(out / "audit_issues.csv")
    summary["full_audit"] = {"issue_counts": dict(Counter(i["level"] + ":" + i["check"] for i in audit_issues)),
                             "errors": [i for i in audit_issues if i["level"] == "ERROR"]}

    # Compile each distinct source/settings pair once, with the compiler recorded in the data.
    jobs, memberships = {}, defaultdict(list)
    for scope, entries in [("clean_combined", exports[clean_files[2]]), ("legacy", exports["vulnerabilities.json"])]:
        for entry in entries:
            metadata = by_name[entry["name"]]["compiler"] if scope == "clean_combined" else entry["compiler"]
            flags = check_compile.solc_args(metadata)
            path = sb / entry["path"]
            key = (entry["path"], entry["pragma"], tuple(flags), sha(path.read_bytes()))
            jobs[key] = (entry, path, flags)
            memberships[key].append(scope)
    binary_info = {}
    for version in sorted({key[1] for key in jobs}):
        binary = check_compile.solc_bin(version)
        if binary:
            process = subprocess.run([binary, "--version"], capture_output=True, text=True, timeout=10)
            check(process.returncode == 0 and re.search(r"Version:\s*" + re.escape(version) + r"(?:\+|\s|$)", process.stdout),
                  "compiler_binary_version", (version, process.stdout))
            binary_info[version] = {"path": binary, "sha256": sha(Path(binary).read_bytes())}
        else:
            summary["environment_limitations"].append({"kind": "missing_compiler", "version": version})
    print("Compiling", len(jobs), "distinct source/settings pairs", flush=True)

    def compile_one(key):
        entry, path, flags = jobs[key]
        begin = time.monotonic()
        info = binary_info.get(entry["pragma"], {})
        result = {"name": entry["name"], "scopes": ";".join(memberships[key]), "pragma": entry["pragma"],
                  "path": entry["path"], "compiler_flags": " ".join(flags), "source_sha256": key[3],
                  "solc_binary_sha256": info.get("sha256", ""), "solc_ok": 0, "solc_error": ""}
        try:
            if not info:
                raise RuntimeError("Missing compiler")
            process = subprocess.run([info["path"], *flags, "--bin", str(path)], capture_output=True,
                                     text=True, errors="replace", timeout=120)
            result["solc_ok"] = int(process.returncode == 0)
            if process.returncode:
                result["solc_error"] = check_compile.first_error(process.stderr or process.stdout)
        except (OSError, RuntimeError, subprocess.TimeoutExpired) as error:
            result["solc_error"] = str(error)
        result["duration_seconds"] = round(time.monotonic() - begin, 3)
        return key, result

    compiled = []
    pending_keys = list(jobs)
    if args.reuse_results:
        cached = csv_rows(out / "compile_report.csv")
        pending_keys = []
        for key in jobs:
            entry, _, flags = jobs[key]
            info = binary_info.get(entry["pragma"], {})
            old = next((r for r in cached if r["name"] == entry["name"] and r["path"] == entry["path"]
                        and r["pragma"] == entry["pragma"] and r["compiler_flags"] == " ".join(flags)
                        and r["source_sha256"] == key[3] and r["solc_binary_sha256"] == info.get("sha256", "")
                        and r["scopes"] == ";".join(memberships[key])), None)
            if old:
                compiled.append({**old, "solc_ok": int(old["solc_ok"]),
                                 "duration_seconds": float(old["duration_seconds"])})
            else:
                pending_keys.append(key)
        print("Reused", len(compiled), "source/settings/compiler-bound results", flush=True)
    with ThreadPoolExecutor(max_workers=args.j) as executor:
        futures = [executor.submit(compile_one, key) for key in pending_keys]
        for index, future in enumerate(as_completed(futures), 1):
            key, result = future.result()
            compiled.append(result)
            if not result["solc_ok"]:
                print("COMPILE FAIL", result["name"], result["solc_error"], flush=True)
            if index % 25 == 0 or index == len(pending_keys):
                print("Compiled", index, "/", len(pending_keys), flush=True)
    compiled.sort(key=lambda row: row["name"])
    save_csv(out / "compile_report.csv", compiled)
    summary["compilation"] = {"unique_jobs": len(jobs), "compilers": binary_info}
    saved_rows = {r["name"]: r for r in csv_rows(ev / "compile_report.csv")}
    for scope in ("clean_combined", "legacy"):
        selected = [r for r in compiled if scope in r["scopes"].split(";")]
        unavailable = [r for r in selected if not r["solc_binary_sha256"]]
        failed = [r for r in selected if r["solc_binary_sha256"] and not r["solc_ok"]]
        summary["compilation"][scope] = {"total": len(selected), "passed": sum(r["solc_ok"] for r in selected),
                                          "attempted": len(selected) - len(unavailable),
                                          "unavailable": unavailable, "failures": failed}
        for row in selected:
            if scope == "clean_combined":
                check(row["solc_ok"] == 1, "clean_compile_failure", row["name"])
                for field in ("source_sha256", "solc_binary_sha256", "compiler_flags"):
                    check(row[field] == saved_rows[row["name"]][field], "saved_compile_evidence_differs", (row["name"], field))
    binding = restoration.verify_uranium_runtime(root, check_compile.solc_bin("0.5.16"))
    save_json(out / "uranium_pair_binding.json", binding)
    check(binding == load(ev / "uranium_pair_binding.json"), "uranium_binding_differs", binding)
    summary["uranium_runtime"] = binding
    saved_run = load(ev / "compile_run.json")
    for field, path in [("ground_truth_sha256", sb / clean_files[0]),
                        ("combined_ground_truth_sha256", sb / clean_files[2]),
                        ("poc_ground_truth_sha256", sb / clean_files[1]),
                        ("report_sha256", ev / "compile_report.csv"),
                        ("uranium_pair_binding_sha256", ev / "uranium_pair_binding.json")]:
        check(saved_run[field] == sha(path.read_bytes()), "saved_compile_manifest_hash", field)
    for relative, digest in protected.items():
        check(sha((root / relative).read_bytes()) == digest, "input_changed_during_verification", relative)
    summary["input_files_unchanged"] = len(protected)
    summary["finished_at_utc"] = datetime.now(timezone.utc).isoformat()
    summary["clean_snapshot_integrity_passed"] = not errors
    summary["benchmark_ready_without_label_review"] = False
    summary["limitations"] = ["No exploit PoC execution; historical RPC evidence is replayed from saved responses.",
                              "DASP categories are inherited; this run does not independently reclassify vulnerabilities.",
                              "Declaration annotations remain declaration annotations; do not assume every label is a statement.",
                              "Legacy compilation and legacy labels are reported separately from the clean subset."]
    summary["path_convention"] = "Executor paths are repository-relative; $SOLC_SELECT_ARTIFACTS denotes the local compiler directory. Original upstream compilation source paths are retained."
    save_json(out / "summary.json", portable(summary, root))
    print(json.dumps({"clean_snapshot_integrity_passed": not errors, "integrity_errors": errors,
                      "compilation": {s: {k: v for k, v in summary["compilation"][s].items()
                                           if k not in {"unavailable", "failures"}}
                                      for s in ("clean_combined", "legacy")}},
                     ensure_ascii=False, indent=2), flush=True)
    return int(bool(errors))


if __name__ == "__main__":
    raise SystemExit(main())
