# Rà vòng hai — thống kê 265 ID source

**114/265 ID đủ checklist hồ sơ GT tĩnh đề xuất (43,02%);151 chưa đủ.** Không đổi số lượng so với vòng1. Có140 supplied source claims được hỗ trợ có điều kiện:114 đủ hồ sơ và26 còn thiếu evidence.120 claims unresolved;5 supplied claims bị phản chứng. **Formal confirmed vẫn0**, chờ review độc lập và receipt đúng policy. Đây không phải114 contract đã audit hoàn chỉnh hay đã chứng minh incident runtime.

Đọc [Excel19 sheet](statistics_265.xlsx), [bảng đủ265 ID](cases_265.csv), [114 ready](ready_114.csv), [151 pending](not_ready_151.csv). Mỗi dòng có chain/address, source/hash, Notion/location/mapping, PoC/blob/link, binding scope, compile snapshot, file/logic/deployment scope, category, điều kiện, gap, việc cần làm và ghi chú vòng2. [JSON chi tiết và evidence pointers](review.json) / [quyết định](decisions.json) / [manifest](manifest.json).

Vòng2 do một reviewer thực hiện, chưa có human/independent approval. Đọc lại265 quyết định/checklist/counterevidence; đọc source function context cho140 claims được hỗ trợ, cùng fixture controls và một số held cases quan trọng.125 cases còn lại có decisive gap đủ giữ pending; không nhận đã audit toàn bộ mỗi source. [Các function context đã kiểm](function_context_checks.json) chỉ là bằng chứng đọc, không phải statement GT. Source/Notion/PoC lấy từ snapshot đã khóa hash; không chạy exploit/compiler/RPC hoặc tải lại Notion.

## Tiêu chuẩn và đơn vị đếm

Ready theo profile `manual-static-evidence-v1-round2`: (1) có retained Notion với locator function/statement, (2) link GitHub PoC giải được, kể cả correction có attribution như DPC, (3) source/hash và saved exact-source compile pass, (4) source/PoC relation được đối chiếu ở scope ghi rõ, (5) supplied mechanism, controls, category, vị trí hàm và preconditions được source hỗ trợ, (6) root cục bộ hoặc static component graph đã đóng gói. Compile, tên hàm trùng hay địa chỉ xuất hiện đơn lẻ không đủ tự quyết định.

Direct literal binding yếu hơn historical runtime/source equality; receipt chỉ chứng minh hop/block được ghi. Các điều kiện allowance/state/liquidity còn được giữ có điều kiện, chưa gọi là đã verify runtime. **Hồ sơ ready114 là đầu vào để duyệt**, không bypass policy formal v2 yêu cầu independent review/approved preconditions/incident identity.5 claim bị phản chứng và151 pending đều **không** trở thành negative/safe examples.

Mẫu số265 là source IDs thuộc bundles01–03; có243 PoC-path groups tạm thời.114 ready thuộc112 groups; chưa chốt đây là112 vụ độc lập. GT view có116 findings và150 function/modifier locations (149 function/constructor +1 modifier). Dòng evidence không tự là scored statement. **0 statement GT được duyệt mới ở vòng2.**

## Theo bộ và chain

| group | total | static_ready | not_ready | source_claim_supported | notion_present | saved_compile_passed |
| --- | --- | --- | --- | --- | --- | --- |
| 01_verified | 55 | 49 | 6 | 49 | 55 | 55 |
| 02_ai_labels_need_verification | 101 | 24 | 77 | 44 | 58 | 80 |
| 03_missing_evidence_manual_review | 109 | 41 | 68 | 47 | 87 | 87 |

| group | total | static_ready | not_ready |
| --- | --- | --- | --- |
| arb | 12 | 4 | 8 |
| avax | 1 | 1 | 0 |
| base | 12 | 3 | 9 |
| bsc | 103 | 52 | 51 |
| eth | 114 | 49 | 65 |
| gnosis | 1 | 0 | 1 |
| opt | 6 | 3 | 3 |
| poly | 16 | 2 | 14 |

## Bộ cũ và thay đổi

| group | total | static_ready | not_ready |
| --- | --- | --- | --- |
| Final33 | 33 | 28 | 5 |
| PR2 proposal36 | 36 | 33 | 3 |
| PR4 proposal160 | 160 | 110 | 50 |

| round1 | round2 | count |
| --- | --- | --- |
| True | True | 114 |
| True | False | 0 |
| False | True | 0 |
| False | False | 151 |

Final33 giữ nguyên;5 ID chưa đủ ở profile này:15 CAROLProtocol,76 PancakeBunny,153 Orion,162 Omni NFT,217 Rari. Những ID này cần joint accounting/component package. Proposal36/160 là view khác, không là lệnh thêm/xóa bộ33.

**Đính chính DxSale122:** lời giải thích vòng1 nói có timelock guard là quá mạnh. Source174–175 chỉ dùng `if` để đổi `locked`; không gate payout180 bằng thời gian. PoC61 gọi generated mapping getter `DXLOCKERLP`, log62 không chứng minh claim drain. Vẫn giữ supplied claim chưa được chứng minh; không suy toàn contract an toàn. Vòng2 không tạo finding độc lập ngoài scope claim hoặc payload mới. Bản vòng1 giữ byte nguyên để truy vết, sử dụng giải thích corrected ở vòng2.

**LQDX150:** giữ `alert_poc_demonstration`, fixture tự tạo victim balance/approval;LP/refund về victim.114 ready gồm113 hồ sơ có reported incident context +1 demo;113 không phải113 incident đã verified runtime. **LuckeyTiger194:** fixture cấp5 ETH cho target bằng `vm.deal` và warp timestamp; bổ sung giới hạn funding/entropy historical. Không coi actor prank hay funding helper tự động làm GT sai.

Source phụ BunnyMinterV2 và Rari Comptroller có trong excluded-reference ngoài265; đã kiểm path/hash và scope receipt. Bunny vẫn thiếu Vault historical/source-consumption package;Rari chưa bind Comptroller proxy trong fixture với source e16. Có file phụ không làm tăng ready hay mẫu số. Chi tiết ở `external_helpers` trong decisions/review JSON.

## 151 ID chưa đủ: một blocker chính mỗi ID

Đây là **phân việc review**, không phải151 ID chỉ có một lỗi evidence. Thứ tự ưu tiên được quyết định từng ID trong decisions, không tính từ keyword source. Xem `overlapping_gaps` để biết một mẫu có nhiều vấn đề.

| label | count |
| --- | --- |
| Thiếu package component/consumer và call edges | 48 |
| Thiếu compile pass hoặc có compile failure | 35 |
| Thiếu Notion, locator hoặc link PoC | 25 |
| Chưa chốt historical source/implementation/upgrade binding | 17 |
| Sai/chưa chốt target, version hoặc claim bị phản chứng | 12 |
| Chưa chốt invariant, quyền hoặc full accounting trace | 12 |
| Notion mô tả contract/hàm khác | 2 |

Các gap chồng lấp — **không cộng thành151**:

| gap | count |
| --- | --- |
| missing_notion | 65 |
| no_saved_compile_pass | 43 |
| notion_without_explicit_locator | 17 |
| notion_without_poc_link | 2 |
| recorded_component_consumer_gap | 50 |
| supplied_claim_defeated | 5 |
| unresolved_historical_binding_in_audit | 35 |
| unresolved_source_claim | 120 |
| wrong_notion_target | 2 |

## Chuỗi Notion → GitHub PoC → source

| metric | count | denominator | meaning |
| --- | --- | --- | --- |
| source_hash_ok | 265 | 265 | Bằng chứng snapshot, không mới chạy compiler hoặc live RPC |
| notion_present | 200 | 265 | Bằng chứng snapshot, không mới chạy compiler hoặc live RPC |
| saved_compile_passed | 222 | 265 | Bằng chứng snapshot, không mới chạy compiler hoặc live RPC |
| poc_retained_blob_match | 265 | 265 | Bằng chứng snapshot, không mới chạy compiler hoặc live RPC |
| notion_missing | 65 | 265 | Không nhận không tồn tại trên Notion hiện tại |
| notion_explicit_locator | 183 | 265 | 183 ID: 134 function,46 statement,3 mixed; code match không chứng minh root |
| notion_present_no_explicit_locator | 17 | 200 | Chỉ text/code retained; chưa đọc ảnh |
| notion_poc_retained_resolved | 197 | 200 | Không tính DPC anchor typo |
| notion_poc_reviewer_resolved | 1 | 200 | DPC, giữ URL gốc và attribution correction |
| notion_without_poc_link | 2 | 200 | 1inch Fusion V1 và SiloFinance |
| notion_images_uninspected_ids | 57 | 265 | Không suy ảnh không chứa code |

200 Notion snapshots có183 explicit locator (134 function,46 statement,3 mixed),17 chỉ narrative/text hiện giữ.65 còn lại không có snapshot gắn ID; không khẳng định trên Notion hiện tại không tồn tại.197 link được audit resolve +DPC1 correction =198/200;1inch Fusion/Silo2 không có link trong retained page.265 source hashes và265 PoC blob khớp snapshot tại commit DeFiHackLabs `def3b01fd63d10013dcb24da03d7ed64b19d199a`, thời điểm kiểm được ghi mỗi dòng; chưa tải mới vòng2.57 ID có ảnh chưa xem.

Saved compile:222 pass,42 thiếu compiler và1 Premia failure; không chạy compile mới.55 records cũ có schema khác167 records ghi result=passed; sử dụng normalized saved_compile_passed đã audit/hash-bind, không đếm result string thiếu thành fail.

Mapping text/code/selector được giữ riêng, **không phải số GT đã xác nhận**:

| group | total | static_ready | not_ready |
| --- | --- | --- | --- |
| all_explicit_annotations_mapped | 70 | 57 | 13 |
| explicit_location_not_mapped | 5 | 0 | 5 |
| function_mapping_in_target_or_base | 103 | 56 | 47 |
| function_mapping_only_in_other_owner | 3 | 0 | 3 |
| function_selector_needs_abi_resolution | 1 | 0 | 1 |
| no_explicit_location_in_retained_notion | 82 | 0 | 82 |
| partial_explicit_annotation_mapping | 1 | 1 | 0 |

## Single/multi phải tách ba trục

| group | total | static_ready | not_ready |
| --- | --- | --- | --- |
| multi_file | 158 | 58 | 100 |
| single_file | 107 | 56 | 51 |

107 single-file có103 file chứa nhiều contract definitions; chỉ4 có một definition.158 multi-file không đồng nghĩa158 lỗi multi-contract. Flattening/source dependencies không phải deployed-address graph.

Logic assessment giữ từ evidence gốc (chưa coi là topology chắc chắn cho toàn265):

| group | total | static_ready | not_ready |
| --- | --- | --- | --- |
| multi_contract_logic | 26 | 0 | 26 |
| not_established_from_retained_review | 46 | 0 | 46 |
| offchain_or_privileged_key_issue | 2 | 0 | 2 |
| secondary_or_duplicate_target_needs_role_review | 13 | 2 | 11 |
| single_target_logic_in_current_static_review | 153 | 112 | 41 |
| unresolved_vulnerable_target | 25 | 0 | 25 |

153 ID có root được assessment định vị ở một target;26 ID explicitly multi-contract;86 ID khác chưa chốt, gồm target/scope/component/privileged cases. Đây không phải153 single deployed contracts đã chứng nhận. Static THB graph có2 selected IDs69/92, nhưng mỗi ID giữ claim riêng; chưa có independent graph approval.50 ID có component/consumer gap ghi nhận (48 primary component +187/189 còn gap), có thể trùng Notion/compile/binding gaps.

Deployment và binding được xuất riêng để người review không gộp proxy/source với một deployment:

| group | total | static_ready | not_ready |
| --- | --- | --- | --- |
| direct_target_in_current_metadata | 216 | 96 | 120 |
| historical_indirect_relation_retained | 27 | 17 | 10 |
| proxy_or_implementation_relation_needs_historical_proof | 19 | 0 | 19 |
| proxy_stub_without_selected_logic | 2 | 0 | 2 |
| target_with_external_library_annotation | 1 | 1 | 0 |

| group | total | static_ready | not_ready |
| --- | --- | --- | --- |
| direct_static_literal | 202 | 96 | 106 |
| retained_archive_relation | 19 | 12 | 7 |
| retained_legacy_archive_relation | 9 | 6 | 3 |
| unresolved_historical_relation | 35 | 0 | 35 |

## Category và fixture

| category | source_ids_with_primary_category | findings |
| --- | --- | --- |
| access_control | 35 | 35 |
| arbitrary_call | 9 | 9 |
| bad_randomness | 5 | 5 |
| business_logic_flaw | 11 | 11 |
| dos | 1 | 2 |
| insufficient_validation | 7 | 7 |
| miscalculation | 13 | 13 |
| price_manipulation | 3 | 4 |
| reentrancy | 15 | 15 |
| rounding | 3 | 3 |
| sandwich | 2 | 2 |
| slippage | 3 | 3 |
| under_overflow | 7 | 7 |

Category là profile nội bộ có version;không nhận tương thích DASP chỉ vì xuất SmartBugs JSON. Findings có116 vì split LPMine/Akutar; primary-source counts tổng114.

| method | all_ids | ready_ids |
| --- | --- | --- |
| deal | 17 | 5 |
| deal_helper | 67 | 32 |
| etch | 3 | 0 |
| prank | 34 | 6 |
| roll | 18 | 5 |
| rollFork | 1 | 1 |
| setNonce | 1 | 0 |
| startPrank | 28 | 10 |
| warp | 27 | 13 |

Một ID có thể có nhiều methods; bảng này là token scan một danh sách hữu hạn, không là pass/fail hoặc bằng chứng replay. Xem [fixture notes từng ID](fixture_review.json) và preconditions trong CSV. Funding/time/actor setup khác injected victim consent/state; phải đọc context. Không phát hành train/test split: giữ cùng PoC, source clone và component family cùng phía; source equality không tự là duplicate incident.

## Dùng và kiểm lại

[ready_function_gt.json](ready_function_gt.json) giữ114 source-version IDs/116 findings/150 locations để review, có link/hash về round1 và round2. Nó không thay canonical v2, source, final33, GT nền hay approval receipts. [statistics.json](statistics.json) là số liệu máy đọc;Excel19 sheet thuận tiện lọc từng mẫu.

```sh
python3 -B _tools/build_round2_gt_report.py --check
```

Check xác nhận input/output hashes,coverage,range/line pointers,ready conditions,GT membership và số liệu từ quyết định đã viết. Nó không tự tìm lỗi hay xác nhận exploit. [validation_results.json](validation_results.json) ghi kiểm artifact thực chạy; kết quả49 unit tests cũ của PR không được nhận là đã chạy lại ở vòng2.
