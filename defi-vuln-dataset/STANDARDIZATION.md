# Từ bản đóng gói ban đầu đến catalog 0.1.0

Mốc so sánh là commit `d620508` của repo phát hành. Cây source, 6 JSON nhãn
và CSV lịch sử vẫn giữ nguyên. Các số liệu dưới đây dùng ID mẫu làm đơn vị,
trừ khi có ghi khác. Không có thay đổi phán quyết GT.

| Chỉ số | Bản đầu | Bản chuẩn hóa |
|---|---|---|
| ID mẫu | 265 | 265, gắn với 243 nhóm case tạm thời |
| Tra cứu | index 23 cột | bảng gốc 35 cột, [bảng mở rộng 62 cột](metadata/contracts_enriched.csv) và JSON có schema, trỏ đến 6 bộ nhãn |
| URL Notion | 194 ID, 184 URL riêng | 200 ID, 189 URL riêng |
| Phạm vi | README đếm 239 single, 26 multi theo thư mục | 153 single, 26 multi, 86 chưa rõ theo hồ sơ |
| Source gốc | README ghi 4.895, Git lưu 3.758 file | 3.843 file trong 265 gói, gồm 85 file khôi phục |
| Compile | 264 đạt | 264 file gộp đạt, 265 ID build được khi tính cả dạng nhiều file |
| Phân loại | 164 ID có mã, 101 chưa có | giữ nguyên, 16 trong 18 mã có mặt ở category catalog |
| Baseline / rà tĩnh / bộ 05 | 33 / 114 / 110 | giữ nguyên, có bảng giao nhau |
| Vị trí bộ 05 | 215 | 44 mapping Notion và 171 đề xuất, gồm 8 vị trí chỉ cung cấp ngữ cảnh |
| Xác nhận chính thức | 0 | 0 |

## Cách đọc số liệu

1. [Catalog](ground_truth/canonical.json) nối ID với file gắn nhãn, hash,
   bằng chứng, báo cáo compile và tham chiếu nhãn. Dùng [bảng tra cứu](metadata/contracts.csv)
   để lọc. Có 251 hash file gắn nhãn riêng và 240 nhóm liên thông theo case hoặc hash.
   Đã có [bản chia thử nghiệm](splits/README.md) theo 231 nhóm mở rộng, chờ rà soát.
2. [Bảng độ phủ](metadata/coverage.csv) chia mỗi ID vào đúng một hàng theo thứ tự
   dưới đây. Các cột baseline, có URL và compile là thuộc tính của từng hàng.
   Lệnh `python3 -B tools/review.py --check` kiểm tra lại bảng từ catalog.
3. [Bảng việc cần rà](metadata/review_queue.csv) chỉ theo dõi 9 bất đồng và
   86 ID chưa rõ phạm vi, trong đó có 34 ID cần rà lại sau compile. Xem
   [báo cáo duyệt](RELEASE_REVIEW.md) để biết điều kiện còn thiếu.

| Nhóm | ID | Single | Multi | Chưa rõ | Thuộc bộ 33 |
|---|---:|---:|---:|---:|---:|
| Bộ 05 khớp category catalog | 101 | 101 | 0 | 0 | 21 |
| Bộ 05 lệch category catalog | 9 | 9 | 0 | 0 | 6 |
| Có trong 01, thiếu trong 05 | 4 | 2 | 0 | 2 | 1 |
| Có category, ngoài 01 | 50 | 41 | 9 | 0 | 5 |
| Chưa có category | 101 | 0 | 17 | 84 | 0 |
| **Tổng** | **265** | **153** | **26** | **86** | **33** |

Hai hàng cùng có 101 ID là hai tập tách biệt. Việc khớp category chỉ thể hiện
hai nguồn dùng cùng mã. Độ đúng của vị trí và phán quyết GT cần đánh giá riêng.
