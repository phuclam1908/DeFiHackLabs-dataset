#!/usr/bin/env python3
"""Compile every labelled Solidity file with the compiler version Etherscan recorded.

Reads csv/index_all.csv and each sample's compiler.json, runs the matching solc
from solc-select's artifact directory, and writes csv/compile_report.csv.

Needs: pip install --user solc-select ; solc-select install <versions>
Run from the repository root:  python3 tools/compile_check.py -j 2
"""
import argparse, csv, json, os, re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ARTI = os.path.join(os.path.expanduser("~"), ".solc-select", "artifacts")


def solc_bin(ver):
    d = os.path.join(ARTI, "solc-%s" % ver)
    for n in ("solc-%s" % ver, "solc-%s.exe" % ver, "solc"):
        p = os.path.join(d, n)
        if os.path.isfile(p) and os.access(p, os.X_OK):
            return p
    return None


def installed_versions():
    if not os.path.isdir(ARTI):
        return []
    out = []
    for d in os.listdir(ARTI):
        m = re.fullmatch(r"solc-(\d+)\.(\d+)\.(\d+)", d)
        if m and solc_bin(d[5:]):
            out.append(tuple(int(x) for x in m.groups()))
    return sorted(out, reverse=True)


def pragma_constraints(path):
    """Every `pragma solidity ...` clause in the file, as (op, version) pairs."""
    try:
        text = open(path, encoding="utf-8", errors="replace").read()
    except OSError:
        return []
    cons = []
    for raw in re.findall(r"pragma\s+solidity\s+([^;]+);", text):
        for part in raw.replace("||", " ").split():
            m = re.fullmatch(r"(\^|~|>=|<=|>|<|=)?v?(\d+)\.(\d+)\.(\d+)", part.strip())
            if m:
                cons.append((m.group(1) or "=", tuple(int(x) for x in m.groups()[1:])))
    return cons


def satisfies(ver, cons):
    for op, v in cons:
        if op == "^":
            if ver[0] != v[0] or ver < v:
                return False
        elif op == "~":
            if ver[:2] != v[:2] or ver < v:
                return False
        elif op == ">=":
            if ver < v:
                return False
        elif op == ">":
            if ver <= v:
                return False
        elif op == "<=":
            if ver > v:
                return False
        elif op == "<":
            if ver >= v:
                return False
        else:
            if ver != v:
                return False
    return True


def version_from_pragma(path):
    """Highest installed solc that satisfies every pragma in the file."""
    cons = pragma_constraints(path)
    if not cons:
        return ""
    for ver in installed_versions():
        if satisfies(ver, cons):
            return "%d.%d.%d" % ver
    return ""


def settings(sample_dir):
    """Optimizer/EVM settings from the sample's compiler.json."""
    p = os.path.join(sample_dir, "compiler.json")
    out = {"version": "", "optimize": False, "runs": 200, "evm": None,
           "via_ir": False, "name": ""}
    if not os.path.isfile(p):
        return out
    d = json.load(open(p, encoding="utf-8"))
    # For a proxy the flattened file is the implementation, so its compiler
    # settings are the ones that apply (the proxy's own are for the stub).
    impl = d.get("implementation") or {}
    if str(d.get("Proxy") or "0") == "1" and impl.get("CompilerVersion"):
        d = dict(d, **{k: v for k, v in impl.items() if v not in (None, "")})
        d["settings_source"] = "etherscan_implementation"
        for k in ("settings_optimizer_enabled", "settings_optimizer_runs",
                  "settings_evm_version"):
            d.pop(k, None)          # tro lai field cua implementation
    m = re.search(r"v?(\d+\.\d+\.\d+)", d.get("CompilerVersion") or "")
    out["version"] = m.group(1) if m else ""
    out["name"] = d.get("ContractName") or ""
    out["via_ir"] = bool(d.get("viaIR"))

    # Standard-JSON settings win over the flat fields when Etherscan kept both.
    if "settings_optimizer_enabled" in d:
        out["optimize"] = bool(d["settings_optimizer_enabled"])
    else:
        out["optimize"] = str(d.get("OptimizationUsed") or "0") == "1"
    runs = d.get("settings_optimizer_runs", d.get("Runs"))
    try:
        out["runs"] = int(runs) if runs is not None else 200
    except (TypeError, ValueError):
        out["runs"] = 200
    evm = str(d.get("settings_evm_version") or d.get("EVMVersion") or "").strip()
    out["evm"] = None if evm.lower() in ("", "default", "none") else evm
    return out


def first_error(text):
    for line in (text or "").splitlines():
        if "Error" in line or "error:" in line.lower():
            return line.strip()[:300]
    return (text or "").strip().splitlines()[0][:300] if (text or "").strip() else ""


def compile_one(row):
    path = os.path.join(ROOT, row["labeled_path"])
    sdir = os.path.dirname(os.path.dirname(path))        # .../<sample>/labeled/x.sol -> <sample>
    s = settings(sdir)
    res = dict(sample_id=row["sample_id"], project=row["project"],
               incident_date=row["incident_date"], category=row["category"],
               bucket=row["bucket"], labeled_path=row["labeled_path"],
               contract_name=s["name"], solc_version=s["version"],
               optimize=int(s["optimize"]), runs=s["runs"], evm=s["evm"] or "",
               via_ir=int(s["via_ir"]), version_used="", version_overridden=0,
               solc_available="", solc_ok="", dropped_evm=0, error="",
               saved_receipt=row.get("saved_compile_passed", ""))
    if not s["version"]:
        res["solc_available"] = 0
        res["error"] = "khong doc duoc CompilerVersion"
        return res
    sb = solc_bin(s["version"])
    res["solc_available"] = int(bool(sb))
    if not sb:
        res["error"] = "chua cai solc %s" % s["version"]
        return res
    args = [sb]
    if s["optimize"]:
        args += ["--optimize", "--optimize-runs", str(s["runs"])]
    if s["evm"]:
        args += ["--evm-version", s["evm"]]
    if s["via_ir"]:
        args += ["--via-ir"]
    args += ["--bin", path]
    try:
        p = subprocess.run(args, capture_output=True, text=True,
                           encoding="utf-8", errors="replace", timeout=300)
    except subprocess.TimeoutExpired:
        res["solc_ok"] = 0
        res["error"] = "timeout 300s"
        return res
    if p.returncode != 0 and s["evm"] and "evm" in (p.stderr or "").lower():
        i = args.index("--evm-version")        # solc cu khong biet evm version moi
        args = args[:i] + args[i + 2:]
        res["dropped_evm"] = 1
        p = subprocess.run(args, capture_output=True, text=True,
                           encoding="utf-8", errors="replace", timeout=300)
    # Etherscan's recorded version sometimes disagrees with the flattened file's
    # own pragmas. Fall back to a version the pragmas accept and say so.
    if p.returncode != 0 and "requires different compiler version" in (p.stderr or ""):
        alt = version_from_pragma(path)
        ab = solc_bin(alt) if alt and alt != s["version"] else None
        if ab:
            args2 = [ab] + args[1:]
            p2 = subprocess.run(args2, capture_output=True, text=True,
                                encoding="utf-8", errors="replace", timeout=300)
            if p2.returncode == 0:
                res["version_used"] = alt
                res["version_overridden"] = 1
                res["solc_ok"] = 1
                res["error"] = ("pragma cua file khong nhan %s (Etherscan ghi); "
                                "compile dat voi %s" % (s["version"], alt))
                return res

    res["solc_ok"] = int(p.returncode == 0)
    res["version_used"] = res["version_used"] or s["version"]
    if not res["solc_ok"]:
        res["error"] = first_error(p.stderr)
    return res


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("-j", "--jobs", type=int, default=2, help="song song (may it RAM nen de 2)")
    ap.add_argument("--out", default="csv/compile_report.csv")
    ap.add_argument("--only", default="", help="loc theo sample_id chua chuoi nay")
    a = ap.parse_args()

    rows = list(csv.DictReader(open(os.path.join(ROOT, "csv/index_all.csv"), encoding="utf-8")))
    if a.only:
        rows = [r for r in rows if a.only in r["sample_id"]]
    print("compile %d mau, song song %d" % (len(rows), a.jobs), flush=True)

    out = []
    with ThreadPoolExecutor(max_workers=a.jobs) as ex:
        for i, res in enumerate(ex.map(compile_one, rows), 1):
            out.append(res)
            if i % 25 == 0 or i == len(rows):
                ok = sum(1 for r in out if r["solc_ok"] == 1)
                print("  %3d/%d  pass=%d" % (i, len(rows), ok), flush=True)

    out.sort(key=lambda r: (r["bucket"], r["category"], r["sample_id"]))
    dst = os.path.join(ROOT, a.out)
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    cols = list(out[0].keys())
    with open(dst, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=cols)
        w.writeheader()
        w.writerows(out)

    npass = sum(1 for r in out if r["solc_ok"] == 1)
    nfail = sum(1 for r in out if r["solc_ok"] == 0)
    nmiss = sum(1 for r in out if r["solc_available"] == 0)
    print()
    print("pass            : %d" % npass)
    print("fail            : %d" % nfail)
    print("thieu compiler  : %d" % nmiss)
    print("-> %s" % a.out)
    return 0


if __name__ == "__main__":
    sys.exit(main())
