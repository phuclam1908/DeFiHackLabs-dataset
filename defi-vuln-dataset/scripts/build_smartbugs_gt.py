#!/usr/bin/env python3
"""
Tao ground truth dinh dang SmartBugs-curated (vulnerabilities.json) tu defi-dataset.

Moi contract (dong trong summary.csv co vuln_lines) -> 1 file .sol da flatten:
    smartbugs_format/dataset/<category>/<chain>_<address>.sol
va 1 entry trong smartbugs_format/vulnerabilities.json:
    {"name", "path", "pragma", "source", "vulnerabilities": [{"lines": [..], "category": ..}], ...}

So dong = dong khai bao `function <ten>(` cua ham loi trong file da flatten.
Ngoai le: --only-notion-marked dung clean_notion_marked.py de map annotation
thuc te, xuat source explorer va tach cac mau khong du bang chung.

Chay:  python build_smartbugs_gt.py [--root <defi-dataset>] [--only-notion-marked]
"""
import argparse, csv, json, os, re, sys
from collections import OrderedDict

IMPORT_RE = re.compile(r'^[ \t]*import\b[^;]*;', re.M)
IMPORT_PATH_RE = re.compile(r'["\']([^"\']+\.sol)["\']')
SPDX_RE = re.compile(r'SPDX-License-Identifier:')
FUNC_RE = r"^\s*function\s+{}\s*\("


def read_folder(folder):
    """Doc tat ca file .sol trong thu muc contract -> {relpath: content} (relpath dung '/')."""
    files = {}
    for root, _, fs in os.walk(folder):
        for f in fs:
            if f.endswith(".sol"):
                p = os.path.join(root, f)
                rel = os.path.relpath(p, folder).replace("\\", "/")
                with open(p, encoding="utf-8", errors="replace") as fh:
                    files[rel] = fh.read()
    return files


def resolve(imp, importer, keys):
    """Tim file trong bo source ung voi duong dan import."""
    base = os.path.dirname(importer)
    cands = []
    if imp.startswith("."):
        cands.append(os.path.normpath(os.path.join(base, imp)).replace("\\", "/"))
    cands.append(imp.lstrip("/"))
    for c in cands:
        if c in keys:
            return c
    tail = imp.split("/")
    pkg = tail[1] if imp.startswith("@") and len(tail) > 1 else ""
    for n in range(len(tail), 0, -1):  # khop theo duoi duong dan
        suf = "/".join(tail[-n:])
        hit = [k for k in keys if (k == suf or k.endswith("/" + suf)) and k != importer]
        if len(hit) > 1 and pkg:  # remapping @openzeppelin/contracts vs contracts-upgradeable
            up = "upgradeable" in pkg
            hit = [k for k in hit if ("upgradeable" in k) == up] or hit
        if len(hit) == 1:
            return hit[0]
    return None


def topo_order(files):
    keys = set(files)
    deps = {k: [] for k in files}
    for k, src in files.items():
        for stmt in IMPORT_RE.findall(src):
            m = IMPORT_PATH_RE.search(stmt)
            if m:
                r = resolve(m.group(1), k, keys)
                if r and r != k:
                    deps[k].append(r)
    order, state = [], {}

    def visit(k):
        if state.get(k) == 2:
            return
        if state.get(k) == 1:  # vong lap import
            return
        state[k] = 1
        for d in deps[k]:
            visit(d)
        state[k] = 2
        order.append(k)
    for k in sorted(files):
        visit(k)
    return order


def closure(files, roots):
    """Tap file can thiet: file goc + tat ca file no import (de quy)."""
    keys = set(files)
    need, stack = set(), [r for r in roots if r in files]
    while stack:
        k = stack.pop()
        if k in need:
            continue
        need.add(k)
        for stmt in IMPORT_RE.findall(files[k]):
            m = IMPORT_PATH_RE.search(stmt)
            if m:
                r = resolve(m.group(1), k, keys)
                if r:
                    stack.append(r)
    return {k: v for k, v in files.items() if k in need}


DEF_RE = re.compile(r'^[ \t]*(?:abstract\s+)?(?:contract|interface|library)\s+(\w+)', re.M)
# dinh nghia cap file (cot 0): hang, ham tu do, user-defined value type, struct/enum/error/event
# (khong doi ten ham tu do / event: Solidity cho phep overload, doi ten se lam hong `using {f} for T global`)
FILE_DEF_RE = re.compile(r'^(?:type\s+(\w+)\s+is\b|(?:struct|enum|error)\s+(\w+)|[\w.\[\]]+(?:\s+(?:public|private|internal|immutable))*\s+constant\s+(\w+)\s*=)', re.M)


def file_defs(src):
    out = set(DEF_RE.findall(src))
    for g in FILE_DEF_RE.findall(src):
        out.update(x for x in g if x)
    return out
DOC_BLOCK_BEFORE_IMPORT = re.compile(r"/\*\*(?!/)(?:(?!\*/).)*\*/(?=\s*import\b)", re.S)
DOC_LINES_BEFORE_IMPORT = re.compile(r"(?:^[ \t]*///.*\n)+(?=\s*import\b)", re.M)
ABICODER_RE = re.compile(r'^[ \t]*pragma\s+(?:experimental\s+ABIEncoderV2|abicoder\s+v(\d))\s*;', re.M)


def parse_imports(src, importer, keys):
    """-> list (kind, target, data): ('all', t, None) | ('ns', t, alias) | ('sym', t, [(ten_goc, alias)])."""
    res = []
    for stmt in IMPORT_RE.findall(src):
        m = IMPORT_PATH_RE.search(stmt)
        t = m and resolve(m.group(1), importer, keys)
        if not t:
            continue
        body = re.sub(r"\s+", " ", stmt)
        mb = re.match(r"\s*import ?\{([^}]*)\}", body)
        mn = re.match(r"\s*import ?\* ?as (\w+)", body) or re.search(r"['\"] as (\w+)\s*;", body)
        if mb:
            syms = []
            for part in mb.group(1).split(","):
                w = part.split()
                if w:
                    syms.append((w[0], w[2] if len(w) >= 3 and w[1] == "as" else w[0]))
            res.append(("sym", t, syms))
        elif mn:
            res.append(("ns", t, mn.group(1)))
        else:
            res.append(("all", t, None))
    return res


def rename_symbols(files, order):
    """Sua cac van de do flatten gay ra (giu nguyen so dong):
    - contract/interface/library trung ten giua cac file -> doi ten ban thu 2 tro di thanh <Ten>_2, ...
    - import alias (import {A as B}, import "x" as X, import * as X) -> thay bang ten that.
    Moi file duoc viet lai theo dinh nghia ma chinh file do nhin thay qua do thi import."""
    keys = set(files)
    defs = {k: file_defs(v) for k, v in files.items()}
    imps = {k: parse_imports(v, k, keys) for k, v in files.items()}
    owners = {}
    for k in order:
        for n in defs[k]:
            owners.setdefault(n, []).append(k)
    newname = {}
    for n, ks in owners.items():
        for i, k in enumerate(ks[1:], 2):
            newname[(k, n)] = f"{n}_{i}"

    def lookup(f, n, seen=None):
        seen = seen if seen is not None else set()
        if (f, n) in seen:
            return None
        seen.add((f, n))
        if n in defs[f]:
            return f, n
        for kind, t, data in imps[f]:
            r = None
            if kind == "all":
                r = lookup(t, n, seen)
            elif kind == "sym":
                for orig, alias in data:
                    if alias == n:
                        r = lookup(t, orig, seen)
                        break
            if r:
                return r
        return None

    memo = {}

    def mapped(f, n):
        if (f, n) not in memo:
            r = lookup(f, n)
            memo[(f, n)] = newname.get(r, r[1]) if r else None
        return memo[(f, n)]

    dup = {n for n, ks in owners.items() if len(ks) > 1}
    out = {}
    for f, src in files.items():
        ns = {data: t for kind, t, data in imps[f] if kind == "ns"}
        alias = {a for kind, t, data in imps[f] if kind == "sym" for o, a in data if o != a}
        toks = dup | alias | set(ns)
        if not toks:
            out[f] = src
            continue
        pat = re.compile(r"(?<![\w.$])(" + "|".join(sorted(map(re.escape, toks), key=len, reverse=True)) + r")\b(\s*\.\s*(\w+))?")

        def sub(m):
            tok, rest, mem = m.group(1), m.group(2) or "", m.group(3)
            if tok in ns and mem:
                return mapped(ns[tok], mem) or mem
            return (mapped(f, tok) or tok) + rest
        out[f] = pat.sub(sub, src)
    return out


def flatten(files):
    """Tra ve (text, offsets{relpath: so dong da co truoc noi dung file})."""
    out, offsets, line_count, seen_spdx, seen_abi = [], {}, 0, False, False
    order = topo_order(files)
    # pragma ABI coder: chi giu 1 pragma v2 (ABIEncoderV2/abicoder v2) dau tien; comment moi pragma con lai,
    # ke ca "abicoder v1" (gop thanh 1 source unit thi v2 la tap cha; >=0.8 mac dinh v2, <0.8 mac dinh v1)
    files = rename_symbols(files, order)
    for k in order:
        src = files[k].replace("\r\n", "\n").replace("\r", "\n")
        # NatSpec dung ngay truoc import -> comment thuong (neu khong, khi bo import no se gan vao
        # dinh nghia ke tiep, vd. error, va solc bao "Documentation tag ... not valid")
        src = DOC_BLOCK_BEFORE_IMPORT.sub(lambda m: "/* " + m.group(0)[3:], src)
        src = DOC_LINES_BEFORE_IMPORT.sub(lambda m: re.sub(r"(?m)^([ \t]*)///", r"\1// ", m.group(0)), src)
        # bo import nhung giu nguyen so dong
        src = IMPORT_RE.sub(lambda m: "\n" * m.group(0).count("\n"), src)

        def abi(m):
            nonlocal seen_abi
            keep = not seen_abi and m.group(1) in (None, "2")
            seen_abi = seen_abi or keep
            return m.group(0) if keep else "// " + m.group(0).lstrip()
        src = ABICODER_RE.sub(abi, src)
        # chi giu 1 SPDX
        lines = src.split("\n")
        for i, l in enumerate(lines):
            if SPDX_RE.search(l):
                if seen_spdx:
                    lines[i] = l.replace("SPDX-License-Identifier:", "SPDX-License:")
                seen_spdx = True
        header = f"// File: {k}"
        out.append(header)
        line_count += 1
        offsets[k] = line_count
        out.extend(lines)
        line_count += len(lines)
    return "\n".join(out) + "\n", offsets


def pick_source_set(files, vuln_files):
    """Proxy co ca implementation/: chi flatten bo chua ham loi de tranh trung ten contract."""
    impl = {k: v for k, v in files.items() if k.startswith("implementation/")}
    main = {k: v for k, v in files.items() if not k.startswith("implementation/")}
    if not impl:
        return main, False
    vf = set(vuln_files)
    if any(os.path.basename(k) in vf for k in impl) and not any(os.path.basename(k) in vf for k in main):
        return {k[len("implementation/"):]: v for k, v in impl.items()}, True
    return main, False


def compiler_settings(cfg):
    """Phien ban + optimizer/viaIR/evmVersion tu config.json (Etherscan getsourcecode)."""
    s = {"version": re.sub(r"^v|\+.*$", "", cfg.get("CompilerVersion", "")),
         "optimize": cfg.get("OptimizationUsed") == "1", "runs": int(cfg.get("Runs") or 200),
         "via_ir": False, "evm": None}
    evm = (cfg.get("EVMVersion") or "").lower()
    if evm and evm != "default":
        s["evm"] = evm
    src = cfg.get("SourceCode", "")
    if src.startswith("{{"):
        try:
            st = json.loads(src[1:-1]).get("settings", {})
            s["via_ir"] = bool(st.get("viaIR"))
            s["evm"] = st.get("evmVersion") or s["evm"]
            opt = st.get("optimizer", {})
            if "enabled" in opt:
                s["optimize"] = bool(opt["enabled"])
            s["runs"] = int(opt.get("runs", s["runs"]))
        except Exception:
            pass
    return s


def find_lines(files, offsets, func_names, vuln_files, orig_lines):
    """Map dong goc (file, line) -> dong trong file flatten; kiem tra lai bang ten ham."""
    result = []
    for name, fname, ln in zip(func_names, vuln_files, orig_lines):
        ln = int(ln)
        hit = None
        for k in files:
            if os.path.basename(k) == fname and k in offsets:
                lines = files[k].replace("\r\n", "\n").replace("\r", "\n").split("\n")
                if ln <= len(lines) and re.search(FUNC_RE.format(re.escape(name)), lines[ln - 1]):
                    hit = offsets[k] + ln
                    break
        if hit:
            result.append(hit)
    return result


def function_end(lines, start):
    """Tim dong ket thuc ham (dem ngoac nhon, bo qua comment/chuoi don gian)."""
    depth, seen = 0, False
    for i in range(start - 1, len(lines)):
        l = re.sub(r'//.*$|"(?:\\.|[^"\\])*"|\'(?:\\.|[^\'\\])*\'', "", lines[i])
        for ch in l:
            if ch == "{":
                depth += 1
                seen = True
            elif ch == "}":
                depth -= 1
                if seen and depth == 0:
                    return i + 1
            elif ch == ";" and not seen:
                return i + 1
    return start


def dup_names(text):
    c = {}
    for m in re.finditer(r'^\s*(?:abstract\s+)?(?:contract|interface|library)\s+(\w+)', text, re.M):
        c[m.group(1)] = c.get(m.group(1), 0) + 1
    return sorted(k for k, v in c.items() if v > 1)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    ap.add_argument("--out", default=None)
    ap.add_argument("--only-notion-marked", action="store_true")
    ap.add_argument("--no-manual", action="store_true", help="bo qua labels/manual_labels.csv")
    ap.add_argument("--high-confidence", action="store_true",
                    help="chi giu nhan chac chan: notion_marked + nhan tay confidence=high")
    a = ap.parse_args()
    if a.only_notion_marked:
        if a.high_confidence:
            ap.error("--only-notion-marked and --high-confidence select different datasets")
        from pathlib import Path
        try:
            from . import clean_notion_marked as cleaner
        except ImportError:
            import clean_notion_marked as cleaner
        root = Path(a.root).resolve()
        sb = root / "smartbugs_format"
        if a.out and Path(a.out).resolve() != sb:
            ap.error("The evidence-backed Notion export uses <root>/smartbugs_format; use --root for another checkout")
        inputs_path = sb / cleaner.EVIDENCE_DIR / "inputs.json"
        entries, reports = cleaner.build(root, cleaner.load(inputs_path))
        cleaner.validate(root, entries, reports)
        print(cleaner.export(root, sb, inputs_path, entries, reports))
        return
    root = a.root
    out_dir = a.out or os.path.join(root, "smartbugs_format")
    rows = list(csv.DictReader(open(os.path.join(root, "summary.csv"), encoding="utf-8-sig")))
    # nhan tay (labels/manual_labels.csv, status=labeled) cho cac dong chua co vuln_lines
    lab_path = os.path.join(root, "labels", "manual_labels.csv")
    if not a.no_manual and os.path.exists(lab_path):
        labs = {(l["vuln_type"], l["chain"], l["address"].lower()): l
                for l in csv.DictReader(open(lab_path, encoding="utf-8-sig")) if l["status"] == "labeled"}
        n = 0
        for r in rows:
            l = labs.get((r["vuln_type"], r["chain"], r["address"].lower()))
            if l and not r["vuln_lines"]:
                r.update(vuln_function=l["vuln_function"], vuln_files=l["vuln_file"],
                         vuln_lines=l["vuln_line"], line_source="manual",
                         confidence=l.get("confidence", ""))
                n += 1
        print(f"nhan tay: {n}/{len(labs)} dong duoc ap dung")
    rows = [r for r in rows if r["vuln_lines"]]
    if a.only_notion_marked:
        rows = [r for r in rows if r["line_source"] == "notion_marked"]
    if a.high_confidence:
        rows = [r for r in rows if r["line_source"] == "notion_marked"
                or (r["line_source"] == "manual" and r.get("confidence") == "high")]

    # gop cac loai cua cung 1 contract vao 1 entry
    groups = OrderedDict()
    for r in rows:
        groups.setdefault((r["chain"], r["address"].lower()), []).append(r)

    entries, problems = [], []
    for (chain, addr), rs in groups.items():
        r0 = rs[0]
        folder = os.path.join(root, r0["folder"])
        files = read_folder(folder)
        vf_all = [x for x in r0["vuln_files"].split(";") if x]
        src_set, use_impl = pick_source_set(files, vf_all)
        roots = [k for k in src_set if os.path.basename(k) in set(vf_all)]
        main_name = r0["contract_name"]
        roots += [k for k, v in src_set.items() if re.search(rf"\b(contract|library)\s+{re.escape(main_name)}\b", v)]
        sub = closure(src_set, roots)
        if sub:
            src_set = sub
        text, offsets = flatten(src_set)
        fl = [x for x in r0["vuln_files"].split(";") if x]
        ll = [x for x in r0["vuln_lines"].split(";") if x]
        # moi dong vuln_lines -> tim ten ham nao khop tai dong do
        mapped = []
        for f, l in zip(fl, ll):
            ok = None
            for n in [x for x in r0["vuln_function"].split(";") if x]:
                m = find_lines(src_set, offsets, [n], [f], [l])
                if m:
                    ok = m[0]
                    break
            if ok:
                mapped.append(ok)
            else:
                problems.append((r0["project"], f, l))
        if not mapped:
            continue
        stem = f"{chain}_{addr}"
        cat0 = rs[0]["vuln_type"]
        rel = f"dataset/{cat0}/{stem}.sol"
        p = os.path.join(out_dir, rel)
        os.makedirs(os.path.dirname(p), exist_ok=True)
        with open(p, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(text)
        cfg_path = os.path.join(folder, "implementation", "config.json") if use_impl else os.path.join(folder, "config.json")
        if not os.path.exists(cfg_path):
            cfg_path = os.path.join(folder, "config.json")
        comp = compiler_settings(json.load(open(cfg_path, encoding="utf-8")))
        pragma = comp.pop("version")
        flat_lines = text.split("\n")
        vulns = []
        for r in rs:
            for ln in sorted(set(mapped)):
                vulns.append({"lines": [ln], "category": r["vuln_type"],
                              "function_range": [ln, function_end(flat_lines, ln)]})
        dups = dup_names(text)
        entries.append({
            "name": f"{stem}.sol",
            "path": rel,
            "pragma": pragma,
            "source": r0["poc_url"] or r0["notion_url"],
            "vulnerabilities": vulns,
            # thong tin them (evaluate.py bo qua cac khoa nay)
            "project": r0["project"], "date": r0["date"], "contract_name": r0["contract_name"],
            "chain": chain, "address": r0["address"], "functions": r0["vuln_function"],
            "line_source": r0["line_source"], "address_source": r0["address_source"],
            "flatten_conflict": dups,  # khac rong -> file gop van con contract trung ten (rename_symbols chua xu ly duoc)
            "compiler": comp,  # setting dung khi bien dich (tu config.json goc), _tools/check_compile.py doc khoa nay
        })

    name = ("vulnerabilities_notion_marked.json" if a.only_notion_marked else
            "vulnerabilities_high_confidence.json" if a.high_confidence else "vulnerabilities.json")
    if a.high_confidence:
        # dung format goc cua SmartBugs-curated: chi name/path/pragma/source/vulnerabilities[{lines, category}]
        entries = [{"name": e["name"], "path": e["path"], "pragma": e["pragma"], "source": e["source"],
                    "vulnerabilities": [{"lines": v["lines"], "category": v["category"]} for v in e["vulnerabilities"]]}
                   for e in entries]
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, name), "w", encoding="utf-8") as fh:
        json.dump(entries, fh, indent=2, ensure_ascii=False)
    cats = {}
    for e in entries:
        for v in e["vulnerabilities"]:
            cats[v["category"]] = cats.get(v["category"], 0) + 1
    print(f"{name}: {len(entries)} file, {sum(len(e['vulnerabilities']) for e in entries)} nhan dong")
    print("theo loai:", dict(sorted(cats.items())))
    if problems:
        print(f"{len(problems)} dong khong map duoc:", problems[:10])


if __name__ == "__main__":
    main()
