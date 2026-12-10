# Dataset v2: hồ sơ vụ hack, source và ground truth để review

**Cập nhật vòng hai trên đủ 265 ID:** [báo cáo và thống kê chi tiết](report/manual_gt_round2_2026-12-09/README.md), [Excel 19 sheet](report/manual_gt_round2_2026-12-09/statistics_265.xlsx), [bảng 265 dòng](report/manual_gt_round2_2026-12-09/cases_265.csv) và [GT cấp hàm đề xuất](report/manual_gt_round2_2026-12-09/ready_function_gt.json). Giữ **114 hồ sơ GT tĩnh đề xuất / 151 chưa đủ**; **formal confirmed vẫn 0**. Vòng hai do một reviewer thực hiện, không phải independent approval. 114 gồm 113 hồ sơ có reported incident context và 1 LQDX alert/demo; chưa xác minh runtime các incident này.

Vòng hai đính chính giải thích timelock của DxSale, bổ sung giả định fixture LuckeyTiger, chia 151 ID thành bảy nhóm blocker chính và giữ các gap chồng lấp riêng. [Vòng một](report/manual_gt_2026-12-09/README.md) được giữ nguyên để truy vết; dùng giải thích corrected của vòng hai. Các số 160/328 bên dưới mô tả snapshot proposal trước hai lượt rà, không phải bộ GT đã duyệt.

Dataset hiện có nhiều snapshot annotation và nhiều proposal dùng policy khác nhau. PR này đưa chúng vào một cấu trúc có thể truy vết **vụ/PoC → contract/phiên bản source → finding → vị trí → bằng chứng → quyết định review**, đồng thời đóng gói bảng kiểm cho đủ 265 ID.

Đây là bản **đề xuất để người dùng review**. Bộ 33 trong `final.json` và các GT/source cũ được giữ nguyên. PR này không nhận là đã chứng nhận GT cho toàn bộ 265 contract.

## 1. Đọc gì trước

1. [Excel kiểm 265 ID](report/evidence_chain_2026-12-09/evidence_chain_265.xlsx): sheet `Checklist_265` và `Viec_can_lam`.
2. [Catalog Markdown đủ 265 ID](dataset_v2/CATALOG.md): project, chain/address, source, Notion, scope và finding.
3. [Danh sách finding đề xuất](dataset_v2/findings.csv), [hàng chờ review](dataset_v2/review_queue.csv), [manifest và số lượng](dataset_v2/manifest.json).
4. [Canonical dataset](dataset_v2/dataset.json), [schema](dataset_v2/schema.json), [policy](dataset_v2/policy.json).
5. [Chi tiết audit](report/evidence_chain_2026-12-09/audit.json), gồm block Notion, hàm, dòng raw/flatten, tên owner, link PoC và giới hạn bằng chứng.

## 2. Số lượng và ý nghĩa

| Thành phần | Số lượng | Ý nghĩa |
|---|---:|---|
| ID contract được giữ | 265 | Đủ bundles 01/02/03, gồm cả các mẫu hold/reject/exclusion để đối chiếu |
| Nhóm case theo PoC | 243 | Seed từ đường dẫn PoC đã lưu; chưa xem đây là 243 vụ độc lập đã adjudicate |
| Assessment | 265 | Mỗi ID có disposition cũ, finding liên quan và các bằng chứng thiếu |
| Contract có nhãn statement đề xuất | 160 | Giữ bộ 160/328 của PR #4 như một candidate view riêng |
| Vị trí statement đề xuất | 328 | Có source hash, vai trò root/sink/context và nguồn nhãn |
| Finding canonical | 161 | Akutar tách hai cơ chế DoS độc lập; không thêm contract mới |
| Contract có function GT đề xuất | 160 | 209 finding/function entries; function span lấy từ đúng source |
| Evidence records | 1.486 | File/hash và JSON Pointer để kiểm tra lại nguồn |
| Nhóm multi-contract hoặc nhiều target | 29 | Có component/call-path assessment và trạng thái chưa đủ package |
| Finding mới được confirmed | 0 | Chờ review; không tự tạo approval |

Các số trên là các view liên quan, không cộng thành contract mới. Bộ final lịch sử vẫn là **33**. GT đề xuất của PR #2 có 36 contract, gồm 17 ID của final33 và 19 ID khác; proposal Notion 160 bao gồm các ID của các proposal trước đó.

**Không dùng proposal 36 hoặc 160 như lệnh thay thế/xóa bộ 33.** `dataset_v2` có workflow riêng; không gọi `promote_final.py` và không ghi vào `final.json`.

## 3. Kết quả kiểm chuỗi bằng chứng

- 200/265 ID có nội dung Notion được gắn trong snapshot; 65 ID chưa có. Đã đối chiếu thêm bảng Notion 734 dòng: hai trường hợp chỉ mới có candidate cùng tên/PoC, chưa tự gán vì cần đối chiếu ngày/PoC.
- Trong 200 ID có Notion: 49 có vị trí câu lệnh, 134 ở cấp hàm; 17 chưa chỉ rõ từ text đã lưu. Hàm được chấp nhận là một mức GT hợp lệ.
- 197/200 liên kết Notion → PoC được đối chiếu, kể cả các tên file/anchor cũ đã đổi. DPC có lệch ngày trong README; 1inch Fusion V1 và SiloFinance chưa có link PoC trong nội dung Notion đã lưu.
- 265/265 PoC tồn tại trong GitHub tree tại commit `def3b01fd63d10013dcb24da03d7ed64b19d199a`, cùng Git blob với snapshot. Thời điểm kiểm tree được giữ trong báo cáo; builder không gọi mạng để khẳng định lại trạng thái hiện tại.
- 265/265 source flatten khớp hash manifest. Việc có source/hash không tự chứng minh đúng target lúc hack: source đã vá, proxy stub, sai incident/implementation vẫn mang trạng thái cần xử lý.
- 173 ID có mapping annotation/hàm, một ID có mapping một phần. Các trường hợp khác owner, không tìm thấy hàm hoặc còn selector chưa resolve được giữ riêng. Khớp văn bản không tự chứng minh category hoặc root cause đúng.
- 57 ID có ảnh Notion chưa đọc. Nếu text chưa đủ chỉ vị trí, cần khôi phục ảnh gốc; không kết luận ảnh không chứa code.

Một cải thiện cụ thể trong PR: selector `0xc9586258` của MulticallWithETH đã được resolve offline bằng ABI verified thành `aggregate((address,bytes,uint256,bool)[])`. Có test vector Keccak Ethereum; không dùng nhầm NIST SHA3-256.

Ví dụ vấn đề cần người review:

- **Chainge:** Notion nói `setReward`, source đích hiện giữ là `MinterProxyV2` và PoC đi qua `swap`. Cần đối chiếu lại quan hệ Notion/target thay vì ép một dòng code khớp.
- **GMX:** OrderBook, PositionManager và Vault cùng được giữ trong một nhóm PoC; không loại source thành negative hoặc bản sao chỉ vì cùng một vụ.
- **MixedSwapRouter:** giữ những mapping rõ; fragment mơ hồ được ghi riêng, không tự xuất thêm dòng.

## 4. Single contract và multi contract

Dataset lưu riêng ba trục:

1. **Đóng gói source:** 107 single-file, 158 multi-file. Trong 107 file đơn, 103 có nhiều định nghĩa contract. Số file không phải số địa chỉ deploy.
2. **Kiến trúc triển khai:** direct target, proxy/implementation, library/module hoặc quan hệ chưa đủ bằng chứng lịch sử.
3. **Phạm vi logic lỗi:** theo các assessment tĩnh hiện có, 153 ID định vị logic ở một target, 26 ID cần nhiều contract; các ID khác còn vướng scope, binding, target, secondary role hoặc lỗi ngoài code. Đây không phải một cuộc audit ngữ nghĩa độc lập mới cho mọi ID.

`component_package_complete` không tự bật cho các nhóm multi-contract. Package cần có node với chain/address/role/source hash, edge gọi có bằng chứng, và reviewer xác nhận quan hệ lịch sử. Các component bên ngoài còn thiếu được ghi trong `component_requirements`.

## 5. Ground truth và nguồn nhãn

Mỗi finding có category/profile, root cause, đường gọi, counterevidence, evidence IDs và một hoặc nhiều vị trí:

- `level=function`: contract, function/signature và span trong source. Không tự thêm nhãn câu lệnh.
- `level=statement`: vị trí 1-based trên đúng file/hash. `roles` phân biệt `root`, `sink`, `context`; `scored` xác định vị trí thuộc profile export.
- `origin=notion_code_mapping`: dòng được truy về code Notion.
- `origin=static_review_proposal` hoặc `manual_curation_proposal`: nhãn do rà source/PoC; không gán ngược thành marker Notion.

Parser phân biệt function, constructor, receive/fallback và modifier. Ví dụ root của Auctus ở thân modifier `setExchange` vẫn là statement hợp lệ; modifier không bị xuất thành một function entrypoint.

`preconditions` của các finding nhập từ proposal cũ được đánh dấu **chưa adjudicate riêng**. Counterevidence được giữ ở trường riêng. Reviewer cần bổ sung điều kiện state, balance, approval, quyền và fork block trước khi confirmed; không đổi tên counterevidence thành preconditions để giả rằng trường này đã đầy đủ.

Một finding nhập có thể còn là claim group cần review/split. Hai cơ chế Akutar đã được tách rõ: push-refund DoS ở 602/603 và counter khóa tiền project ở 617.

GT chỉ mô tả các claim đã xác định của incident. Không coi vùng code chưa gắn nhãn, các ID hold/reject hoặc exclusions là safe/negative. Metadata `negative_label` giữ `null`.

## 6. Các view xuất ra

| File | Cách sử dụng |
|---|---|
| [statement_proposed.smartbugs.json](dataset_v2/views/statement_proposed.smartbugs.json) | Candidate 160/328, schema SmartBugs 5 trường; giữ các vị trí selected của proposal gốc |
| [statement_roots_proposed.smartbugs.json](dataset_v2/views/statement_roots_proposed.smartbugs.json) | Profile chỉ chấm root, bỏ context và sink-only |
| [function_proposed.json](dataset_v2/views/function_proposed.json) | GT ứng viên cấp hàm, có finding/case/source hash và span |
| [multi_contract_proposed.json](dataset_v2/views/multi_contract_proposed.json) | Nhóm nhiều target/multi-contract, call-path notes và phần component còn thiếu |
| [statement_confirmed.smartbugs.json](dataset_v2/views/statement_confirmed.smartbugs.json) | Hiện `[]`; chỉ có nhãn khi receipt hợp lệ |
| [function_confirmed.json](dataset_v2/views/function_confirmed.json) | Hiện không có entries; workflow approval tương tự |

SmartBugs là **format export**, không mặc định mọi category tương thích DASP. Nhãn Notion như `arbitrary_call`, `precision` và `price_manipulation` không bị ép vào `unchecked_low_level_calls` hoặc `arithmetic`.

`path` trong hai SmartBugs views được tính từ nơi chứa JSON và trỏ source hiện có trong repo. Clone cả repo để sử dụng; không tải riêng JSON rồi giả định source đã được copy theo. Các view function dùng `path_base=repository_root`.

## 7. Quy trình review rồi xác nhận

1. Review case/grouping, block và các test thực sự thuộc incident. Thêm `case_reviews` vào [curation.json](dataset_v2/curation.json) với reviewer, reviewer độc lập, evidence notes và check thật.
2. Với multi-contract, bổ sung `component_packages`: nodes/source/roles, edges và bằng chứng. Không bật complete khi thiếu component hoặc quan hệ lịch sử.
3. Dùng `finding_updates` để sửa category, root cause, preconditions, counterevidence, call path hoặc locations của finding cũ. Có thể giữ finding ở `held`; lịch sử GT cũ vẫn không đổi. `additional_findings` dùng cho claim mới, kể cả GT chỉ ở cấp hàm.
4. Chạy builder và lấy `finding_id`, `label_sha256`, evidence IDs mới từ canonical.
5. Sau review thật, thêm receipt vào [review_decisions.json](dataset_v2/review_decisions.json). Source, target lịch sử, vị trí, root cause, preconditions, category và independent review phải được xác nhận. Xem [template](dataset_v2/review_receipt.example.json).
6. Chạy builder/check lại. Chỉ confirmed views nhận những finding có receipt đúng digest, case đã review, compile cũ đúng hash và component package đã review nếu cần.

Receipt cũ bị từ chối khi nhãn/source/evidence/policy/case context thay đổi. Không tự bật checks trong template. Không bắt buộc replay exploit theo phạm vi hiện tại; luôn ghi riêng đã/chưa replay.

Trước khi dùng cho train/test, cần review ranh giới case, source trùng và các họ fork/near-clone. Không chia các component của một incident hoặc source trùng sang hai phía. PR này chưa phát hành train/test split.

## 8. Kiểm tra và tái lập

Python 3.10+, `openpyxl` cho workbook; `jsonschema` để kiểm thêm schema khai báo. Semantic validator vẫn chạy khi không có `jsonschema`.

```sh
python3 -B _tools/audit_evidence_chain.py --check
python3 -B _tools/build_dataset_v2.py --check
python3 -B -m unittest discover -s tests -p test_dataset_v2.py -v
```

Để sinh lại outputs sau một chỉnh sửa có chủ đích, bỏ `--check`. Audit sử dụng auxiliary snapshot đã đóng gói trong repo, không cần `_cache` ngoài repo hoặc file `/tmp`. `--check` không ghi đè outputs.

Test mới kiểm source/identity/hash, JSON Pointer, chức năng giữ hàm mà không tự sinh statement, marker header/comment, stale approval, case context và ràng buộc multi-contract. Kết quả các check cuối nằm trong [validation_results.json](report/dataset_v2_2026-12-09/validation_results.json).

Không chạy compiler, exploit hoặc RPC mới trong PR này. Những thiếu hụt Notion, ảnh, target/binding và semantic review vẫn hiển thị trong review queue, thay vì gán nhãn để đạt số lượng.

## 9. Phạm vi Git

PR mới xếp trên `review/notion-taxonomy-proposal-2026-12-06` (PR #4), để phần diff chỉ chứa audit và cấu trúc v2 mới. `main`, PR #4, Solidity sources, các bundle manifests và năm GT nền không được sửa trong PR này. Chưa merge hoặc promote.
