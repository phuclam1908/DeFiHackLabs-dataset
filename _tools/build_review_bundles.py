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
    "01_verified": "Annotation đã đối chiếu; không có cờ category cần review trong lần rà soát hiện tại",
    "02_ai_labels_need_verification": "Nhãn tay do AI gán, cần xác minh; không dùng như ground truth đã xác nhận",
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


def canonical(entry, source):
    grouped = defaultdict(set)
    for category, line in pairs(entry):
        grouped[category].add(line)
    vulns = [{"lines": sorted(lines), "category": cat} for cat, lines in sorted(grouped.items())]
    result = {"name": entry["name"], "path": f"contracts/{vulns[0]['category']}/{entry['name']}",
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


def legacy_bindings(root, entries, summary_rows, manual_rows):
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
        if entry["line_source"] not in {"manual", "root_cause_text", "poc_description"}:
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
        ("confidence", "Confidence AI cũ", 24), ("legacy_reason", "Ghi chú hồ sơ cũ", 110),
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
        ("Nhãn ứng viên", "AI/mô tả/PoC bổ sung/category chưa chốt là dữ liệu cần review, không dùng để kết luận nhãn đã verified."),
        ("Chưa có GT", "ground_truth.json = [] có nghĩa chưa có mẫu được gán nhãn, không có nghĩa các contract là benign/an toàn."),
        ("Nhật ký", "Các ghi chú 41 mẫu chưa GT được kế thừa từ hồ sơ cũ; chưa xác minh mới từng vụ."),
        ("Final", "final.json khởi tạo với 40 mẫu chỉ có vị trí trong thân hàm, không có 6 cờ category đã ghi nhận. Chỉ bổ sung sau review và compile; không tự gộp nhãn AI."),
        ("Giới hạn", "Category các bộ cũ kế thừa; không tuyên bố đã kiểm chứng toàn bộ taxonomy hoặc replay exploit. Hai snapshot 40/63 giữ nguyên khi cập nhật final."),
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
    bindings = legacy_bindings(root, legacy_entries, summary_rows, manual_rows)
    print(f"Reproduced {len(bindings)} legacy source bindings; {sum(b['uses_implementation'] for b in bindings.values())} implementations", flush=True)
    locations = read_csv(audit / "notion_locations.csv")
    headers = {r["name"] for r in locations if r["kind"] == "function_header"}
    categories_pending = {name for name, e in current.items() if any(v["category"] == "unchecked_low_level_calls" for v in e["vulnerabilities"])}
    ready = {r["name"] for r in reports if r["status"] == "accepted"} - categories_pending
    body_only = ready - headers
    if len(ready) != 63 or len(body_only) != 40:
        raise ValueError("Selection changed; re-review filtering policy")
    no_gt = {name for name, row in workbook.items() if row["Trạng thái địa chỉ"] == "Chưa có ground truth xuất ra"}
    excluded = {name for name, row in workbook.items() if row["Trạng thái địa chỉ"] in {"Target cũ đã được thay thế", "Loại: phiên bản đã vá"}}
    ai = {e["name"] for e in legacy_entries if e["line_source"] == "manual"}
    manual = set(workbook) - ready - no_gt - excluded - ai
    buckets = {"01_verified": ready, "02_ai_labels_need_verification": ai,
               "03_missing_evidence_manual_review": manual, "04_no_ground_truth": no_gt,
               "05_excluded_reference": excluded}
    if ([len(buckets[k]) for k in ROLES] != [63, 101, 101, 41, 7]
            or sum(map(len, buckets.values())) != len(workbook) or len(workbook) != 313):
        raise ValueError("Unexpected address partition")
    if set().union(*buckets.values()) != set(workbook):
        raise ValueError("Unaccounted sample IDs")
    out.mkdir(parents=True)
    index = {"created_at_utc": datetime.now(timezone.utc).isoformat(),
             "source_workbook": source_book.relative_to(root).as_posix(),
             "source_workbook_sha256": runtime.sha(source_book.read_bytes()),
             "selection_policy": "keep both 40 body-only and 63 declaration-inclusive snapshots; final begins with 40; exclude all six open category flags",
             "sample_ids": 313, "original_addresses": 307, "replacement_targets": 6,
             "final": "01_verified/final.json", "packages": {}, "assignment": {}}
    all_rows = []
    for role, names in buckets.items():
        destination = out / role
        destination.mkdir()
        manifest = {"schema_version": 1, "role": ROLES[role], "scope": "offline static evidence; no exploit replay",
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
                        "label_origin": bookrow["Nguồn nhãn"], "label_verified": role == "01_verified",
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
                normalized = canonical(entry, metadata["expected_source"])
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
                    relative = Path("contracts") / name.removesuffix(".sol") / src.relative_to(source_folder)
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
            manifest["cases"][name] = metadata
            if record:
                original_provenance.append(record)
            relevant_comp = bookrow["Compile bộ clean mới"] if name in current else bookrow["Compile legacy mới"]
            missing_compiler = "thiếu solc" in (relevant_comp or "") or "Lỗi compile" in (relevant_comp or "")
            is_header = name in headers or (record and record["project"] == "BYToken")
            reason = bookrow["Kết luận / lý do chưa đạt"] or ""
            if name in categories_pending:
                reason += "\nCần review taxonomy: tag Arbitrary call/Call-Delegatecall không tự chứng minh unchecked return value."
            if role == "01_verified" and name not in body_only:
                reason += "\nGiữ trong bản 63 có khai báo/tham số; chưa đưa vào final/body-only vì có vị trí ở header."
            row = {
                "id": name, "chain": chain, "address": address, "project": metadata["project"], "bundle": role,
                "status": bookrow["Trạng thái địa chỉ"], "reason": reason,
                "categories": bookrow["Category hiện tại"] or "", "source_address": metadata.get("source_address", ""),
                "source_verified": "Có; theo snapshot" if name in current or name in bindings else "Chưa xác nhận đúng target lỗi",
                "source": metadata["expected_source"], "poc": metadata["poc"], "notion": metadata["notion"],
                "contract_path": metadata.get("contract_path") or "", "all_source_paths": join(copied),
                "lines": "; ".join(map(str, sorted({n for _, n in pairs(entry)}))) if entry and role != "05_excluded_reference" else "",
                "granularity": bookrow["Loại vị trí nhãn"] or "", "compiler": entry["pragma"] if entry else bookrow["Phiên bản compiler"] or "",
                "compile_status": relevant_comp or "Chưa kiểm tra", "confidence": bookrow["Confidence nhãn AI cũ"] or "",
                "need_source": "Có" if role == "04_no_ground_truth" and any(token in (bookrow["Nhóm lý do chưa có GT"] or "").lower() for token in ["implementation", "sai địa chỉ"]) else "Không",
                "need_binding": "Có" if role in {"02_ai_labels_need_verification", "03_missing_evidence_manual_review", "04_no_ground_truth"} and not (record and record.get("historical_block")) else "Không",
                "need_annotation": "Có" if role in {"02_ai_labels_need_verification", "04_no_ground_truth"} or (role == "03_missing_evidence_manual_review" and name not in categories_pending) else "Không",
                "need_statement": "Có" if role in {"02_ai_labels_need_verification", "04_no_ground_truth"} or (role == "01_verified" and name not in body_only) or (role == "03_missing_evidence_manual_review" and (is_header or name not in current)) else "Không",
                "need_category": "Có" if role in {"02_ai_labels_need_verification", "03_missing_evidence_manual_review", "04_no_ground_truth"} else "Không",
                "need_compiler": "Có" if missing_compiler else "Không",
                "historical_evidence": str(record.get("historical_block", "")) if record else "Chưa ràng buộc lịch sử trong hồ sơ clean",
                "legacy_reason": bookrow["Ghi chú bằng chứng"] or bookrow["Nhóm lý do chưa có GT"] or "",
                "replacement": bookrow["Target thay thế cho địa chỉ này"] or "",
            }
            spreadsheet_rows.append(row)
            all_rows.append(row)
            index["assignment"][name] = role
        gt.sort(key=lambda e: e["name"])
        if role == "01_verified":
            files = [("ground_truth_with_declarations.json", [{**e, "path": "snapshots/with_declarations/" + e["path"]} for e in gt], False),
                     ("ground_truth_body_only.json", [{**e, "path": "snapshots/body_only/" + e["path"]} for e in gt if e["name"] in body_only], True),
                     ("final.json", [e for e in gt if e["name"] in body_only], True)]
            ledger = {e["name"]: {"source_sha256": manifest["cases"][e["name"]]["source_sha256"],
                                  "label_sha256": runtime.label_hash(e), "reviewer": "saved_annotation_review_and_current_filter",
                                  "scope": "static annotation/compile evidence; no open category flag in saved review; exploit not replayed",
                                  "evidence": [manifest["cases"][e["name"]]["notion"], manifest["cases"][e["name"]]["poc"]]}
                      for e in files[-1][1]}
            dump(destination / "final_reviews.json", {"schema_version": 1, "contracts": ledger})
            dump(destination / "excluded_ids.json", sorted(excluded))
            dump(destination / "review_receipt.example.json", {
                "instructions": "Copy this template; replace example values after manual review. Checks remain false until actually verified.",
                "project": "Reviewed project", "reviewer": "Reviewer name",
                "source_file": "../02_ai_labels_need_verification/contracts/access_control/eth_0x1111111111111111111111111111111111111111.sol",
                "source_sha256": "REPLACE_WITH_ACTUAL_SOURCE_SHA256",
                "source_address": "0x1111111111111111111111111111111111111111",
                "compiler": {"version": "0.8.20", "optimize": False, "runs": 200, "via_ir": False, "evm": None},
                "entry": {"name": "eth_0x1111111111111111111111111111111111111111.sol", "pragma": "0.8.20",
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
        excel_name = {"01_verified": "inventory.xlsx", "02_ai_labels_need_verification": "ai_labels_need_verification.xlsx",
                      "03_missing_evidence_manual_review": "missing_evidence.xlsx", "04_no_ground_truth": "unlabeled_contracts.xlsx",
                      "05_excluded_reference": "excluded_reference.xlsx"}[role]
        write_excel(destination / excel_name, ROLES[role], spreadsheet_rows,
                    read_csv(root / "skipped.csv") if role == "04_no_ground_truth" else None)
        text = (f"{role}\n{ROLES[role]}\n\n"
                f"ID mẫu: {len(names)}. Ground truth: " + ", ".join(f"{filename} ({len(es)} contract)" for filename, es, _ in files) + ".\n"
                "Mỗi path trong JSON tính từ thư mục chứa JSON và trỏ đúng file .sol. Source là explorer của địa chỉ source; PoC nằm trong provenance/Excel.\n"
                "Source được copy nguyên bytes; không đổi dòng hoặc tự đánh lại nhãn. Một nhóm category có thể được gộp các dòng nhưng giữ nguyên mọi cặp (category, line).\n"
                "Python 3.10+: python3 verify.py\nCompile (chỉ dùng compiler đã cài): python3 verify.py --compile\n"
                "Các file JSON chỉ có đúng schema SmartBugs; metadata, compiler settings và trạng thái bằng chứng nằm ngoài GT trong manifest/provenance.\n"
                "Ground truth = [] là chưa có nhãn; không diễn giải thành contract an toàn. Các bộ AI/review không phải nhãn đã verified.\n"
                "Giới hạn: xác minh snapshot tĩnh, chưa replay exploit, chưa xác minh toàn bộ taxonomy. Bản thân việc compile không chứng minh có lỗ hổng.\n")
        if role == "01_verified":
            text += ("\nfinal.json khởi tạo bằng 40 mẫu body-only, để cập nhật dần. Hai ground_truth_* là snapshot 40/63, không tự cập nhật theo final.\n"
                     "Source riêng: final.json dùng contracts/ (40 file); bản body-only dùng snapshots/body_only/contracts/ (40); bản có khai báo dùng snapshots/with_declarations/contracts/ (63). Không quét gộp ba cây source khi chấm một GT.\n"
                     "63 mẫu chỉ có nghĩa đã đối chiếu annotation và không có 6 cờ category của review hiện tại; không tuyên bố đã review lại mọi category.\n"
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
        "\n\nTổng phân bổ độc lập: 313 ID = 307 địa chỉ gốc + 6 target thay thế. Hai GT 40/63 và final là các góc nhìn chồng lấp trong cùng bộ 63, không cộng số contract của ba file.\n"
        "final chính: 01_verified/final.json. Các bộ AI/review/no-GT/excluded không tự gộp vào final.\n"
        "Source .sol có path tương đối từ JSON. PoC được lưu riêng; source trong GT là explorer của đúng source address/config. Metadata compiler ở manifest.json.\n"
        "63/40 là mức bằng chứng tĩnh theo review hiện tại, chưa replay exploit hoặc phân loại lại toàn bộ taxonomy.\n", encoding="utf-8")
    print("Created", out, flush=True)


if __name__ == "__main__":
    main()
