# Script đang dùng

27 script, toàn bộ chỉ dùng stdlib trừ phần compile (cần `solc-select`).
**Không script nào gọi mạng** trừ `crawl.py` và hai script capture (ghi rõ bên dưới).

Chạy từ gốc repo (`DeFiHackLabs-dataset/`), không phải từ trong thư mục này.

## Thu thập dữ liệu

| Script | Việc | Mạng |
|---|---|---|
| `crawl.py` | Pipeline chính: gộp Notion + README repo, suy ra địa chỉ, tải source Etherscan | **Có** |
| `capture_expansion_evidence.py` | Thu bằng chứng công khai đã tải cho mọi package | **Có** |
| `capture_historical_bindings.py` | Thu bằng chứng JSON-RPC lịch sử cho target gián tiếp (chỉ đọc) | **Có** |

> `crawl.py` cần biến môi trường `ETHERSCAN_API_KEY`. **Không commit key.**

## Dựng dataset và ground truth

| Script | Việc |
|---|---|
| `build_dataset_v2.py` | Builder chính: dựng/kiểm dataset có phiên bản + các view GT đề xuất |
| `build_smartbugs_gt.py` | Xuất GT định dạng SmartBugs-curated, có flatten |
| `build_review_bundles.py` | Tạo package SmartBugs mang đi được từ workbook địa chỉ đã rà |
| `build_round2_gt_report.py` | Dựng báo cáo lượt rà thứ hai (không compile, không RPC, không duyệt) |
| `build_manual_gt_review.py` | Đóng gói 265 quyết định rà tĩnh, không tự phán quyết |
| `build_notion_taxonomy_proposal.py` | Rà taxonomy Notion 265 vụ, tách riêng GT đề xuất |
| `build_semantic_proposal.py` | Xuất đề xuất đã rà, không sửa final/snapshot/source |
| `build_expansion_review.py` | Dựng kho bằng chứng + đề xuất đã rà tay từ input đã khóa |
| `promote_final.py` | Thêm 1 contract đã rà và compile vào `final.json`, không đổi snapshot |

Mỗi builder có cờ `--check`: dựng lại rồi so từng byte với bản đã lưu.
**Chạy `--check` trước và sau mọi thay đổi.**

## Kiểm tra và xác minh

| Script | Việc |
|---|---|
| `audit_evidence_chain.py` | Rà offline chuỗi Notion → PoC → source đã verify → vị trí, cho 265 vụ |
| `audit_dataset.py` | Kiểm toàn diện: toàn vẹn, dòng nhãn, nhãn tay, GT, compile |
| `check_review_bundles.py` | Kiểm link source, path, nhãn đã copy, workbook, cô lập source final |
| `bundle_runtime.py` | Kiểm package mang đi được; tuỳ chọn compile đúng file source của nó |
| `validate_historical_bindings.py` | Xác minh offline bằng chứng quan hệ địa chỉ lịch sử |
| `validate_proposal_binding.py` | Kiểm địa chỉ PoC tĩnh và phản hồi archive legacy |
| `verify_excluded_external.py` | Đối chiếu 20 mẫu bị loại với PoC, archive/RPC công khai |
| `solidity_locations.py` | Tìm vị trí trong source + selector ABI, không cần compiler hay mạng |

## Compile

| Script | Việc |
|---|---|
| `check_compile.py` | Compile file flatten bằng `solc` đúng phiên bản (+ slither nếu có) |
| `check_notion_compile.py` | Chỉ compile phần Notion đã clean, dùng setting Etherscan đã lưu |

> Cần `solc-select`. Máy ít RAM nên chạy `-j 2`.

## Chấm điểm

| Script | Việc |
|---|---|
| `evaluate_function.py` | Chấm theo **hàm** (`function_range`) thay vì theo dòng |
| `evaluate_identity_safe.py` | Chạy evaluator SmartBugs qua adapter định danh không mất mát |
| `evaluation_identity.py` | Giữ tên source gốc, khớp bản ghi theo chain/address |

> `evaluation_identity.py` **từ chối** khớp theo basename mơ hồ — tránh chấm sai
> khi hai contract khác chain trùng tên file.

## Khôi phục

| Script | Việc |
|---|---|
| `clean_notion_marked.py` | Dựng lại bộ 72 ứng viên gốc kèm hiệu chỉnh ngoài đã rà |
| `restore_notion_marked.py` | Áp hiệu chỉnh theo từng mẫu lên snapshot nghiêm ngặt |

## Lưu ý

- Dữ liệu trong `../single_contract/` và `../multi_contract/` là **bản sao đã
  sắp xếp lại**. Các script trên đọc layout gốc (`dataset_bundles_2026-12-05/`,
  `dataset_v2/`, 9 thư mục loại ở gốc repo), không đọc `dataset/`.
- Baseline bị khóa hash. Sửa file trong `02_.../manifest.json`,
  `02_.../provenance.json`, `labels/expansion_review_2026-12-06.json`,
  `report/manual_gt_2026-12-09/decisions.json` và `review.json` sẽ làm builder
  dừng — đó là cơ chế bảo vệ, không phải lỗi.
