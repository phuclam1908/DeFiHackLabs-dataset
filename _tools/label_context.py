#!/usr/bin/env python3
"""
In ngu canh de gan nhan tay vuln_lines cho 1 contract trong summary.csv:
root cause, cac muc Notion, PoC (bo interface/import), danh sach ham cua contract loi kem file:dong.

Chay: python _tools/label_context.py <so thu tu | chain@address> [--poc-lines 140] [--all-funcs]
      python _tools/label_context.py --list        (liet ke contract chua co vuln_lines / chua co nhan tay)
"""
import argparse, csv, json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
import crawl  # noqa: E402

LABELS = os.path.join(ROOT, "labels", "manual_labels.csv")


def pending():
    rows = [r for r in csv.DictReader(open(os.path.join(ROOT, "summary.csv"), encoding="utf-8-sig")) if not r["vuln_lines"]]
    done = set()
    if os.path.exists(LABELS):
        done = {(r["vuln_type"], r["chain"], r["address"].lower()) for r in csv.DictReader(open(LABELS, encoding="utf-8-sig"))}
    return rows, done


def read_sources(folder):
    files = {}
    for root, _, fs in os.walk(folder):
        for f in fs:
            if f.endswith(".sol"):
                p = os.path.join(root, f)
                files[os.path.relpath(p, folder).replace("\\", "/")] = open(crawl.longpath(p), encoding="utf-8", errors="replace").read()
    return files


def poc_text(cache, url):
    m = re.search(r"/blob/main/(src/test/\S+\.sol)", url or "")
    if not m:
        return ""
    try:
        return cache.get("github:" + m.group(1), lambda: {"t": crawl.http(crawl.RAW_BASE + m.group(1))})["t"] or ""
    except Exception as e:
        return f"(khong tai duoc PoC: {e})"


def strip_poc(src, limit):
    out, skip, depth = [], False, 0
    for l in src.splitlines():
        s = l.strip()
        if not s or s.startswith("import ") or s.startswith("pragma ") or s.startswith("// SPDX"):
            continue
        if re.match(r"(interface|library)\s+\w+", s) and not skip:
            skip, depth = True, 0
        if skip:
            depth += l.count("{") - l.count("}")
            if depth <= 0 and "}" in l:
                skip = False
            continue
        out.append(l.rstrip())
    return out[:limit], len(out)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("target", nargs="?")
    ap.add_argument("--list", action="store_true")
    ap.add_argument("--poc-lines", type=int, default=140)
    ap.add_argument("--all-funcs", action="store_true")
    a = ap.parse_args()
    rows, done = pending()
    if a.list or not a.target:
        for i, r in enumerate(rows):
            mark = "x" if (r["vuln_type"], r["chain"], r["address"].lower()) in done else " "
            print(f"[{mark}] {i:3d} {r['date']} {r['project'][:28]:28} {r['vuln_type'][:14]:14} {r['chain']}@{r['address']} {r['contract_name']}")
        print(f"{len(rows)} contract chua co vuln_lines, {sum(1 for r in rows if (r['vuln_type'], r['chain'], r['address'].lower()) in done)} da co nhan tay")
        return
    if a.target.isdigit():
        r = rows[int(a.target)]
    else:
        ch, ad = a.target.split("@")
        r = next(x for x in rows if x["chain"] == ch and x["address"].lower() == ad.lower())
    cache = crawl.Cache(ROOT)
    print(f"== {r['date']} {r['project']} | {r['vuln_type']} | {r['chain']}@{r['address']} | {r['contract_name']} | lost {r['lost']}")
    for k in ("root_cause", "root_cause_detail", "readme_type", "attack_chain_functions", "attack_chain_lines", "attack_chain_files", "address_source", "poc_url", "notion_url"):
        if r[k]:
            print(f"{k}: {r[k][:900]}")
    if r["notion_url"]:
        pid = r["notion_url"].rsplit("/", 1)[1]
        pid = f"{pid[:8]}-{pid[8:12]}-{pid[12:16]}-{pid[16:20]}-{pid[20:]}"
        try:
            sec = crawl.notion_page(cache, pid)
            for name in ("root", "code", "analysis"):
                txt = "\n".join(t for _, t in sec[name]).strip()
                if txt:
                    print(f"\n-- notion.{name}:\n{txt[:1800]}")
        except Exception as e:
            print("(notion loi)", e)
    poc = poc_text(cache, r["poc_url"])
    if poc:
        lines, n = strip_poc(poc, a.poc_lines)
        print(f"\n-- PoC ({n} dong sau khi bo interface; in {len(lines)}):")
        print("\n".join(lines))
    folder = os.path.join(ROOT, r["folder"])
    files = read_sources(folder)
    names = {r["contract_name"]}
    ic = os.path.join(folder, "implementation", "config.json")
    if os.path.exists(ic):
        names.add(json.load(open(ic, encoding="utf-8")).get("ContractName", ""))
    print(f"\n-- source: {len(files)} file .sol; contract chinh {names}")
    for nm in names:
        for f, src in files.items():
            if re.search(rf"\bcontract\s+{re.escape(nm)}\b", src):
                print(f"   {nm} dinh nghia trong {f}")
    idx = crawl.function_index(files, next(iter(names - {""}), r["contract_name"]))
    main_files = {f for f, src in files.items() if any(re.search(rf"\bcontract\s+{re.escape(n)}\b", src) for n in names if n)}
    funcs = sorted((loc[0], loc[1], n) for n, locs in idx.items() for loc in locs
                   if a.all_funcs or loc[0] in main_files)
    print("-- ham (file:dong ten):")
    cur = None
    buf = []
    for f, ln, n in funcs:
        if f != cur:
            if buf:
                print("   " + " ".join(buf))
            print(f"  [{f}]")
            cur, buf = f, []
        buf.append(f"{n}:{ln}")
    if buf:
        print("   " + " ".join(buf))


if __name__ == "__main__":
    main()
