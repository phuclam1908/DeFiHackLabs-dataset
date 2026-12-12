# Quy ước bản nháp 0.1.0

[Catalog](../ground_truth/canonical.json) làm bảng tra cứu chung. Sáu file JSON
trong `labels/` được giữ nguyên. Tên thư mục `ground_truth` không thể hiện mức duyệt.

## Tra cứu và tính số mẫu

- `sample_id` là khóa kế thừa. Dùng để nối các CSV. Không lấy địa chỉ, ngày hay tên
  dự án làm khóa. Giữ nguyên ID khi sửa phân loại. Phân biệt `address` của đối tượng
  với `source_address` của mã được ghi nhận.
- `case_id` nhóm các ID theo hồ sơ gốc. `sha256` tính trên byte của file `path`
  trong `labeled/`. Có 7 nhóm trùng hash. Giữ các ID trùng để bảo toàn lịch sử.
  `original_available` tính cả 6 gói đã khôi phục. Bảng index lịch sử giữ nguyên.
- `contracts.csv` bổ sung `group_id` bằng SHA-256 của các ID sắp tăng dần,
  nối bằng LF, trong mỗi nhóm liên thông theo cùng case hoặc cùng hash.
  240 nhóm này chỉ dùng cho snapshot hiện tại. Xem [bản chia thử nghiệm](../splits/README.md) để dùng 231 nhóm mở rộng sau kiểm tra gần trùng.
- `scope` dùng bằng chứng `scope_evidence`. Mức `unresolved` giữ nguyên khi chưa đủ
  căn cứ. Số file trong gói và thư mục lưu trữ không quyết định phạm vi logic.
- `notion_link_recovered` đánh dấu 6 URL bổ sung từ bảng rà vòng hai. Có 200 ID
  với 189 URL riêng biệt. Chưa kiểm tra khả năng truy cập. `notion_level` mô tả
  độ chi tiết của trang cho từng ID, không quyết định nguồn của từng vị trí.

## Đọc nhãn và duyệt thay đổi

1. Theo `label_refs` đến file tương đối từ gốc repo. Phần sau dấu # là JSON Pointer
   có chỉ số từ 0. Với bộ 05, duyệt lần lượt từng nhóm rồi từng phần tử `lines`
   trong thứ tự lưu. `ordinal` ở [provenance.csv](provenance.csv) bắt đầu từ 1
   và đặt lại cho từng ID. Mảng `statements` trong catalog giữ cùng thứ tự.
2. Nguồn vị trí lấy từ `dataset_v2` khi khớp ID, hash, dòng và category bộ 05.
   `notion_code_mapping` ghi nhận đối chiếu đoạn code, không đảm bảo trang nêu
   số dòng. `static_review_proposal` là suy luận từ lần rà tĩnh. Giữ riêng vai trò
   `root`, `sink`, `context`. Một vị trí có hai vai trò vẫn chỉ đếm một lần.
3. Dùng [quyết định metadata](category_review.csv) cho 9 ID bất đồng. Giữ lại
   giá trị lịch sử. Việc duyệt độc lập để chấm theo loại vẫn cần receipt ở repo gốc.
4. `previous_pass` ghi receipt cũ, `compile_pass` lấy từ báo cáo compile của repo này.
   [34 ID](reassess_after_compile.csv) đã compile được sau khi từng bị chặn chính vì
   compile. Cần rà lại các điều kiện khác. Không tự nâng mức nhãn.
5. `baseline` và `static_ready` là hai cờ riêng. Để chuyển sang xác nhận chính thức,
   áp dụng policy và các kiểm tra receipt của repo gốc, gồm xác nhận độc lập của
   người thứ hai. Bản nháp này khóa `formally_confirmed` ở false. Khi thay đổi
   phải cập nhật phiên bản, schema, kiểm tra và lịch sử quyết định.

## Tái tạo

Chạy ở gốc repo phát hành. Bản này lấy dữ liệu từ DeFiHackLabs-dataset tại
`0c5be4e`. Bốn hash đầu vào nằm trong `upstream_sha256`. Bảng [manifest](manifest.json)
ghi hash của schema, hai bảng CSV đầu vào, sáu file nhãn, catalog và bảng sinh ra.

```sh
python3 -B tools/release.py --check
python3 -B tools/release.py --upstream ../DeFiHackLabs-dataset --check
```

Lệnh đầu kiểm tra bản phát hành độc lập. Lệnh sau dựng lại trong bộ nhớ và so
từng byte với bản đang lưu. Khi chủ động cập nhật từ repo gốc, thay `--check`
ở lệnh sau bằng `--write`, kiểm tra diff và chạy lại cả hai lệnh.
Manifest giúp phát hiện sai khác. Trước khi công bố cần rà quyền phân phối
từng nguồn, phạm vi dữ liệu chia sẻ, thông tin nhạy cảm và gắn phiên bản phát hành.

## Kiểm tra bảng rà soát và source

```sh
python3 -B tools/review.py --check
python3 -B tools/review.py --upstream ../DeFiHackLabs-dataset --check
python3 -B -m unittest discover -s tests
```

Lệnh review bao gồm kiểm tra catalog. Khi cập nhật, chạy `release.py` rồi
`review.py` với cùng `--upstream` và `--write`. Lệnh ghi cần repo gốc.
Kiểm tra offline dùng [review_inputs.json](review_inputs.json) chứa các cờ
từ vòng hai và tập category cũ theo ID. Khi có repo gốc, lệnh thứ hai dựng
lại cả các trường này. [review_manifest.json](review_manifest.json) ghi hash
các bảng bổ sung và manifest của catalog.

- [review_queue.csv](review_queue.csv) giữ `recorded_gaps` và `remaining_gaps`.
  Trường sau chỉ bỏ cờ `no_saved_compile_pass` nếu báo cáo hiện tại đạt.
  Các mã trong một ô cách nhau bằng ký tự `|`. Hàng trống ở cột cờ vẫn có thể
  chờ phân xử category hoặc phạm vi. Xem [báo cáo](../RELEASE_REVIEW.md).
- [source_inventory.csv](source_inventory.csv) lưu hash của meta và compiler.
  `source_tree_sha256` là SHA-256 của JSON ánh xạ đường dẫn POSIX tương đối
  trong `source/` sang SHA-256 từng file, mã hóa bằng `release.encode`.
  Giá trị trống khi thiếu gói. Hash dùng để phát hiện sai khác so với bản này.

## Bản xem trước

Sau khi kiểm tra các bảng, chạy `python3 -B tools/preview.py --write` từ gốc repo
để cập nhật [preview.html](../preview.html). Bỏ `--write` để so sánh từng byte.
Trang chỉ dùng các số đếm được chọn trong hai file summary. Chưa công bố ra ngoài.

## Bảng tra cứu đầy đủ

[contracts_enriched.csv](contracts_enriched.csv) mở rộng 35 cột của bảng gốc
thành 62 cột. Khóa nối là `sample_id`. Đọc `cohort` dưới dạng chuỗi để giữ số 0
đầu mã bộ nguồn. Mã này độc lập với số đầu tên file trong `labels/`.
`review.py` kiểm tra cùng ID, hash file và URL Notion giữa bảng taxonomy,
bảng chuỗi bằng chứng và hai vòng rà. Hash các bảng đầu vào lưu ở
[review_inputs.json](review_inputs.json).

| category_status | ID | Cách đọc |
|---|---:|---|
| reviewed | 105 | Có rà tĩnh, không ghi đè mã bộ 05. Gồm 4 ID ngoài bộ 05 |
| reviewed_override | 9 | Dùng mã trùng giữa hai vòng rà và bộ 01. Mã bộ 05 vẫn giữ nguyên |
| recorded | 50 | Có mã trong hồ sơ nhưng chưa đạt rà tĩnh |
| no_catalog_with_notion | 68 | Có tag Notion nguyên văn, chưa có mã chuẩn |
| no_catalog_or_notion_tag | 33 | Chỉ có mã bộ nguồn, không có category catalog hay tag Notion |

- Dùng `category` khi tra cứu. `prior_category` là mã lịch sử và
  `round1_category` là kết quả vòng một. `legacy_taxonomy_status` ghi trạng thái
  tại thời điểm lập taxonomy. Không dùng trạng thái cũ để suy ra kết quả compile hiện tại.
- `notion_type_raw` có thể chứa nhiều tag cho cả vụ. Không chuyển tự động thành
  nhãn cho từng contract. `notion_link_count` đếm liên kết GitHub PoC trong hồ sơ
  Notion đã lưu, `notion_link_status` ghi trạng thái đối chiếu lịch sử.
  `notion_image_count` và `notion_images_inspected` tách số ảnh khỏi việc đọc ảnh.
  Với `notion_status=no_snapshot`, số 0 chỉ phản ánh thiếu bản lưu.
- `conflicting_link_candidate` đánh dấu khi có URL trong coverage_audit.csv
  cùng tên dự án và ngày nhưng không khớp tham chiếu PoC. DominoTT là trường hợp
  duy nhất. Bảng giữ nguyên URL trống. Chưa gọi lại dịch vụ ngoài.
- Ba cột `*_definition_count` ghi số khai báo trong hồ sơ source. `case_target_count`
  là số ID cùng nhóm case. `scope_origin` ghi nguồn nhận định phạm vi.
  Các số đếm không xác lập phạm vi logic.
- `source_status=labeled_only` đánh dấu ID thiếu gói gốc. `blocker_status=none_recorded`
  nghĩa là vòng hai không ghi trở ngại chính. Không suy ra đã duyệt GT.

## Khôi phục và biên dịch

[Danh sách khôi phục](restored_packages.json) ghi hash 85 file của RL Token,
PancakeBunny, Uranium, SafeMoon, GoodDollar và Rari Capital. Ánh xạ tên file
theo `provenance.json` trong kho bằng chứng, đối chiếu chain, địa chỉ, ID và
hash file gộp. Gói có thể chỉ chứa các đơn vị nguồn cần thiết cho target.
Việc khôi phục này không bổ sung các contract liên quan còn thiếu trong case.

Kiểm tra bằng repo nguồn ở commit `0c5be4e`. Thêm `--write` ở lệnh đầu khi
cần dựng lại 6 gói trước khi dựng catalog. Lệnh mặc định chỉ đối chiếu.

```sh
python3 -B tools/restore_packages.py --upstream ../DeFiHackLabs-dataset
python3 -B tools/review.py --upstream ../DeFiHackLabs-dataset --check
```

`compile_pass` trong catalog và coverage áp dụng riêng cho file gộp.
`build_layout` của bảng mở rộng cho biết dạng build được. Chỉ Premia cần
`implementation`. Báo cáo flat mới phải khớp từng byte với CSV lịch sử.
Script sau dùng đúng phiên bản solc đã cài qua solc-select, cần chạy từ gốc repo.

```sh
fresh=$(mktemp -d)
python3 -B tools/compile_check.py -j 2 --out "$fresh/current.csv"
python3 -B tools/build_receipt.py --fresh-report "$fresh/current.csv"
```

Lệnh thứ hai biên dịch 119 file bằng Standard JSON, kiểm tra có output cho
đúng target và so hash compiler, input, chuỗi bytecode object với biên nhận.
Biên nhận không chứng minh bytecode khớp deployment. Khi cập nhật có chủ đích,
thêm `--write` ở lệnh thứ hai sau khi dựng catalog và trước khi dựng bảng review.
`tools/review.py --check` kiểm tra hash và biên nhận offline, không gọi solc.

## Đọc hồ sơ license

Tra [bảng theo gói](license_packages.csv) theo `sample_id`, sau đó lọc cùng ID
ở [bảng theo file](license_inventory.csv). Cột `declarations` lưu mảng JSON
các chuỗi SPDX phát hiện được. Một biểu thức chứa AND hoặc OR được giữ nguyên.
Các phép so sánh phân biệt chữ hoa, chữ thường và không suy luận tính tương
đương pháp lý. `layout_difference` so tập chuỗi tìm thấy ở file gộp và toàn bộ
gói nguồn, kể cả thư mục implementation nếu có.

Với file thiếu marker, `notice_hint` chỉ ra mẫu chữ đầu tiên khớp theo thứ tự
của hàm cùng tên trong `tools/review.py`. `no_pattern_match` chỉ có nghĩa là
không khớp các mẫu đã kiểm. Cột `missing_marker_hints` tổng hợp theo gói.
`review_items` liệt kê các việc còn chờ, phân cách bằng `|`. Trước khi duyệt
cần đối chiếu thông báo bản quyền và điều khoản của từng nguồn, kèm bằng chứng
gắn với SHA-256 tương ứng. Các bảng sinh lại tự động, không sửa tay để duyệt.

## Nhãn lịch sử và đề xuất

Bảng mở rộng giữ riêng các nguồn. Các cột dạng danh sách dùng mảng JSON, trong
đó `[]` nghĩa là không có mã được ghi nhận từ nguồn tương ứng.

- `bundle_categories` lấy mã trực tiếp từ `input_label_pairs` trong ba manifest
  của bundle ngày 2026-12-05 sau khi khớp ID, chain, địa chỉ và SHA-256.
  249 ID có một mã, 16 ID có hai mã. `bundle_manifest` là đường dẫn trong
  repo bằng chứng. `bundle_label_origin` và `bundle_label_verified` giữ giá trị
  gốc. Cả 265 ID có cờ xác minh bundle bằng false. Các mã cũ thuộc hệ phân loại
  riêng, không dùng thay `category`.
- `notion_category_codes` chép các mã theo đối chiếu chính xác từng tag với
  `synonym_normalization` trong `labels/notion_taxonomy_policy_2026-12-06.json`.
  Giữ tag chưa khớp ở `notion_type_raw`. Không chọn mã chính ngay cả khi chỉ
  một tag khớp vì tag thuộc bài phân tích. Trong 101 ID trống `category`,
  45 ID khớp một mã, 22 khớp nhiều mã, 1 chỉ có tag ngoài bảng và 33 thiếu tag.
- `v2_function_entries` và `v2_statement_entries` đếm các mục có sẵn trong
  `dataset_v2/views/function_proposed.json` và `statement_proposed.smartbugs.json`.
  Đối chiếu bằng ID và hash hoặc đường dẫn nguồn duy nhất gắn với hash trong
  `dataset_v2/dataset.json`. Có 209 bản ghi cấp hàm và 328 mục cấp câu lệnh
  trên cùng 160 ID. Trong đó 110 ID thuộc bộ 05 và 50 ID chưa đạt rà tĩnh.
  Giá trị 0 chỉ biểu thị vắng trong view tương ứng. Bảng không thêm nhãn mới
  hoặc thay đổi điều kiện duyệt. Không cộng các tập giao nhau.

Tên trạng thái `raw_tags_only` và `no_category_evidence` của bảng 55 cột cũ
lần lượt đổi thành `no_catalog_with_notion` và `no_catalog_or_notion_tag`
để phản ánh sự có mặt của mã phân loại cũ.
