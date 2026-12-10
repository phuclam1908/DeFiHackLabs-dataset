#!/usr/bin/env python3
"""Export the saved dataset review as a filtered workbook, one row per sample address.

Run with the Python environment containing xlsxwriter. No network or dataset writes.
"""
from collections import Counter, defaultdict
from datetime import datetime, timezone
import csv
import json
from pathlib import Path

import xlsxwriter
from xlsxwriter.utility import xl_col_to_name


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
SB = ROOT / "smartbugs_format"
EV = SB / "notion_marked_evidence"
DEST = ROOT / "report" / "thong_ke_tung_addr_2026-12-05.xlsx"

STATES = {
    "NOTION_STATIC": "Đạt bằng chứng tĩnh (Notion)",
    "POC_ONLY": "PoC bổ sung; thiếu annotation Notion",
    "REPLACED": "Target cũ đã được thay thế",
    "FIXED": "Loại: phiên bản đã vá",
    "ROOT_CAUSE": "Chờ xác minh: nhãn từ mô tả root cause",
    "POC_DESCRIPTION": "Chờ xác minh: nhãn từ mô tả PoC",
    "UNVERIFIED_MANUAL": "Chờ xác minh: nhãn chưa được kiểm chứng",
    "NO_GT": "Chưa có ground truth xuất ra",
}
WHY = {
    "ROOT_CAUSE": "Nhãn suy từ mô tả root cause; chưa có mapping annotation được kiểm chứng như bộ Notion đã clean.",
    "POC_DESCRIPTION": "Nhãn suy từ mô tả PoC; chưa đủ bằng chứng annotation/vị trí lỗi theo tiêu chí bộ Notion.",
    "UNVERIFIED_MANUAL": "Nhãn chưa được kiểm chứng, gồm mức high/medium tự ghi trong hồ sơ; chưa được xác minh theo quy trình clean hiện tại.",
    "POC_ONLY": "Source/PoC hỗ trợ vị trí tĩnh nhưng không có annotation Notion hợp lệ; giữ trong bộ bổ sung.",
    "FIXED": "Notion xác định địa chỉ này là phiên bản đã vá; loại khỏi ba bộ xuất mới.",
    "REPLACED": "Target/source ban đầu không đúng phiên bản hoặc contract chứa lỗi; hồ sơ đã có target thay thế.",
    "NOTION_STATIC": "Đã đối chiếu source, compiler, annotation và mapping dòng; có PoC tham chiếu. Category chưa review toàn bộ; exploit chưa replay.",
    "NO_GT": "Chưa có ground truth trong bộ xuất legacy hoặc bộ clean; lý do chi tiết lấy từ hồ sơ nhãn hiện có, chưa xác minh mới từng vụ.",
}
NO_GT_LABELS = {
    "impl_unverified": "Thiếu source implementation/facet liên quan",
    "unclear": "Chưa xác định được vị trí lỗi",
    "vyper": "Vyper; ngoài phạm vi GT Solidity",
    "no_code_bug": "Chưa xác định lỗi code phù hợp",
    "rug_pull": "Rug pull/backdoor; cần quyết định phạm vi",
    "wrong_address": "Sai địa chỉ contract",
}
DOMAINS = {
    "eth": "etherscan.io", "bsc": "bscscan.com", "arb": "arbiscan.io",
    "poly": "polygonscan.com", "base": "basescan.org", "opt": "optimistic.etherscan.io",
    "avax": "snowtrace.io", "gnosis": "gnosisscan.io", "linea": "lineascan.build",
}


def load(path):
    return json.loads(path.read_text(encoding="utf-8"))


def read_csv(path):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def join(values):
    return "\n".join(dict.fromkeys(str(v) for v in values if v not in (None, "")))


def sample_name(row):
    return f"{row['chain']}_{row['address'].lower()}.sol"


def name_parts(name):
    chain, address = name.removesuffix(".sol").split("_", 1)
    return chain, address


def date_string(value):
    return f"{value[:4]}-{value[4:6]}-{value[6:]}" if len(value) == 8 and value.isdigit() else value


def main():
    summary = load(HERE / "summary.json")
    review = load(HERE / "review.json")
    provenance = load(EV / "provenance.json")["candidates"]
    legacy = {e["name"]: e for e in load(SB / "vulnerabilities.json")}
    original = {e["name"] for e in load(EV / "original.json")}
    current = {e["name"]: e for e in load(SB / "vulnerabilities_verified_combined.json")}
    raw = read_csv(ROOT / "summary.csv")
    manual = read_csv(ROOT / "labels/manual_labels.csv")
    skipped = read_csv(ROOT / "skipped.csv")
    compile_rows = read_csv(HERE / "compile_report.csv")
    locations = read_csv(HERE / "notion_locations.csv")
    groups, manual_groups, location_groups = defaultdict(list), defaultdict(list), defaultdict(list)
    for row in raw:
        groups[sample_name(row)].append(row)
    for row in manual:
        manual_groups[sample_name(row)].append(row)
    for row in locations:
        location_groups[row["name"]].append(row)
    records = {r["name"]: r for r in provenance}
    original_records = {r.get("original_name", r["name"]): r for r in provenance}
    replacements = {r["original_name"]: r["name"] for r in provenance
                    if r.get("original_name", r["name"]) != r["name"]}
    review_evidence = {r["name"]: r for r in review["category_review_evidence"]}
    compile_by_name = defaultdict(list)
    for row in compile_rows:
        compile_by_name[row["name"]].append(row)

    def compile_result(name, scope):
        result = next((r for r in compile_by_name[name] if scope in r["scopes"].split(";")), None)
        if result is None:
            return "Chưa kiểm tra trong đợt này", ""
        if not result["solc_binary_sha256"]:
            return "Chưa thử: thiếu solc " + result["pragma"], "Thiếu compiler; lần tải bổ sung bị lỗi DNS."
        if result["solc_ok"] == "1":
            return "Đạt", ""
        return "Lỗi compile", result["solc_error"]

    def category_review(name):
        if name in review_evidence:
            return "Có bằng chứng cần review: call có kiểm tra kết quả"
        if name in current and any(v["category"] == "unchecked_low_level_calls" for v in current[name]["vulnerabilities"]):
            return "Cần review taxonomy của nhóm 6 mẫu"
        return "Category kế thừa; chưa review toàn bộ" if name in current else "Chưa được review trong đợt này"

    addresses = []
    for name in sorted(set(groups) | set(current)):
        chain, address = name_parts(name)
        record = records.get(name)
        rows = groups.get(name, [])
        if not rows and record:
            rows = groups[record["original_name"]]
        labels = manual_groups.get(name, [])
        old = legacy.get(name)
        state = "NO_GT"
        if name in replacements:
            state = "REPLACED"
        elif record and record["status"] == "accepted":
            state = "NOTION_STATIC"
        elif record and record["status"] == "poc_supported":
            state = "POC_ONLY"
        elif record and record.get("disposition") == "excluded_fixed_version":
            state = "FIXED"
        elif old:
            state = {"root_cause_text": "ROOT_CAUSE", "poc_description": "POC_DESCRIPTION", "manual": "UNVERIFIED_MANUAL"}[old["line_source"]]
        label_statuses = sorted({r["status"] for r in labels})
        unresolved = join(NO_GT_LABELS.get(s, s) for s in label_statuses)
        granularity = "Chưa xác minh granularity"
        if name in location_groups:
            kinds = {r["kind"] for r in location_groups[name]}
            granularity = "Hỗn hợp" if len(kinds) > 1 else "Khai báo/tham số hàm" if "function_header" in kinds else "Trong thân hàm"
        elif state == "POC_ONLY":
            granularity = "Khai báo hàm (PoC)" if record["project"] == "BYToken" else "Trong thân hàm (PoC)"
        clean_compile, clean_error = compile_result(name, "clean_combined")
        legacy_compile, legacy_error = compile_result(name, "legacy")
        source_address = record.get("source_address", "") if record else ""
        source_url = record.get("source") if record else None
        if not source_url:
            source_url = f"https://{DOMAINS[chain]}/address/{address}#code" if chain in DOMAINS else ""
        source_note = "Nguồn đã đối chiếu trong snapshot" if record else "Link địa chỉ gốc; chưa đối chiếu theo quy trình clean"
        if record and record.get("uses_implementation"):
            source_note += "; code ở implementation/facet, có thể khác địa chỉ mẫu"
        reasons = [WHY[state]]
        if state == "NO_GT":
            reasons += [unresolved, join(r["reason"] for r in labels)]
        if state == "REPLACED":
            reasons.append("Target thay thế: " + name_parts(replacements[name])[1])
        origin = record.get("evidence_origin") if record else None
        if not origin and state == "NOTION_STATIC":
            origin = "notion_strict"
        origin = origin or (old["line_source"] if old else "hồ sơ cũ; chưa có GT")
        addresses.append({
            "id": name, "chain": chain, "address": address,
            "project": join([record["project"]] if record else [r["project"] for r in rows]),
            "state": state, "status": STATES[state], "why": join(reasons),
            "category_review": category_review(name),
            "categories": join(record["original_categories"] if record else [r["vuln_type"] for r in rows]),
            "granularity": granularity,
            "clean_lines": "; ".join(map(str, record.get("clean_lines", []))) if record and record.get("clean_lines") else "",
            "clean_compile": clean_compile, "legacy_compile": legacy_compile,
            "compiler": current[name]["pragma"] if name in current else old["pragma"] if old else join(r["compiler"] for r in rows),
            "source_address": source_address,
            "replacement_address": name_parts(replacements[name])[1] if name in replacements else "",
            "original_address": name_parts(record["original_name"])[1] if record and name not in groups else "",
            "origin": origin, "manual_confidence": join(r["confidence"] for r in labels if r["status"] == "labeled"),
            "no_gt_reason": unresolved if state == "NO_GT" else "",
            "incident_date": join(date_string(r["date"]) for r in rows),
            "poc": record["poc"] if record else join(r["poc_url"] for r in rows),
            "notion": record["notion"] if record else join(r["notion_url"] for r in rows),
            "explorer": source_url, "source_note": source_note,
            "path": "smartbugs_format/" + current[name]["path"] if name in current else "smartbugs_format/" + old["path"] if old else join(r["folder"] for r in rows),
            "historical_block": record.get("historical_block", "") if record else "",
            "compile_error": clean_error or legacy_error,
            "notes": join(record.get("notes", [])) if record else "",
        })
    by_id = {r["id"]: r for r in addresses}
    cases = []
    for name in sorted(groups):
        old = by_id[name]
        target = replacements.get(name, name)
        final = by_id[target]
        cases.append({
            "id": name, "chain": old["chain"], "address": old["address"], "project": old["project"],
            "original_status": old["status"], "target_address": final["address"],
            "target_changed": "Có; đã sửa target" if target != name else "Không",
            "status": final["status"], "state": final["state"], "why": final["why"],
            "category_review": final["category_review"], "categories": final["categories"],
            "granularity": final["granularity"], "clean_lines": final["clean_lines"],
            "clean_compile": final["clean_compile"], "legacy_compile": old["legacy_compile"],
            "source_address": final["source_address"], "poc": final["poc"], "explorer": final["explorer"],
        })
    addr_counts = Counter(r["state"] for r in addresses)
    case_counts = Counter(r["state"] for r in cases)
    assert len(addresses) == 313 and len(cases) == 307
    assert addr_counts == {"NOTION_STATIC": 69, "POC_ONLY": 2, "REPLACED": 6, "FIXED": 1,
                           "ROOT_CAUSE": 63, "POC_DESCRIPTION": 30, "UNVERIFIED_MANUAL": 101, "NO_GT": 41}
    assert case_counts == {k: v for k, v in addr_counts.items() if k != "REPLACED"}
    assert len(original) == 72 and original.issubset(groups) and len(replacements) == 6

    wb = xlsxwriter.Workbook(DEST, {"strings_to_formulas": False, "strings_to_urls": False})
    wb.set_properties({"title": "Thống kê dataset theo từng địa chỉ", "author": "Dataset review",
                       "comments": "Offline snapshot review; source, labels and original evidence unchanged."})
    title_fmt = wb.add_format({"bold": True, "font_size": 19, "font_color": "#FFFFFF", "bg_color": "#17365D", "valign": "vcenter"})
    note_fmt = wb.add_format({"font_size": 10, "font_color": "#44546A", "text_wrap": True, "valign": "vcenter"})
    text_fmt = wb.add_format({"font_size": 10, "valign": "top", "text_wrap": True})
    address_fmt = wb.add_format({"font_name": "Consolas", "font_size": 10, "valign": "top"})
    url_fmt = wb.add_format({"font_color": "#0563C1", "underline": True, "font_size": 10, "text_wrap": True, "valign": "top"})
    green = wb.add_format({"bg_color": "#E2F0D9", "font_color": "#375623"})
    yellow = wb.add_format({"bg_color": "#FFF2CC", "font_color": "#7F6000"})
    red = wb.add_format({"bg_color": "#FCE4D6", "font_color": "#9C0006"})
    blue = wb.add_format({"bg_color": "#DDEBF7", "font_color": "#1F4E78"})
    count_fmt = wb.add_format({"bold": True, "font_size": 12, "num_format": "0", "align": "center", "valign": "top"})

    def clean_value(value):
        if value is None:
            return ""
        if isinstance(value, str) and len(value) > 32767:
            return value[:32730] + " [Nội dung rút gọn]"
        return value

    def table(sheet_name, title, note, columns, rows):
        sheet = wb.add_worksheet(sheet_name)
        sheet.hide_gridlines(2)
        sheet.set_zoom(85)
        sheet.merge_range(0, 0, 0, len(columns) - 1, title, title_fmt)
        sheet.set_row(0, 32)
        sheet.merge_range(1, 0, 1, len(columns) - 1, note, note_fmt)
        sheet.set_row(1, 31)
        sheet.set_default_row(44)
        sheet.set_row(2, 8)
        sheet.set_row(3, 32)
        for col, (key, header, width) in enumerate(columns):
            fmt = address_fmt if key in {"address", "source_address", "target_address", "original_address", "replacement_address"} else text_fmt
            sheet.set_column(col, col, width, fmt)
        data = [[clean_value(row.get(key, "")) for key, _, _ in columns] for row in rows]
        sheet.add_table(3, 0, 3 + len(rows), len(columns) - 1, {
            "style": "Table Style Medium 2", "data": data,
            "columns": [{"header": header} for _, header, _ in columns],
        })
        sheet.freeze_panes(4, min(3, len(columns)))
        sheet.repeat_rows(0, 3)
        sheet.set_landscape()
        sheet.fit_to_pages(1, 0)
        sheet.set_paper(9)
        sheet.set_footer("&LDeFi dataset | Snapshot 2026-12-05&RTrang &P / &N")
        for col, (key, _, _) in enumerate(columns):
            if key in {"status", "original_status"}:
                for phrase, fmt in [("Đạt bằng chứng tĩnh", green), ("PoC bổ sung", blue),
                                    ("đã vá", red), ("đã được thay thế", red), ("Chờ xác minh", yellow)]:
                    sheet.conditional_format(4, col, 3 + len(rows), col, {"type": "text", "criteria": "containing", "value": phrase, "format": fmt})
            if key == "category_review":
                for phrase in ["Có bằng chứng", "Cần review taxonomy"]:
                    sheet.conditional_format(4, col, 3 + len(rows), col, {"type": "text", "criteria": "containing", "value": phrase, "format": yellow})
            if key in {"clean_compile", "legacy_compile"}:
                for phrase, fmt in [("Đạt", green), ("Lỗi compile", red), ("thiếu solc", yellow)]:
                    sheet.conditional_format(4, col, 3 + len(rows), col, {"type": "text", "criteria": "containing", "value": phrase, "format": fmt})
            if key in {"poc", "notion", "explorer"}:
                for rownum, row in enumerate(rows, 4):
                    value = row.get(key, "")
                    if value.startswith(("https://", "http://")) and "\n" not in value:
                        sheet.write_url(rownum, col, value, url_fmt, value)
        return sheet

    overview = wb.add_worksheet("Tong_quan")
    overview.hide_gridlines(2)
    overview.set_column("A:A", 53, text_fmt)
    overview.set_column("B:C", 19, count_fmt)
    overview.set_column("D:D", 93, text_fmt)
    overview.merge_range("A1:D1", "THỐNG KÊ DATASET THEO TỪNG ĐỊA CHỈ", title_fmt)
    overview.set_row(0, 36)
    overview.merge_range("A2:D3", "Snapshot verify ngày 2026-12-05 (Asia/Ho_Chi_Minh). Đạt bằng chứng tĩnh gồm source/compiler/annotation/PoC tham chiếu; category chưa review toàn bộ và exploit chưa replay.", note_fmt)
    overview.write_row("A5", ["Nhóm", "ID địa chỉ (313)", "Hồ sơ gốc (307)", "Cách hiểu"], wb.add_format({"bold": True, "bg_color": "#D9E2F3", "text_wrap": True}))
    explanations = {
        "NOTION_STATIC": "69 target hiện tại = 63 địa chỉ gốc + 6 target thay thế; không phải xác nhận category/exploit hoàn chỉnh.",
        "POC_ONLY": "BYToken, BabyDogeCoin02; source/PoC tĩnh hỗ trợ nhưng thiếu annotation Notion hợp lệ.",
        "REPLACED": "6 địa chỉ gốc được giữ để đối chiếu; kết quả hồ sơ tương ứng chuyển sang target thay thế.",
        "FIXED": "GYMNetwork 0xb131… là phiên bản đã vá; loại khỏi ba bộ xuất mới.",
        "ROOT_CAUSE": "Chưa có mapping annotation được kiểm chứng như bộ Notion.",
        "POC_DESCRIPTION": "Mô tả PoC không tự xác nhận vị trí lỗi.",
        "UNVERIFIED_MANUAL": "101 contract: 76 high, 25 medium theo nhãn chưa kiểm chứng; chưa review theo pipeline clean.",
        "NO_GT": "41 mẫu theo hồ sơ cũ; chi tiết ở sheet Chua_co_GT_41.",
    }
    for rownum, state in enumerate(STATES, 5):
        overview.write(rownum, 0, STATES[state], text_fmt)
        overview.write_formula(rownum, 1, f'=COUNTIF(Theo_addr!$E$5:$E$317,"{STATES[state]}")', count_fmt, addr_counts[state])
        overview.write_formula(rownum, 2, f'=COUNTIF(Ho_so_goc!$H$5:$H$311,"{STATES[state]}")', count_fmt, case_counts[state])
        overview.write(rownum, 3, explanations[state], text_fmt)
        overview.set_row(rownum, 42)
    overview.write("A14", "Tổng", wb.add_format({"bold": True}))
    overview.write_formula("B14", "=SUM(B6:B13)", count_fmt, 313)
    overview.write_formula("C14", "=SUM(C6:C13)", count_fmt, 307)
    overview.write("D14", "313 = 307 địa chỉ gốc + 6 target thay thế. Implementation/facet có thể khác địa chỉ mẫu, được ghi ở cột riêng.", text_fmt)
    metrics = [
        ("Bộ Notion", "69 contract / 91 vị trí", "52 strict + 11 sửa mapping có review + 6 thay target/source lịch sử."),
        ("Bộ PoC bổ sung", "2 contract / 2 vị trí", "Bộ gộp: 71 contract / 93 vị trí."),
        ("Unit tests", "45 / 45 đạt", "Số test của pipeline, không phải số contract."),
        ("Compile bộ gộp", "71 / 71 đạt", "Compiler/flags/source hash được ghi trong report kiểm chứng."),
        ("Compile legacy", "222 đạt; 1 lỗi; 43 chưa thử", "Premia lỗi; thiếu 19 solc versions và tải bổ sung bị lỗi DNS. Không cộng vào số contract tổng."),
        ("Vị trí Notion", "24 header; 67 trong thân hàm", "45 contract chỉ có vị trí trong thân hàm; 3 hỗn hợp; 21 chỉ có header. 48 có ít nhất một vị trí trong thân hàm."),
        ("Category cần review", "6 mẫu; 4 có bằng chứng cụ thể", "Auctus, Dexible, Rico, Dough Finance có kiểm tra kết quả call tại vị trí gán nhãn unchecked_low_level_calls."),
        ("Độ phủ bộ clean", "7 / 9 category", "Thiếu time_manipulation và short_addresses."),
        ("Bằng chứng offline", "20 / 20 hồ sơ replay đạt", "71 trang Notion, 71 PoC, 77 config Etherscan khớp cache; UraniumPair khớp runtime lịch sử đã lưu."),
        ("Chưa thực hiện", "Replay exploit / RPC mới / Slither mới", "Các ghi chú NO_GT là trạng thái hồ sơ cũ, chưa xác minh lại từng vụ."),
        ("Skipped", "187 dòng / 166 vụ", "Nằm ngoài 307 hồ sơ; có dòng không có địa chỉ. Không tính là 187 contract duy nhất."),
    ]
    overview.merge_range("A16:D16", "KẾT QUẢ VÀ GIỚI HẠN KIỂM CHỨNG", wb.add_format({"bold": True, "bg_color": "#D9E2F3"}))
    for rownum, (label, value, note) in enumerate(metrics, 16):
        overview.write(rownum, 0, label, text_fmt)
        overview.merge_range(rownum, 1, rownum, 2, value, text_fmt)
        overview.write(rownum, 3, note, text_fmt)
        overview.set_row(rownum, 42)
    overview.merge_range("A29:D29", "CÁCH ĐỌC WORKBOOK", wb.add_format({"bold": True, "bg_color": "#D9E2F3"}))
    instructions = [
        ("Theo_addr", "Mỗi dòng là một ID mẫu (chain + địa chỉ). 6 target cũ và 6 target thay thế là các dòng riêng, liên kết bằng cột địa chỉ."),
        ("Ho_so_goc", "307 dòng theo hồ sơ gốc. Đọc riêng trạng thái địa chỉ gốc và kết quả hồ sơ sau sửa target để tránh nhầm target cũ là mẫu đạt."),
        ("Vi_tri_Notion", "91 vị trí trong file flatten, dòng 1-based; phân biệt khai báo/tham số với thân hàm."),
        ("Chua_co_GT_41 / Can_review", "Lọc lý do thiếu ground truth và 6 mẫu cần review taxonomy. Không tự đổi nhãn."),
        ("Compile / Bo_qua_187", "272 cặp source/compiler/settings phân biệt và 187 dòng skipped. Hai bảng này không cộng vào 313 địa chỉ mẫu."),
        ("Màu sắc", "Xanh lá: bằng chứng tĩnh/compile đạt. Vàng: cần review hoặc thiếu compiler. Đỏ: target cũ/bản đã vá/compile lỗi. Xanh dương: PoC bổ sung."),
        ("Mốc dữ liệu", "Nguồn là các report đã lưu trong report/reverification_2026-12-05; không có crawl, RPC hoặc exploit mới. Source và nhãn giữ nguyên."),
    ]
    for rownum, (label, note) in enumerate(instructions, 29):
        overview.write(rownum, 0, label, text_fmt)
        overview.merge_range(rownum, 1, rownum, 3, note, text_fmt)
        overview.set_row(rownum, 37)
    overview.freeze_panes(5, 1)
    overview.set_landscape()
    overview.fit_to_pages(1, 0)

    addr_columns = [
        ("chain", "Chain", 9), ("address", "Địa chỉ mẫu", 45), ("project", "Dự án", 24),
        ("origin", "Nguồn nhãn", 27), ("status", "Trạng thái địa chỉ", 40),
        ("why", "Kết luận / lý do chưa đạt", 82), ("category_review", "Review category", 59),
        ("categories", "Category hiện tại", 31), ("granularity", "Loại vị trí nhãn", 27),
        ("clean_lines", "Dòng nhãn clean (1-based)", 24), ("clean_compile", "Compile bộ clean mới", 31),
        ("legacy_compile", "Compile legacy mới", 31), ("compiler", "Phiên bản compiler", 25),
        ("source_address", "Địa chỉ source / implementation / facet", 45),
        ("replacement_address", "Target thay thế cho địa chỉ này", 45),
        ("original_address", "Địa chỉ gốc trước thay target", 45),
        ("manual_confidence", "Confidence nhãn chưa kiểm chứng", 25), ("no_gt_reason", "Nhóm lý do chưa có GT", 42),
        ("incident_date", "Ngày vụ việc", 17), ("poc", "Link PoC", 67), ("notion", "Link Notion", 62),
        ("explorer", "Link explorer source / địa chỉ gốc", 72), ("source_note", "Phạm vi đối chiếu source", 64),
        ("path", "Đường dẫn source từ root", 77), ("historical_block", "Block bằng chứng lịch sử", 25),
        ("compile_error", "Chi tiết compile", 85), ("notes", "Ghi chú bằng chứng", 82), ("id", "ID mẫu", 52),
    ]
    table("Theo_addr", "313 ID MẪU — THEO TỪNG CHAIN VÀ ĐỊA CHỈ", "307 địa chỉ gốc + 6 target thay thế. Đạt bằng chứng tĩnh chưa bao gồm xác minh category toàn bộ hoặc replay exploit.", addr_columns, addresses)
    case_columns = [
        ("chain", "Chain", 9), ("address", "Địa chỉ gốc", 45), ("project", "Dự án", 24),
        ("original_status", "Trạng thái địa chỉ gốc", 40), ("target_address", "Target hiện tại của hồ sơ", 45),
        ("target_changed", "Đã thay target?", 25), ("source_address", "Địa chỉ source / implementation", 45),
        ("status", "Kết quả hồ sơ sau sửa target", 40), ("why", "Lý do / phạm vi xác minh", 82),
        ("category_review", "Review category", 59), ("categories", "Category", 31),
        ("granularity", "Loại vị trí nhãn", 27), ("clean_lines", "Dòng clean", 24),
        ("clean_compile", "Compile target clean", 31), ("legacy_compile", "Compile địa chỉ gốc legacy", 31),
        ("poc", "Link PoC", 67), ("explorer", "Link source target hiện tại", 72), ("id", "ID hồ sơ gốc", 52),
    ]
    table("Ho_so_goc", "307 HỒ SƠ GỐC — KẾT QUẢ SAU SỬA TARGET", "69 hồ sơ có bằng chứng tĩnh sau khi thay đúng target cho 6 trường hợp; 238 hồ sơ còn lại chưa đủ tiêu chí Notion hoặc thuộc diện loại/tách riêng.", case_columns, cases)

    loc_rows = []
    for row in locations:
        record = records[row["name"]]
        chain, address = name_parts(row["name"])
        loc_rows.append({**row, "line": int(row["line"]), "chain": chain, "address": address,
                         "kind_vi": "Khai báo/tham số hàm" if row["kind"] == "function_header" else "Trong thân hàm",
                         "categories": join(record["original_categories"]),
                         "category_review": category_review(row["name"]), "explorer": record["source"], "poc": record["poc"]})
    table("Vi_tri_Notion", "91 VỊ TRÍ NOTION — DÒNG 1-BASED TRONG FILE FLATTEN", "24 vị trí ở khai báo/tham số; 67 trong thân hàm. Chưa khẳng định mọi vị trí là câu lệnh lỗi đã được exploit chứng minh.", [
        ("chain", "Chain", 9), ("address", "Địa chỉ mẫu", 45), ("project", "Dự án", 24),
        ("categories", "Category", 31), ("line", "Dòng flatten", 16), ("kind_vi", "Loại vị trí", 27),
        ("code", "Code tại dòng", 120), ("mapping", "Phương pháp mapping", 33),
        ("category_review", "Review category", 59), ("path", "Path từ smartbugs_format", 77),
        ("explorer", "Link source", 72), ("poc", "Link PoC", 67)], loc_rows)

    no_gt = [r for r in addresses if r["state"] == "NO_GT"]
    assert len(no_gt) == 41
    table("Chua_co_GT_41", "41 CONTRACT CHƯA CÓ GROUND TRUTH XUẤT RA", "Lý do theo ghi chú/nhãn cũ; chưa xác minh mới từng vụ. 23 thiếu source impl/facet, 5 chưa rõ, 4 Vyper, 4 chưa rõ lỗi code phù hợp, 3 rug pull, 2 sai địa chỉ.", [
        ("chain", "Chain", 9), ("address", "Địa chỉ gốc", 45), ("project", "Dự án", 24),
        ("no_gt_reason", "Nhóm lý do", 45), ("why", "Chi tiết hồ sơ hiện có", 125),
        ("categories", "Category cũ", 31), ("explorer", "Link địa chỉ gốc", 72),
        ("poc", "Link PoC", 67), ("notion", "Link Notion", 62)], no_gt)

    category_rows = []
    for row in addresses:
        if row["id"] not in current or "unchecked_low_level_calls" not in row["categories"]:
            continue
        item = review_evidence.get(row["id"])
        context = join(f"{c['line']}: {c['code']}" for c in item["return_value_handling"]) if item else "Chưa kết luận riêng; cần review theo root cause và chính sách taxonomy của nhóm."
        category_rows.append({**row, "evidence": context,
                              "action": "Review theo root cause; Call/Delegatecall hoặc Arbitrary call không tự chứng minh unchecked return value."})
    assert len(category_rows) == 6
    table("Can_review", "6 MẪU CẦN REVIEW CATEGORY", "4 mẫu có bằng chứng return-value được kiểm tra tại vị trí gán nhãn; 2 mẫu còn lại cùng nhóm cần review. Không tự đổi nhãn trong lần xuất workbook.", [
        ("chain", "Chain", 9), ("address", "Địa chỉ mẫu", 45), ("project", "Dự án", 24),
        ("category_review", "Trạng thái review", 59), ("categories", "Category hiện tại", 31),
        ("clean_lines", "Dòng nhãn", 24), ("evidence", "Bằng chứng tại source", 120),
        ("action", "Việc cần làm", 90), ("explorer", "Link source", 72), ("poc", "Link PoC", 67)], category_rows)

    skip_rows = [{**r, "date": date_string(r["date"])} for r in skipped]
    table("Bo_qua_187", "187 DÒNG SKIPPED — NGOÀI 307 HỒ SƠ ĐÃ THU THẬP", "Tương ứng 166 vụ, không phải 187 contract duy nhất. Một số dòng thiếu địa chỉ; không gộp bảng này vào tổng địa chỉ mẫu.", [
        ("chain", "Chain", 10), ("address", "Địa chỉ (có thể trống)", 45), ("project", "Dự án", 27),
        ("date", "Ngày", 17), ("vuln_type", "Category dự kiến", 31), ("reason", "Lý do bỏ qua", 110),
        ("source", "Nguồn hồ sơ", 25), ("poc_url", "PoC URL", 67), ("notion_url", "Notion URL", 62)], skip_rows)

    compiled = []
    for row in compile_rows:
        chain, address = name_parts(row["name"])
        result = "Chưa thử: thiếu solc " + row["pragma"] if not row["solc_binary_sha256"] else "Đạt" if row["solc_ok"] == "1" else "Lỗi compile"
        compiled.append({**row, "duration_seconds": float(row["duration_seconds"]), "chain": chain, "address": address,
                         "project": by_id[row["name"]]["project"], "result": result})
    table("Compile", "272 CẶP SOURCE / COMPILER / SETTINGS PHÂN BIỆT", "71 mẫu clean và 266 mẫu legacy có phần giao nhau; kết quả trùng source/settings được dùng chung. Clean 71 đạt; legacy 222 đạt, Premia lỗi, 43 chưa thử.", [
        ("chain", "Chain", 9), ("address", "Địa chỉ mẫu", 45), ("project", "Dự án", 24),
        ("scopes", "Bộ dữ liệu", 27), ("result", "Kết quả", 35), ("pragma", "Solc version", 18),
        ("compiler_flags", "Compiler flags", 65), ("solc_error", "Lỗi / hạn chế môi trường", 110),
        ("path", "Path từ smartbugs_format", 77), ("source_sha256", "SHA256 source", 69),
        ("solc_binary_sha256", "SHA256 compiler", 69), ("duration_seconds", "Thời gian (giây)", 21)], compiled)
    wb.close()
    print(json.dumps({"workbook": str(DEST), "sheets": 8, "address_rows": len(addresses),
                      "original_case_rows": len(cases), "address_status_counts": dict(addr_counts),
                      "original_case_status_counts": dict(case_counts),
                      "source_review_finished_at_utc": summary["finished_at_utc"],
                      "generated_at_utc": datetime.now(timezone.utc).isoformat()}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
