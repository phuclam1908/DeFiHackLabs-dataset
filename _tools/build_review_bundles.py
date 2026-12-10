#!/usr/bin/env python3
"""Create new portable SmartBugs packages from the reviewed address workbook.

Refuses to overwrite an existing output, including the incrementally maintained final.json.
"""
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path
import argparse
import copy
import csv
import hashlib
import json
import re
import shutil
import sys

import openpyxl
import xlsxwriter

import build_smartbugs_gt as legacy_builder
import bundle_runtime as runtime

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import crawl

ROLES = {
    "01_verified": "Annotation đã đối chiếu, đã lọc các vấn đề đã biết; chưa kiểm chứng ngữ nghĩa toàn bộ",
    "02_ai_labels_need_verification": "Nhãn chưa được kiểm chứng, cần xác minh; không dùng như ground truth đã xác nhận",
    "03_missing_evidence_manual_review": "Nhãn ứng viên từ mô tả, PoC bổ sung hoặc category đang cần review",
    "04_no_ground_truth": "Chưa có nhãn ground truth; không phải mẫu âm tính/contract an toàn",
    "05_excluded_reference": "Target cũ hoặc phiên bản đã vá; lưu đối chiếu, không dùng làm mẫu lỗi",
}


def dump(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def read_csv(path):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def join(values):
    return "\n".join(dict.fromkeys(str(v) for v in values if v not in (None, "")))


def pairs(entry):
    return {(v["category"], n) for v in entry["vulnerabilities"] for n in v["lines"]}


def original_source_identity(files, target, config):
    """Resolve the original filename declaring the verified compilation target."""
    candidates = [path for path, text in files.items()
                  if re.search(r"(?m)^\s*(?:abstract\s+)?(?:contract|library)\s+" + re.escape(target) + r"\b", text)]
    preferred = [config[k] for k in ["ContractFileName", "FileName"] if config.get(k)]
    chosen = None
    for preferred_path in preferred:
        hits = [path for path in candidates if path.replace("\\", "/") == preferred_path.replace("\\", "/")]
        if len(hits) == 1:
            chosen = hits[0]
            break
    if chosen is None and len(candidates) == 1:
        chosen = candidates[0]
    if chosen is None:
        raise ValueError(f"Original target source filename is ambiguous: {target}: {candidates}")
    filename = Path(chosen.replace("\\", "/")).name
    if not filename.endswith(".sol"):
        raise ValueError("Expected original Solidity filename: " + chosen)
    return {"original_source_filename": filename, "original_source_path": chosen, "source_contract_name": target}


def original_source_names(root, reports, bindings):
    result = {}
    for name, binding in bindings.items():
        config = runtime.load(root / binding["config_path"])
        result[name] = original_source_identity(crawl.split_sources(config), config["ContractName"], config)
    import restore_notion_marked as restoration
    evidence = root / "smartbugs_format/notion_marked_evidence"
    external, cache, extras = restoration.load_evidence(root)
    external = {r["name"]: r for r in external["records"]}
    strict = {r["name"]: r for r in runtime.load(evidence / "excluded_initial_20.json")}
    inputs = runtime.load(evidence / "inputs.json")
    for record in reports:
        if record["status"] not in {"accepted", "poc_supported"}:
            continue
        if record.get("config_path"):
            config = runtime.load(root / record["config_path"])
            files, target = crawl.split_sources(config), config["ContractName"]
        else:
            name = record["original_name"]
            files, _, _, spec, _, _ = restoration.replacement_bundle(root, external[name], strict[name], inputs, cache, extras)
            config, target = {}, spec["name"]
        result[record["name"]] = original_source_identity(files, target, config)
    return result


def canonical(entry, source, original_filename):
    grouped = defaultdict(set)
    for category, line in pairs(entry):
        grouped[category].add(line)
    vulns = [{"lines": sorted(lines), "category": cat} for cat, lines in sorted(grouped.items())]
    chain, address = entry["name"].removesuffix(".sol").split("_", 1)
    result = {"name": original_filename, "path": f"contracts/{vulns[0]['category']}/{chain}/{address}/{original_filename}",
              "pragma": entry["pragma"], "source": source, "vulnerabilities": vulns}
    if pairs(result) != pairs(entry):
        raise ValueError("Export changed label positions/categories")
    return result


def workbook_rows(path):
    book = openpyxl.load_workbook(path, read_only=True, data_only=True)
    sheet = book["Theo_addr"]
    headers = [c.value for c in sheet[4]]
    rows = [dict(zip(headers, values)) for values in sheet.iter_rows(min_row=5, values_only=True)]
    book.close()
    return {r["ID mẫu"]: r for r in rows}


def legacy_bindings(root, entries, summary_rows, manual_rows, extra_ids=()):
    """Reproduce flattened text, bind actual implementation source to cached metadata."""
    rows = copy.deepcopy(summary_rows)
    labels = {(r["vuln_type"], r["chain"], r["address"].lower()): r for r in manual_rows if r["status"] == "labeled"}
    groups = defaultdict(list)
    for row in rows:
        label = labels.get((row["vuln_type"], row["chain"], row["address"].lower()))
        if label and not row["vuln_lines"]:
            row.update(vuln_files=label["vuln_file"], vuln_function=label["vuln_function"],
                       vuln_lines=label["vuln_line"], line_source="manual")
        if row["vuln_lines"]:
            groups[(row["chain"], row["address"].lower())].append(row)
    result = {}
    for entry in entries:
        if entry["line_source"] not in {"manual", "root_cause_text", "poc_description"} and entry["name"] not in extra_ids:
            continue
        row = groups[entry["chain"], entry["address"].lower()][0]
        folder = root / row["folder"]
        files = legacy_builder.read_folder(str(folder))
        vulnerable_files = [x for x in row["vuln_files"].split(";") if x]
        selected, impl = legacy_builder.pick_source_set(files, vulnerable_files)
        roots = [k for k in selected if Path(k).name in set(vulnerable_files)]
        roots += [k for k, text in selected.items() if re.search(r"\b(contract|library)\s+" + re.escape(row["contract_name"]) + r"\b", text)]
        subset = legacy_builder.closure(selected, roots)
        if subset:
            selected = subset
        text, _ = legacy_builder.flatten(selected)
        if text != (root / "smartbugs_format" / entry["path"]).read_text(encoding="utf-8"):
            raise ValueError("Legacy source cannot be reproduced: " + entry["name"])
        main_config = runtime.load(folder / "config.json")
        cfg_path = folder / "implementation" / "config.json" if impl else folder / "config.json"
        config = runtime.load(cfg_path)
        address = main_config.get("Implementation", "").lower() if impl else row["address"].lower()
        if not re.fullmatch(r"0x[0-9a-f]{40}", address):
            raise ValueError("Cannot bind actual source address: " + entry["name"])
        key = f"etherscan:{crawl.CHAIN_IDS[row['chain']]}:{address}"
        cached = root / "_cache" / (hashlib.sha1(key.encode()).hexdigest() + ".json")
        response = runtime.load(cached)
        if response.get("status") != "1" or response["result"][0] != config:
            raise ValueError("Source config differs from address-bound explorer cache")
        result[entry["name"]] = {
            "source_address": address, "uses_implementation": impl,
            "expected_source": f"https://{runtime.DOMAINS[row['chain']]}/address/{address}#code",
            "source_sha256": runtime.sha(text.encode()),
            "config_path": cfg_path.relative_to(root).as_posix(),
            "config_sha256": runtime.sha(cfg_path.read_bytes()),
            "explorer_cache_sha256": runtime.sha(cached.read_bytes()),
            "compiler": {"version": entry["pragma"], **entry["compiler"]},
            "source_binding_scope": "config/source/address cache matched; incident historical binding still needs manual review",
        }
    return result


def write_excel(path, title, rows, skipped=None):
    book = xlsxwriter.Workbook(path, {"strings_to_formulas": False, "strings_to_urls": False})
    title_fmt = book.add_format({"bold": True, "font_size": 17, "font_color": "white", "bg_color": "#17365D"})
    text = book.add_format({"text_wrap": True, "valign": "top", "font_size": 10})
    link = book.add_format({"font_color": "#0563C1", "underline": True, "text_wrap": True})
    warn = book.add_format({"bg_color": "#FFF2CC", "font_color": "#7F6000"})
    columns = [
        ("chain", "Chain", 9), ("address", "Địa chỉ mẫu", 45), ("project", "Dự án", 25),
        ("source_filename", "Tên file source gốc", 34), ("contract_name", "Tên contract trong source", 35),
        ("bundle", "Bộ dữ liệu", 39), ("status", "Trạng thái", 49),
        ("reason", "Lý do / việc cần làm", 105), ("categories", "Category hiện tại", 31),
        ("source_address", "Địa chỉ source / implementation", 45),
        ("source_verified", "Config/source cache đã đối chiếu?", 30),
        ("source", "Source explorer (không phải PoC)", 73), ("poc", "Link PoC", 68),
        ("notion", "Link Notion", 65), ("contract_path", "Path tới file contract từ thư mục bộ", 80),
        ("all_source_paths", "Các file source đi kèm", 95), ("lines", "Dòng nhãn ứng viên (1-based)", 29),
        ("granularity", "Loại vị trí", 29), ("compiler", "Compiler", 22),
        ("compile_status", "Compile trong lần verify trước", 39),
        ("need_source", "Cần tìm source đúng target?", 29),
        ("need_binding", "Cần xác minh source tại thời điểm vụ việc?", 35),
        ("need_annotation", "Cần annotation/review vị trí độc lập?", 35),
        ("need_statement", "Cần xác định dòng trong thân hàm?", 33),
        ("need_category", "Cần review category?", 28),
        ("need_compiler", "Cần compiler/khắc phục compile?", 33),
        ("historical_evidence", "Block / bằng chứng lịch sử", 45),
        ("confidence", "Confidence chưa kiểm chứng", 24), ("legacy_reason", "Ghi chú hồ sơ cũ", 110),
        ("replacement", "Target thay thế", 45), ("id", "ID mẫu", 54),
    ]
    sheet = book.add_worksheet("Theo_addr")
    sheet.hide_gridlines(2)
    sheet.set_zoom(85)
    sheet.merge_range(0, 0, 0, len(columns)-1, title, title_fmt)
    sheet.set_row(0, 34)
    sheet.merge_range(1, 0, 1, len(columns)-1,
                      "Có = còn cần kiểm tra/tìm bằng chứng; Không = không có khoảng trống đã ghi nhận cho mục đó, không phải bảo đảm tuyệt đối. Snapshot tĩnh; exploit chưa replay. Path trong GT tính từ thư mục chứa JSON.", text)
    sheet.set_row(1, 35)
    sheet.set_default_row(52)
    for c, (_, _, width) in enumerate(columns):
        sheet.set_column(c, c, width, text)
    sheet.add_table(3, 0, 3+len(rows), len(columns)-1, {"style": "Table Style Medium 2",
        "columns": [{"header": label} for _, label, _ in columns],
        "data": [[str(r.get(key, ""))[:32760] for key, _, _ in columns] for r in rows]})
    sheet.freeze_panes(4, 3)
    sheet.set_row(3, 42)
    for c, (key, _, _) in enumerate(columns):
        if key.startswith("need_"):
            sheet.conditional_format(4, c, 3+len(rows), c, {"type": "cell", "criteria": "==", "value": '"Có"', "format": warn})
        if key in {"source", "poc", "notion"}:
            for n, r in enumerate(rows, 4):
                url = r.get(key, "")
                if url.startswith("https://") and "\n" not in url:
                    sheet.write_url(n, c, url, link, url)
    info = book.add_worksheet("Huong_dan")
    info.set_column(0, 0, 35, text)
    info.set_column(1, 1, 125, text)
    notes = [
        ("Phạm vi", "Bảng theo ID mẫu chain+address. Source có thể ở implementation/facet khác; cột source được ghi riêng."),
        ("Path ground truth", "Ground truth trỏ một file contracts/.../*.sol, không trỏ thư mục. Các file được sao chép giữ nguyên bytes để giữ nguyên dòng nhãn."),
        ("Source ground truth", "Explorer của đúng địa chỉ source đã đối chiếu từ config/cache hoặc provenance; PoC được giữ ở cột riêng."),
        ("Nhãn ứng viên", "Nhãn chưa kiểm chứng/mô tả/PoC bổ sung/category chưa chốt là dữ liệu cần review, không dùng để kết luận nhãn đã verified."),
        ("Chưa có GT", "ground_truth.json = [] có nghĩa chưa có mẫu được gán nhãn, không có nghĩa các contract là benign/an toàn."),
        ("Nhật ký", "Các ghi chú 41 mẫu chưa GT được kế thừa từ hồ sơ cũ; chưa xác minh mới từng vụ."),
        ("Tên file và địa chỉ", "Tên .sol/name trong GT là tên file gốc. Thư mục category/chain/address phân biệt các mẫu trùng tên. ID mẫu là khóa nội bộ, không phải tên file source."),
        ("Final", "final.json dùng vị trí trong thân hàm và đã loại các vấn đề target/category đã biết. Chỉ bổ sung sau review và compile; không tự gộp nhãn chưa kiểm chứng."),
        ("Giới hạn", "Category các bộ cũ kế thừa; chưa kiểm chứng ngữ nghĩa/taxonomy toàn bộ hoặc replay exploit. Hai snapshot giữ nguyên khi cập nhật final. Xem semantic_review.json."),
    ]
    for n, pair in enumerate(notes):
        info.write_row(n, 0, pair)
        info.set_row(n, 54)
    if skipped is not None:
        ws = book.add_worksheet("Skipped_187")
        keys = list(skipped[0])
        ws.set_column(0, len(keys)-1, 35, text)
        ws.add_table(0, 0, len(skipped), len(keys)-1, {"style": "Table Style Medium 2",
            "columns": [{"header": key} for key in keys],
            "data": [[r.get(k, "") for k in keys] for r in skipped]})
        ws.freeze_panes(1, 2)
    book.close()


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--root", type=Path, default=ROOT)
    ap.add_argument("--out", type=Path)
    args = ap.parse_args()
    root = args.root.resolve()
    out = args.out.resolve() if args.out else root / "dataset_bundles_2026-12-05"
    if out.exists():
        raise SystemExit("Refusing to overwrite existing packages/final.json: " + str(out))
    sb = root / "smartbugs_format"
    evidence = sb / "notion_marked_evidence"
    audit = root / "report" / "reverification_2026-12-05"
    source_book = root / "report" / "thong_ke_tung_addr_2026-12-05.xlsx"
    workbook = workbook_rows(source_book)
    reports = runtime.load(evidence / "provenance.json")["candidates"]
    report_by_name = {r["name"]: r for r in reports}
    legacy_entries = runtime.load(sb / "vulnerabilities.json")
    legacy = {e["name"]: e for e in legacy_entries}
    current = {e["name"]: e for e in runtime.load(sb / "vulnerabilities_verified_combined.json")}
    summary_rows = read_csv(root / "summary.csv")
    manual_rows = read_csv(root / "labels" / "manual_labels.csv")
    raw = defaultdict(list)
    for r in summary_rows:
        raw[r["chain"] + "_" + r["address"].lower() + ".sol"].append(r)
    excluded = {name for name, row in workbook.items() if row["Trạng thái địa chỉ"] in {"Target cũ đã được thay thế", "Loại: phiên bản đã vá"}}
    bindings = legacy_bindings(root, legacy_entries, summary_rows, manual_rows, excluded)
    source_names = original_source_names(root, reports, bindings)
    print(f"Reproduced {len(bindings)} legacy source bindings; {sum(b['uses_implementation'] for b in bindings.values())} implementations", flush=True)
    locations = read_csv(audit / "notion_locations.csv")
    headers = {r["name"] for r in locations if r["kind"] == "function_header"}
    categories_pending = {name for name, e in current.items() if any(v["category"] == "unchecked_low_level_calls" for v in e["vulnerabilities"])}
    semantic_review = runtime.load(audit / "semantic_review.json")
    quarantine = semantic_review["cases"]
    accepted = {r["name"] for r in reports if r["status"] == "accepted"}
    if len(quarantine) != 8 or not set(quarantine).issubset(accepted):
        raise ValueError("Unexpected semantic review overlay; review the selection policy")
    ready = accepted - categories_pending - set(quarantine)
    body_only = ready - headers
    if len(ready) != 55 or len(body_only) != 33:
        raise ValueError("Selection changed; re-review filtering policy")
    no_gt = {name for name, row in workbook.items() if row["Trạng thái địa chỉ"] == "Chưa có ground truth xuất ra"}
    excluded = {name for name, row in workbook.items() if row["Trạng thái địa chỉ"] in {"Target cũ đã được thay thế", "Loại: phiên bản đã vá"}}
    ai = {e["name"] for e in legacy_entries if e["line_source"] == "manual"}
    manual = set(workbook) - ready - no_gt - excluded - ai
    buckets = {"01_verified": ready, "02_ai_labels_need_verification": ai,
               "03_missing_evidence_manual_review": manual, "04_no_ground_truth": no_gt,
               "05_excluded_reference": excluded}
    if ([len(buckets[k]) for k in ROLES] != [55, 101, 109, 41, 7]
            or sum(map(len, buckets.values())) != len(workbook) or len(workbook) != 313):
        raise ValueError("Unexpected address partition")
    if set().union(*buckets.values()) != set(workbook):
        raise ValueError("Unaccounted sample IDs")
    out.mkdir(parents=True)
    index = {"created_at_utc": datetime.now(timezone.utc).isoformat(),
             "source_layout": "category/chain/address/original-source-filename; GT name is original filename",
             "source_workbook": source_book.relative_to(root).as_posix(),
             "source_workbook_sha256": runtime.sha(source_book.read_bytes()),
             "selection_policy": "33 body-only and 55 declaration-inclusive; final begins with 33; exclude six prior category flags and eight target/category review holds; remaining cases are not exhaustively semantically verified",
             "semantic_review": "semantic_review.json",
             "semantic_review_sha256": runtime.sha((audit / "semantic_review.json").read_bytes()),
             "sample_ids": 313, "original_addresses": 307, "replacement_targets": 6,
             "final": "01_verified/final.json", "packages": {}, "assignment": {}}
    shutil.copyfile(audit / "semantic_review.json", out / "semantic_review.json")
    all_rows = []
    for role, names in buckets.items():
        destination = out / role
        destination.mkdir()
        manifest = {"schema_version": 2, "role": ROLES[role], "scope": "offline static evidence; no exploit replay",
                    "ground_truth_files": [], "cases": {}, "source_files": {}}
        gt, spreadsheet_rows, original_provenance = [], [], []
        for name in sorted(names):
            bookrow = workbook[name]
            record = report_by_name.get(name)
            entry = current.get(name) or legacy.get(name)
            chain, address = name.removesuffix(".sol").split("_", 1)
            metadata = {"project": bookrow["Dự án"], "chain": chain, "address": address,
                        "bucket": role, "prior_workbook_status": bookrow["Trạng thái địa chỉ"],
                        "category_review": bookrow["Review category"],
                        "label_origin": bookrow["Nguồn nhãn"], "label_verified": False,
                        "annotation_mapping_verified": name in accepted,
                        "semantic_verification_status": "review_hold" if name in quarantine else "not_exhaustively_verified",
                        "label_verification_scope": ROLES[role], "exploit_replayed": False,
                        "categories_independently_reclassified": False}
            copied = []
            if entry:
                if record and name in current:
                    metadata.update({"expected_source": record["source"], "source_address": record["source_address"],
                        "source_sha256": record["flatten_sha256"], "compiler": record["compiler"],
                        "uses_implementation": record.get("uses_implementation", False),
                        "config_path": record.get("config_path"), "historical_block": record.get("historical_block"),
                        "source_binding_scope": "saved annotation/source/target provenance and reviewed historical corrections"})
                elif name in bindings:
                    metadata.update(bindings[name])
                else:
                    metadata.update({"expected_source": f"https://{runtime.DOMAINS[chain]}/address/{address}#code",
                                     "source_address": address, "source_sha256": runtime.sha((sb / entry["path"]).read_bytes()),
                                     "compiler": {"version": entry["pragma"], **entry["compiler"]},
                                     "source_binding_scope": "excluded source retained as reference only"})
                metadata.update(source_names[name])
                normalized = canonical(entry, metadata["expected_source"], metadata["original_source_filename"])
                src = sb / entry["path"]
                paths = [normalized["path"]]
                if role == "01_verified":
                    paths = ["snapshots/with_declarations/" + normalized["path"]]
                    if name in body_only:
                        paths += ["snapshots/body_only/" + normalized["path"], normalized["path"]]
                for relative in paths:
                    target = destination / relative
                    target.parent.mkdir(parents=True, exist_ok=True)
                    shutil.copyfile(src, target)
                    if runtime.sha(target.read_bytes()) != metadata["source_sha256"]:
                        raise ValueError("Source copy changed bytes: " + name)
                    manifest["source_files"][relative] = runtime.sha(target.read_bytes())
                metadata["contract_path"] = paths[-1]
                metadata["input_ground_truth_path"] = "smartbugs_format/" + entry["path"]
                metadata["input_label_pairs"] = sorted(pairs(entry))
                if role not in {"04_no_ground_truth", "05_excluded_reference"}:
                    gt.append(normalized)
                copied.extend(paths)
            else:
                metadata.update({"expected_source": f"https://{runtime.DOMAINS[chain]}/address/{address}#code",
                                 "source_address": "", "source_binding_scope": "raw available files; relevant vulnerable source/labels not confirmed"})
                folders = list(dict.fromkeys(r["folder"] for r in raw[name]))
                source_folder = root / folders[0]
                for src in sorted(source_folder.rglob("*")):
                    if not src.is_file() or (src.suffix not in {".sol", ".vy"} and src.name != "config.json"):
                        continue
                    relative = Path("contracts") / Path(folders[0]).parts[0] / chain / address / src.relative_to(source_folder)
                    target = destination / relative
                    target.parent.mkdir(parents=True, exist_ok=True)
                    shutil.copyfile(src, target)
                    manifest["source_files"][relative.as_posix()] = runtime.sha(target.read_bytes())
                    if src.suffix in {".sol", ".vy"}:
                        copied.append(relative.as_posix())
                metadata["raw_folder"] = folders[0]
                metadata["contract_path"] = None
            metadata["source_files"] = copied
            metadata["poc"] = bookrow["Link PoC"] or ""
            metadata["notion"] = bookrow["Link Notion"] or ""
            if name in quarantine:
                metadata["semantic_review"] = quarantine[name]
            manifest["cases"][name] = metadata
            if record:
                original_provenance.append(record)
            relevant_comp = bookrow["Compile bộ clean mới"] if name in current else bookrow["Compile legacy mới"]
            missing_compiler = "thiếu solc" in (relevant_comp or "") or "Lỗi compile" in (relevant_comp or "")
            is_header = name in headers or (record and record["project"] == "BYToken")
            reason = bookrow["Kết luận / lý do chưa đạt"] or ""
            if name in categories_pending:
                reason += "\nCần review taxonomy: tag Arbitrary call/Call-Delegatecall không tự chứng minh unchecked return value."
            if name in quarantine:
                reason = quarantine[name]["reason"] + "\nCần làm: " + quarantine[name]["required_review"]
            if role == "01_verified" and name not in body_only:
                reason += "\nGiữ trong bản có khai báo/tham số; chưa đưa vào final/body-only vì có vị trí ở header."
            row = {
                "id": name, "chain": chain, "address": address, "project": metadata["project"], "bundle": role,
                "source_filename": metadata.get("original_source_filename", "Nhiều file gốc; xem danh sách"),
                "contract_name": metadata.get("source_contract_name", ""),
                "status": "Tạm giữ: cần review target/category" if name in quarantine else bookrow["Trạng thái địa chỉ"], "reason": reason,
                "categories": bookrow["Category hiện tại"] or "", "source_address": metadata.get("source_address", ""),
                "source_verified": "Chưa xác nhận đúng target lỗi" if name in quarantine and quarantine[name]["block_same_target_promotion"] else ("Có; theo snapshot source, chưa chứng minh target lỗi" if name in current or name in bindings else "Chưa xác nhận đúng target lỗi"),
                "source": metadata["expected_source"], "poc": metadata["poc"], "notion": metadata["notion"],
                "contract_path": metadata.get("contract_path") or "", "all_source_paths": join(copied),
                "lines": "; ".join(map(str, sorted({n for _, n in pairs(entry)}))) if entry and role != "05_excluded_reference" else "",
                "granularity": bookrow["Loại vị trí nhãn"] or "", "compiler": entry["pragma"] if entry else bookrow["Phiên bản compiler"] or "",
                "compile_status": relevant_comp or "Chưa kiểm tra", "confidence": bookrow["Confidence nhãn chưa kiểm chứng"] or "",
                "need_source": "Có" if (name in quarantine and quarantine[name]["block_same_target_promotion"]) or (role == "04_no_ground_truth" and any(token in (bookrow["Nhóm lý do chưa có GT"] or "").lower() for token in ["implementation", "sai địa chỉ"])) else "Không",
                "need_binding": "Có" if role in {"02_ai_labels_need_verification", "03_missing_evidence_manual_review", "04_no_ground_truth"} and not (record and record.get("historical_block")) else "Không",
                "need_annotation": "Có" if role in {"02_ai_labels_need_verification", "04_no_ground_truth"} or (role == "03_missing_evidence_manual_review" and name not in categories_pending) else "Không",
                "need_statement": "Có" if (name in quarantine and quarantine[name]["block_same_target_promotion"]) or role in {"02_ai_labels_need_verification", "04_no_ground_truth"} or (role == "01_verified" and name not in body_only) or (role == "03_missing_evidence_manual_review" and (is_header or name not in current)) else "Không",
                "need_category": "Có" if role in {"02_ai_labels_need_verification", "03_missing_evidence_manual_review", "04_no_ground_truth"} else "Không",
                "need_compiler": "Có" if missing_compiler else "Không",
                "historical_evidence": str(record.get("historical_block", "")) if record else "Chưa ràng buộc lịch sử trong hồ sơ clean",
                "legacy_reason": bookrow["Ghi chú bằng chứng"] or bookrow["Nhóm lý do chưa có GT"] or "",
                "replacement": bookrow["Target thay thế cho địa chỉ này"] or "",
            }
            spreadsheet_rows.append(row)
            all_rows.append(row)
            index["assignment"][name] = role
        gt.sort(key=runtime.sample_id)
        if role == "01_verified":
            files = [("ground_truth_with_declarations.json", [{**e, "path": "snapshots/with_declarations/" + e["path"]} for e in gt], False),
                     ("ground_truth_body_only.json", [{**e, "path": "snapshots/body_only/" + e["path"]} for e in gt if runtime.sample_id(e) in body_only], True),
                     ("final.json", [e for e in gt if runtime.sample_id(e) in body_only], True)]
            ledger = {runtime.sample_id(e): {"source_sha256": manifest["cases"][runtime.sample_id(e)]["source_sha256"],
                                  "label_sha256": runtime.label_hash(e), "reviewer": "saved_annotation_review_and_current_filter",
                                  "scope": "static annotation/compile evidence; no open category flag in saved review; exploit not replayed",
                                  "evidence": [manifest["cases"][runtime.sample_id(e)]["notion"], manifest["cases"][runtime.sample_id(e)]["poc"]]}
                      for e in files[-1][1]}
            dump(destination / "final_reviews.json", {"schema_version": 1, "contracts": ledger})
            dump(destination / "excluded_ids.json", sorted(excluded | {n for n, q in quarantine.items() if q["block_same_target_promotion"]}))
            dump(destination / "review_receipt.example.json", {
                "instructions": "Copy this template; replace example values after manual review. Checks remain false until actually verified.",
                "project": "Reviewed project", "reviewer": "Reviewer name", "chain": "eth",
                "address": "0x1111111111111111111111111111111111111111",
                "source_file": "../02_ai_labels_need_verification/contracts/access_control/eth/0x1111111111111111111111111111111111111111/OriginalName.sol",
                "source_sha256": "REPLACE_WITH_ACTUAL_SOURCE_SHA256",
                "source_address": "0x1111111111111111111111111111111111111111",
                "compiler": {"version": "0.8.20", "optimize": False, "runs": 200, "via_ir": False, "evm": None},
                "entry": {"name": "OriginalName.sol", "pragma": "0.8.20",
                          "source": "https://etherscan.io/address/0x1111111111111111111111111111111111111111#code",
                          "vulnerabilities": [{"lines": [1], "category": "access_control"}]},
                "checks": {"source_verified": False, "target_binding_verified": False,
                           "statement_lines_verified": False, "category_verified": False},
                "evidence": ["REPLACE_WITH_ACTUAL_EVIDENCE_REFERENCE"], "exploit_replayed": False, "notes": ""})
        else:
            filename = {"02_ai_labels_need_verification": "ground_truth_ai_candidates.json",
                        "03_missing_evidence_manual_review": "ground_truth_review_candidates.json"}.get(role, "ground_truth.json")
            files = [(filename, gt, False)]
        for filename, entries, body in files:
            dump(destination / filename, entries)
            manifest["ground_truth_files"].append({"path": filename, "count": len(entries),
                "mutable": filename == "final.json", "body_only": body,
                "sha256": runtime.sha((destination / filename).read_bytes())})
        dump(destination / "manifest.json", manifest)
        dump(destination / "provenance.json", {"scope": ROLES[role], "cases": manifest["cases"], "original_clean_records": original_provenance})
        shutil.copyfile(Path(__file__).with_name("bundle_runtime.py"), destination / "verify.py")
        if role == "01_verified":
            shutil.copyfile(Path(__file__).with_name("promote_final.py"), destination / "promote_final.py")
        for helper in ["evaluation_identity.py", "evaluate_function.py", "evaluate_identity_safe.py", "EVALUATION.md"]:
            shutil.copyfile(Path(__file__).with_name(helper), destination / helper)
        excel_name = {"01_verified": "inventory.xlsx", "02_ai_labels_need_verification": "ai_labels_need_verification.xlsx",
                      "03_missing_evidence_manual_review": "missing_evidence.xlsx", "04_no_ground_truth": "unlabeled_contracts.xlsx",
                      "05_excluded_reference": "excluded_reference.xlsx"}[role]
        write_excel(destination / excel_name, ROLES[role], spreadsheet_rows,
                    read_csv(root / "skipped.csv") if role == "04_no_ground_truth" else None)
        text = (f"{role}\n{ROLES[role]}\n\n"
                f"ID mẫu: {len(names)}. Ground truth: " + ", ".join(f"{filename} ({len(es)} contract)" for filename, es, _ in files) + ".\n"
                "Mỗi path trong JSON tính từ thư mục chứa JSON và trỏ đúng file .sol. Source là explorer của địa chỉ source; PoC nằm trong provenance/Excel.\n"
                "Cấu trúc source: contracts/<category>/<chain>/<address>/<tên_file_gốc>.sol. name trong GT giữ nguyên tên file; khóa nội bộ trong manifest dùng chain+address để tránh nhầm các file trùng tên.\n"
                "Chấm điểm: không dùng name/basename làm khóa. Dùng evaluate_identity_safe.py --evaluate-py /path/evaluate.py --gt <GT.json> [các cờ evaluator gốc]. Kết quả cần path/chain+address hoặc evaluation_manifest.json; basename trùng sẽ báo lỗi.\n"
                "Source được copy nguyên bytes; không đổi dòng hoặc tự đánh lại nhãn. Một nhóm category có thể được gộp các dòng nhưng giữ nguyên mọi cặp (category, line).\n"
                "Python 3.10+: python3 verify.py\nCompile (chỉ dùng compiler đã cài): python3 verify.py --compile\n"
                "Các file JSON chỉ có đúng schema SmartBugs; metadata, compiler settings và trạng thái bằng chứng nằm ngoài GT trong manifest/provenance.\n"
                "Ground truth = [] là chưa có nhãn; không diễn giải thành contract an toàn. Các bộ chưa kiểm chứng/review không phải nhãn đã verified.\n"
                "Giới hạn: xác minh snapshot tĩnh, chưa replay exploit, chưa xác minh toàn bộ taxonomy. Bản thân việc compile không chứng minh có lỗ hổng.\n")
        if role == "01_verified":
            text += (f"\nfinal.json khởi tạo bằng {len(body_only)} mẫu body-only, để cập nhật dần. Hai ground_truth_* là snapshot {len(body_only)}/{len(ready)}, không tự cập nhật theo final.\n"
                     f"Source riêng: final.json dùng contracts/ ({len(body_only)} file); bản body-only dùng snapshots/body_only/contracts/ ({len(body_only)}); bản có khai báo dùng snapshots/with_declarations/contracts/ ({len(ready)}). Không quét gộp ba cây source khi chấm một GT.\n"
                     "Đã loại 6 cờ category cũ và 8 mẫu có vấn đề target/category bổ sung. 33/55 là mức bằng chứng tĩnh sau lọc; chưa chứng nhận ngữ nghĩa của toàn bộ mẫu còn lại.\n"
                     "Chạy: python3 verify.py --compile --gt final.json\n"
                     "Mẫu receipt: review_receipt.example.json. Ghi source hash, source address, compiler, reviewer và bằng chứng; chỉ bật checks sau review thật.\n"
                     "Bổ sung sau review: python3 promote_final.py --review review_receipt.json --dry-run; sau đó bỏ --dry-run để cập nhật final và ledger, giữ bản backup.\n")
        if role == "04_no_ground_truth":
            text += "\n41 mẫu này vẫn có source/config một phần (có thể chỉ proxy) hoặc Vyper; thiếu nhãn/đúng implementation. Sheet Skipped_187 chứa riêng các dòng ngoài 307 hồ sơ, có thể không có source hoặc địa chỉ; không tự tạo source/GT cho các dòng đó.\n"
        (destination / "README.txt").write_text(text, encoding="utf-8")
        runtime.validate(destination)
        index["packages"][role] = {"cases": len(names), "ground_truths": {f: len(es) for f, es, _ in files},
                                    "source_files": len(manifest["source_files"]), "excel": excel_name}
        print(role, len(names), index["packages"][role]["ground_truths"], flush=True)
    write_excel(out / "all_bundles.xlsx", "PHÂN BỔ 313 ID MẪU VÀO CÁC BỘ ĐỘC LẬP", all_rows)
    dump(out / "index.json", index)
    (out / "README.txt").write_text(
        "Các bộ SmartBugs theo thống kê địa chỉ ngày 2026-12-05\n\n" +
        "\n".join(f"{role}: {item['cases']} ID mẫu; " + str(item["ground_truths"]) for role, item in index["packages"].items()) +
        f"\n\nTổng phân bổ độc lập: 313 ID = 307 địa chỉ gốc + 6 target thay thế. Hai GT {len(body_only)}/{len(ready)} và final là các góc nhìn chồng lấp trong cùng bộ {len(ready)}, không cộng số contract của ba file.\n"
        "final chính: 01_verified/final.json. Các bộ chưa kiểm chứng/review/no-GT/excluded không tự gộp vào final.\n"
        "Source .sol có path tương đối từ JSON. PoC được lưu riêng; source trong GT là explorer của đúng source address/config. Metadata compiler ở manifest.json.\n"
        "33/55 là mức bằng chứng tĩnh sau lọc các vấn đề đã biết; chưa replay exploit hoặc kiểm chứng ngữ nghĩa/taxonomy toàn bộ. Chi tiết 8 mẫu tạm giữ: semantic_review.json và Excel bộ 03.\n", encoding="utf-8")
    print("Created", out, flush=True)


if __name__ == "__main__":
    main()
