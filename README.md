# DeFi Vulnerability Dataset

Bộ smart contract Solidity từ các vụ hack DeFi thực tế, kèm loại lỗi, vị trí lỗi và hồ sơ bằng chứng. Dữ liệu được tổng hợp từ source đã verify trên Etherscan, trang Notion *DeFi Hacks Analysis* và PoC của [DeFiHackLabs](https://github.com/SunWeb3Sec/DeFiHackLabs).

> **Bản nháp 0.1.0.** Nhãn là đề xuất từ rà tĩnh, có dùng AI. Chưa có nhãn nào được người duyệt độc lập hoặc xác nhận chính thức. Chưa chạy lại exploit.

**Bắt đầu tại [`defi-vuln-dataset/`](defi-vuln-dataset/README.md).** Các thư mục còn lại chủ yếu lưu dữ liệu gốc và bằng chứng.

## Số liệu

| | Số contract |
|---|---:|
| Tổng số mẫu, thuộc 243 nhóm vụ tạm thời | **265** |
| Có source và build được ít nhất một dạng | 265 |
| Đã phân loại lỗi | 164 |
| Đủ bằng chứng tĩnh | **114** |
| Có nhãn cấp dòng lệnh, 215 vị trí | **110** |
| Không còn bất đồng về loại lỗi | **101** |
| Chưa đủ bằng chứng | 151 |
| Xác nhận chính thức | **0** |

Các nhóm giao nhau nên không cộng lại.

| Loại lỗi | Tổng | Đủ bằng chứng tĩnh |
|---|---:|---:|
| access_control | 51 | 35 |
| reentrancy | 24 | 15 |
| arbitrary_call | 17 | 9 |
| miscalculation | 15 | 13 |
| business_logic_flaw | 14 | 11 |
| under_overflow | 10 | 7 |
| insufficient_validation | 8 | 7 |
| bad_randomness | 6 | 5 |
| slippage | 5 | 3 |
| price_manipulation | 3 | 3 |
| sandwich | 3 | 2 |
| rounding | 3 | 3 |
| precision | 2 | 0 |
| dos | 1 | 1 |
| math | 1 | 0 |
| misconfiguration | 1 | 0 |
| Chưa phân loại | 101 | 0 |

## Nên dùng file nào

| Mục đích | File |
|---|---|
| Tra cứu 265 mẫu | [`contracts_enriched.csv`](defi-vuln-dataset/metadata/contracts_enriched.csv) |
| Thử nghiệm phát hiện vị trí lỗi | [`05_eval_statement_smartbugs.json`](defi-vuln-dataset/labels/05_eval_statement_smartbugs.json), 110 mẫu |
| Thử nghiệm theo loại lỗi | File trên, bỏ 9 mẫu trong [`category_review.csv`](defi-vuln-dataset/metadata/category_review.csv) |
| Xem 114 mẫu đủ bằng chứng tĩnh | [`01_verified_static.json`](defi-vuln-dataset/labels/01_verified_static.json) |
| Xem các mẫu còn thiếu gì | [`04_insufficient_evidence.json`](defi-vuln-dataset/labels/04_insufficient_evidence.json) |

Số dòng tính từ 1 theo file trong thư mục `labeled/`. Vị trí không có nhãn nghĩa là **chưa biết**, không phải an toàn.

## Kiểm tra dữ liệu

Cần Python 3.10 trở lên.

```sh
cd defi-vuln-dataset
python3 -m pip install -r tools/requirements-release.txt
python3 -B tools/review.py --check
python3 -B tools/splits.py --check
python3 -B -m unittest discover -s tests
```

## Cấu trúc

| Đường dẫn | Nội dung |
|---|---|
| `defi-vuln-dataset/` | **Bản dataset hiện tại**: source, nhãn, metadata, bản chia thử nghiệm |
| `dataset_v2/`, `report/` | Mô hình dữ liệu và hồ sơ bằng chứng |
| `dataset_bundles_2026-12-05/` | Các gói đầu vào đã khóa hash |
| `access_control/`, `reentrancy/`, `arithmetic/`… | Source thu thập ban đầu |
| `smartbugs_format/`, `vulnerabilities_*.json` | Các bộ nhãn cũ, giữ để đối chiếu |
| `crawl.py`, `_tools/`, `tests/` | Pipeline và kiểm tra |

## Giới hạn

- **Người duyệt:** hồ sơ vòng một ghi reviewer là Codex. Vòng hai do cùng reviewer thực hiện, nên không phải duyệt độc lập.
- **Phiên bản source:** 96/114 mẫu mới khớp địa chỉ trực tiếp giữa PoC và source, chưa chứng minh bytecode lúc bị hack giống hệt.
- **Vụ nhiều contract:** 26 mẫu thuộc 20 vụ còn thiếu source của contract liên quan.
- **Phân loại:** hệ thống 18 loại không tương thích trực tiếp với DASP.
- **Dữ liệu bị bỏ qua:** 187 dòng, trong đó 108 dòng là contract chỉ có bytecode. Xem [`skipped.csv`](skipped.csv).

Xem thêm [báo cáo rà soát](defi-vuln-dataset/RELEASE_REVIEW.md), [cách trích dẫn](defi-vuln-dataset/CITATION.md) và [README cũ](README_HISTORY.md).

## License

| Phần | License |
|---|---|
| Code tự viết | [MIT](LICENSES/MIT.txt) |
| Nhãn, metadata và tài liệu tự tạo | [CC BY 4.0](LICENSES/CC-BY-4.0.txt) |
| Source contract, PoC, nội dung Notion | **Theo chủ sở hữu gốc**, repo này không cấp phép lại |

Một số contract ghi `UNLICENSED` hoặc không khai báo license. Hãy kiểm tra từng file trước khi dùng lại. Chi tiết ở [LICENSE](LICENSE) và [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).
