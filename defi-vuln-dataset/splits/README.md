# Bản chia thử nghiệm 0.1.0

Bản chia bao phủ cả 265 ID. Trạng thái `draft_pending_family_and_case_review`
giữ nguyên cho tới khi rà xong danh tính sự cố và các nhóm source liên quan
theo policy của repo bằng chứng. Mọi mức duyệt nhãn được giữ nguyên.

| Tập | ID | Nhóm liên quan | Nhóm case | Hash file gộp riêng |
|---|---:|---:|---:|---:|
| [Train](train.txt) | 212 | 185 | 195 | 199 |
| [Validation](validation.txt) | 27 | 23 | 23 | 26 |
| [Test](test.txt) | 26 | 23 | 25 | 26 |
| **Tổng** | **265** | **231** | **243** | **251** |

Mỗi file TXT gồm một `sample_id` trên mỗi dòng. [assignments.csv](assignments.csv)
nối ID với `partition` và `family_id`. Khi lọc một tập con, giữ nguyên partition
theo ID. Tỷ lệ trong tập con có thể khác 80/10/10. Nhãn vắng vẫn có trạng thái
chưa biết. Tập test là danh sách công khai trong repo và chưa được giữ kín.

## Cách tạo

1. Xét toàn bộ 34.980 cặp ID. Ghép khi trùng case, nhóm cũ, SHA-256 của
   file gộp hoặc cả cây source, tên dự án, URL Notion hay địa chỉ. So địa chỉ
   giữa cả hai cột target và source, kể cả khác chain. Bỏ giá trị trống.
   Việc gộp bảo thủ có thể giữ hai sự cố độc lập trong cùng một tập.
2. Với file gộp, bỏ dòng trắng và gom khoảng trắng trong từng dòng. Lấy tập
   cửa sổ 5 dòng liên tiếp, băm BLAKE2b 128 bit. File ngắn dùng một cửa sổ.
   Ghép khi số cửa sổ chung chia cho số cửa sổ trong hợp đạt ít nhất 65%.
   Ngưỡng thử nghiệm này giữ cùng tập cả hai cặp tương đồng 70–80% bị tách
   ở lượt thử ngưỡng 80%. Đây là so sánh văn bản, có thể bị ảnh hưởng bởi
   thư viện chung và có thể bỏ sót phiên bản đã đổi tên hoặc sắp xếp lại.
3. [related_pairs.csv](related_pairs.csv) ghi 63 cặp có quan hệ trực tiếp,
   gồm 11 cặp có hash khác nhưng đạt ngưỡng. Các lý do có thể giao nhau.
   Cột `shared` và `union` cho phép kiểm tra tỷ lệ trước làm tròn. Ghép bắc cầu
   thành 231 nhóm. `family_id` là SHA-256 của dãy ID sắp tăng, nối bằng LF.
4. Chọn tỷ lệ thử nghiệm 80/10/10, phân bổ phần dư lớn nhất, ưu tiên validation
   nếu hòa với test. Xếp nhóm lớn trước, phá hòa bằng SHA-256 của seed nối với
   mã nhóm. Chọn tập còn dư tỷ lệ chỗ trống cao nhất và chứa được cả nhóm.
   Nếu không xếp được thì dừng, không tách nhóm. Cách này không phân tầng theo
   category, năm hoặc chain. Xem [phân bố thực tế](summary.json).

## Kiểm tra

Chạy từ thư mục gốc sau khi cài phụ thuộc của repo.

```sh
python3 -B tools/review.py --check
python3 -B tools/splits.py --check
python3 -B -m unittest discover -s tests
```

Lệnh đầu xác minh metadata và source. Lệnh tiếp theo tái tạo bản chia trong bộ
nhớ, đối chiếu từng byte và [manifest](manifest.json). Test bổ sung so trực tiếp
cửa sổ văn bản giữa các tập. Dùng `--write` thay `--check` ở lệnh thứ hai khi
cập nhật có chủ đích. Mọi thay đổi danh sách ID cần được ghi nhận theo phiên bản.
