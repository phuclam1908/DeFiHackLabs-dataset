#!/usr/bin/env python3
"""
Crawl DeFi hack dataset:
  Notion RCA (DeFiHackLabs) -> loc 9 loai lo hong -> doc trang Root cause
  -> PoC tren GitHub (lay dia chi Vulnerable Contract) -> Etherscan V2 (tai source)
  -> <loai>/<chain>@<address>/ + summary.csv (tong) + <loai>/summary.csv

Chi dung thu vien chuan cua Python (khong can pip install).

Cach chay (cmd):
    set ETHERSCAN_API_KEY=<key cua ban>
    python crawl.py
Tuy chon:
    --limit N        chi chay N vu dau (de thu)
    --only NAME      chi chay vu co ten chua NAME (vd: NGFS)
    --no-etherscan   chi chay Notion + GitHub (khong tai source)
    --out DIR        thu muc dau ra (mac dinh: thu muc chua script)
Ket qua tai ve duoc cache trong _cache/, chay lai se khong goi lai API.
"""
import argparse, csv, hashlib, json, os, re, sys, time, urllib.error, urllib.request

NOTION = "https://web3sec.notion.site"
COLLECTION_ID = "a6d2accd-2bb6-46ea-bd12-1fefca097d98"
VIEW_ID = "46715906-19bd-4b2a-b16a-15256e4fbba1"
ETHERSCAN = "https://api.etherscan.io/v2/api"
GITHUB_TREE = "https://api.github.com/repos/SunWeb3Sec/DeFiHackLabs/git/trees/main?recursive=1"
RAW_BASE = "https://raw.githubusercontent.com/SunWeb3Sec/DeFiHackLabs/main/"

# Nhan Type tren Notion -> 9 loai chinh
CATEGORIES = {
    "unchecked_low_level_calls": r"^(call/delegatecall|arbitrary call)$",
    "reentrancy": r"^reentrancy$",
    "time_manipulation": r"^time$",
    "short_addresses": r"short.?address",
    "front_running": r"^(mev|sandwich|front.?running|slippage)$",
    "denial_of_service": r"^(dos|denial of service)$",
    "bad_randomness": r"^(bad randomness|weak rng)$",
    "arithmetic": r"^(under/overflow|math|miscalculation|precision|rounding)$",
    "access_control": r"^(access control|lack of permission control|uninitialized)$",
}

# Nhan loai loi trong tieu de README (### YYYYMMDD Name - Type) -> 9 loai chinh
README_CATEGORIES = {
    "reentrancy": r"(?<!non)re-?entr",  # bo qua "nonReentrant"
    "access_control": r"access.?control|permission|unprotected|uninitiali[sz]ed|privilege|unauthori[sz]ed|authori[sz]ation|missing (owner|role|auth)|anyone can|public (function|mint|burn)|unrestricted|no role",
    "arithmetic": r"overflow|underflow|precis+ion|rounding|miscalculat|incorrect (\w+ )?calculation|truncat|division|math",
    "unchecked_low_level_calls": r"arbitrary (external |yul )?call|unchecked (return|call|low)|delegatecall|low.?level|call injection|arbitrary calldata",
    "front_running": r"front.?run|sandwich|\bmev\b|slippage",
    "time_manipulation": r"timestamp|time manipulation",
    "bad_randomness": r"random|\brng\b",
    "denial_of_service": r"denial of service|\bdos\b|grief",
    "short_addresses": r"short.?address",
}

# Explorer domain -> (ten chain, chainid)
EXPLORERS = {
    "etherscan.io": ("eth", 1), "etherscan.com": ("eth", 1),
    "bscscan.com": ("bsc", 56),
    "arbiscan.io": ("arb", 42161),
    "basescan.org": ("base", 8453),
    "polygonscan.com": ("poly", 137),
    "snowtrace.io": ("avax", 43114), "snowscan.xyz": ("avax", 43114),
    "optimistic.etherscan.io": ("opt", 10),
    "ftmscan.com": ("fantom", 250),
    "lineascan.build": ("linea", 59144),
    "gnosisscan.io": ("gnosis", 100),
    "blastscan.io": ("blast", 81457),
    "mantlescan.info": ("mantle", 5000), "mantlescan.xyz": ("mantle", 5000),
    "moonriver.moonscan.io": ("moonriver", 1285),
    "era.zksync.network": ("zksync", 324), "explorer.zksync.io": ("zksync", 324),
    "sonicscan.org": ("sonic", 146),
    "scrollscan.com": ("scroll", 534352),
}
FORK_NAMES = {
    "mainnet": "eth", "ethereum": "eth", "bsc": "bsc", "arbitrum": "arb", "base": "base",
    "polygon": "poly", "avalanche": "avax", "avax": "avax", "optimism": "opt",
    "fantom": "fantom", "linea": "linea", "gnosis": "gnosis", "blast": "blast",
    "mantle": "mantle", "sonic": "sonic", "scroll": "scroll",
}
CHAIN_IDS = {name: cid for name, cid in EXPLORERS.values()}

SUMMARY_FIELDS = [
    "contract_name", "vuln_type", "root_cause", "root_cause_detail",
    "vuln_function", "vuln_lines", "vuln_files",
    "attack_chain_functions", "attack_chain_lines", "attack_chain_files",
    "chain", "address", "date", "project", "lost", "compiler",
    "proxy", "implementation", "source", "readme_type", "address_source", "line_source", "folder", "poc_url", "notion_url",
]
SKIP_FIELDS = ["source", "project", "date", "vuln_type", "address", "chain", "reason", "poc_url", "notion_url"]

UA = {"User-Agent": "Mozilla/5.0 (defi-dataset-crawler)"}
GENERIC = {"_msgSender", "_msgData", "owner", "name", "symbol", "decimals", "totalSupply", "balanceOf", "allowance"}
ERC20_COMMON = {"transfer", "transferFrom", "approve", "deposit", "withdraw", "sync", "skim", "swap", "getReserves", "mint", "burn"}
MARKER = re.compile(r"<-+|-+>|vulnerable point|//\s*(@audit|vuln|bug|issue|here|problem|exploit|root cause)", re.I)
FUNC_DEF = re.compile(r"^\s*function\s+([A-Za-z_]\w*)\s*\(")
ADDR_URL = re.compile(r"https?://(?:www\.)?([a-z0-9.-]+)/(?:#/)?address/(0x[0-9a-fA-F]{40})")
ADDR_BARE = re.compile(r"\b(0x[0-9a-fA-F]{40})\b")


# ---------------------------------------------------------------- helpers
def http(url, data=None, headers=None, retries=4):
    hdr = dict(UA, **(headers or {}))
    body = None
    if data is not None:
        body = json.dumps(data).encode()
        hdr["Content-Type"] = "application/json"
    last = None
    for i in range(retries):
        try:
            req = urllib.request.Request(url, data=body, headers=hdr)
            with urllib.request.urlopen(req, timeout=60) as r:
                return r.read().decode("utf-8", "replace")
        except urllib.error.HTTPError as e:
            if e.code == 404:
                return None
            last = e
        except Exception as e:  # noqa
            last = e
        time.sleep(2 * (i + 1))
    raise RuntimeError(f"HTTP that bai: {url[:80]} ({last})")


class Cache:
    def __init__(self, root):
        self.root = os.path.join(root, "_cache")
        os.makedirs(self.root, exist_ok=True)

    def get(self, key, fn):
        p = os.path.join(self.root, hashlib.sha1(key.encode()).hexdigest() + ".json")
        if os.path.exists(p):
            with open(p, encoding="utf-8") as f:
                return json.load(f)
        val = fn()
        if val is not None:
            with open(p, "w", encoding="utf-8") as f:
                json.dump(val, f)
        return val


def longpath(p):
    p = os.path.abspath(p)
    if os.name == "nt" and not p.startswith("\\\\?\\"):
        return "\\\\?\\" + p
    return p


def safe_rel(path):
    path = path.replace("\\", "/")
    parts = [re.sub(r'[<>:"|?*]', "_", x) for x in path.split("/") if x not in ("", ".", "..")]
    return os.path.join(*parts) if parts else "Contract.sol"


def val(rec):
    v = (rec or {}).get("value") or {}
    return v.get("value", v) if isinstance(v, dict) and "value" in v and "id" not in v else v


def text_of(prop):
    return "".join(seg[0] for seg in (prop or []) if seg and isinstance(seg[0], str))


# ---------------------------------------------------------------- Notion
def notion_rows(cache):
    def fetch():
        body = {"collection": {"id": COLLECTION_ID}, "collectionView": {"id": VIEW_ID},
                "loader": {"type": "reducer", "reducers": {"collection_group_results": {"type": "results", "limit": 5000}},
                           "searchQuery": "", "userTimeZone": "Asia/Saigon"}}
        return json.loads(http(NOTION + "/api/v3/queryCollection", body))
    r = cache.get("notion:collection", fetch)
    ids = r["result"]["reducerResults"]["collection_group_results"]["blockIds"]
    blocks = r["recordMap"]["block"]
    schema = val(r["recordMap"]["collection"][COLLECTION_ID])["schema"]
    key = {p["name"]: k for k, p in schema.items()}
    rows = []
    for bid in ids:
        p = val(blocks.get(bid)).get("properties", {})
        g = lambda n: text_of(p.get(key.get(n, "?"))).strip()
        rows.append({"id": bid, "date": g("Date"), "project": g("Title"), "type": g("Type"),
                     "lost": g("Lost"), "poc": g("POC"), "root_cause": g("Root cause")})
    return rows


def notion_page(cache, pid):
    def fetch():
        body = {"pageId": pid, "limit": 200, "cursor": {"stack": []}, "chunkNumber": 0, "verticalColumns": False}
        return json.loads(http(NOTION + "/api/v3/loadPageChunk", body))
    r = cache.get("notion:page:" + pid, fetch)
    blocks = r["recordMap"].get("block", {})
    out, seen = [], set()

    def walk(bid):
        if bid in seen:
            return
        seen.add(bid)
        b = val(blocks.get(bid))
        if not b:
            return
        if bid != pid:
            out.append((b.get("type", ""), text_of(b.get("properties", {}).get("title"))))
        for c in b.get("content", []) or []:
            walk(c)
    walk(pid)
    # chia theo muc
    sections = {"root": [], "code": [], "tx": [], "analysis": []}
    cur = None
    heads = [("root", r"^\s*root\s*cause\s*:?"), ("code", r"^\s*vulnerable\s+code[^:]*:?"),
             ("tx", r"^\s*attack\s+tx[^:]*:?"), ("analysis", r"^\s*analysis\s*:?")]
    for typ, txt in out:
        for name, rx in heads:
            m = re.match(rx, txt, re.I)
            if m and typ != "code":
                cur, txt = name, txt[m.end():]
                break
        if cur and txt.strip():
            sections[cur].append((typ, txt))
    return sections


# ---------------------------------------------------------------- GitHub PoC
def norm(x):
    return re.sub(r"[^a-z0-9]", "", (x or "").lower())


def file_key(path):
    b = os.path.basename(path).lower()
    b = re.sub(r"(\.t)?\.sol", "", b).replace("_exp", "").replace("exp", "")
    return "n:" + norm(b.replace("1inch", "oneinch"))


def name_key(x):
    return norm((x or "").lower().replace("1inch", "oneinch"))


def usd_amount(text):
    """'$166K' / '165K USDC' / '~1.2M US$' -> so USD; token khac (ETH, BNB...) -> None."""
    t = (text or "").replace(",", "")
    m = re.search(r"([\d.]+)\s*([kKmM])?", t)
    if not m or not re.search(r"\$|usd|usdc|usdt|busd|dai", t, re.I):
        return None
    try:
        v = float(m.group(1))
    except ValueError:
        return None
    return v * {"k": 1e3, "m": 1e6}.get((m.group(2) or "").lower(), 1)


def same_loss(a, b):
    x, y = usd_amount(a), usd_amount(b)
    return bool(x and y and abs(x - y) <= 0.1 * max(x, y))


def slug(x):
    return re.sub(r"[^a-z0-9 -]", "", x.lower()).replace(" ", "-")


class PocFetcher:
    """Tim file PoC: link truc tiep -> ten file trong repo -> README (theo ngay + ten du an)."""
    READMES = ["README.md"] + [f"past/{y}/README.md" for y in range(2021, 2026)]

    def __init__(self, cache):
        self.cache, self._tree, self._readme = cache, None, None

    def tree(self):
        if self._tree is None:
            self._tree = {}
            try:
                t = self.cache.get("github:tree", lambda: json.loads(http(GITHUB_TREE, retries=2)))
            except Exception as e:
                print("     (khong lay duoc danh sach file GitHub:", e, ")")
                return self._tree
            for x in t.get("tree", []):
                if x["path"].endswith(".sol") and x["path"].startswith("src/test/"):
                    b = os.path.basename(x["path"]).lower()
                    self._tree.setdefault(b, x["path"])
                    self._tree.setdefault(file_key(x["path"]), x["path"])
        return self._tree

    def readme(self):
        """[(date, title, anchor_slug, sol_path)] tu cac README."""
        if self._readme is None:
            self._readme = []
            for rp in self.READMES:
                txt = self.cache.get("github:" + rp, lambda rp=rp: {"t": http(RAW_BASE + rp)})["t"] or ""
                for sec in re.split(r"\n(?=### \d{8} )", txt):
                    m = re.match(r"### (\d{8}) ([^\n]*)", sec)
                    if not m:
                        continue
                    p = re.search(r"src/test/[^\s)\]\"']+?\.sol", sec)
                    if p:
                        head = m.group(1) + " " + m.group(2).strip()
                        name, _, typ = m.group(2).partition(" - ")
                        lost = re.search(r"Lost:?\s*([^\n]+)", sec)
                        links = [(EXPLORERS[d][0], a) for d, a in ADDR_URL.findall(sec) if d in EXPLORERS]
                        self._readme.append((m.group(1), name.strip(), slug(head), p.group(0), typ.strip(),
                                             lost.group(1).strip() if lost else "", links))
        return self._readme

    def from_readme(self, date, project, anchor=""):
        rows = self.readme()
        if anchor:
            for d, t, s, p, *_ in rows:
                if s == anchor.lower() or s.startswith(anchor.lower()):
                    return p
            m = re.match(r"(\d{8})-(.*)", anchor)
            if m:
                date = m.group(1)
                hit = self.from_readme(date, m.group(2).split("---")[0])
                if hit:
                    return hit
        n = name_key(project)
        if not n:
            return None

        import datetime as _dt

        def near(d):
            try:
                return abs((_dt.date(int(d[:4]), int(d[4:6]), int(d[6:8])) - _dt.date(int(date[:4]), int(date[4:6]), int(date[6:8]))).days) <= 3
            except (ValueError, TypeError):
                return False

        def score(t):
            k = name_key(t)
            if k == n:
                return 3
            if min(len(k), len(n)) >= 3 and (n in k or k in n):
                return 2
            if re.findall(r"\d+", k) != re.findall(r"\d+", n):
                return 0
            import difflib
            r = difflib.SequenceMatcher(None, k, n).ratio()
            return r if min(len(k), len(n)) >= 5 and r >= 0.75 else 0

        best, best_s = None, 0
        for d, t, s, p, *_ in rows:
            if near(d):
                sc = score(t) - (0.01 * abs(int(d) - int(date)) if d.isdigit() and date.isdigit() else 0)
                if sc > best_s:
                    best, best_s = p, sc
        return best

    def _raw(self, path):
        return self.cache.get("github:" + path, lambda: {"t": http(RAW_BASE + path)})["t"]

    def fetch(self, path):
        """Tai PoC; neu link hong thi tim file cung ten trong repo. Tra ve (path_that, src)."""
        if not path:
            return None, None
        src = self._raw(path)
        if src is None:
            alt = self.tree().get(os.path.basename(path).lower()) or self.tree().get(file_key(path))
            if alt and alt != path:
                path, src = alt, self._raw(alt)
        return (path, src) if src else (None, None)

    def get(self, poc_field, date="", project=""):
        f = poc_field or ""
        path = None
        m = re.search(r"github\.com/SunWeb3Sec/DeFiHackLabs/blob/[^/\s]+/(\S+?\.sol)", f)
        if m:
            path = m.group(1)
        p2, src = self.fetch(path)
        if src is None:
            a = re.search(r"#(\d{8}-[^\s)]+)", f)
            p2, src = self.fetch(self.from_readme(date, project, a.group(1) if a else ""))
        path = p2
        if src is None:
            return None, None
        return "https://github.com/SunWeb3Sec/DeFiHackLabs/blob/main/" + path, src


def fork_chain(poc):
    m = re.search(r'createSelectFork\(\s*"([^"]+)"', poc)
    if not m:
        return None
    v = m.group(1).lower()
    if v in FORK_NAMES:
        return FORK_NAMES[v]
    for key, name in (("bsc", "bsc"), ("bnb", "bsc"), ("arb", "arb"), ("base", "base"), ("polygon", "poly"),
                      ("matic", "poly"), ("avax", "avax"), ("avalanche", "avax"), ("optimism", "opt"),
                      ("fantom", "fantom"), ("linea", "linea"), ("blast", "blast"), ("gnosis", "gnosis"),
                      ("mantle", "mantle"), ("sonic", "sonic"), ("scroll", "scroll"), ("eth", "eth"), ("mainnet", "eth")):
        if key in v:
            return name
    return None


def vulnerable_addresses(poc):
    """Tra ve [(chain, address)] tu cac dong 'Vulnerable/Victim Contract' trong header PoC."""
    header = "\n".join(l for l in poc.splitlines()[:80] if l.strip().startswith("//"))
    default_chain = None
    for d, a in ADDR_URL.findall(header):
        if d in EXPLORERS:
            default_chain = EXPLORERS[d][0]
            break
    if not default_chain:
        default_chain = fork_chain(poc)
    found = []
    for line in header.splitlines():
        if not re.search(r"vulnerable|victim", line, re.I):
            continue
        urls = ADDR_URL.findall(line)
        if urls:
            for d, a in urls:
                found.append((EXPLORERS.get(d, (None,))[0] or default_chain, a))
        else:
            for a in ADDR_BARE.findall(line):
                found.append((default_chain, a))
    uniq, seen = [], set()
    for c, a in found:
        if a.lower() not in seen:
            seen.add(a.lower())
            uniq.append((c, a))
    return uniq


NOISE = re.compile(r"https?://|SPDX|0x[0-9a-fA-F]{20,}|adding labels|stack trace|^[-=*_ ]{3,}$|^interface\b|"
                   r"^@?(KeyInfo|Info|Analysis|Attacker|Attack|Vulnerable|Victim|Post-?mortem|Twitter|Hacking|TX|Summary|"
                   r"Total Lost|Lost|Profit|Exploit tx|Owner \d)\b", re.I)


def poc_header_text(poc):
    """Mo ta trong comment cua PoC (uu tien doan sau 'Root cause' / '@Summary')."""
    lines = []
    for l in poc.splitlines()[:200]:
        t = l.strip()
        if not t.startswith(("//", "*", "/*")):
            continue
        t = t.lstrip("/* ").strip()
        m = re.match(r"(?:@?summary|root ?cause|vulnerability|description)\s*:?\s*(.*)", t, re.I)
        if m:
            lines.append("|ROOT|" + m.group(1))
            continue
        if t and not NOISE.search(t) and len(t) > 12:
            lines.append(t)
    text = " ".join(lines)
    if "|ROOT|" in text:
        text = text[text.index("|ROOT|"):]
    return re.sub(r"\s+", " ", text.replace("|ROOT|", " ")).strip()[:1200]


def poc_called_functions(poc, idx):
    body = "\n".join(l for l in poc.splitlines() if not l.strip().startswith("//"))
    body = re.sub(r"interface\s+\w+[^{]*\{[^}]*\}", "", body, flags=re.S)
    out = []
    for w in re.findall(r"\.\s*([A-Za-z_]\w*)\s*(?:\{[^}]*\})?\s*\(", body):
        if w in idx and w not in out and w not in GENERIC and w not in ERC20_COMMON:
            out.append(w)
    return out


def described_functions(text, idx):
    out = []
    for a, b in re.findall(r"`?([A-Za-z_]\w{2,})`?\s*\(|`([A-Za-z_]\w{2,})`", text):
        w = a or b
        if w in idx and w not in out and w not in GENERIC and w not in ERC20_COMMON and w not in PURE:
            out.append(w)
    return out


OTHER_LABEL = re.compile(r"\b(exploited|target|token|vault|pool|pair|proxy|contract|protocol|staking|bridge|market)\b", re.I)
SKIP_LABEL = re.compile(r"router|factory|attack|exploiter|hacker|eoa|profit|\btx\b|beneficiary|receiver|w?eth\b|usdt|usdc|busd|wbnb|\bdai\b|weth|flash", re.I)


def other_header_addresses(poc, default_chain=None):
    header = [l for l in poc.splitlines()[:120] if l.strip().startswith("//")]
    chain = default_chain
    for l in header:
        for d, _ in ADDR_URL.findall(l):
            if d in EXPLORERS:
                chain = chain or EXPLORERS[d][0]
    if not chain:
        chain = fork_chain(poc)
    out, seen = [], set()
    for l in header:
        label = l.split(":")[0] if ":" in l else l
        if not OTHER_LABEL.search(label) or SKIP_LABEL.search(label):
            continue
        for d, a in ADDR_URL.findall(l) or [(None, x) for x in ADDR_BARE.findall(l)]:
            c = EXPLORERS.get(d, (None,))[0] if d else chain
            if a.lower() not in seen:
                seen.add(a.lower())
                out.append((c or chain, a))
    return out


BODY_DECL = re.compile(r"^\s*(?:([A-Za-z_]\w*)\s+)?(?:(?:public|private|internal|constant|immutable|payable)\s+)*([A-Za-z_]\w*)\s*=\s*(?:([A-Za-z_]\w*)\s*\(\s*(?:payable\s*\()?\s*)?(0x[0-9a-fA-F]{40})")
BODY_SKIP = re.compile(r"cheat|^vm$|attacker|exploiter|hacker|router|factory|weth|wbnb|wmatic|wavax|usdt|usdc|busd|\bdai\b|wbtc|btcb|balancer|dodo|aave|uniswap|pancake|flash", re.I)
NAME_STOP = {"token", "finance", "protocol", "the", "network", "defi", "swap", "exchange", "dao", "nft", "coin",
             "contract", "pool", "vault", "bridge", "platform", "capital", "money", "labs", "exp", "unverified"}


def body_addresses(poc, project):
    """Du phong cuoi: hang dia chi trong than PoC ma ten bien/kieu chua ten du an."""
    toks = [w for w in re.split(r"[^a-z0-9]+", project.lower()) if len(w) >= 3 and w not in NAME_STOP]
    if not toks:
        return []
    chain = fork_chain(poc)
    if not chain:
        for d, _ in ADDR_URL.findall(poc):
            if d in EXPLORERS:
                chain = EXPLORERS[d][0]
                break
    out, seen = [], set()
    for l in poc.splitlines():
        if l.strip().startswith("//"):
            continue
        m = BODY_DECL.match(l)
        if not m:
            continue
        typ, var, ctor, addr = m.group(1) or "", m.group(2), m.group(3) or "", m.group(4)
        label = f"{typ} {var} {ctor}"
        if BODY_SKIP.search(label) or addr.lower() in seen:
            continue
        if any(t in norm(label) for t in toks):
            seen.add(addr.lower())
            out.append((chain, addr))
    return out[:3]


INFRA = re.compile(r"^(PancakePair|UniswapV2Pair|UniswapV3Pool|PancakeV3Pool|WETH9|WBNB|BEP20USDT|TetherToken|FiatTokenProxy|"
                   r"PancakeRouter|UniswapV2Router02|SwapRouter|BiswapPair|ApePair|BakerySwapPair|MdexPair|DPPAdvanced|DPPOracle|DVM|Vault)$")


def notion_addresses(sections):
    """Du phong: link explorer .../address/0x... trong muc Vulnerable code tren Notion."""
    out, seen = [], set()
    for _, txt in sections["code"]:
        for d, a in ADDR_URL.findall(txt):
            if d in EXPLORERS and a.lower() not in seen:
                seen.add(a.lower())
                out.append((EXPLORERS[d][0], a))
    return out


# ---------------------------------------------------------------- Etherscan
class Etherscan:
    def __init__(self, cache, key):
        self.cache, self.key, self.last = cache, key, 0.0

    def source(self, chain, addr):
        if not chain:  # khong biet chain -> thu cac chain pho bien
            last = None
            for ch in ("eth", "bsc", "base", "arb", "poly", "opt", "avax"):
                info, err = self.source(ch, addr)
                if info and (info.get("SourceCode") or "").strip():
                    info["_detected_chain"] = ch
                    return info, None
                last = last or err
            return {"SourceCode": ""}, None
        cid = CHAIN_IDS.get(chain)
        if not cid:
            return None, f"chain khong ho tro: {chain}"

        def fetch():
            for attempt in range(6):
                wait = 0.25 - (time.time() - self.last)
                if wait > 0:
                    time.sleep(wait)
                self.last = time.time()
                url = f"{ETHERSCAN}?chainid={cid}&module=contract&action=getsourcecode&address={addr}&apikey={self.key}"
                j = json.loads(http(url))
                res = j.get("result")
                if j.get("status") == "1" and isinstance(res, list):
                    return j
                if isinstance(res, str) and "rate limit" in res.lower():
                    time.sleep(1.5 * (attempt + 1))
                    continue
                return {"error": res or j.get("message")}
            return {"error": "rate limit"}
        j = self.cache.get(f"etherscan:{cid}:{addr.lower()}", fetch)
        if "error" in j:
            return None, f"etherscan: {j['error']}"
        return j["result"][0], None


def split_sources(info):
    src = info.get("SourceCode") or ""
    if src.startswith("{{"):
        return {k: v["content"] for k, v in json.loads(src[1:-1])["sources"].items()}
    if src.startswith("{"):
        try:
            j = json.loads(src)
            if "sources" in j:
                j = j["sources"]
            return {k: v["content"] for k, v in j.items()}
        except Exception:
            pass
    return {(info.get("ContractName") or "Contract") + ".sol": src}


# ---------------------------------------------------------------- tim dong loi
PURE = set()  # ham pure (thu vien toan hoc...) -> khong dung lam diem loi khi doan tu chu


def function_index(files, main_contract):
    """name -> [(file, line)] chi gom ham co than (khong phai interface)."""
    idx = {}
    PURE.clear()
    order = sorted(files, key=lambda f: (0 if re.search(rf"\bcontract\s+{re.escape(main_contract)}\b", files[f]) else 1, f))
    for fname in order:
        lines = files[fname].splitlines()
        for i, l in enumerate(lines):
            m = FUNC_DEF.match(l)
            if not m:
                continue
            rest = "\n".join(lines[i:i + 15])
            b, s = rest.find("{"), rest.find(";")
            if b != -1 and (s == -1 or b < s):
                idx.setdefault(m.group(1), []).append((fname, i + 1))
                if re.search(r"\bpure\b", rest[:b]):
                    PURE.add(m.group(1))
    return idx


def locate(names, idx):
    lines, fls = [], []
    for n in names:
        locs = idx.get(n, [])
        if not locs:
            continue
        first_file = locs[0][0]
        for f, ln in locs:
            if f == first_file:
                lines.append(str(ln))
                fls.append(os.path.basename(f))
    return ";".join(lines), ";".join(fls)


def analyse(sections, idx):
    names = set(idx)
    words = lambda t: [w for w in re.findall(r"[A-Za-z_]\w{2,}", t) if w in names]
    vuln, chain = [], []
    # 1) dong duoc danh dau trong doan code tren Notion
    for typ, txt in sections["code"]:
        cur = None
        for line in txt.splitlines():
            m = re.search(r"\bfunction\s+([A-Za-z_]\w*)", line)
            if m:
                cur = m.group(1)
            if MARKER.search(line):
                cand = m.group(1) if m else cur
                if cand and cand in names and cand not in vuln:
                    vuln.append(cand)
    source = "notion_marked" if vuln else ""
    # 2) khong co danh dau -> ham duoc nhac trong Root cause
    if not vuln:
        for typ, txt in sections["root"]:
            for w in words(txt):
                if w not in vuln and w not in GENERIC and w not in ERC20_COMMON and w not in PURE:
                    vuln.append(w)
        source = "root_cause_text" if vuln else ""
    # 3) chuoi tan cong: ham trong doan code + Analysis, tru ham loi
    cands = [w for _, t in sections["code"] for w in re.findall(r"\bfunction\s+([A-Za-z_]\w*)", t)]
    cands += [w for _, t in sections["analysis"] for w in words(t)]
    for w in cands:
        if w in GENERIC:
            continue
        if True:
            if w in names and w not in vuln and w not in chain:
                chain.append(w)
    return vuln, chain, source


# ---------------------------------------------------------------- main
def write_csv(path, fields, rows):
    try:
        open(longpath(path), "a").close()
    except PermissionError:  # file dang mo trong Excel
        root, ext = os.path.splitext(path)
        path = f"{root}_{time.strftime('%H%M%S')}{ext}"
        print(f"  (file goc dang bi khoa, ghi sang {os.path.basename(path)})")
    with open(longpath(path), "w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=fields, extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)


def load_overrides(root):
    """labels/address_overrides.csv: dia chi sai (token/nan nhan/ha tang) -> dia chi contract loi that (gan tay).
    {old_lower: [(new_addresses, categories|None, project_lower)]}; project rong = moi vu"""
    p = os.path.join(root, "labels", "address_overrides.csv")
    ov = {}
    if os.path.exists(p):
        with open(p, encoding="utf-8-sig") as f:
            for r in csv.DictReader(f):
                news = [x.strip() for x in r["new_addresses"].split(";") if x.strip()]
                cs = {x.strip() for x in r["categories"].split(";") if x.strip()} or None
                ov.setdefault(r["old_address"].strip().lower(), []).append((news, cs, r.get("project", "").strip().lower()))
    return ov


def apply_overrides(addrs, cats, addr_src, overrides, project=""):
    """-> [(chain, addr, cats_cua_dia_chi, address_source)]; dia chi bi override duoc thay (theo loai neu co cot categories)."""
    out = {}
    proj = project.strip().lower()
    ov = {k: [(n, c) for n, c, p in v if not p or p == proj] for k, v in overrides.items()}  # chi ap dung cho dung vu
    out_override = {n.lower() for v in ov.values() for news, _ in v for n in news}

    def add(chain, addr, cs, src):
        k = addr.lower()
        if k in out:
            out[k][2].extend(c for c in cs if c not in out[k][2])
            # dia chi co san trong PoC header/Notion -> giu nguon goc; nguon yeu hon (bi loc ha tang) -> giu manual_override
            if out[k][3] == "manual_override" and src in ("poc_header", "notion_code_link"):
                out[k][3] = src
        elif src in ("poc_header_other", "poc_body_name_match") and k in out_override:
            out[k] = [chain, addr, list(cs), "manual_override"]
        else:
            out[k] = [chain, addr, list(cs), src]
    for chain, addr in addrs:
        left = list(cats)
        for news, cs in ov.get(addr.lower(), []):
            moved = [c for c in left if cs is None or c in cs]
            if not moved:
                continue
            left = [c for c in left if c not in moved]
            for n in news:
                add(chain, n, moved, "manual_override")
        if left:
            add(chain, addr, left, addr_src)
    return [tuple(v) for v in out.values()]


def build_incidents(cache, poc_f):
    """Danh sach vu = Notion ∪ README, gop theo file PoC. Tra ve (rows, readme, incidents) - chua loc 9 loai."""
    # ---- 1) gom danh sach vu: Notion + README cua repo, gop theo file PoC
    rows = notion_rows(cache)
    readme = poc_f.readme()
    readme_paths = {x[3]: x for x in readme}
    incidents, by_key = [], {}

    def cats_of(tags, table):
        return [c for c, rx in table.items() if any(re.search(rx, t, re.I) for t in tags)]

    for r in rows:
        m = re.search(r"github\.com/SunWeb3Sec/DeFiHackLabs/blob/[^/\s]+/(\S+?\.sol)", r["poc"])
        a_ = re.search(r"#(\d{8}-[^\s)]+)", r["poc"])
        path = None
        if m:
            p0 = m.group(1)
            alt = poc_f.tree().get(os.path.basename(p0).lower()) or poc_f.tree().get(file_key(p0))
            path = p0 if p0 in readme_paths else (alt if alt in readme_paths else None)
        if not path:
            path = poc_f.from_readme(r["date"], r["project"], a_.group(1) if a_ else "")
        if not path:
            same = [x for x in readme if x[0] == r["date"]]
            if len(same) == 1:  # cung ngay, khac ten -> chi nhan khi trang Notion khop dia chi/ten voi PoC
                try:
                    sec = notion_page(cache, r["id"])
                    txt = " ".join(t for v in sec.values() for _, t in v)
                    _, src = poc_f.fetch(same[0][3])
                    addrs = {x.lower() for x in ADDR_BARE.findall(txt)}
                    if src and (any(x in src.lower() for x in addrs) or name_key(same[0][1]) in name_key(txt)
                                or same_loss(r["lost"], same[0][5])):
                        path = same[0][3]
                except Exception:
                    pass
        key = path or "notion:" + r["id"]
        inc = by_key.setdefault(key, {"path": path, "notion": None, "readme": readme_paths.get(path), "cats": []})
        if inc["notion"] is None:
            inc["notion"] = r
            if key not in [i[0] for i in incidents]:
                incidents.append((key, inc))
        for c in cats_of([t.strip() for t in r["type"].split(",") if t.strip()], CATEGORIES):
            if c not in inc["cats"]:
                inc["cats"].append(c)
    for x in readme:
        inc = by_key.get(x[3])
        if inc is None:
            inc = by_key[x[3]] = {"path": x[3], "notion": None, "readme": x, "cats": []}
            incidents.append((x[3], inc))
        inc["readme"] = inc["readme"] or x
        for c in cats_of([x[4]], README_CATEGORIES):
            if c not in inc["cats"]:
                inc["cats"].append(c)
    return rows, readme, [i for _, i in incidents]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=os.path.dirname(os.path.abspath(__file__)))
    ap.add_argument("--apikey", default=os.environ.get("ETHERSCAN_API_KEY", ""))
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--only", default="")
    ap.add_argument("--no-etherscan", action="store_true")
    a = ap.parse_args()
    if not a.no_etherscan and not a.apikey:
        sys.exit("Thieu API key: set ETHERSCAN_API_KEY=... hoac --apikey ...")

    cache = Cache(a.out)
    overrides = load_overrides(os.path.dirname(os.path.abspath(__file__)))
    poc_f = PocFetcher(cache)
    es = Etherscan(cache, a.apikey)

    rows, readme, incidents = build_incidents(cache, poc_f)
    incidents = [i for i in incidents if i["cats"]]
    for i in incidents:
        i["date"] = (i["notion"] or {}).get("date") or i["readme"][0]
        i["project"] = (i["notion"] or {}).get("project") or i["readme"][1]
        i["source"] = "+".join(x for x, v in (("notion", i["notion"]), ("readme", i["readme"])) if v)
    incidents.sort(key=lambda i: i["date"], reverse=True)
    if a.only:
        incidents = [i for i in incidents if a.only.lower() in i["project"].lower()]
    if a.limit:
        incidents = incidents[:a.limit]
    src_count = {}
    for i in incidents:
        src_count[i["source"]] = src_count.get(i["source"], 0) + 1
    print(f"Notion: {len(rows)} vu, README: {len(readme)} vu -> sau loc 9 loai: {len(incidents)} vu {src_count}")

    empty_sections = {"root": [], "code": [], "tx": [], "analysis": []}
    summary, skipped = [], []
    for n, inc in enumerate(incidents, 1):
        r, rd, cats = inc["notion"] or {}, inc["readme"], inc["cats"]
        notion_url = f"{NOTION}/{r['id'].replace('-', '')}" if r else ""
        readme_type = rd[4] if rd else ""
        base = {"source": inc["source"], "project": inc["project"], "date": inc["date"],
                "vuln_type": ";".join(cats), "notion_url": notion_url}
        print(f"[{n}/{len(incidents)}] {inc['date']} {inc['project']} ({','.join(cats)}) [{inc['source']}]", flush=True)
        try:
            if r:
                poc_url, poc = poc_f.get(r["poc"], r["date"], r["project"])
            else:
                poc_url, poc = None, None
            if not poc and inc["path"]:
                p2, poc = poc_f.fetch(inc["path"])
                poc_url = "https://github.com/SunWeb3Sec/DeFiHackLabs/blob/main/" + p2 if poc else None
            if not poc:
                skipped.append(dict(base, reason="khong co PoC tren GitHub", poc_url=r.get("poc", "")))
                continue
            sections = notion_page(cache, r["id"]) if r else empty_sections
            addrs, addr_src = vulnerable_addresses(poc), "poc_header"
            if not addrs:
                addrs, addr_src = notion_addresses(sections), "notion_code_link"
            if not addrs:
                addrs, addr_src = other_header_addresses(poc), "poc_header_other"
            if not addrs:
                addrs, addr_src = body_addresses(poc, inc["project"]), "poc_body_name_match"
            if not addrs and rd and len(rd) > 6:
                addrs, addr_src = list(dict.fromkeys(rd[6]))[:3], "readme_link"
            if not addrs:
                skipped.append(dict(base, reason="PoC va Notion deu khong ghi dia chi vulnerable contract", poc_url=poc_url))
                continue
            poc_desc = poc_header_text(poc)
            root_detail = (" ".join(t for _, t in sections["root"]).strip() or poc_desc)[:800]
            for chain, addr, cats, addr_src in apply_overrides(addrs, inc["cats"], addr_src, overrides, inc["project"]):
                if a.no_etherscan:
                    print(f"     -> {chain}@{addr}")
                    continue
                info, err = es.source(chain, addr)
                if err:
                    skipped.append(dict(base, address=addr, chain=chain, reason=err, poc_url=poc_url))
                    continue
                if not (info.get("SourceCode") or "").strip():
                    skipped.append(dict(base, address=addr, chain=chain, reason="chua verify (chi co bytecode) -> bo qua", poc_url=poc_url))
                    continue
                chain = info.pop("_detected_chain", chain)
                if addr_src in ("poc_header_other", "poc_body_name_match") and INFRA.match(info.get("ContractName") or ""):
                    skipped.append(dict(base, address=addr, chain=chain, reason=f"contract ha tang ({info.get('ContractName')}), khong phai contract loi", poc_url=poc_url))
                    continue
                files = split_sources(info)
                impl = (info.get("Implementation") or "").strip()
                impl_files = {}
                if info.get("Proxy") == "1" and re.fullmatch(r"0x[0-9a-fA-F]{40}", impl):
                    iinfo, ierr = es.source(chain, impl)
                    if iinfo and (iinfo.get("SourceCode") or "").strip():
                        impl_files = {"implementation/" + k: v for k, v in split_sources(iinfo).items()}
                all_files = dict(files, **impl_files)
                idx = function_index(all_files, info.get("ContractName") or "")
                vuln, chainf, how = analyse(sections, idx)
                if not vuln:  # khong co nhan Notion -> ham duoc nhac trong mo ta PoC/README
                    vuln = described_functions(poc_desc + " " + readme_type, idx)
                    how = "poc_description" if vuln else ""
                for w in poc_called_functions(poc, idx):  # cac ham cua contract loi ma PoC goi
                    if w not in vuln and w not in chainf:
                        chainf.append(w)
                vl, vf = locate(vuln, idx)
                cl, cf = locate(chainf, idx)
                for cat in cats:
                    folder = os.path.join(cat, f"{chain}@{addr}")
                    for fname, content in all_files.items():
                        p = os.path.join(a.out, folder, safe_rel(fname))
                        os.makedirs(longpath(os.path.dirname(p)), exist_ok=True)
                        with open(longpath(p), "w", encoding="utf-8", newline="") as f:
                            f.write(content)
                    with open(longpath(os.path.join(a.out, folder, "config.json")), "w", encoding="utf-8") as f:
                        json.dump(info, f, indent=4)
                    if impl_files:  # compiler version/setting cua implementation (khac proxy)
                        with open(longpath(os.path.join(a.out, folder, "implementation", "config.json")), "w", encoding="utf-8") as f:
                            json.dump(iinfo, f, indent=4)
                    summary.append({
                        "contract_name": info.get("ContractName"), "vuln_type": cat,
                        "root_cause": r.get("root_cause") or readme_type, "root_cause_detail": root_detail,
                        "vuln_function": ";".join(vuln), "vuln_lines": vl, "vuln_files": vf,
                        "attack_chain_functions": ";".join(chainf), "attack_chain_lines": cl, "attack_chain_files": cf,
                        "chain": chain, "address": addr, "date": inc["date"], "project": inc["project"],
                        "lost": r.get("lost") or (rd[5] if rd else ""), "compiler": info.get("CompilerVersion"),
                        "proxy": info.get("Proxy"), "implementation": impl if impl_files else "",
                        "source": inc["source"], "readme_type": readme_type,
                        "address_source": addr_src, "line_source": how,
                        "folder": folder.replace("\\", "/"), "poc_url": poc_url, "notion_url": notion_url,
                    })
                print(f"     -> {chain}@{addr} {info.get('ContractName')} vuln={','.join(vuln) or '-'} [{how or 'khong xac dinh'}]")
        except Exception as e:  # khong de 1 vu loi lam dung ca qua trinh
            skipped.append(dict(base, reason=f"loi: {e}", poc_url=r.get("poc", inc["path"])))
            print("     !! " + str(e))

    if a.no_etherscan:
        return
    # gop dong trung (cung loai + cung contract), uu tien dong co nhan tot hon
    rank = {"notion_marked": 0, "root_cause_text": 1, "poc_description": 2, "": 3}
    best = {}
    for x in summary:
        k = (x["vuln_type"], x["chain"], x["address"].lower())
        if k not in best or rank.get(x["line_source"], 3) < rank.get(best[k]["line_source"], 3):
            best[k] = x
    summary = list(best.values())
    summary.sort(key=lambda x: (x["vuln_type"], x["date"]))
    write_csv(os.path.join(a.out, "summary.csv"), SUMMARY_FIELDS, summary)
    for cat in sorted({x["vuln_type"] for x in summary}):
        write_csv(os.path.join(a.out, cat, "summary.csv"), SUMMARY_FIELDS, [x for x in summary if x["vuln_type"] == cat])
    write_csv(os.path.join(a.out, "skipped.csv"), SKIP_FIELDS, skipped)
    print(f"\nXong: {len(summary)} contract trong summary.csv, {len(skipped)} muc bi bo qua (xem skipped.csv)")
    counts = {}
    for x in summary:
        counts[x["vuln_type"]] = counts.get(x["vuln_type"], 0) + 1
    for c, k in sorted(counts.items()):
        print(f"  {c}: {k}")


if __name__ == "__main__":
    main()
