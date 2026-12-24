# Dataset lỗ hổng smart contract từ các vụ hack DeFi thực tế

**Bản nháp 0.1.0** có 265 ID mẫu Solidity, 243 nhóm `case_id` và 251 SHA-256
khác nhau của file gắn nhãn. Một nhóm case có thể chứa nhiều mẫu.
Số vụ thực tế cần được đối chiếu thêm. **Chưa có nhãn nào được xác nhận chính thức.**

## Bắt đầu

Đọc [Dataset Card](DATASET_CARD.md), [hướng dẫn trích dẫn](CITATION.md)
và [lịch sử phiên bản](CHANGELOG.md). [Hướng dẫn đóng gói](tools/README.md)
mô tả cách dựng ZIP thống kê trên máy. Repo đầy đủ đang công khai ở dạng nháp,
chưa phải bản phát hành chính thức.

Xem [so sánh với bản đầu](STANDARDIZATION.md) và [độ phủ 265 ID](metadata/coverage.csv).

[Bản chia thử nghiệm](splits/README.md) gồm 212 ID train, 27 validation và
26 test. Chưa duyệt chính thức danh tính các sự cố và nhóm gần trùng.

Mở [preview.html](preview.html) bằng trình duyệt để xem thống kê song ngữ
Anh và Việt khi offline. File này có thể mở riêng, không chứa source, ID
từng mẫu hay URL tham chiếu.

- Xem [báo cáo rà soát và điều kiện phát hành](RELEASE_REVIEW.md) cùng [95 ID chờ xử lý](metadata/review_queue.csv).
- Tra cứu 265 ID ở [bảng metadata 62 cột](metadata/contracts_enriched.csv) và các tổng số ở [summary.json](metadata/summary.json).
- Dùng [catalog JSON](ground_truth/canonical.json) với [JSON Schema](schemas/catalog.schema.json)
  để liên kết các bộ nhãn theo ID. Xem [quy ước metadata](metadata/README.md),
  [18 loại](TAXONOMY.md) và [giới hạn nhãn](labels/README.md).
- Kiểm tra bản tải về bằng Python 3.10+ từ thư mục gốc repo.

```sh
python3 -m pip install -r tools/requirements-release.txt
python3 -B tools/review.py --check
python3 -B tools/splits.py --check
python3 -B tools/preview.py
python3 -B -m unittest discover -s tests
```

Lệnh review kiểm tra cả catalog và gói source. Kiểm tra chạy offline sau khi cài phụ thuộc. Kết quả compile được đọc từ báo cáo có sẵn.

## Cấu trúc

```
defi-vuln-dataset/
├── single_contract/            239 ID theo cách đóng gói cũ
│   └── <loại_lỗi>/
│       └── <YYYY-MM-DD>/       ngày xảy ra vụ hack
│           ├── labeled/        file nhãn trỏ tới (đã flatten, khớp hash)
│           ├── source/         source gốc khi có
│           └── meta.json
│
├── multi_contract/              26 contract / 20 vụ — lỗ hổng trải nhiều contract
│   └── <loại_lỗi>/
│       └── <YYYY-MM-DD>/
│           ├── target/<address>/    contract được gắn cờ mang lỗ hổng
│           │   └── labeled/ source/ meta.json compiler.json
│           ├── related/README.md    contract liên quan — CHƯA có source
│           └── case.json            vai trò + component còn thiếu
│
├── splits/                     bản chia thử nghiệm theo nhóm
├── labels/                     nhãn tách theo mức xác minh
├── csv/                        bảng tổng hợp và phân loại
├── scripts/                    script của pipeline gốc
└── tools/
    ├── compile_check.py        compile lại toàn bộ (chạy được)
    └── build/                  script đã dựng ra cây này (chỉ để tham khảo)
```

Dùng `records[].path` trong catalog tính từ gốc repo. Một số đường dẫn lồng
trong các nhãn cũ còn trỏ về cây bằng chứng gốc.

Thư mục con trong `multi_contract/` đặt tên theo **địa chỉ contract**, không theo
tên dự án, để path không tiết lộ dấu hiệu nhận dạng.

Cả 20 vụ multi-contract đều **thiếu contract liên quan**: 26 contract target đã có
source, nhưng các contract cần thêm để chứng minh lỗ hổng thì chưa thu thập được.
`related/` vì vậy chỉ có README liệt kê những gì còn thiếu.

`_unclassified/` chứa 101 contract chưa chốt được loại lỗi (bị chặn trước bước
phân loại) — xem `csv/unclassified.csv`.

## Hai bản source, dùng cho hai việc khác nhau

| | Dùng khi |
|---|---|
| `labeled/` | Chấm điểm. **Số dòng trong nhãn tính theo file này** (1-based), đã flatten, khớp `labeled_sha256` |
| `source/` | Đọc/phân tích contract thật. Gói source từ kho bằng chứng, có ở 265/265 ID |

## Số liệu

| | |
|---|---:|
| Contract | **265** |
| — logic single contract | 153 |
| — chưa xác định phạm vi logic | 86 |
| — multi contract | 26 (20 vụ) |
| Có loại lỗi | 164 |
| Chưa phân loại | 101 |
| Nhãn đã đối chiếu source | **114** |
| **Compile được trên file gộp** | **264** |
| **Build được ít nhất một dạng** | **265** |
| **Đã xác nhận chính thức** | **0** |
| File source gốc | 3.843 |
| Khoảng ngày sự cố trong catalog | 2017–2026 |

## Compile

```
file gộp đạt      264 / 265
ít nhất một dạng  265 / 265
thiếu compiler    0
dùng --via-ir    19 mẫu
proxy: lấy setting của implementation   29 mẫu
đổi phiên bản theo pragma                1 mẫu (ghi rõ trong report)
```

So với receipt cũ trong dataset nguồn: **0 mẫu thụt lùi**, **42 mẫu từ fail sang pass**
nhờ cài đủ compiler và đọc đúng `viaIR` / setting của implementation.

## Các nhãn đã được ghi trong nguồn

Cả 265 ID có mã phân loại cũ trong `bundle_categories`. Các manifest gốc ghi
chưa xác minh. 164 ID có `category` theo catalog hiện tại. Khi đối chiếu, xem
[quy ước cho từng nguồn](metadata/README.md#nhãn-lịch-sử-và-đề-xuất).

## Dùng trong nghiên cứu

Bộ `05` có 110 ID single-contract và 215 vị trí đề xuất, gồm 8 vị trí chỉ cung cấp
ngữ cảnh. [9 ID lệch loại](metadata/category_review.csv) đã có mã thống nhất cho metadata.
Các ID này chờ duyệt độc lập trước khi chấm theo loại.
Khi so sánh thử nghiệm, ghi rõ phiên bản, danh sách ID, cách xử lý bất đồng và vai trò
được tính điểm. Chưa đủ căn cứ để công bố recall tuyệt đối.

- Trong 114 ID đã rà tĩnh, 112 có phạm vi single-contract và 2 còn chưa rõ.
- Giữ nguyên `family_id` trong cùng tập, che tên dự án, đường dẫn và nhãn khi cấp đầu vào.
  Cần rà các nhóm gần trùng đã phát hiện trước khi công bố tập chia chính thức.
- Vị trí chưa gắn nhãn có trạng thái chưa biết. Không dùng làm mẫu âm.
- Phân loại nội bộ gồm 18 loại. Định dạng JSON của bộ `05` không đảm bảo tương thích DASP.

## Giới hạn đã biết

- `formal_confirmed = 0` — chưa mẫu nào qua đủ 7 điều kiện duyệt.
- 151 mẫu chưa đủ bằng chứng; 101 mẫu chưa có category chuẩn trong catalog.
- Compile: **264/265 đạt**, đủ cả 53 phiên bản compiler. Mẫu duy nhất không đạt là
  **Premia** — overload hàm tự do của PRB-Math trở nên nhập nhằng sau khi flatten.
  Premia build được với 119 file implementation và solc 0.8.19. Xem [biên nhận](metadata/build_receipt.json)
  và [cách tái tạo](metadata/README.md#khôi-phục-và-biên-dịch).
- 65 ID thiếu URL Notion trong catalog; 57 mẫu có ảnh Notion chưa đọc.
- Chưa replay exploit nào.
- 20 vụ multi-contract đều **thiếu component**: contract liên quan chưa có source
  (ghi trong `case.json` → `missing_components`).
- Hồ sơ rà vòng một ghi reviewer là Codex. Vòng hai do cùng reviewer thực hiện,
  nên chưa có người duyệt độc lập.

## License

Code tự viết dùng MIT. Nhãn, metadata và tài liệu tự tạo dùng CC BY 4.0.
Source contract, PoC và nội dung Notion giữ điều khoản của chủ sở hữu gốc,
dự án không cấp phép lại. Quyền phân phối từng file source vẫn chờ duyệt.
Xem [LICENSE](../LICENSE), [nội dung bên thứ ba](../THIRD_PARTY_NOTICES.md)
và [kiểm kê từng file](metadata/license_inventory.csv).
