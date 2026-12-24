# Lịch sử README (đến 12/12/2026)

> Tài liệu lưu trữ. Số liệu và trạng thái dưới đây có thể đã cũ. Xem [README hiện tại](README.md).

Source smart contract đã verify từ Etherscan, phân tích Notion DeFi Hacks Analysis và PoC của SunWeb3Sec/DeFiHackLabs. Dữ liệu gốc có 325 dòng, 307 contract duy nhất thuộc 283 vụ; 187 dòng bị bỏ qua tương ứng 166 vụ. Lọc theo 9 loại lỗi; `short_addresses` chưa có mẫu.

## Đề xuất primary taxonomy theo Notion — rà lại 265 case

Bản mới nhất trong [PR #4](https://github.com/phuclam1908/DeFiHackLabs-dataset/pull/4) xuất riêng **160 mẫu / 328 vị trí** tại [ground_truth_notion_taxonomy_proposed.json](dataset_bundles_2026-12-05/ground_truth_notion_taxonomy_proposed.json). Phạm vi là **265 ID** thuộc ba bộ 01/02/03; **105 ID không xuất**: 43 hold_compile, 9 hold_binding, 11 hold_scope, 3 hold_taxonomy, 19 exclusions trùng source/sự cố và 20 rejects. Exclusion không phải nhãn an toàn/âm tính.

Lượt rà lại thay thế con số 166/342 trước đó: SumerMoney, XocolatlLiquidator, SubQuerySettings, WaleCoin, ArcadiaFi và SMOOFSStaking được chuyển sang hold_binding vì chưa nối đủ caller trong PoC với source tại block fork. JPulsepot đổi [1945,2019] thành [2019,2020], giữ lệnh swap và amountOutMin=0 thay cho dòng chỉ khởi tạo biến router.

Đọc [bảng kiểm tay 265 ID](report/notion_taxonomy_2026-12-06/manual_check.csv), [hồ sơ chi tiết](report/notion_taxonomy_2026-12-06/review.json), [các mẫu chưa xuất và evidence thiếu](report/notion_taxonomy_2026-12-06/non_exported.json) và [policy](labels/notion_taxonomy_policy_2026-12-06.json). Mỗi mẫu xuất một primary category snake_case; Type/Root của Notion giữ nguyên. **128** mẫu dùng Notion cache, **32** dùng PoC/README fallback được ghi riêng.

Source/PoC hashes, dòng body, compile cũ đúng source/flags và request/response lịch sử được kiểm tra offline. **132** đề xuất có source address trực tiếp trong phần code PoC; **28** dùng quan hệ archive đã lưu (19 hồ sơ hiện tại cộng 9 hồ sơ legacy khác). Các legacy envelopes cần thiết đã đóng gói trong [legacy_binding_relations.json](report/notion_taxonomy_2026-12-06/legacy_binding_relations.json); Rico có thêm bằng chứng định tuyến flash selector từ legacy, ngoài facet membership của capture mới. Không đồng nhất các quan hệ này với full source/runtime bytecode equality.

**160 mẫu đã bao gồm 47 ID DASP trước đó**. `final.json` vẫn 33; các GT DASP cũ, source Solidity và manifest bundle giữ nguyên. Không compile lại, replay PoC hoặc promote. Đây là đề xuất chờ review, chưa có human approval.

## Hồ sơ rà source–line–PoC — 2026-12-06

Hai PR đề xuất tách khỏi GT đang dùng, cùng dựa trên baseline `1e9a20a`:

| Hồ sơ | Mẫu đã rà sâu | Mẫu đề xuất | Vị trí đề xuất | Chưa xuất |
|---|---:|---:|---:|---:|
| [PR #2: bộ 01_verified](https://github.com/phuclam1908/DeFiHackLabs-dataset/pull/2/files) | 55 | 36 | 55 | 19 |
| [PR #3: rà mở rộng](https://github.com/phuclam1908/DeFiHackLabs-dataset/pull/3/files) | 15 | 11 | 24 | 4 |
| Tổng ID độc lập | 70 | 47 | 79 | 23 |

PR #2 có `ground_truth_proposed_36.json` và hồ sơ 55 mẫu trong `report/semantic_review_2026-12-06/`. Review đã lưu tại `report/semantic_review_2026-12-06/PR_REVIEW.md`; bốn binding còn mở không thuộc export 36 mẫu. PR #3 có `ground_truth_expansion_proposed.json`, matrix 313 ID và hồ sơ từng mẫu trong `report/evidence_expansion_2026-12-06/`. Các liên kết PR ở bảng dẫn đến file của từng nhánh, kể cả khi chỉ một PR đã được tích hợp.

Cả 313 ID có PoC khớp cached Git blob; 241 ID có Notion cache. Đây là toàn vẹn snapshot, không phải 313 mẫu đã rà ngữ nghĩa. Phạm vi mở rộng còn 236/251 ID chưa rà sâu: 195 có nhãn ứng viên, 41 cần target/flattened labels. Bảy reference giữ riêng.

Các đề xuất giữ đúng tên và bytes source, số dòng 1-based và schema SmartBugs; `final.json` vẫn là 33 mẫu. Root/sink, nhãn Notion gốc, PoC anchors, phản chứng và phần thiếu được ghi riêng. Chưa promote, compile lại hoặc replay exploit. FFIST/Utopia được nhận dưới quy ước đề xuất rõ ràng về predictable airdrop recipient kết hợp overwrite balance; Parity tháng 7/2017 giữ confidence medium do thiếu runtime proof của library lịch sử.

Phiên rà theo lịch đã dừng. Coverage 10 phút trước đó không đầy đủ; PR #3 giữ log thật và `monitoring_receipt.json`. Các số liệu ở phần lịch sử bên dưới thuộc lần bàn giao trước.

## Lịch sử kiểm tra — 2026-12-05

**Bộ đã clean đạt kiểm tra toàn vẹn và tái lập snapshot. Category DASP còn cần review trước khi dùng làm ground truth để chấm theo loại lỗi.**

| Hạng mục | Kết quả verify gần nhất |
|---|---|
| Mapping, đường dẫn, dòng nhãn và hash | Đạt; bộ Notion 69 contract / 91 vị trí, bộ gộp 71 contract / 93 vị trí |
| Unit test | 54/54 đạt, gồm kiểm thử đóng gói và giữ tên file gốc |
| Compile bộ gộp | 71/71 đạt bằng compiler và flags đã ghi trong bằng chứng |
| Hồ sơ xác minh lịch sử | Replay offline 20/20 hồ sơ; runtime UraniumPair khớp nguyên vẹn với bytecode lịch sử đã lưu |
| Cache nguồn | 71 trang Notion, 71 PoC và 77 cặp config/response Etherscan khớp snapshot |
| Compile legacy trong lần này | 222 đạt / 223 đã thử; Premia lỗi; 43/266 mẫu chưa thử vì thiếu 19 phiên bản compiler, tải bổ sung bị lỗi DNS |

Các điểm còn mở:

- **P1 — Category:** ít nhất 4/6 mẫu mang nhãn `unchecked_low_level_calls` (Auctus, Dexible, Rico, Dough Finance) có kiểm tra kết quả call ngay tại vị trí được gán nhãn. Pipeline đang gộp `Call/Delegatecall` và `Arbitrary call` vào category này. Cần review cả 6 mẫu theo root cause; chưa đổi category tự động.
- **P2 — Độ chi tiết của nhãn:** 24/91 vị trí Notion nằm ở khai báo hoặc tham số hàm; 67 vị trí nằm trong thân hàm. Bộ gộp tương ứng 25/93 và 68/93. Cần chốt cách chấm trước khi đánh giá định vị câu lệnh.
- **Legacy:** Premia vẫn lỗi flatten/compile; 43 mẫu thiếu compiler chưa có kết luận compile mới. Bốn cảnh báo Slither là từ report cũ; lần này chưa chạy lại Slither.
- **Độ phủ và giới hạn:** bộ đã clean có 7/9 category, chưa có `time_manipulation` và `short_addresses`; chưa replay exploit PoC và chưa truy vấn RPC/explorer mới.

Hồ sơ lần rà soát: [kết luận và bằng chứng nhãn](report/reverification_2026-12-05/review.json), [kết quả kiểm tra](report/reverification_2026-12-05/summary.json), [compile](report/reverification_2026-12-05/compile_report.csv), [việc còn mở](report/reverification_2026-12-05/findings.csv), [từng vị trí Notion](report/reverification_2026-12-05/notion_locations.csv). Các report khóa snapshot trước lần cập nhật tài liệu này; source, nhãn và bằng chứng cũ giữ nguyên. Kết quả chạy tại workspace, kèm kiểm tra `--check` trên bản repository và đối chiếu hash các file chung giữa hai bản.

## Các bộ đóng gói riêng từ thống kê địa chỉ

Các bộ mới nằm trong [dataset_bundles_2026-12-05](dataset_bundles_2026-12-05/README.txt); dữ liệu cũ giữ nguyên. File tích lũy để dùng và cập nhật dần là [final.json](dataset_bundles_2026-12-05/01_verified/final.json), hiện còn **33 contract** có nhãn trong thân hàm sau lọc các vấn đề đã biết. Hai snapshot riêng còn **33 mẫu body-only** và **55 mẫu gồm cả khai báo/tham số hàm**. Đã loại 6 cờ category cũ và tạm chuyển thêm 8 mẫu có vấn đề target/category sang bộ 03; xem [bằng chứng và việc cần làm](report/reverification_2026-12-05/semantic_review.json). **Đây chưa phải chứng nhận ngữ nghĩa đầy đủ cho 33/55 mẫu còn lại.**

| Thư mục | ID mẫu | Nội dung |
|---|---:|---|
| `01_verified/` | 55 | Hai ground truth 33/55 và `final.json` hiện có 33; mỗi bản có cây source riêng |
| `02_ai_labels_need_verification/` | 101 | Nhãn chưa kiểm chứng giữ nguyên vị trí/category, cần verified |
| `03_missing_evidence_manual_review/` | 109 | 93 nhãn từ mô tả, 2 PoC bổ sung, 6 cờ category cũ và 8 mẫu tạm giữ mới; có `missing_evidence.xlsx` |
| `04_no_ground_truth/` | 41 | Source/config hiện có, Excel lý do thiếu GT và sheet 187 dòng skipped; GT là `[]` |
| `05_excluded_reference/` | 7 | 6 target cũ đã thay và 1 bản GYM đã vá; GT là `[]` |

Mỗi GT dùng đúng schema SmartBugs; `path` tính từ JSON và trỏ file `.sol`, `source` trỏ explorer của đúng source/implementation. Source copy nguyên bytes; PoC và metadata compiler nằm riêng trong provenance/Excel/manifest. Các bộ chưa kiểm chứng/review là nhãn ứng viên; `[]` không được hiểu là mẫu an toàn. Các số 33/55/final là các góc nhìn có phần giao nhau, không cộng thành các contract mới.

Tên file giữ đúng tên nguồn gốc từ metadata/source verified, còn địa chỉ nằm ở thư mục: `contracts/<category>/<chain>/<address>/<tên_file_gốc>.sol`. Ví dụ `name` là `UraniumPair.sol`, `path` là `contracts/arithmetic/bsc/0x9b9bad4c6513e0ff3fb77c739359d59601c7caff/UraniumPair.sol`. Tên như `Token.sol` có thể trùng giữa các địa chỉ; công cụ phân biệt bằng chain/địa chỉ trong path. Nội dung flatten và số dòng nhãn giữ nguyên. **Không dùng evaluator ghi khóa theo name/basename trực tiếp**: dùng [adapter và hướng dẫn chấm theo chain/address](_tools/EVALUATION.md). Basename mơ hồ sẽ báo lỗi, không đoán mapping.

Trong `01_verified`, chạy `python3 verify.py --compile --gt final.json`. Bổ sung sau review bằng `promote_final.py` và mẫu `review_receipt.example.json`; công cụ kiểm tra source hash, dòng trong thân hàm, category được reviewer xác nhận và compile, đồng thời lưu backup của final. Hai snapshot không bị ghi đè. Mức xác minh hiện tại vẫn là snapshot tĩnh; exploit chưa replay và category chưa phân loại lại toàn bộ.

## Snapshot Notion marked lịch sử

Đã xử lý toàn bộ 72 mẫu theo chỉ đạo founder ngày 2026-12-04. Giữ nguyên 52 mẫu strict, khôi phục 11 mẫu đã xác minh mapping và thay đúng target/source lịch sử cho 6 mẫu. Không thêm category hoặc suy nhãn từ tên hàm.

Snapshot annotation lịch sử là [vulnerabilities_notion_marked.json](smartbugs_format/vulnerabilities_notion_marked.json), gồm **69 mẫu** đã đối chiếu annotation, source, target và dòng theo hồ sơ review. Snapshot này vẫn chứa các mẫu có vấn đề target/category nêu trong semantic_review.json; không dùng trực tiếp như nhãn chắc chắn. Chưa chạy lại exploit; hai mẫu PoC bổ sung nằm trong file riêng dưới đây.

| Bộ dữ liệu | Contract | Vị trí | Nhóm category | Nguồn nhãn |
|---|---:|---:|---:|---|
| [Notion marked](smartbugs_format/vulnerabilities_notion_marked.json) | 69 | 91 | 71 | Annotation Notion, gồm các bản sửa có review và bằng chứng ngoài |
| [PoC bổ sung](smartbugs_format/vulnerabilities_poc_supported.json) | 2 | 2 | 2 | BYToken, BabyDogeCoin02; thiếu inline marker Notion |
| [Bộ gộp](smartbugs_format/vulnerabilities_verified_combined.json) | 71 | 93 | 73 | Hai nguồn nhãn trên; nguồn bằng chứng ghi trong provenance |

GYM `0xb131…` là bản đã vá, bị loại khỏi ba bộ xuất mới ở trên. Hai bộ legacy giữ nguyên để đối chiếu, không phải bộ đã clean. [Chi tiết 17 bản sửa và 3 mẫu còn lại](smartbugs_format/notion_marked_evidence/RESTORATION.md).

- [Ground truth](smartbugs_format/vulnerabilities_notion_marked.json): chỉ `name`, `path`, `pragma`, `source`, `vulnerabilities[{lines, category}]`.
- [Báo cáo 72 mẫu](smartbugs_format/notion_marked_evidence/REPORT.md): bảng dòng cũ/mới, file gốc, mẫu bị tách.
- [Provenance](smartbugs_format/notion_marked_evidence/provenance.json): Notion, PoC, block ID, annotation, dòng gốc/flatten, contract chứa code, compiler và hash.
- [Ba mẫu ngoài bộ Notion](smartbugs_format/notion_marked_evidence/excluded.json): hai mẫu PoC bổ sung và một bản GYM đã vá.
- [Chỉ mục các bản sửa](smartbugs_format/notion_marked_evidence/restoration.json), [source/compiler lịch sử](smartbugs_format/notion_marked_evidence/restoration_sources.json.gz).
- [Xác minh 20 mẫu ban đầu](smartbugs_format/notion_marked_evidence/EXTERNAL_VERIFICATION_20.md): replay offline 58 cặp request/response trên [snapshot loại ban đầu](smartbugs_format/notion_marked_evidence/excluded_initial_20.json).
- [Đầu vào gốc](smartbugs_format/notion_marked_evidence/original.json) và [snapshot để tái lập offline](smartbugs_format/notion_marked_evidence/inputs.json).
- [Kết quả compile lần clean](smartbugs_format/notion_marked_evidence/compile_report.csv), kèm hash ở [compile_run.json](smartbugs_format/notion_marked_evidence/compile_run.json).

`source` là link explorer của địa chỉ có source, không phải link PoC. `path` tính **từ thư mục chứa JSON**. `lines` là số dòng **1-based trong đúng file ở `path`**, sau flatten. `pragma` là phiên bản compiler cụ thể từ metadata verified. Đường dẫn source gốc trong provenance tính từ repository root. Sáu mẫu sửa target có tên/path chứa đúng địa chỉ source mới và compiler của phiên bản lịch sử.

Ví dụ SATX: nhãn cũ chọn các khai báo `_transfer` ở dòng gốc 448 và 967. Annotation thật nằm ở `super._transfer(from, _tokenOwner, amount);`, dòng gốc **985**, tương ứng dòng flatten **986**. NGFS vẫn giữ dòng gốc 521 → flatten 1165 vì Notion đánh dấu ngay khai báo hàm; không suy thêm câu lệnh bên trong hàm.

Matcher strict chỉ bỏ qua whitespace/comment. Mười bảy ngoại lệ đã review được ghi riêng trong `restoration.json` và `mapping_reason`, gồm typo, liên kết library/facet và source lịch sử; source/snippet gốc không bị sửa. PancakeBunny có mapping ngữ nghĩa từ công thức LP cũ sang source lịch sử và được ghi rõ. MixedSwapRouter chỉ xuất hai marker duy nhất; fragment `data.` mơ hồ không được gán tùy ý.

Comment có sẵn trong source không được dùng làm annotation Notion. BabyDogeCoin02 chỉ có nhãn PoC bổ sung: `// <- this breaks...` vốn có ở `CoinToken.sol:1060` không được coi là dấu đánh thêm. BYToken cũng xuất riêng vì không có inline marker trong thân source.

Giới hạn: **chưa replay exploit PoC** và chưa phân loại lại category. Hồ sơ 20 mẫu bổ sung có truy vấn archive tại block được ghi trong bằng chứng; các mẫu strict còn lại vẫn là kiểm tra snapshot. PoC khớp Git blob trong cây GitHub đã cache. Nhãn PoC bổ sung là vị trí hỗ trợ bởi source/PoC tĩnh, không phải annotation Notion hay kết quả exploit đã chạy. Tập không khẳng định đã liệt kê mọi lỗi của contract.

## Chạy lại và kiểm tra

Công cụ mapping và test chỉ cần Python 3.10+, dùng thư viện chuẩn. Không cần API key hoặc truy cập mạng để clean lại từ snapshot.

```sh
python3 _tools/clean_notion_marked.py --check
python3 _tools/verify_excluded_external.py --check
python3 -m unittest discover -s tests -v
python3 _tools/clean_notion_marked.py
# Lệnh cũ cũng chuyển sang pipeline mới:
python3 _tools/build_smartbugs_gt.py --only-notion-marked
```

Để compile cả 71 mẫu, cài `solc-select` và các phiên bản ghi trong provenance (các bản cần thêm sau khôi phục: `0.8.12`, `0.8.14`, `0.8.17`). Công cụ không tự tải compiler. Lệnh này cũng kiểm tra runtime bytecode UraniumPair khớp nguyên vẹn tại block hack:

```sh
python3 _tools/check_notion_compile.py -j 3
python3 _tools/audit_dataset.py
```

Audit toàn dataset vẫn có thể báo lỗi Premia và Slither của các bộ legacy; xem báo cáo compile riêng để kiểm tra bộ Notion đã clean.

## Các dữ liệu khác

| Thành phần | Nội dung |
|---|---|
| `summary.csv`, `<category>/summary.csv` | Bảng gốc; `vuln_lines` vẫn là dòng khai báo hàm theo pipeline cũ |
| `<category>/<chain>@<address>/` | Source gốc và `config.json`; proxy có thể có `implementation/` |
| `smartbugs_format/vulnerabilities.json` | Legacy: 266 contract / 421 nhãn; nhãn ở cấp hàm, `source` vẫn là PoC |
| `smartbugs_format/vulnerabilities_high_confidence.json` | Legacy: 148 contract / 182 nhãn; có nhãn chưa kiểm chứng, chưa được clean theo pipeline mới |
| `skipped.csv`, `report/` | Các trường hợp bỏ qua và audit toàn dataset |
| `labels/` | Nhãn tay/override của pipeline cũ; không được dùng để tạo nhãn trong bộ Notion mới |

Các file `.sol` cũ, summary và hai bộ legacy được giữ để đối chiếu; source lịch sử thêm ở đường dẫn mới. Cả ba file JSON đều có bản export ở root với prefix `smartbugs_format/` trong `path` để đường dẫn vẫn đúng từ vị trí đó. Các bản export có thể khác hash vì khác base path.

Kết quả bàn giao ngày 2026-12-04: **45/45 unit test, compile 71/71** ở cả workspace và `DeFiHackLabs-dataset/`; replay 20/20 hồ sơ xác minh offline và runtime bytecode UraniumPair đạt. Peer-review lần bàn giao: reviewer A approve #34, reviewer B approve #35. Các vấn đề category và độ chi tiết nhãn ghi nhận ngày 2026-12-05 nằm trong mục tình trạng hiện tại ở đầu tài liệu. Chưa replay exploit PoC.
