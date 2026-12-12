#!/usr/bin/env python3
"""
Kiem tra bien dich cac file flatten trong smartbugs_format/dataset bang solc (dung phien ban trong
vulnerabilities.json, setting optimizer/viaIR lay tu khoa "compiler") va chay slither.

Can: pip install solc-select slither-analyzer ; solc-select install <cac phien ban>
Chay: python _tools/check_compile.py [--no-slither] [--only <ten file>...] [-j 6]
Ket qua: smartbugs_format/compile_report.csv
"""
import argparse, csv, json, os, re, shutil, subprocess, sys
from concurrent.futures import ThreadPoolExecutor

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SB = os.path.join(ROOT, "smartbugs_format")
ARTI = os.path.join(os.path.expanduser("~"), ".solc-select", "artifacts")


def solc_bin(ver):
    d = os.path.join(ARTI, f"solc-{ver}")
    for n in (f"solc-{ver}", f"solc-{ver}.exe"):
        if os.path.isfile(os.path.join(d, n)):
            return os.path.join(d, n)
    return None


def solc_args(s):
    a = []
    if s["optimize"]:
        a += ["--optimize", "--optimize-runs", str(s["runs"])]
    if s["via_ir"]:
        a += ["--via-ir"]
    if s["evm"]:
        a += ["--evm-version", s["evm"]]
    return a


def first_error(text):
    lines = [l for l in text.splitlines() if l.strip()]
    for i, l in enumerate(lines):
        if re.search(r"\bError\b|error:", l) and "Warning" not in l:
            return " | ".join(lines[i:i + 2])[:300]
    return (lines[-1] if lines else "")[:300]


def check(entry, run_slither):
    path = os.path.join(SB, entry["path"])
    ver = entry["pragma"]
    res = {"name": entry["name"], "category": entry["vulnerabilities"][0]["category"], "pragma": ver,
           "project": entry.get("project", ""), "flatten_conflict": ";".join(entry.get("flatten_conflict", [])),
           "solc_ok": "", "solc_error": "", "slither_ok": "", "slither_findings": "", "slither_error": ""}
    sb = solc_bin(ver)
    if not sb:
        res["solc_error"] = f"khong co solc {ver}"
        return res
    s = entry.get("compiler") or {"optimize": False, "runs": 200, "via_ir": False, "evm": None}
    args = solc_args(s)
    p = subprocess.run([sb, *args, "--bin", path], capture_output=True, text=True, encoding="utf-8", errors="replace")
    if p.returncode != 0 and "--evm-version" in args and "evm" in p.stderr.lower():
        i = args.index("--evm-version")  # solc cu khong biet evm moi -> bo
        args = args[:i] + args[i + 2:]
        p = subprocess.run([sb, *args, "--bin", path], capture_output=True, text=True, encoding="utf-8", errors="replace")
    res["solc_ok"] = int(p.returncode == 0)
    if p.returncode:
        res["solc_error"] = first_error(p.stderr)
    if run_slither:
        cmd = ["slither", path, "--solc", sb, "--json", "-", "--disable-color"]
        if args:
            cmd += ["--solc-args", " ".join(args)]
        q = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
        try:
            j = json.loads(q.stdout)
            res["slither_ok"] = int(bool(j.get("success")))
            if j.get("success"):
                res["slither_findings"] = len(j.get("results", {}).get("detectors", []))
            else:
                res["slither_error"] = (j.get("error") or "")[:300].replace("\n", " | ")
        except Exception:
            res["slither_ok"] = 0
            res["slither_error"] = first_error(q.stderr or q.stdout)
    return res


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--no-slither", action="store_true")
    ap.add_argument("--only", nargs="*")
    ap.add_argument("-j", type=int, default=6)
    ap.add_argument("--out", default=os.path.join(SB, "compile_report.csv"))
    a = ap.parse_args()
    if not a.no_slither and not shutil.which("slither"):
        sys.exit("khong tim thay slither trong PATH")
    entries = json.load(open(os.path.join(SB, "vulnerabilities.json"), encoding="utf-8"))
    if a.only:
        entries = [e for e in entries if e["name"] in a.only]
    with ThreadPoolExecutor(a.j) as ex:
        out = list(ex.map(lambda e: check(e, not a.no_slither), entries))
    with open(a.out, "w", encoding="utf-8-sig", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(out[0]))
        w.writeheader()
        w.writerows(out)
    n = len(out)
    print(f"solc ok: {sum(1 for r in out if r['solc_ok'] == 1)}/{n}")
    if not a.no_slither:
        print(f"slither ok: {sum(1 for r in out if r['slither_ok'] == 1)}/{n}")
    for r in out:
        if r["solc_ok"] != 1 or (not a.no_slither and r["slither_ok"] != 1):
            print(f"  FAIL {r['name']} ({r['pragma']}): {r['solc_error'] or r['slither_error']}")


if __name__ == "__main__":
    main()
