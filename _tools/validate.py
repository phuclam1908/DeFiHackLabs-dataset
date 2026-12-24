import csv, json, hashlib, os, re, sys, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import crawl as c

D = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
cache = c.Cache(D)
ERC = {"transfer", "transferFrom", "approve", "balanceOf", "allowance", "totalSupply", "deposit", "withdraw",
       "name", "symbol", "decimals", "owner", "sync", "skim", "swap", "getReserves"}

def raw(key):
    p = os.path.join(D, "_cache", hashlib.sha1(key.encode()).hexdigest() + ".json")
    return json.load(open(p, encoding="utf-8")) if os.path.exists(p) else None

def header_text(poc):
    return "\n".join(l for l in poc.splitlines()[:120] if l.strip().startswith(("//", "*", "/*")))

def defined(idx):
    return set(idx)

def desc_funcs(text, idx):
    out = []
    for w in re.findall(r"`?([A-Za-z_]\w{2,})`?\s*\(|`([A-Za-z_]\w{2,})`", text):
        w = w[0] or w[1]
        if w in idx and w not in out and w not in c.GENERIC:
            out.append(w)
    return out

def call_funcs(poc, idx):
    body = "\n".join(l for l in poc.splitlines() if not l.strip().startswith("//"))
    body = re.sub(r"interface\s+\w+[^{]*\{[^}]*\}", "", body, flags=re.S)  # bo khai bao interface
    out = []
    for w in re.findall(r"\.\s*([A-Za-z_]\w*)\s*(?:\{[^}]*\})?\s*\(", body):
        if w in idx and w not in out and w not in ERC:
            out.append(w)
    return out

marked = {m.group(1).lower() for m in re.finditer(r"-> \w+@(0x[0-9a-fA-F]{40}) .*\[notion_marked\]", open(os.path.join(D, "crawl.log"), encoding="utf-8").read())}
seen = set(); rows = []
for r in csv.DictReader(open(os.path.join(D, "summary.csv"), encoding="utf-8-sig")):
    if r["address"].lower() in marked and r["address"].lower() not in seen:
        seen.add(r["address"].lower()); rows.append(r)
stat = collections.Counter()
for r in rows:
    path = r["poc_url"].split("/blob/main/")[1]
    poc = (raw("github:" + path) or {}).get("t")
    cid = c.CHAIN_IDS[r["chain"]]
    es = raw(f"etherscan:{cid}:{r['address'].lower()}")
    if not poc or not es or "result" not in es:
        stat["missing"] += 1; continue
    info = es["result"][0]
    files = c.split_sources(info)
    idx = c.function_index(files, info.get("ContractName") or "")
    truth = set(r["vuln_function"].split(";"))
    A = desc_funcs(header_text(poc), idx)
    B = call_funcs(poc, idx)
    stat["n"] += 1
    stat["A_any"] += bool(A); stat["A_hit"] += bool(truth & set(A)); stat["A_first"] += bool(A and A[0] in truth)
    stat["B_any"] += bool(B); stat["B_hit"] += bool(truth & set(B)); stat["B_first"] += bool(B and B[0] in truth)
    stat["B_only1"] += len(B) == 1; stat["B_only1_hit"] += len(B) == 1 and B[0] in truth
    AB = A or B
    stat["AB_first"] += bool(AB and AB[0] in truth); stat["AB_hit"] += bool(truth & set(AB))
    print(f"{r['project'][:18]:18} truth={sorted(truth)} A={A[:4]} B={B[:5]}")
print(dict(stat))
