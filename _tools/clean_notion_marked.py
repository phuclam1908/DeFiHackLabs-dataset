#!/usr/bin/env python3
"""Rebuild the original 72-candidate subset with reviewed external corrections.

Offline by design. The strict matcher stays unchanged; reviewed sample-specific
corrections bind historical sources, target identities and annotated statements.
PoC-supported samples have a separate export. Existing Solidity and legacy
datasets remain intact; historical source files are added at new paths.
"""
from __future__ import annotations

import argparse
from collections import Counter, defaultdict
import csv
import hashlib
import json
from pathlib import Path
import re
import sys
from urllib.parse import unquote, urlsplit

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import crawl
try:
    from . import build_smartbugs_gt as legacy
except ImportError:
    import build_smartbugs_gt as legacy

ROOT = Path(__file__).resolve().parents[1]
GT_NAME = "vulnerabilities_notion_marked.json"
EVIDENCE_DIR = "notion_marked_evidence"
DOMAINS = {
    "eth": "etherscan.io", "bsc": "bscscan.com", "arb": "arbiscan.io",
    "base": "basescan.org", "poly": "polygonscan.com",
    "opt": "optimistic.etherscan.io", "avax": "snowtrace.io",
    "gnosis": "gnosisscan.io", "linea": "lineascan.build",
}
TOKEN = re.compile(r'//[^\n]*|/\*[\s\S]*?\*/|"(?:\\.|[^"\\])*"|\'(?:\\.|[^\'\\])*\'|\w+|[^\s]')
ANNOTATION = re.compile(
    r"vulnerable\s+(?:callback\s+)?point|vulnerable\s+code\s+section|"
    r"//\s*vulnerable\b|//\s*@audit\b|"
    r"<-+\s*(?:never\s+checks|no\s+reentrancy\s+guard)|"
    r"rounded\s+down[^\n]*should\s+be\s+rounded\s+up", re.I)
HEADINGS = [("root", r"^\s*root\s*cause\s*:?") ,
            ("code", r"^\s*vulnerable\s+code[^:]*:?"),
            ("tx", r"^\s*attack\s+tx[^:]*:?"),
            ("analysis", r"^\s*analysis\s*:?")]


def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def load(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def dump(path, value):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def read_csv(path):
    with Path(path).open(encoding="utf-8-sig", newline="") as fh:
        return list(csv.DictReader(fh))


def page_id(url):
    raw = url.rstrip("/").rsplit("/", 1)[-1].split("?")[0].replace("-", "")
    if not re.fullmatch(r"[0-9a-fA-F]{32}", raw):
        raise ValueError(f"Unsupported Notion URL: {url}")
    return "-".join([raw[:8], raw[8:12], raw[12:16], raw[16:20], raw[20:]])


def cache_file(root, key):
    return root / "_cache" / (hashlib.sha1(key.encode()).hexdigest() + ".json")


def ordered_blocks(doc, pid):
    records = doc["recordMap"]["block"]
    seen, out = set(), []

    def walk(bid):
        if bid in seen:
            return
        seen.add(bid)
        b = crawl.val(records.get(bid))
        if not b:
            return
        props = b.get("properties", {})
        links = []
        for segments in props.values():
            if not isinstance(segments, list):
                continue
            for seg in segments:
                if isinstance(seg, list) and len(seg) > 1:
                    for annotation in seg[1]:
                        if isinstance(annotation, list) and len(annotation) > 1 and annotation[0] == "a":
                            links.append(annotation[1])
        text = crawl.text_of(props.get("title"))
        links += re.findall(r"https?://[^\s<>\"\)]+", text)
        out.append({"id": bid, "type": b.get("type", ""), "text": text,
                    "links": sorted(set(links)), "last_edited_time": b.get("last_edited_time")})
        for child in b.get("content", []) or []:
            walk(child)
    walk(pid)
    return out


def capture(root, output):
    """Capture once; the result contains only existing public evidence, no labels added."""
    if output.exists():
        raise ValueError(f"Input snapshot already exists: {output}; it must not be overwritten")
    original_path = root / "smartbugs_format" / GT_NAME
    original = load(original_path)
    if len(original) != 72:
        raise ValueError("Capture requires the original 72-entry input, not an already cleaned export")
    backup = output.parent / "original.json"
    if backup.exists() and backup.read_bytes() != original_path.read_bytes():
        raise ValueError("Original backup differs; do not overwrite the original candidates")
    backup.parent.mkdir(parents=True, exist_ok=True)
    if not backup.exists():
        backup.write_bytes(original_path.read_bytes())
    keys = {(e["chain"], e["address"].lower()) for e in original}
    rows = [r for r in read_csv(root / "summary.csv")
            if r["line_source"] == "notion_marked" and (r["chain"], r["address"].lower()) in keys]
    collection_path = cache_file(root, "notion:collection")
    collection = load(collection_path)
    schema = crawl.val(collection["recordMap"]["collection"][crawl.COLLECTION_ID])["schema"]
    sk = {v["name"]: k for k, v in schema.items()}
    tree_path = cache_file(root, "github:tree")
    tree = load(tree_path)
    tree_files = {x["path"]: x["sha"] for x in tree.get("tree", []) if x.get("type") == "blob"}
    pages, pocs, etherscan = {}, {}, {}
    for row in rows:
        folder = root / row["folder"]
        main_config = load(folder / "config.json")
        configs = [(folder / "config.json", row["address"].lower())]
        if (folder / "implementation" / "config.json").exists():
            configs.append((folder / "implementation" / "config.json", main_config.get("Implementation", "").lower()))
        for cfg_path, address in configs:
            cfg = load(cfg_path)
            cid = crawl.CHAIN_IDS[row["chain"]]
            response_path = cache_file(root, f"etherscan:{cid}:{address}")
            response = load(response_path)
            if response.get("status") != "1" or response["result"][0] != cfg:
                raise ValueError("Source config does not equal its address-keyed Etherscan response: " + str(cfg_path))
            etherscan[cfg_path.relative_to(root).as_posix()] = {
                "chain": row["chain"], "chain_id": cid, "address": address,
                "cache_sha256": sha(response_path.read_bytes()), "config_sha256": sha(cfg_path.read_bytes()),
            }
        pid = page_id(row["notion_url"])
        if pid not in pages:
            p = cache_file(root, "notion:page:" + pid)
            props = crawl.val(collection["recordMap"]["block"].get(pid)).get("properties", {})
            pages[pid] = {
                "url": row["notion_url"], "cache_sha256": sha(p.read_bytes()),
                "blocks": ordered_blocks(load(p), pid),
                "collection": {k: crawl.text_of(props.get(sk.get(k, "?")))
                               for k in ["Type", "POC", "Title", "Date", "Root cause"]},
            }
        path = row["poc_url"].split("/blob/main/")[-1]
        if path not in pocs:
            p = cache_file(root, "github:" + path)
            text = load(p)["t"]
            raw = text.encode("utf-8")
            blob_sha = hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest()
            pocs[path] = {"url": row["poc_url"], "text": text,
                          "cache_sha256": sha(p.read_bytes()), "sha256": sha(raw),
                          "git_blob_sha": blob_sha, "tree_blob_sha": tree_files.get(path)}
    dump(output, {"schema_version": 1, "original_sha256": sha(original_path.read_bytes()),
                  "original_entries": original, "summary_rows": rows, "pages": pages, "pocs": pocs,
                  "etherscan": etherscan,
                  "collection_cache_sha256": sha(collection_path.read_bytes()),
                  "github_tree_sha": tree.get("sha")})


def lex(text):
    """Tokens with zero-based character offsets and one-based lines; retain strings."""
    result, line, end = [], 1, 0
    for m in TOKEN.finditer(text):
        line += text[end:m.start()].count("\n")
        value = m.group()
        if not value.startswith(("//", "/*")):
            result.append((value, line, m.start()))
        line += value.count("\n")
        end = m.end()
    return result


def values(tokens):
    return [t[0] for t in tokens]


def scopes(text):
    tokens = lex(text)
    ts = values(tokens)
    stack, pairs = [], {}
    for i, token in enumerate(ts):
        if token == "{":
            stack.append(i)
        elif token == "}" and stack:
            pairs[stack.pop()] = i
    contracts, functions = [], []
    for i, token in enumerate(ts):
        if token not in ("contract", "library", "interface") or i + 1 >= len(ts):
            continue
        start = next((j for j in range(i + 2, len(ts)) if ts[j] in ("{", ";")), None)
        if start not in pairs:
            continue
        bases = []
        head = ts[i + 2:start]
        if "is" in head:
            depth, want = 0, True
            for t in head[head.index("is") + 1:]:
                if want and re.fullmatch(r"[A-Za-z_]\w*", t):
                    bases.append(t)
                    want = False
                if t == "(":
                    depth += 1
                elif t == ")":
                    depth -= 1
                elif t == "," and depth == 0:
                    want = True
        contracts.append({"name": ts[i + 1], "kind": token, "bases": bases,
                          "start": i, "open": start, "end": pairs[start]})
    for i, token in enumerate(ts):
        if token != "function" or i + 2 >= len(ts) or ts[i + 2] != "(":
            continue
        start = next((j for j in range(i + 2, len(ts)) if ts[j] in ("{", ";")), None)
        if start not in pairs:
            continue  # interface declarations do not identify an implementation
        owner = next((c for c in contracts if c["open"] < i < c["end"]), None)
        functions.append({"name": ts[i + 1], "start": i, "open": start, "end": pairs[start],
                          "owner": owner, "line": tokens[i][1]})
    return tokens, contracts, functions


def clean_snippet_line(line):
    # Raw arrows are Notion annotations, not Solidity. Arrows in comments disappear in lex().
    raw = re.search(r"<-+[^\n]*|\s+//", line)
    return line[:raw.start()] if raw else line


def source_comments(files):
    """Keep original comments as evidence; strings containing comment syntax do not count."""
    return [{"source_file": name, "source_line": source.count("\n", 0, m.start()) + 1,
             "comment": m.group()}
            for name, source in files.items() for m in TOKEN.finditer(source)
            if m.group().startswith(("//", "/*"))]


def normalized_comment(text):
    return " ".join(re.sub(r"//|/\*|\*/", "", text).split()).casefold()


def explicit_markers(block, original_comments=()):
    lines = block["text"].splitlines()
    clean = [clean_snippet_line(l) for l in lines]
    signatures = list(re.finditer(r"\bfunction\s+([A-Za-z_]\w*)\s*\(", "\n".join(clean)))
    for index, line in enumerate(lines):
        annotation = ANNOTATION.search(line)
        if not annotation:
            continue
        line_tokens = list(TOKEN.finditer(line))
        if any(m.group().startswith(('"', "'")) and m.start() <= annotation.start() < m.end()
               for m in line_tokens):
            continue  # a string literal containing "vulnerable point" is not an annotation
        # Removing comments for code matching must not turn a copied source comment
        # into independent Notion evidence. Conservatively reject the same annotation
        # text anywhere in the selected original sources, including multiline comments.
        annotation_end = next((m.end() for m in line_tokens
                               if m.group().startswith(("//", "/*"))
                               and m.start() <= annotation.start() < m.end()), len(line))
        annotation_text = normalized_comment(line[annotation.start():annotation_end])
        inherited = [comment for comment in original_comments
                     if annotation_text in normalized_comment(comment["comment"])]
        if inherited:
            yield {"block_id": block["id"], "snippet_line": index + 1,
                   "annotation": line, "error": "annotation_already_present_in_source_comment",
                   "original_source_comments": inherited}
            continue
        target = index
        kind = "inline"
        if not lex(clean[index]):
            target += 1
            while target < len(lines) and not lex(clean[target]):
                target += 1
            kind = "following_statement" if "section" not in line.lower() else "section_start"
        prefix = "\n".join(clean[:target + 1])
        funcs = [m for m in signatures if m.start() < len(prefix)]
        function = funcs[-1] if funcs else None
        if target >= len(lines) or not function:
            yield {"block_id": block["id"], "snippet_line": index + 1,
                   "annotation": line, "error": "annotation_has_no_source_function"}
            continue
        fn_line = "\n".join(clean).count("\n", 0, function.start())
        joined = "\n".join(clean)
        brace = joined.find("{", function.start())
        semicolon = joined.find(";", function.start())
        signature = joined[function.start():brace + 1] if brace >= 0 and (semicolon < 0 or brace < semicolon) else ""
        signature_end_line = joined.count("\n", 0, brace) if signature else -1
        item = {"block_id": block["id"], "snippet_line": index + 1,
                "target_snippet_line": target + 1, "annotation": line,
                "snippet_code": clean[target].strip(), "function": function.group(1),
                "marker_kind": kind, "target_tokens": values(lex(clean[target])),
                "signature_tokens": values(lex(signature)) if target <= signature_end_line else [],
                "function_snippet_line": fn_line + 1}
        if not signature:
            item["error"] = "snippet_has_no_function_body"
        yield item


def code_blocks(page):
    current = None
    for block in page["blocks"]:
        if block["type"] != "code":
            for section, pattern in HEADINGS:
                if re.match(pattern, block["text"], re.I):
                    current = section
                    break
        if current == "code" and block["type"] == "code":
            yield block


def all_links(page):
    return sorted({url for block in page["blocks"] for url in block["links"]})


def source_address(url):
    match = re.search(r"/(?:address|token)/(0x[0-9a-fA-F]{40})(?:\b|$)", url)
    return match.group(1).lower() if match else None


def file_set(root, row, original):
    folder = root / row["folder"]
    files = legacy.read_folder(str(folder))
    vulnerable_files = [x for x in row["vuln_files"].split(";") if x]
    selected, impl = legacy.pick_source_set(files, vulnerable_files)
    roots = [k for k in selected if Path(k).name in set(vulnerable_files)]
    roots += [k for k, v in selected.items()
              if re.search(rf"\b(contract|library)\s+{re.escape(row['contract_name'])}\b", v)]
    subset = legacy.closure(selected, roots)
    if subset:
        selected = subset
    text, offsets = legacy.flatten(selected)
    path = root / "smartbugs_format" / original["path"]
    if path.read_text(encoding="utf-8") != text:
        raise ValueError("flattened_source_not_reproducible")
    config_path = folder / "implementation" / "config.json" if impl else folder / "config.json"
    config = load(config_path)
    cfg_sources = crawl.split_sources(config)
    for name, source in selected.items():
        matches = [content for p, content in cfg_sources.items()
                   if Path(crawl.safe_rel(p)).as_posix() == name]
        if len(matches) != 1 or matches[0].replace("\r\n", "\n").replace("\r", "\n") != source:
            raise ValueError("raw_source_differs_from_etherscan_config:" + name)
    return selected, offsets, text, impl, config, config_path


def find_marker(marker, parsed, allowed):
    if marker.get("error"):
        return [], marker["error"]
    needle = marker["target_tokens"]
    signature = marker["signature_tokens"]
    if not needle:
        return [], "empty_marked_statement"
    matches = []
    for filename, (tokens, contracts, functions) in parsed.items():
        ts = values(tokens)
        for function in functions:
            if function["name"] != marker["function"]:
                continue
            owner = function["owner"]
            if owner and allowed is not None and owner["name"] not in allowed:
                continue
            if signature and ts[function["start"]:function["open"] + 1] != signature:
                continue
            for start in range(function["start"], function["end"] - len(needle) + 2):
                if ts[start:start + len(needle)] == needle:
                    matches.append({"source_file": filename, "source_line": tokens[start][1],
                                    "source_end_line": tokens[start + len(needle) - 1][1],
                                    "function": function["name"], "function_line": function["line"],
                                    "owner": owner["name"] if owner else None,
                                    "owner_kind": owner["kind"] if owner else None})
    return matches, "exact_tokens" if len(matches) == 1 else ("ambiguous_marked_statement" if matches else "marked_code_not_found_in_target")


def reference_targets(page):
    """Parse what the saved links say; an explorer anchor is never treated as proof."""
    targets = []
    for url in all_links(page):
        address = source_address(url)
        if not address:
            continue
        fragment = unquote(urlsplit(url).fragment)
        file_index = re.search(r"(?:^|#)F(\d+)", fragment)
        line = re.search(r"(?:^|#)L(\d+)", fragment)
        targets.append({"url": url, "address": address,
                        "reported_file_index": int(file_index[1]) if file_index else None,
                        "reported_line": int(line[1]) if line else None})
    return targets


def fixed_addresses(page):
    found, fixed = set(), False
    for block in page["blocks"]:
        if re.search(r"\bbug\s+fixed\b", block["text"], re.I):
            fixed = True
            continue
        if fixed:
            addresses = {source_address(u) for u in block["links"]} - {None}
            if addresses:
                found.update(addresses)
                fixed = False
    return found


def validate_inputs(inputs):
    originals = inputs["original_entries"]
    if len(originals) != 72 or len({e["name"] for e in originals}) != 72:
        raise ValueError("Input must remain the original 72 distinct candidates")
    for path, poc in inputs["pocs"].items():
        raw = poc["text"].encode()
        blob = hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest()
        if sha(raw) != poc["sha256"] or blob != poc["git_blob_sha"] or blob != poc["tree_blob_sha"]:
            raise ValueError("PoC content differs from the saved GitHub tree blob: " + path)


def build_strict(root, inputs):
    validate_inputs(inputs)
    original_path = root / "smartbugs_format" / EVIDENCE_DIR / "original.json"
    if sha(original_path.read_bytes()) != inputs["original_sha256"] or load(original_path) != inputs["original_entries"]:
        raise ValueError("Original candidate snapshot has changed")
    rows = defaultdict(list)
    for row in inputs["summary_rows"]:
        rows[(row["chain"], row["address"].lower())].append(row)
    entries, reports = [], []
    for original in inputs["original_entries"]:
        key = original["chain"], original["address"].lower()
        group = rows[key]
        row = group[0]
        page = inputs["pages"][page_id(row["notion_url"])]
        poc_path = row["poc_url"].split("/blob/main/")[-1]
        poc = inputs["pocs"][poc_path]
        urls = all_links(page)
        report = {"name": original["name"], "project": row["project"], "date": row["date"],
                  "chain": key[0], "address": row["address"], "original_path": original["path"],
                  "original_vulnerabilities": original["vulnerabilities"],
                  "original_categories": sorted({v["category"] for v in original["vulnerabilities"]}),
                  "notion": row["notion_url"], "notion_cache_sha256": page["cache_sha256"],
                  "notion_type": page["collection"]["Type"], "readme_type": row["readme_type"],
                  "notion_title": page["collection"]["Title"],
                  "notion_date": page["collection"]["Date"],
                  "notion_poc_reference": page["collection"]["POC"],
                  "notion_github_links": [u for u in urls if "github.com/SunWeb3Sec/DeFiHackLabs" in u],
                  "poc": poc["url"], "poc_sha256": poc["sha256"],
                  "poc_git_blob_sha": poc["git_blob_sha"],
                  "poc_tree_blob_matches": poc["git_blob_sha"] == poc["tree_blob_sha"],
                  "address_literal_in_poc": key[1] in poc["text"].lower(),
                  "notion_source_links": [u for u in urls if source_address(u)],
                  "notion_reference_targets": reference_targets(page),
                  "markers": [], "issues": [], "notes": [], "status": "excluded"}
        reports.append(report)
        if re.sub(r"\D", "", page["collection"]["Date"]) != row["date"]:
            report["issues"].append("incident_date_disagrees_with_notion_collection")
        if key[1] in fixed_addresses(page):
            report["issues"].append("notion_identifies_this_address_as_bug_fixed")
        try:
            files, offsets, text, impl, config, config_path = file_set(root, row, original)
        except (ValueError, OSError, KeyError) as error:
            report["issues"].append(str(error))
            continue
        main_config = load(root / row["folder"] / "config.json")
        source_addr = main_config.get("Implementation", "").lower() if impl else key[1]
        config_rel = config_path.relative_to(root).as_posix()
        snapshot = inputs["etherscan"][config_rel]
        if snapshot["address"] != source_addr or snapshot["chain"] != key[0] or snapshot["config_sha256"] != sha(config_path.read_bytes()):
            report["issues"].append("etherscan_address_or_config_snapshot_mismatch")
        report.update({"source_address": source_addr, "source_contract_name": config["ContractName"],
                       "deployment_contract_name": main_config["ContractName"],
                       "uses_implementation": impl,
                       "config_path": config_rel,
                       "config_sha256": sha(config_path.read_bytes()),
                       "etherscan_cache_sha256": snapshot["cache_sha256"],
                       "flatten_sha256": sha(text.encode()),
                       "compiler_version": config["CompilerVersion"],
                       "compiler": legacy.compiler_settings(config)})
        links_for_addr = [u for u in urls if source_address(u) == source_addr]
        if impl and not links_for_addr:
            report["issues"].append("implementation_not_bound_to_notion_source_link")
        elif not links_for_addr and not report["address_literal_in_poc"]:
            report["issues"].append("source_address_not_bound_to_notion_or_poc")
        if not report["address_literal_in_poc"]:
            report["notes"].append("PoC is an incident reference; this address is not a literal in its saved text. No replay or historical proxy binding is claimed.")
        parsed = {name: scopes(source) for name, source in files.items()}
        bases = {c["name"]: c["bases"] for _, cs, _ in parsed.values() for c in cs}
        allowed, todo = set(), [config["ContractName"]]
        while todo:
            name = todo.pop()
            if name not in allowed:
                allowed.add(name)
                todo.extend(bases.get(name, []))
        report["target_and_base_contracts"] = sorted(allowed)
        found = []
        original_comments = source_comments(files)
        all_markers = [m for block in code_blocks(page)
                       for m in explicit_markers(block, original_comments)]
        for marker in all_markers:
            matches, method = find_marker(marker, parsed, allowed)
            public_marker = {k: v for k, v in marker.items() if not k.endswith("_tokens")}
            public_marker.update({"match_status": method, "matches": matches})
            if not matches:
                foreign, _ = find_marker(marker, parsed, None)
                public_marker["matches_outside_deployed_contract"] = foreign
            if len(matches) == 1:
                match = matches[0]
                ln = offsets[match["source_file"]] + match["source_line"]
                source_lines = files[match["source_file"]].splitlines()
                public_marker.update({"flatten_line": ln,
                                      "source_code": source_lines[match["source_line"] - 1],
                                      "flatten_code": text.splitlines()[ln - 1],
                                      "source_sha256": sha(files[match["source_file"]].encode()),
                                      "raw_source_path": (Path(row["folder"]) / ("implementation" if impl else "") / match["source_file"]).as_posix()})
                found.append(public_marker)
            report["markers"].append(public_marker)
        if not all_markers:
            report["issues"].append("no_explicit_source_annotation")
        if not found:
            report["issues"].append("no_unique_marked_statement_in_deployed_contract_or_bases")
        # Partial coverage of the saved annotations is never silently exported.
        if len(found) != len(all_markers):
            report["issues"].append("unresolved_or_foreign_annotations")
        if report["issues"]:
            continue
        categories = report["original_categories"]
        lines = sorted({m["flatten_line"] for m in found})
        version = re.sub(r"^v|\+.*$", "", config["CompilerVersion"])
        if version != original["pragma"]:
            report["issues"].append("compiler_version_mismatch")
            continue
        report["status"] = "accepted"
        report["source"] = f"https://{DOMAINS[key[0]]}/address/{source_addr}#code"
        report["clean_lines"] = lines
        # Category assignments are inherited unchanged; no new category is generated.
        entries.append({"name": original["name"], "path": original["path"], "pragma": version,
                        "source": report["source"],
                        "vulnerabilities": [{"lines": lines, "category": category} for category in categories]})
    return entries, reports


def build(root, inputs):
    from _tools import restore_notion_marked as restoration
    entries, reports = build_strict(root, inputs)
    return restoration.apply(root, inputs, entries, reports)


def validate(root, entries, reports):
    from _tools import restore_notion_marked as restoration
    restoration.validate(root, entries, reports)


def validate_entries(root, entries, reports, allow_poc=False):
    by_name = {r["name"]: r for r in reports}
    if len(by_name) != len(reports) or len({e["name"] for e in entries}) != len(entries):
        raise ValueError("duplicate candidate/export name")
    expected_names = {r["name"] for r in reports if r["status"] == "accepted"}
    if allow_poc:
        expected_names.update(r["name"] for r in reports if r["status"] == "poc_supported")
    if not {e["name"] for e in entries}.issubset(expected_names) or (not allow_poc and {e["name"] for e in entries} != expected_names):
        raise ValueError("export does not contain exactly the accepted candidates")
    for entry in entries:
        if set(entry) != {"name", "path", "pragma", "source", "vulnerabilities"}:
            raise ValueError("non-SmartBugs fields in export")
        report = by_name[entry["name"]]
        rel = Path(entry["path"])
        if rel.is_absolute() or ".." in rel.parts or entry["path"] != report.get("path", report["original_path"]):
            raise ValueError("dataset path must be the original relative path")
        path = root / "smartbugs_format" / entry["path"]
        resolved = path.resolve()
        if not resolved.is_relative_to((root / "smartbugs_format" / "dataset").resolve()):
            raise ValueError("source path escapes dataset")
        is_poc = allow_poc and report["status"] == "poc_supported"
        if not is_poc and (report["status"] != "accepted" or report["issues"]):
            raise ValueError("unverified entry in export")
        expected_url = f"https://{DOMAINS[report['chain']]}/address/{report['source_address']}#code"
        if entry["source"] != expected_url or entry["source"] != report["source"]:
            raise ValueError("source does not identify the verified source contract")
        if entry["pragma"] != re.sub(r"^v|\+.*$", "", report["compiler_version"]):
            raise ValueError("compiler version does not match verified metadata")
        if sorted(v["category"] for v in entry["vulnerabilities"]) != report["original_categories"]:
            raise ValueError("category assignment differs from the input")
        if sha(path.read_bytes()) != report["flatten_sha256"]:
            raise ValueError("flatten hash mismatch")
        source_lines = path.read_text(encoding="utf-8").splitlines()
        evidence_lines = ({m["line"] for m in report["poc_statement_checks"] if m["matched"] and m["line"] in report["clean_lines"]}
                          if is_poc else {m["flatten_line"] for m in report["markers"] if m.get("matches") and len(m["matches"]) == 1})
        for vuln in entry["vulnerabilities"]:
            if set(vuln) != {"lines", "category"} or vuln["category"] not in report["original_categories"]:
                raise ValueError("new category or invalid vulnerability schema")
            if vuln["lines"] != sorted(set(vuln["lines"])) or set(vuln["lines"]) != evidence_lines:
                raise ValueError("lines are not exactly backed by annotations")
            if any(type(n) is not int or not 1 <= n <= len(source_lines) for n in vuln["lines"]):
                raise ValueError("line outside source file")


def export(root, sb, inputs_path, entries, reports):
    dump(sb / GT_NAME, entries)
    dump(sb / EVIDENCE_DIR / "provenance.json", {
        "schema_version": 2, "input_sha256": sha(inputs_path.read_bytes()),
        "path_bases": {"dataset_path": "relative to the ground-truth JSON", "raw_source_path": "relative to the workspace/repository root"},
        "verification_scope": "Strict Notion snapshots plus 17 reviewed external corrections and historical source bindings. Two PoC-supported samples are separate from Notion annotations. PoCs were not replayed. Categories are inherited, not independently reclassified.",
        "candidates": reports})
    dump(sb / EVIDENCE_DIR / "excluded.json", [r for r in reports if r["status"] != "accepted"])
    fields = ["name", "project", "status", "address", "source_address", "source_contract_name", "notion", "poc", "clean_lines", "issues"]
    with (sb / EVIDENCE_DIR / "audit.csv").open("w", encoding="utf-8", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=fields)
        writer.writeheader()
        for report in reports:
            writer.writerow({key: ";".join(map(str, report.get(key, []))) if isinstance(report.get(key), list) else report.get(key, "") for key in fields})
    original_by_name = {e["name"]: e for e in load(inputs_path)["original_entries"]}
    stats = {"original_contracts": len(reports), "accepted_contracts": len(entries),
             "excluded_contracts": sum(r["status"] != "accepted" for r in reports),
             "vulnerability_groups": sum(len(e["vulnerabilities"]) for e in entries),
             "unique_marked_lines": sum(len(r["clean_lines"]) for r in reports if r["status"] == "accepted"),
             "contracts_with_changed_lines": sum(
                 {n for v in e["vulnerabilities"] for n in v["lines"]} !=
                 {n for v in original_by_name[next(r for r in reports if r['name'] == e['name']).get('original_name', e['name'])]["vulnerabilities"] for n in v["lines"]}
                 for e in entries),
             "categories": dict(Counter(v["category"] for e in entries for v in e["vulnerabilities"])),
             "poc_supported_contracts": sum(r["status"] == "poc_supported" for r in reports),
             "combined_contracts": len(entries) + sum(r["status"] == "poc_supported" for r in reports),
             "fixed_versions_excluded": sum(r.get("disposition") == "excluded_fixed_version" for r in reports)}
    dump(sb / EVIDENCE_DIR / "stats.json", stats)
    excluded = [r for r in reports if r["status"] != "accepted"]
    markdown = ["# Kết quả clean Notion marked", "",
                f"Đầu vào: {len(reports)} contract. Bộ Notion: {len(entries)} contract, {stats['unique_marked_lines']} vị trí, {stats['vulnerability_groups']} nhóm category. Ngoài bộ Notion: {len(excluded)} mẫu (2 mẫu PoC riêng, 1 bản đã vá). Bộ gộp: {stats['combined_contracts']} mẫu.", "",
                "52 mẫu giữ nguyên từ pipeline strict; 11 mẫu có sửa mapping riêng sau xác minh ngoài; 6 mẫu thay đúng target/source lịch sử. Tất cả 17 bản sửa được ràng buộc với hồ sơ truy vấn lịch sử và cache source. Không replay PoC hoặc phân loại lại category.", "",
                "Matcher strict vẫn chỉ bỏ qua whitespace/comment. Ngoại lệ typo, library/facet và source lịch sử được ghi riêng ở `restoration.json` và `mapping_reason`; không sửa source/snippet để ép khớp. MixedSwapRouter chỉ xuất hai marker duy nhất, giữ fragment `data.` mơ hồ trong `unexported_markers`.", "",
                "Mũi tên `this breaks` không được coi là annotation. Nội dung annotation trùng comment có sẵn trong source gốc cũng bị từ chối (kể cả comment đứng riêng hoặc nhiều dòng); comment gốc không phải bằng chứng đánh dấu thêm từ Notion.", "",
                "`source` là explorer của địa chỉ source. `path` tính từ thư mục chứa JSON; `lines` là dòng 1-based trong chính file đó. `pragma` là phiên bản compiler cụ thể trong metadata Etherscan, không phải suy ra từ pragma trong snippet. PoC/Notion và dòng source gốc nằm trong `provenance.json`.", "",
                "## Mẫu giữ lại", "",
                "| Project (Notion) | Dòng GT cũ | Dòng flatten mới | File gốc và dòng được đánh dấu |",
                "|---|---|---|---|"]
    for report in reports:
        if report["status"] != "accepted":
            continue
        old = sorted({n for v in report["original_vulnerabilities"] for n in v["lines"]})
        raw = "; ".join(f"`{m['matches'][0]['source_file']}:{m['matches'][0]['source_line']}`" for m in report["markers"])
        markdown.append(f"| [{report['project']}]({report['notion']}) | {', '.join(map(str, old))} | {', '.join(map(str, report['clean_lines']))} | {raw} |")
    markdown += ["", "## Mẫu ngoài bộ Notion", "",
                 "BYToken và BabyDogeCoin02 thiếu marker Notion: xuất riêng tại `vulnerabilities_poc_supported.json`, không dùng comment gốc làm annotation. Bộ gộp `vulnerabilities_verified_combined.json` gồm 71 mẫu và có nguồn bằng chứng trong provenance. GYM 0xb131… là bản đã vá, bị loại khỏi mọi tập vulnerable. Bản gốc vẫn còn nguyên trong `original.json`.", "",
                 "| Project | Địa chỉ | Lý do chưa chấp nhận |",
                 "|---|---|---|"]
    for report in excluded:
        foreign = sorted({m["owner"] for point in report["markers"] for m in point.get("matches_outside_deployed_contract", [])})
        details = "; ".join(report["issues"])
        if foreign:
            details += "; code nằm trong " + ", ".join(foreign)
        markdown.append(f"| [{report['project']}]({report['notion']}) | `{report['address']}` | {details} |")
    markdown += ["", "## Kiểm tra tái lập", "", "```sh",
                 "python3 _tools/clean_notion_marked.py --check",
                 "python3 -m unittest discover -s tests -v",
                 "python3 _tools/check_notion_compile.py", "```", "",
                 "Compile cần các phiên bản solc được liệt kê trong provenance. File `compile_report.csv` và `compile_run.json` ghi kết quả chạy thực tế và hash; report compile cũ không tự được coi là kết quả của lần clean này.", ""]
    (sb / EVIDENCE_DIR / "REPORT.md").write_text("\n".join(markdown), encoding="utf-8")
    alias = root / GT_NAME
    if alias.exists():
        dump(alias, [{**entry, "path": "smartbugs_format/" + entry["path"]} for entry in entries])
    from _tools import restore_notion_marked as restoration
    restoration.export_supplements(root, reports)
    return stats


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--root", type=Path, default=ROOT)
    ap.add_argument("--capture-inputs", action="store_true", help="Capture the original 72 entries and cached evidence once")
    ap.add_argument("--check", action="store_true", help="Recompute offline and compare; write nothing")
    args = ap.parse_args()
    root = args.root.resolve()
    sb = root / "smartbugs_format"
    inputs_path = sb / EVIDENCE_DIR / "inputs.json"
    if args.capture_inputs:
        capture(root, inputs_path)
    inputs = load(inputs_path)
    if not args.check:
        from _tools import restore_notion_marked as restoration
        _, strict_reports = build_strict(root, inputs)
        restoration.materialize(root, inputs, strict_reports)
    entries, reports = build(root, inputs)
    validate(root, entries, reports)
    if args.check:
        if entries != load(sb / GT_NAME):
            raise ValueError("Export differs from saved evidence; rerun the cleaner")
        manifest = load(sb / EVIDENCE_DIR / "provenance.json")
        if manifest["input_sha256"] != sha(inputs_path.read_bytes()) or reports != manifest["candidates"]:
            raise ValueError("Provenance differs from saved evidence")
        if load(sb / EVIDENCE_DIR / "excluded.json") != [r for r in reports if r["status"] != "accepted"]:
            raise ValueError("Excluded-candidate report differs from saved evidence")
        alias = root / GT_NAME
        if alias.exists() and load(alias) != [{**entry, "path": "smartbugs_format/" + entry["path"]} for entry in entries]:
            raise ValueError("Root export has stale content or incorrect relative paths")
        from _tools import restore_notion_marked as restoration
        restoration.check_supplements(root, reports)
        print(f"OK: {len(reports)} candidates, {len(entries)} accepted; source/path/line/provenance checks passed")
    else:
        print(json.dumps(export(root, sb, inputs_path, entries, reports), ensure_ascii=False))


if __name__ == "__main__":
    main()
