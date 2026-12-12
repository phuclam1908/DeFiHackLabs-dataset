# DeFi Incident Dataset

**0.1.0-draft · 12 December 2026 · Aggregate preview**

This draft describes 265 Solidity sample IDs from eight chains. They form 243
provisional case groups. Some IDs share the same source. The preview contains
aggregate statistics only. No label has passed independent confirmation.
A missing label means unknown. The draft cannot establish absolute recall or
represent the prevalence of incidents across DeFi.

## Phạm vi

Mỗi ID đại diện cho một mẫu trong bộ sưu tập. Cùng sự cố có thể liên quan đến
nhiều ID, và cùng nội dung source có thể xuất hiện ở nhiều địa chỉ. Ngày ghi
trong hồ sơ trải từ 19/07/2017 đến 18/11/2026. Các nhóm sự cố vẫn đang chờ
đối chiếu. Không dùng số ID làm số vụ độc lập.

| Đại lượng | Số lượng |
|---|---:|
| ID mẫu | 265 |
| Nhóm sự cố tạm thời | 243 |
| Hash file gộp khác nhau | 251 |
| Gói mã nguồn | 265 |
| File trong các gói mã nguồn | 3.843 |
| ID có liên kết PoC trong index | 265 |
| ID có trang Notion trong bản lưu | 200 |
| URL Notion khác nhau | 189 |

Nguồn hồ sơ gồm DeFiHackLabs, bộ phân tích DeFi trên Notion và mã nguồn
từ các dịch vụ xác minh hợp đồng. Liên kết có trong hồ sơ không đảm bảo
nội dung còn truy cập được. Việc thu thập phụ thuộc vào các vụ đã được
công bố và khả năng lấy mã nguồn. Ethereum và BSC chiếm 217/265 ID.

## Cách đọc nhãn

- Cả 265 ID có mã phân loại kế thừa chưa xác minh. Catalog hiện có mã cho
  164 ID, dùng 16 trong 18 mã định nghĩa. Tag của trang có thể nói về cả vụ.
- Hồ sơ lưu 153 ID có phạm vi logic một contract, 26 ID nhiều contract và
  86 ID chưa xác định. Số file trong gói không quyết định phạm vi logic.
- Bộ đề xuất lịch sử có 160 ID với 209 mục cấp hàm và 328 mục cấp câu lệnh.
  Trong 114 ID đạt rà tĩnh, 110 nằm trong bộ 05 và 4 nằm ngoài bộ này.
- Bộ 05 gồm 215 vị trí, trong đó 44 có đối chiếu đoạn mã Notion và 171 do
  reviewer đề xuất. Tám vị trí chỉ ghi ngữ cảnh đã được tính trong 215.
  Chín ID khác mã giữa các nguồn đang chờ phân xử độc lập.
- Baseline 33 là tập lịch sử được giữ nguyên. Có 28 ID cũng đạt rà tĩnh
  và 27 ID cùng nằm trong bộ 05 và tập đạt rà tĩnh. Không cộng các tập này.

**GT được xác nhận chính thức hiện có 0 ID.** Hai lượt rà trước dùng cùng
người duyệt. Không tính vị trí thiếu nhãn là mẫu âm. Không có kết quả replay
trong phiên bản này. Số liệu thích hợp để mô tả độ phủ và mức độ thiếu dữ liệu.

## Biên dịch và chia tập

264 file gộp biên dịch được. Một ID chỉ đạt khi dùng bản implementation gồm
119 file gốc. Biên dịch thành công không chứng minh mã triển khai lịch sử
trùng khớp hoặc xác nhận nhãn.

Bản chia thử nghiệm dùng 231 nhóm liên quan, gồm 212 ID train, 27 validation
và 26 test. Các nhóm dựa trên sự cố, định danh dùng chung, hash và độ tương
đồng văn bản. Ngưỡng Jaccard 65% trên cửa sổ 5 dòng có thể gom nhầm các file
chung thư viện hoặc bỏ sót nội dung đã viết lại. Chưa duyệt chính thức các nhóm
này. Tập test chưa được giữ kín.

## Đọc gói xem trước

Mở `preview.html` offline. `statistics.json` chứa số đếm tổng hợp và phân bố
theo năm, chain. `coverage.csv` chia mỗi ID vào đúng một trong năm hàng.
Cột `compile_pass` trong bảng này chỉ tính file gộp. `SHA256SUMS` ghi hash
của các file còn lại trong gói. Xem `CITATION.md` để trích dẫn.

Gói xem trước không kèm mã nguồn, đường dẫn PoC, ID mẫu, nhãn chi tiết
hay danh sách phân tập. Quyền phân phối tài liệu bên thứ ba đang được rà soát.
Chưa có giấy phép chung hoặc bản phát hành công khai cho toàn bộ dataset.
