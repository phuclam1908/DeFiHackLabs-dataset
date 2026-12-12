#!/usr/bin/env python3
"""Kiem tra toan dien defi-dataset. Ghi report/audit_issues.csv va in tom tat.
Chay: python _tools/audit_dataset.py   (tu thu muc goc defi-dataset)
"""
import csv, json, os, re, sys, collections, hashlib

ROOT = sys.argv[1] if len(sys.argv) > 1 else "."
os.chdir(ROOT)
issues = []


def issue(level, check, key, detail):
    issues.append({"level": level, "check": check, "key": key, "detail": detail})


def rows(p):
    with open(p, encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


CATS = ["access_control", "arithmetic", "bad_randomness", "denial_of_service", "front_running",
        "reentrancy", "short_addresses", "time_manipulation", "unchecked_low_level_calls"]
FUNC = r"^\s*function\s+{}\s*\("

summary = rows("summary.csv")
stat = collections.Counter()

# ---------- 1. toan ven tung dong summary ----------
seen = collections.Counter()
folder_files = {}
for r in summary:
    key = f"{r['vuln_type']}/{r['chain']}@{r['address']}"
    seen[(r["vuln_type"], r["chain"], r["address"].lower())] += 1
    if r["vuln_type"] not in CATS:
        issue("ERROR", "vuln_type_la", key, r["vuln_type"])
    fd = r["folder"]
    if not os.path.isdir(fd):
        issue("ERROR", "thieu_thu_muc", key, fd)
        continue
    if fd.split("/")[0] != r["vuln_type"]:
        issue("ERROR", "thu_muc_sai_loai", key, fd)
    if fd.split("/")[-1].lower() != f"{r['chain']}@{r['address']}".lower():
        issue("ERROR", "thu_muc_sai_dia_chi", key, fd)
    cfgp = os.path.join(fd, "config.json")
    if not os.path.isfile(cfgp):
        issue("ERROR", "thieu_config", key, "")
        continue
    try:
        cfg = json.load(open(cfgp, encoding="utf-8"))
    except Exception as e:
        issue("ERROR", "config_hong", key, str(e))
        continue
    if not (cfg.get("SourceCode") or "").strip():
        issue("ERROR", "config_khong_source", key, "")
    if (cfg.get("ContractName") or "") != r["contract_name"]:
        issue("WARN", "ten_contract_lech", key, f"config={cfg.get('ContractName')} summary={r['contract_name']}")
    sols = {}
    for root, _, fs in os.walk(fd):
        for f in fs:
            if f.endswith(".sol") or f.endswith(".vy"):
                p = os.path.join(root, f)
                sols[os.path.relpath(p, fd).replace("\\", "/")] = p
    folder_files[fd] = sols
    if not sols:
        issue("ERROR", "khong_co_file_sol", key, "")
    for rel, p in sols.items():
        if os.path.getsize(p) == 0:
            issue("ERROR", "file_rong", key, rel)
    main_cnt = sum(1 for k in sols if not k.startswith("implementation/"))
    src = cfg.get("SourceCode") or ""
    exp = None
    try:
        if src.startswith("{{"):
            exp = len(json.loads(src[1:-1])["sources"])
        elif src.startswith("{"):
            j = json.loads(src)
            exp = len(j.get("sources", j))
        else:
            exp = 1
    except Exception:
        pass
    if exp is not None and main_cnt != exp:
        issue("WARN", "so_file_lech_config", key, f"co {main_cnt}, config {exp}")
    if cfg.get("Proxy") == "1":
        stat["proxy"] += 1
        if not any(k.startswith("implementation/") for k in sols):
            issue("WARN" if r["vuln_lines"] else "INFO", "proxy_khong_co_implementation", key,
                  f"impl={cfg.get('Implementation')} | {r['project']} | vuln_lines={r['vuln_lines'] or '-'}")
    stat["rows"] += 1

for (c, ch, a), n in seen.items():
    if n > 1:
        issue("ERROR", "dong_trung", f"{c}/{ch}@{a}", f"{n} dong")

# ---------- 2. thu muc mo coi ----------
OLD_OVR = set()
if os.path.isfile("labels/address_overrides.csv"):
    OLD_OVR = {x["old_address"].lower() for x in rows("labels/address_overrides.csv")}
INFRA_ADDR = {x["address"].lower() for x in rows("skipped.csv") if x["reason"].startswith("contract ha tang") and x["address"]}
SUM_ADDR = {r["address"].lower() for r in summary}
want = {r["folder"].lower() for r in summary}
for c in CATS:
    if os.path.isdir(c):
        for d in os.listdir(c):
            p = f"{c}/{d}"
            if os.path.isdir(p) and p.lower() not in want:
                try:
                    cn = json.load(open(os.path.join(p, "config.json"), encoding="utf-8")).get("ContractName")
                except Exception:
                    cn = "?"
                addr = d.split("@")[-1].lower()
                why = "dia_chi_cu_da_override" if addr in OLD_OVR else ("contract_ha_tang" if addr in INFRA_ADDR else ("cung_dia_chi_o_loai_khac" if addr in SUM_ADDR else "khong_ro"))
                issue("WARN", "thu_muc_mo_coi", p, f"{cn} | {why}")

# ---------- 3. summary tung loai khop tong ----------
for c in CATS:
    p = os.path.join(c, "summary.csv")
    sub = [r for r in summary if r["vuln_type"] == c]
    if os.path.isfile(p):
        n = len(rows(p))
        if n != len(sub):
            issue("ERROR", "summary_loai_lech", c, f"{c}/summary.csv={n}, summary tong={len(sub)}")
    elif sub:
        issue("ERROR", "thieu_summary_loai", c, "")


# ---------- 4. dong loi tro dung ham ----------
def check_lines(r, ncol, lcol, fcol, tag):
    names = [x for x in r[ncol].split(";") if x]
    lines = [x for x in r[lcol].split(";") if x]
    files = [x for x in r[fcol].split(";") if x]
    key = f"{r['vuln_type']}/{r['chain']}@{r['address']}"
    if len(lines) != len(files):
        issue("ERROR", f"{tag}_so_dong_khac_so_file", key, f"{lines} vs {files}")
    sols = folder_files.get(r["folder"], {})
    for f, l in zip(files, lines):
        cands = [p for k, p in sols.items() if os.path.basename(k) == f]
        if not cands:
            issue("ERROR", f"{tag}_khong_thay_file", key, f)
            continue
        ok = False
        for p in cands:
            L = open(p, encoding="utf-8", errors="replace").read().splitlines()
            if l.isdigit() and int(l) <= len(L) and any(re.search(FUNC.format(re.escape(n)), L[int(l) - 1]) for n in names):
                ok = True
                break
        stat[f"{tag}_checked"] += 1
        if not ok:
            issue("ERROR", f"{tag}_sai_dong", key, f"{f}:{l} khong phai khai bao {names}")
        if len(cands) > 1:
            issue("INFO", f"{tag}_ten_file_trung", key, f"{f} co {len(cands)} ban")


for r in summary:
    if r["vuln_lines"]:
        check_lines(r, "vuln_function", "vuln_lines", "vuln_files", "vuln")
    if r["attack_chain_lines"]:
        check_lines(r, "attack_chain_functions", "attack_chain_lines", "attack_chain_files", "chain")
    if r["vuln_function"] and not r["vuln_lines"]:
        issue("WARN", "co_ham_khong_co_dong", f"{r['vuln_type']}/{r['chain']}@{r['address']}", r["vuln_function"])

# ---------- 5. nhan tay ----------
by_addr = {(r["vuln_type"], r["chain"], r["address"].lower()): r for r in summary}
manual = rows("labels/manual_labels.csv") if os.path.isfile("labels/manual_labels.csv") else []
for m in manual:
    k = (m["vuln_type"], m["chain"], m["address"].lower())
    key = f"{m['vuln_type']}/{m['chain']}@{m['address']}"
    if m["status"] != "labeled":
        continue
    r = by_addr.get(k)
    if not r:
        issue("WARN", "nhan_tay_khong_co_dong_summary", key, m["project"])
        continue
    if r["vuln_lines"]:
        issue("INFO", "nhan_tay_trung_nhan_tu_dong", key, f"tu dong={r['vuln_lines']} tay={m['vuln_line']}")
    sols = folder_files.get(r["folder"], {})
    fns = [x for x in m["vuln_function"].split(";") if x]
    fls = [x for x in m["vuln_file"].split(";") if x]
    lns = re.findall(r"\d+", m["vuln_line"])
    if len(fls) == 1 and len(lns) > 1:
        fls = fls * len(lns)
    for f, ln in zip(fls, lns):
        cands = [p for kk, p in sols.items() if os.path.basename(kk) == f]
        good, kind = False, ""
        for p in cands:
            L = open(p, encoding="utf-8", errors="replace").read().splitlines()
            if int(ln) <= len(L):
                t = L[int(ln) - 1]
                if any(re.search(FUNC.format(re.escape(n)), t) for n in fns):
                    good, kind = True, "decl"
                elif re.match(r"^\s*(function|modifier|constructor|fallback|receive)\b", t):
                    good, kind = True, "decl_khac_ten"
                elif t.strip():
                    kind = "statement:" + t.strip()[:50]
        stat["manual_checked"] += 1
        if not cands:
            issue("ERROR", "nhan_tay_khong_thay_file", key, f)
        elif kind == "decl_khac_ten":
            issue("WARN", "nhan_tay_ham_khac_ten", key, f"{f}:{ln} {fns}")
        elif not good:
            issue("WARN" if kind.startswith("statement") else "ERROR", "nhan_tay_khong_phai_dong_khai_bao", key, f"{f}:{ln} {kind}")

# ---------- 6. ground truth smartbugs_format ----------
gt_files = {}
notion_provenance = {}
np = os.path.join("smartbugs_format", "notion_marked_evidence", "provenance.json")
if os.path.isfile(np):
    with open(np, encoding="utf-8") as f:
        notion_provenance = {e["name"]: e for e in json.load(f)["candidates"]}
for jf in ["vulnerabilities.json", "vulnerabilities_notion_marked.json", "vulnerabilities_high_confidence.json"]:
    p = os.path.join("smartbugs_format", jf)
    if not os.path.isfile(p):
        issue("WARN", "thieu_gt", jf, "")
        continue
    J = json.load(open(p, encoding="utf-8"))
    if jf == "vulnerabilities_notion_marked.json" and notion_provenance:
        try:
            from pathlib import Path
            import clean_notion_marked as cleaner
            root = Path.cwd()
            cleaned, evidence = cleaner.build(root, cleaner.load(root / "smartbugs_format" / cleaner.EVIDENCE_DIR / "inputs.json"))
            cleaner.validate(root, J, evidence)
            if cleaned != J or evidence != list(notion_provenance.values()):
                issue("ERROR", "gt_notion_khong_tai_lap", jf, "JSON/provenance differs from captured evidence")
        except Exception as error:
            issue("ERROR", "gt_notion_khong_tai_lap", jf, str(error))
    names = collections.Counter(e["name"] for e in J)
    for n, c in names.items():
        if c > 1:
            issue("ERROR", "gt_ten_trung", f"{jf}:{n}", f"{c} lan")
    for e in J:
        key = f"{jf}:{e['name']}"
        fp = os.path.join("smartbugs_format", e["path"])
        if not os.path.isfile(fp):
            issue("ERROR", "gt_thieu_file", key, e["path"])
            continue
        if os.path.basename(e["path"]) != e["name"]:
            issue("ERROR", "gt_name_khac_path", key, e["path"])
        L = open(fp, encoding="utf-8", errors="replace").read().splitlines()
        if re.search(r"^\s*import\s", "\n".join(L), re.M):
            issue("WARN", "gt_con_import", key, "")
        for v in e["vulnerabilities"]:
            if v["category"] not in CATS:
                issue("ERROR", "gt_loai_la", key, v["category"])
            for ln in v["lines"]:
                stat[f"gt_{jf}_lines"] += 1
                if type(ln) is not int or not 1 <= ln <= len(L):
                    issue("ERROR", "gt_dong_ngoai_file", key, str(ln))
                    continue
                if jf == "vulnerabilities_notion_marked.json" and notion_provenance:
                    evidence = notion_provenance.get(e["name"], {})
                    backed = {m.get("flatten_line") for m in evidence.get("markers", []) if len(m.get("matches", [])) == 1}
                    if evidence.get("status") != "accepted" or evidence.get("issues") or ln not in backed:
                        issue("ERROR", "gt_notion_thieu_bang_chung", key, str(ln))
                elif not re.match(r"^\s*function\s", L[ln - 1]):
                    issue("ERROR", "gt_dong_khong_phai_ham", key, f"dong {ln}: {L[ln-1].strip()[:60]}")
            fr = v.get("function_range")
            if fr and not (fr[0] <= fr[1] <= len(L)):
                issue("ERROR", "gt_function_range_sai", key, str(fr))
        if jf == "vulnerabilities.json":
            gt_files[e["name"]] = e
        if e.get("flatten_conflict"):
            issue("INFO", "gt_flatten_conflict", key, ",".join(e["flatten_conflict"]))
    # file .sol trong dataset khong co trong json chinh
if gt_files:
    on_disk = set()
    for root, _, fs in os.walk("smartbugs_format/dataset"):
        for f in fs:
            if f.endswith(".sol"):
                on_disk.add(f)
    for f in sorted(on_disk - set(gt_files)):
        issue("WARN", "gt_file_thua", f, "co file .sol nhung khong co trong vulnerabilities.json")
    # dong summary co vuln_lines nhung khong vao GT
    gt_addr = {(e.get("chain"), (e.get("address") or "").lower()) for e in gt_files.values()}
    for r in summary:
        if r["vuln_lines"] and (r["chain"], r["address"].lower()) not in gt_addr:
            issue("WARN", "co_nhan_nhung_khong_vao_gt", f"{r['vuln_type']}/{r['chain']}@{r['address']}", r["project"])
    # compile report
    cr = "smartbugs_format/compile_report.csv"
    if os.path.isfile(cr):
        C = {x["name"]: x for x in rows(cr)}
        for n in gt_files:
            if n not in C:
                issue("WARN", "chua_kiem_tra_bien_dich", n, "")
            else:
                if C[n].get("solc_ok", "").lower() not in ("true", "1", "yes", "ok"):
                    issue("ERROR", "solc_loi", n, C[n].get("solc_error", "")[:120])
                if C[n].get("slither_ok", "").lower() not in ("true", "1", "yes", "ok"):
                    issue("WARN", "slither_loi", n, C[n].get("slither_error", "")[:120])
        for n in C:
            if n not in gt_files:
                issue("INFO", "compile_report_thua", n, "")

# ---------- 7. report/*.csv khop skipped.csv ----------
sk = rows("skipped.csv")
groups = {"unverified.csv": "chua verify", "no_address.csv": "PoC va Notion", "no_poc.csv": "khong co PoC",
          "unsupported_chain.csv": ("etherscan", "chain khong"), "infra_filtered.csv": "contract ha tang"}
for f, pre in groups.items():
    p = os.path.join("report", f)
    n_sk = sum(1 for r in sk if r["reason"].startswith(pre))
    if os.path.isfile(p):
        n = len(rows(p))
        if n != n_sk:
            issue("WARN", "report_cu", f, f"report={n}, skipped.csv={n_sk}")

# ---------- ket qua ----------
os.makedirs("report", exist_ok=True)
with open("report/audit_issues.csv", "w", newline="", encoding="utf-8-sig") as f:
    w = csv.DictWriter(f, fieldnames=["level", "check", "key", "detail"])
    w.writeheader()
    w.writerows(sorted(issues, key=lambda x: ({"ERROR": 0, "WARN": 1, "INFO": 2}[x["level"]], x["check"], x["key"])))
print("THONG KE:", dict(stat))
cnt = collections.Counter((i["level"], i["check"]) for i in issues)
for (lv, ck), n in sorted(cnt.items(), key=lambda x: ({"ERROR": 0, "WARN": 1, "INFO": 2}[x[0][0]], -x[1])):
    ex = [i for i in issues if i["level"] == lv and i["check"] == ck][:3]
    print(f"{lv:5} {ck:38} {n:4}  vd: " + " | ".join(f"{e['key']} {e['detail']}"[:110] for e in ex))
