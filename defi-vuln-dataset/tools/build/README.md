# Script đã dựng ra cây dữ liệu này

Sáu script chạy theo thứ tự, đọc từ repo nguồn `DeFiHackLabs-dataset/`:

| Thứ tự | Script | Việc |
|---:|---|---|
| 1 | `collect.py` | Gom metadata 265 contract: ngày, loại lỗi, scope, hash, compiler, PoC, Notion |
| 2 | `build_tree.py` | Dựng `single_contract/` và `multi_contract/` theo loại + ngày |
| 3 | `fix_source.py` | Copy source gốc Etherscan đệ quy (giữ cây import) + tách `compiler.json` |
| 4 | `fix_multi.py` | Gom contract gắn cờ vào `target/`, viết `related/README.md` |
| 5 | `build_labels.py` | Xuất 6 file nhãn theo mức xác minh |
| 6 | `build_csv.py` | Xuất 8 bảng CSV |

## Lưu ý

Các script này **không chạy lại được từ thư mục hiện tại**: chúng dùng đường dẫn
tuyệt đối tới repo nguồn và tới thư mục tạm của phiên làm việc. Chúng được giữ
lại để **ghi lại cách cây này được tạo ra**, không phải để chạy ngay.

Muốn dựng lại: sửa biến `REPO` ở đầu mỗi script trỏ về bản `DeFiHackLabs-dataset/`
của bạn, và thay đường dẫn `/tmp/.../scratchpad/build/` thành một thư mục tạm
bất kỳ.

Nguồn dữ liệu mà chúng đọc:

- `report/manual_gt_round2_2026-12-09/cases_265.csv` — 265 quyết định rà tĩnh
- `report/manual_gt_round2_2026-12-09/ready_function_gt.json` — 114 nhãn cấp hàm
- `dataset_v2/dataset.json` — case, finding, contract, evidence
- `dataset_v2/views/statement_proposed.smartbugs.json` — nhãn cấp câu lệnh
- `dataset_bundles_2026-12-05/01_verified/final.json` — 33 mẫu khóa hash
- `dataset_bundles_2026-12-05/0{2,3}_*/ground_truth_*.json` — nhãn chưa kiểm chứng
- `summary.csv` — ngày xảy ra vụ, compiler, PoC, Notion
- 8 thư mục loại ở gốc repo nguồn — source gốc Etherscan

## Làm giàu cấu hình compiler (2026-12-11)

| Script | Việc |
|---|---|
| `enrich_compiler_settings.py` | Đọc `config.json` gốc của Etherscan, lấy settings standard-JSON *lồng trong* `SourceCode` và ghi `viaIR`, `settings_optimizer_enabled/runs`, `settings_evm_version` vào `compiler.json` của từng mẫu. Cập nhật 259 mẫu, 19 mẫu có `viaIR = true`. |
| `fill_missing_compilers.py` | Điền `CompilerVersion` và flag cho 6 mẫu không có `config.json` gốc, lấy từ `dataset_bundles_2026-12-05/*/prior_compile_report.csv`; ghi `settings_source = bundle_prior_compile_receipt` để nguồn vẫn truy được. |

Cả hai dùng đường dẫn tuyệt đối tới repo nguồn nên **không chạy lại được ngay** — giữ lại để ghi
cách `compiler.json` được tạo. Muốn kiểm compile thì dùng `tools/compile_check.py`.
