# Tiếp tục trên máy khác

Cập nhật 24/12/2026. Nhánh `handoff/2026-12-24` gộp trạng thái mới nhất của dự án. Khi tài liệu cũ nói khác, dùng file này.

## Cài đặt

```sh
git clone -b handoff/2026-12-24 https://github.com/phuclam1908/DeFiHackLabs-dataset.git
cd DeFiHackLabs-dataset
python3 -m pip install -r defi-vuln-dataset/tools/requirements-release.txt
```

Cần Python 3.10 trở lên. Muốn compile lại thì cài thêm `solc-select` và 53 phiên bản solc có trong cột `compiler` của `defi-vuln-dataset/metadata/contracts_enriched.csv`. Slither và forge chỉ cần khi phân tích tool hoặc replay exploit.

## Kiểm tra sau khi clone

```sh
for f in $(grep -lE -- '--check' _tools/*.py); do python3 -B "$f" --check > /dev/null && echo "OK $f" || echo "FAIL $f"; done
python3 -B -m unittest discover -s tests
python3 -B report/expansion_2026-12-06/verify_expansion_audit.py
cd defi-vuln-dataset
python3 -B tools/review.py --check
python3 -B tools/splits.py --check
python3 -B tools/package_preview.py --write
python3 -B tools/package_preview.py --check
python3 -B -m unittest discover -s tests
```

## Nhánh này gồm gì

- `main` mới nhất, gồm `defi-vuln-dataset/` bản nháp 0.1.0 và MIT License.
- README mới, ghi chú nội dung bên thứ ba và README cũ ở `README_HISTORY.md`.
- Bản ghi trạng thái ngày 11/12 trong `RESUME.md`.
- Kết quả rà mở rộng trong `report/expansion_2026-12-06/`: 110 mẫu đề xuất và 32 bằng chứng archive RPC. **Chưa được duyệt và chưa tính vào các số liệu chính.**
- Ba công cụ `audit_coverage.py`, `label_context.py`, `validate.py` trong `_tools/`. `validate.py` cần thư mục `_cache/`.

## Trạng thái

| | Số mẫu |
|---|---:|
| Tổng | 265 |
| Đủ bằng chứng tĩnh | 114 |
| Có nhãn cấp dòng lệnh | 110 (215 vị trí) |
| Không bất đồng về loại lỗi | 101 |
| Chưa đủ bằng chứng | 151 |
| Xác nhận chính thức | 0 |

## Việc tiếp theo

1. Đối chiếu 110 mẫu đề xuất mở rộng với hồ sơ hiện tại. 44 mẫu đã nằm trong nhóm 114, 66 mẫu thuộc nhóm 151. Bắt đầu từ 11 mẫu vướng phiên bản lịch sử và 22 mẫu từng vướng compile.
2. Tìm người duyệt độc lập cho 101 mẫu. Biên nhận ghi vào `dataset_v2/review_decisions.json`.
3. Phân xử 9 mẫu bất đồng loại lỗi: `defi-vuln-dataset/metadata/category_review.csv`.
4. Chốt taxonomy. Đề xuất giữ 18 loại và thêm cột ánh xạ sang DASP.
5. Rà quyền phân phối: 220 file ghi `UNLICENSED` hoặc tương tự, 276 file không khai báo.
6. Đưa workflow từ `defi-vuln-dataset/.github/` ra gốc repo nếu muốn CI chạy.

## Lưu ý

- PR #4 và #5 vẫn đang mở trên GitHub dù nội dung đã có trong `main`. Tài liệu cũ ghi "đã merge" là chưa chính xác.
- `RESUME.md` và một số file JSON là đầu vào có khóa hash. Sửa xong phải chạy lại toàn bộ lệnh `--check`.
- Không đổi tên `dataset_bundles_2026-12-05/02_ai_labels_need_verification` và không xóa các thư mục loại lỗi ở gốc. Các builder phụ thuộc vào chúng.
- 2/114 mẫu chưa rõ phạm vi: Thunder Brawl và Gangsterfinance.

## Không có trong repo

- API key Etherscan: đặt qua biến môi trường `ETHERSCAN_API_KEY`, không commit.
- `_cache/`: dữ liệu tải về của crawler, khoảng 73 MB. Không cần cho các lệnh kiểm tra ở trên. Chép sang nếu muốn crawl lại mà không tải từ đầu.
