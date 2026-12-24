# Nội dung của bên thứ ba

[MIT License](LICENSE) của repo chỉ áp dụng cho phần tự làm, không áp dụng cho các nội dung dưới đây.

## Mã nguồn smart contract

Source lấy từ các contract đã verify trên Etherscan và các explorer cùng hệ thống. Bản quyền thuộc tác giả từng contract. Việc source được công khai trên explorer không đồng nghĩa với quyền sử dụng lại.

Kiểm kê 4.108 file trong `defi-vuln-dataset/` (3.843 file gốc và 265 file gộp):

| Khai báo SPDX trong file | Số file |
|---|---:|
| Có khai báo khác nhóm bên dưới | 3.612 |
| Có `UNLICENSED`, `NONE` hoặc `NOASSERTION` | 220 |
| Không có khai báo | 276 |

Các khai báo gặp nhiều gồm MIT, GPL, LGPL, AGPL, BUSL-1.1, BSD-3-Clause và Apache-2.0. Một số giấy phép yêu cầu giữ thông báo, công bố mã nguồn hoặc hạn chế mục đích sử dụng.

- [Khai báo của từng file](defi-vuln-dataset/metadata/license_inventory.csv)
- [Tổng hợp theo từng gói](defi-vuln-dataset/metadata/license_packages.csv)

Đây là kiểm kê chuỗi ký tự, không phải kết luận pháp lý. Quyền phân phối của mọi file vẫn ở trạng thái `pending_review`. Kiểm kê chưa bao gồm các bản source nằm ngoài `defi-vuln-dataset/`; các bản đó cũng thuộc tác giả gốc.

## DeFiHackLabs

Danh sách sự cố, liên kết và mã PoC lưu trong hồ sơ bằng chứng lấy từ [SunWeb3Sec/DeFiHackLabs](https://github.com/SunWeb3Sec/DeFiHackLabs), phát hành theo [Apache License 2.0](https://github.com/SunWeb3Sec/DeFiHackLabs/blob/main/LICENSE). Thông tin về phiên bản và hash của PoC được ghi trong từng hồ sơ.

## Notion

Phân tích nguyên nhân, đoạn code và chú thích được trích hoặc lưu từ [DeFi Hacks Analysis - Root Cause Analysis](https://web3sec.notion.site/c582b99cd7a84be48d972ca2126a2a1f). Nội dung này thuộc tác giả gốc. Dự án chưa xác định được giấy phép sử dụng lại.

## Định dạng SmartBugs

Một số file nhãn dùng cấu trúc JSON của [smartbugs-curated](https://github.com/smartbugs/smartbugs-curated).

## Yêu cầu gỡ nội dung

Nếu bạn là chủ sở hữu và muốn sửa thông tin ghi công hoặc gỡ nội dung, hãy [mở issue](https://github.com/phuclam1908/DeFiHackLabs-dataset/issues), kèm đường dẫn file và căn cứ sở hữu.
