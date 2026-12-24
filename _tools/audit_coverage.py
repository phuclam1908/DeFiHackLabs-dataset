#!/usr/bin/env python3
"""
Kiem tra do phu: moi vu trong Notion ∪ README DeFiHackLabs da di dau?
  - ngoai 9 loai DASP (bi loc theo nhan Type) -> thong ke nhan
  - trong 9 loai: co trong summary.csv / skipped.csv (ly do) / KHONG CO O DAU (bat thuong)
  - (--fresh <dir>) so voi README/Notion moi nhat: vu moi chua crawl

Chay: python _tools/audit_coverage.py [--fresh <thu muc cache tam>]
Ket qua: report/coverage_audit.csv
"""
import argparse, collections, csv, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
import crawl  # noqa: E402


def load(cache_root):
    cache = crawl.Cache(cache_root)
    _, _, incs = crawl.build_incidents(cache, crawl.PocFetcher(cache))
    return incs


def key_of(i):
    return i["path"] or "notion:" + i["notion"]["id"]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--fresh", help="thu muc cache rong -> tai lai Notion/README de tim vu moi")
    a = ap.parse_args()

    incs = load(ROOT)
    summ = list(csv.DictReader(open(os.path.join(ROOT, "summary.csv"), encoding="utf-8-sig")))
    skip = list(csv.DictReader(open(os.path.join(ROOT, "skipped.csv"), encoding="utf-8-sig")))
    nurl = lambda i: f"{crawl.NOTION}/{i['notion']['id'].replace('-', '')}" if i["notion"] else ""
    purl = lambda i: crawl.RAW_BASE.replace("raw.githubusercontent.com", "github.com").replace("/main/", "/blob/main/") + i["path"] if i["path"] else ""

    # dia chi tung vu theo crawl.log (de nhan ra vu bi gop vao dong cua vu khac cung contract)
    log_addr, cur = collections.defaultdict(set), None
    if os.path.exists(os.path.join(ROOT, "crawl.log")):
        for l in open(os.path.join(ROOT, "crawl.log"), encoding="utf-8", errors="replace"):
            m = re.match(r"\[\d+/\d+\] (\d{8}) (.+?) \(", l)
            if m:
                cur = (m.group(1), m.group(2))
            m = re.match(r"\s+-> (\w+)@(0x[0-9a-fA-F]{40})", l)
            if m and cur:
                log_addr[cur].add((m.group(1), m.group(2).lower()))
    by_addr = collections.defaultdict(list)
    for r in summ:
        by_addr[(r["chain"], r["address"].lower())].append(r)

    def hits(rows, i):
        p, n = purl(i), nurl(i)
        return [r for r in rows if (p and r.get("poc_url") == p) or (n and r.get("notion_url") == n)]

    out, status_c, other_types = [], collections.Counter(), collections.Counter()
    for i in incs:
        nt = (i["notion"] or {}).get("type", "")
        rt = i["readme"][4] if i["readme"] else ""
        row = {"date": (i["notion"] or {}).get("date") or (i["readme"] or [""])[0],
               "project": (i["notion"] or {}).get("project") or (i["readme"] or ["", ""])[1],
               "categories": ";".join(i["cats"]), "notion_type": nt, "readme_type": rt,
               "poc_url": purl(i), "notion_url": nurl(i), "status": "", "detail": ""}
        if not i["cats"]:
            row["status"] = "ngoai_9_loai"
            for t in [x.strip() for x in nt.split(",") if x.strip()] or [rt or "(trong)"]:
                other_types[t] += 1
        else:
            s, k = hits(summ, i), hits(skip, i)
            if s:
                row["status"] = "summary"
                row["detail"] = f"{len({r['address'].lower() for r in s})} contract" + (f"; +{len(k)} dia chi bi bo" if k else "")
            elif k:
                row["status"] = "skipped"
                row["detail"] = "; ".join(sorted({r["reason"] for r in k}))
            else:
                merged = [r for ad in log_addr.get((row["date"], row["project"]), ()) for r in by_addr.get(ad, [])]
                if merged:
                    row["status"] = "summary_gop"
                    row["detail"] = "cung contract voi vu " + "; ".join(sorted({f"{r['date']} {r['project']}" for r in merged}))
                else:
                    row["status"] = "KHONG_CO"
        status_c[row["status"]] += 1
        out.append(row)

    if a.fresh:
        old = {key_of(i) for i in incs}
        for i in load(a.fresh):
            if key_of(i) not in old:
                out.append({"date": (i["notion"] or {}).get("date") or i["readme"][0],
                            "project": (i["notion"] or {}).get("project") or i["readme"][1],
                            "categories": ";".join(i["cats"]),
                            "notion_type": (i["notion"] or {}).get("type", ""),
                            "readme_type": i["readme"][4] if i["readme"] else "",
                            "poc_url": purl(i), "notion_url": nurl(i),
                            "status": "MOI_CHUA_CRAWL" if i["cats"] else "moi_ngoai_9_loai", "detail": ""})
                status_c[out[-1]["status"]] += 1

    p = os.path.join(ROOT, "report", "coverage_audit.csv")
    crawl.write_csv(p, list(out[0]), out)
    print(f"Tong vu (Notion ∪ README, gop theo PoC): {len(incs)}")
    for k, v in status_c.most_common():
        print(f"  {k}: {v}")
    print("Nhan Type cua cac vu ngoai 9 loai (top 25):")
    for t, n in other_types.most_common(25):
        print(f"  {n:4d}  {t}")
    for r in out:
        if r["status"] in ("KHONG_CO", "MOI_CHUA_CRAWL"):
            print(f"  [{r['status']}] {r['date']} {r['project']} ({r['categories']}) {r['poc_url'] or r['notion_url']}")
    print("->", p)


if __name__ == "__main__":
    main()
