# Báo cáo rà soát bản nháp 0.1.0

**Chưa duyệt phát hành toàn bộ.** Lần đối chiếu này dùng hồ sơ đã lưu và file
trong repo. Chưa có xác nhận độc lập. Cả 33 ID baseline được giữ nguyên.

## 95 ID cần xem lại trong ba nhóm đang xét

[Danh sách](metadata/review_queue.csv) gồm 9 ID bất đồng category và 86 ID
chưa rõ phạm vi logic. 34 ID cần xét lại sau compile nằm trong nhóm 86.
Danh sách này chỉ bao phủ ba câu hỏi trên. Các mẫu ngoài danh sách vẫn cần
được duyệt theo chính sách GT.

### Category

Ở cả [9 ID](metadata/category_review.csv), bộ 05 khớp danh mục của bảng
`dataset_v2/findings.csv`, còn bộ 01 khớp kết quả rà vòng hai. Đây là hai
dòng dữ liệu có nguồn gốc riêng. Không coi các bản sao là phiếu độc lập.

Cả 9 ID có cùng category ở vòng một, vòng hai và bộ 01. Bảng metadata dùng
mã này và ghi `reviewed_override`. Cả hai vòng do cùng người thực hiện.
Cột `metadata_decision` thể hiện quyết định tra cứu, cột `scoring_status`
giữ riêng trạng thái duyệt để chấm. Tạm gác 9 ID khi tính điểm theo loại
đến khi có người duyệt độc lập. Nếu áp dụng lựa chọn này thì còn 101/110 ID
để so sánh thử nghiệm. Không thay đổi file 05. Người duyệt cần ghi mã đã chọn,
căn cứ, hash tài liệu, thời điểm và danh tính trong hồ sơ quyết định ở repo gốc.

### Kết quả compile và phần còn thiếu

42 ID chuyển từ chưa có receipt đạt sang có báo cáo compile đạt. 34 ID từng
bị chặn chính bởi compile. Tám ID còn lại có lý do chính khác, gồm 6 ID cần
đối chiếu lịch sử và 2 ID thiếu thành phần.

| Nhóm vấn đề còn lưu sau khi bỏ cờ thiếu compile ở 34 ID | ID |
|---|---:|
| Chỉ còn yêu cầu xác minh nhận định về source | 18 |
| Thêm thiếu Notion | 11 |
| Thêm thiếu Notion và đối chiếu lịch sử | 1 |
| Thêm thiếu vị trí rõ ràng trong Notion | 3 |
| Thêm thiếu liên kết PoC trên Notion | 1 |

Cả 34 vẫn còn `unresolved_source_claim`. Các hàng trên loại trừ nhau.
[Bảng tổng hợp](metadata/review_summary.json) đếm từng cờ nên có giao nhau.
Đã chạy lại 265 file gộp, báo cáo khớp từng byte với bản lưu. Premia chỉ đạt
khi dùng gói implementation. Giữ nguyên trạng thái của file gộp để bảo toàn lịch sử.

### Phạm vi logic

| Công việc theo hồ sơ hiện hữu | ID |
|---|---:|
| Bổ sung căn cứ về phạm vi logic | 46 |
| Xác nhận đúng đối tượng của hồ sơ | 25 |
| Phân biệt đối tượng phụ hoặc trùng trong cùng case | 13 |
| Xem xét ranh giới với sự cố ngoài chuỗi hoặc khóa đặc quyền | 2 |

Cần ghi căn cứ cho từng quyết định trước khi đổi phạm vi. Hai ID đã qua rà tĩnh
nhưng chưa rõ phạm vi vẫn giữ cả hai trạng thái.

## Kiểm kê gói source

[Bảng kiểm kê](metadata/source_inventory.csv) đếm 3.843 file ở 265 gói
`source/`. Tổng số khai báo trong CSV cũ là 3.504. Có 236 ID khớp số file,
29 ID có thêm thư mục implementation và số file khác khai báo. Cả 265 ID có file riêng trong `labeled/`.

Có 3.608 file chứa chuỗi `SPDX-License-Identifier:`. Còn 235 file thuộc 55
gói thiếu dấu hiệu này. Các trường license lấy nguyên từ metadata compiler.
[Kiểm kê theo file](metadata/license_inventory.csv) bao gồm cả 265 file gộp.
Có 41 file gộp thiếu dấu hiệu SPDX. Trong 4.108 file, 220 có chuỗi
UNLICENSED, NONE hoặc NOASSERTION khi bỏ qua hoa thường. Giữ nguyên chuỗi gốc,
phân biệt Unlicense và UNLICENSED. Đây là kiểm kê chuỗi ký tự. Chưa có quyết định về quyền phân phối cho bất kỳ gói nào.

### Đối chiếu theo gói

[Bảng 265 gói](metadata/license_packages.csv) so sánh khai báo từng file gốc
với file gộp bằng tập chuỗi nguyên văn. Có 110 gói chứa nhiều khai báo khác
nhau và 110 gói có tập khai báo khác file gộp. Các cờ có thể giao nhau.
Có 55 gói chứa file thiếu marker và 40 gói có ít nhất một khai báo cần làm rõ
như UNLICENSED. 99 gói còn lại vẫn cần kiểm tra điều khoản và ghi công.

Trong 276 file thiếu marker, 16 file có văn bản gần với thông báo giấy phép
(6 Apache, 7 GPL và 3 MIT). Có 4 file ghi công, 4 file chỉ nhắc đến MIT,
3 file viết `Licence` trong marker và 249 file không khớp mẫu văn bản đã kiểm.
Các con số đếm file theo đường dẫn nên có thể chứa nhiều bản của cùng nội dung.
Không tự gắn license hay sửa source dựa trên các dấu hiệu này.

## Trước khi phát hành

- [x] Dựng [bản chia thử nghiệm](splits/README.md), kiểm tra đủ ID và tính độc lập theo tiêu chí đã ghi.
- [ ] Rà danh tính sự cố và các nhóm gần trùng trước khi công bố bản chia chính thức.
- [x] Đối chiếu ID, hash, nguồn nhãn, phạm vi và kết quả compile đã lưu.
- [x] Tách các bất đồng và các việc còn thiếu theo ID.
- [ ] Duyệt quyền phân phối, yêu cầu ghi công từng nguồn, nhãn, tài liệu và script.
      Không áp giấy phép chung cho toàn bộ nội dung khi chưa có căn cứ.
- [ ] Chốt phạm vi bản công khai và kiểm tra dữ liệu nhạy cảm của từng tệp dự kiến phát hành.
- [ ] Đối với bản GT chính thức, hoàn tất các cổng của repo gốc và receipt độc lập.
- [x] Ghi phiên bản nháp, cách trích dẫn và nội dung cần có khi báo sai lệch.
- [x] Kiểm thử ZIP xem trước chỉ chứa tài liệu và số liệu tổng hợp.
- [ ] Chốt tác giả, kênh liên hệ và URL chính thức sau khi được phép phát hành.
- [ ] Kiểm thử gói phát hành đầy đủ sau khi chốt quyền phân phối.

Chạy kiểm tra theo [hướng dẫn tái tạo](metadata/README.md). Bảng sinh tự động
sẽ bị ghi lại khi cập nhật. Lưu quyết định đã duyệt ở repo bằng chứng.
