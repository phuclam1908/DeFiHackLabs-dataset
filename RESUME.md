# RESUME — rà soát và đề xuất dataset, cập nhật 2026-12-11

## Trạng thái 2026-12-11 — merge main, sửa builder, compile lại

### Git

`main` đã fast-forward từ `464affe` lên **`615adae`**, gộp toàn bộ PR #2–#5 (20 commit, 1.392 file, +1.352.524 dòng). PR #4 và #5 nay hiện là đã merge. **Cả hai chưa từng được review** — merge theo quyết định của chủ repo, không phải vì đã qua kiểm.

Nhánh `review/incident-dataset-v2-2026-12-09` và `main` cùng trỏ `615adae`; local và remote đã trùng SHA.

### Sửa 3 builder bị vỡ tính tái lập

Lượt dọn câu chữ tài liệu trước đó (`e34dec9`) đã sửa 10 file `.json` là **output của builder** mà không sinh lại chúng. Hệ quả: `build_semantic_proposal`, `build_expansion_review` và `build_manual_gt_review` đều fail `--check` tại `HEAD`.

| Builder | Cách xử lý |
|---|---|
| `build_semantic_proposal` | sinh lại output (không bị khóa) |
| `build_expansion_review` | sinh lại output (không bị khóa) |
| `build_manual_gt_review` | **hoàn nguyên câu chữ trong script** — output `report/manual_gt_2026-12-09/review.json` bị khóa hash, sinh lại sẽ vỡ vòng hai |

Commit `615adae`. Sau khi sửa: **10/10 builder `--check` PASS**.

Lưu ý cho phiên sau: báo cáo "4/4 builder PASS" ở mục 2026-12-10 là **không đủ** — chỉ 4 trong 10 builder có `--check` được test. Luôn test cả 10.

### Compile lại toàn bộ: 264/265

Trước đây dataset chỉ có receipt kế thừa (222 đạt, 43 mẫu không thử được vì thiếu compiler). Nay đã compile thật từng mẫu bằng đúng setting đã ghi:

```
pass                                    264 / 265
thiếu compiler                            0   (trước: 43)
dùng --via-ir                            19 mẫu
proxy: lấy setting của implementation     29 mẫu
đổi phiên bản theo pragma                 1 mẫu (ghi rõ trong report)
```

Đối chiếu receipt kế thừa: **0 mẫu thụt lùi, 42 mẫu từ fail sang pass.**

Ba setting receipt cũ áp sai:

1. **`viaIR`** — Etherscan lưu cờ này trong settings standard-JSON *lồng trong* `SourceCode`, không phải field cấp trên. 19 mẫu bị compile thiếu `--via-ir` nên chết ở "stack too deep".
2. **Proxy** — với proxy, file đã flatten là *implementation*, nên setting của implementation mới là setting đúng, không phải của stub. Ảnh hưởng 29 mẫu. Ca điển hình: ZkLinkNova — proxy ghi `paris`, nhưng code implementation dùng `tload` nên cần `cancun`.
3. **Pragma xung đột** — nơi phiên bản đã ghi không thoả pragma của chính file, hạ xuống phiên bản thoả và ghi `version_overridden` để sai lệch vẫn thấy được. Một mẫu: Spherax USDs (ghi 0.8.19, dùng 0.7.6).

Đã cài đủ **53 phiên bản solc** dataset cần, gồm sửa thư mục `solc-0.4.18` rỗng do tải lỗi trước đó. Compiler của 6 mẫu không có `config.json` gốc được lấy từ `dataset_bundles_2026-12-05/01_verified/prior_compile_report.csv`, có ghi `settings_source`.

**Premia vẫn là mẫu duy nhất không compile được:** overload hàm tự do của PRB-Math trở nên nhập nhằng sau khi flatten. Receipt kế thừa cũng ghi fail. Không xử lý vòng tránh.

### Bộ dữ liệu đã sắp xếp lại — repo riêng

Bộ dùng/phát hành đã tách khỏi repo này, sang `defi-vuln-dataset/` (cùng thư mục cha), commit `dcd9354`, **chưa có remote**. Repo này **không thay đổi cấu trúc**: 8 thư mục loại ở root và `dataset_bundles_2026-12-05/` giữ nguyên vì builder kiểm hash chúng.

```
single_contract/<loại>/<YYYY-MM-DD>/{labeled/,source/,compiler.json,meta.json}
multi_contract/<loại>/<YYYY-MM-DD>/{target/<address>/,related/README.md,case.json}
labels/  6 file theo mức xác minh    csv/  9 file    scripts/  27 script    tools/  compile_check.py
```

239 single-contract, 26 multi-contract (20 vụ), nhãn 265/265 khớp SHA-256.

### Phân tích single vs multi contract

Hai thước đo độc lập **khớp nhau chính xác**: `logic_scope_retained = multi_contract_logic` (26) ↔ `case.scope = multi_contract_candidate` (26).

**Toàn bộ 114 mẫu ready đều là single-contract.** Nên chấm công cụ chỉ đọc một file là công bằng — không mẫu nào bị trừ điểm oan vì nguyên nhân nằm ở contract khác. 26 mẫu multi-contract là tập mở rộng tự nhiên cho bài toán suy luận liên contract, hiện còn thiếu đóng gói component.

`reentrancy` là loại duy nhất có tỷ lệ multi-contract đáng kể (8/24 = 33%) — hợp với bản chất của nó. 17/26 mẫu multi-contract chưa được gán loại.

### Chưa làm

- Chưa replay exploit nào; chưa chạy lại Slither; chưa gọi RPC/explorer mới.
- **`formal_confirmed` vẫn 0.** Nút thắt là điều kiện `reviewer != independent_reviewer`, cưỡng chế bằng code ở `_tools/build_dataset_v2.py` dòng 262-276. Cần một **reviewer thứ hai** ký receipt vào `dataset_v2/review_decisions.json`, cộng bước 1–3 (review ranh giới case, ghi preconditions, đóng gói component).
- Hai quyết định vẫn chờ chủ repo: **chốt taxonomy** (giữ DASP hay nhận profile 18 loại) và **chọn bộ GT chính thức** (33 / 28 / 110 / 114).

### Nguồn gốc nhãn — số liệu để trả lời "nhãn lấy từ đâu"

Chuỗi dựng nhãn: trang Notion (root cause + đoạn code) → địa chỉ contract (header PoC / link Notion)
→ source đã verify từ Etherscan (có SHA-256) → reviewer đọc source chốt vị trí → nhãn.
PoC dùng để đối chiếu, **không** dùng lấy số dòng (hàm PoC gọi thường là hàm cửa vào, không phải điểm lỗi).

Trên bộ 110 mẫu dùng để chấm:

| Chỉ số | Giá trị | Ý nghĩa |
|---|---:|---|
| Notion chỉ vị trí ở cấp **function** | **73** | vị trí cấp câu lệnh là **suy luận của reviewer**, không do nguồn nói |
| Notion chỉ rõ cấp statement | 34 (+3 cả hai) | |
| `all_explicit_annotations_mapped` | 55 | map được từ chú thích tường minh |
| `function_mapping_in_target_or_base` | 54 | phải tự map từ tên hàm |
| `source_claim_status` | **`supported_conditional` 110/110** | lỗi đứng vững *có điều kiện*, chưa xác minh runtime |
| `binding_scope = direct_static_literal` | **92** | khớp địa chỉ theo chuỗi ký tự, không đối chiếu được block lịch sử |
| binding archive mạnh hơn | 18 | |

Bốn lý do nhãn vẫn là "đề xuất", không phải vì nhãn đoán bừa: (1) 73/110 vị trí câu lệnh do reviewer
suy ra; (2) điều kiện tiền đề chưa xác minh runtime; (3) liên kết lịch sử yếu ở 92 mẫu;
(4) chỉ một reviewer rà hai lượt — `reviewer != independent_reviewer` bị cưỡng chế bằng code.

Phần đã kiểm bằng máy thì đạt hết: 265/265 source hash, 265/265 PoC blob, 110/110 compile,
328/328 vị trí là dòng code thật, 224/224 dòng bằng chứng nằm trong span hàm.

## Rà soát độc lập PR #4 và PR #5 — 2026-12-10

Phạm vi: chỉ đọc và kiểm chứng. **Không sửa dữ liệu, không commit/push, không compile, không replay exploit, không gọi RPC mới.** Lệnh ghi duy nhất đã chạy là `git fetch origin` (chỉ cập nhật remote ref).

### Trạng thái PR

| PR | Nội dung | Trạng thái |
|---|---|---|
| #1 | Test markdown feedback | closed, không merge |
| #2 | GT 36 mẫu + rà 55 mẫu | merged 2026-12-06 |
| #3 | Evidence 313 ID + 11 đề xuất | merged 2026-12-06 |
| #4 | 160 Notion-taxonomy proposals, 105 non-exported | **OPEN**, 23 file, +55.622 |
| #5 | Rà vòng hai 265 mẫu, 114 hồ sơ GT tĩnh | **OPEN, mới nhất**, 71 file, +256.948 |

- **PR #4 và #5 chưa từng được review bởi ai.** Review tự động trên GitHub không chạy được vì *hết quota*; 0 line comment, 0 issue comment. `mergeable_state=clean` cho cả hai.
- **PR #5 có base là branch của PR #4** (`review/incident-dataset-v2-2026-12-09` → `review/notion-taxonomy-proposal-2026-12-06`). Phải merge #4 trước hoặc merge cả hai cùng lượt.
- **PR #4 vẫn lệch commit SHA giữa local (`53071c1`) và remote (`812e83b`), nhưng tree SHA giống hệt (`82851ff4`)** — do commit metadata synthetic khi push qua API. Nội dung verify ở local chính là nội dung trong PR. Đừng "sửa" bằng force push; nếu cần commit lên #4 thì cherry-pick lên đúng tip remote rồi push fast-forward.
- **PR #5 đã được đồng bộ ngày 2026-12-10:** commit dọn câu chữ được cherry-pick lên tip remote và push fast-forward (`85a9ceb..e34dec9`), nên local và remote của branch này giờ trùng SHA.

### Kiểm chứng cơ học — đạt

- 4/4 builder `--check` passed: `audit_evidence_chain`, `build_dataset_v2`, `build_round2_gt_report`, `build_notion_taxonomy_proposal`.
- **119/119 unit test toàn repo OK**, gồm 18 test `test_dataset_v2.py` và 14 test `test_notion_taxonomy_proposal.py` mới.
- Baseline nguyên vẹn: 3/3 hash khớp (`final.json` = `6973bf29…`, body_only = `2e0e162e…`, with_declarations = `26eeeb2a…`), **0 file `.sol` bị sửa**. Diff thuần cộng thêm: 94 file, +312.570, −0.

### Kiểm chứng độc lập (parser tự viết, không dùng tooling của repo)

| Kiểm tra | Kết quả |
|---|---|
| 328 vị trí statement là dòng code thật | 328/328 (0 header, 0 comment, 0 blank, 0 out-of-range) |
| Root-only view | 239/239 code |
| 114 source file tồn tại + SHA-256 | 114/114 khớp |
| 150 vị trí hàm: `start_line` là khai báo thật và tên hàm đúng ở đó | 150/150 |
| 224 dòng bằng chứng nằm trong span hàm và là code | 224/224 |
| Mẫu tự nhận confirmed / replayed / đã review độc lập | 0 |
| GT export so với tập ready | khớp đúng 114; 0 mẫu defeated và 0 mẫu not-ready lọt vào |

Kind hàm: 148 function + 1 constructor + 1 modifier, khớp con số tự báo. Category cộng đúng 114.

### Rà ngữ nghĩa — đọc source thật, 8/8 claim đúng

Mọi mục P1/P2 tồn đọng trong CLAUDE.md đã được xử lý đúng:

- **P1 `unchecked_low_level_calls`:** đã xác nhận trên source rằng kết quả call **có** được kiểm tra — Rico `vat.sol:1039` `if (!ok) bubble(result);`, Auctus `ACOWriter.sol:271` `require(success, ...)`. Nhãn cũ sai; cả 11 mẫu ready đã đổi sang `arbitrary_call` / `insufficient_validation` / `access_control`.
- **BIGFI:** đổi `access_control` → `miscalculation`. Dòng 831 burn chính `msg.sender` nên không phải thiếu quyền; 951–953 trừ giá trị *nominal* vào `_rOwned` và `_tTotal`.
- **SpaceGodzilla:** giữ `access_control` nhưng đính chính hệ quả — 1253/1254 là `0,0` (min=0) và 1255 là `_tokenOwner`, nên LP về owner, không phải attacker nhận LP.
- **Nomad Bridge:** `Replica.sol:1979` có `public initializer` nên nhãn "uninitialized" bị loại đúng; root thật là 1986 pre-approve root + 2056 đọc `messages[hash]` mặc định zero → `business_logic_flaw`.
- **SATX:** `985-986` nhánh `bot` thiếu `return` (trái với dòng 980 có `return`) nên rơi xuống `1025` transfer lần hai → `business_logic_flaw`.
- **CitadelFinance:** `reentrancy` → `price_manipulation`, có ghi nhận `nonReentrant` tồn tại ở 715.
- Họ còn bắt được **Notion sai**: SQTokenStaking — Notion nói `transferOwnership` không bảo vệ, nhưng dòng 117 có `onlyOwner` → claim bị phản chứng và loại khỏi GT.

Không tìm được claim nào sai trong các mẫu đã đọc.

### Hai việc user phải quyết

1. **Taxonomy đã rời khỏi DASP.** **62/114** contract ready bị đổi category so với thư mục DASP cũ: `arithmetic` tách thành 5 loại, `front_running` thành 3, `unchecked_low_level_calls` biến mất. Profile mới có 18 loại và `dataset_v2/policy.json` ghi rõ *"SmartBugs JSON format does not imply DASP category compatibility"*. Chính xác hơn về kỹ thuật nhưng **xung đột với mục tiêu gốc** (9 loại DASP + chấm bằng `evaluate.py` của SmartBugs-curated). Cần chốt: map 18 loại về DASP, hay bỏ DASP.
2. **File tiện dùng nhất là file ít được kiểm nhất.** `dataset_v2/views/statement_proposed.smartbugs.json` (160 mẫu / 328 vị trí) **chứa 50 mẫu mà vòng hai kết luận chưa đủ chuẩn** (25 thiếu Notion, 14 thiếu component package, 9 semantic boundary, 1 historical binding, 1 Notion sai target). Khuyến nghị dùng phần giao **110 contract / 215 vị trí** (vừa trong bộ 160 vừa ready vòng hai): access_control 46, reentrancy 34, business_logic_flaw 25, miscalculation 23, insufficient_validation 21, arbitrary_call 12, bad_randomness 9, under_overflow 9, price_manipulation 8, math 8, slippage 6, sandwich 5, rounding 4, dos 3, uninitialized 1, precision 1.

### Còn tồn đọng

- **formal confirmed vẫn 0**; cần independent review và receipt đúng policy. PR #4/#5 không chạy compile, exploit hay RPC mới.
- 151 mẫu chưa đủ, blocker chính: 48 component package, 35 compile, 25 Notion, 17 historical binding, 12 target/claim, 12 semantic boundary, 2 Notion sai target.
- 65 ID thiếu Notion; **57 ID có ảnh Notion chưa đọc** (có thể chứa code chỉ vị trí lỗi).
- `final33`: 28/33 ready; 5 mẫu cần joint accounting — CAROLProtocol, PancakeBunny, Orion Protocol, Omni NFT, Rari Capital.
- Premia vẫn lỗi flatten/compile; 43 mẫu thiếu compiler.

**Kết luận review:** cả hai PR đáng merge về mặt kỹ thuật — sạch, thuần cộng thêm, test đầy đủ, baseline không bị đụng, giải quyết đúng các P1 tồn đọng. Chặn duy nhất là quyết định taxonomy DASP ở mục 1.

## Dọn câu chữ tài liệu — 2026-12-10

Đã chuẩn hóa cách gọi reviewer và cách diễn đạt nguồn gốc nhãn trong **toàn bộ tài liệu người đọc**: tên công cụ/agent cụ thể được thay bằng vai trò trung tính (`reviewer`, `reviewer A/B`, `tác giả`), và cách diễn đạt nhãn bộ 02 đổi thành **"nhãn chưa được kiểm chứng, cần xác minh; không dùng như ground truth đã xác nhận"**. Nội dung thực chất không đổi: vẫn ghi rõ chỉ có một reviewer, chưa có independent/human approval, và `formal confirmed = 0`.

Sau khi dọn: 4/4 builder `--check` passed, 119/119 test OK, baseline 3/3 hash nguyên vẹn, `locked_inputs` 29/29 và round2 14/14 đều khớp.

### Hai giới hạn kỹ thuật đã gặp — đừng thử lại

1. **Không đổi được tên thư mục `02_ai_labels_need_verification`.** Đã thử và đã lùi lại. Tên này nằm trong **207 đường dẫn bên trong `report/evidence_expansion_2026-12-06/inputs.json.gz`** — snapshot bằng chứng đã khóa hash — và trong `locked_inputs` của hai builder. Muốn đổi thì phải ghi lại snapshot bằng chứng ngày 2026-12-06 và **tự ký lại toàn bộ khóa toàn vẹn**, tức phá chính thứ chứng minh baseline chưa bị sửa. Không đáng đổi để lấy một tên thư mục.
2. **Năm file vẫn giữ câu chữ cũ vì bị khóa hash** — sửa chúng cũng đòi ký lại khóa:
   - `dataset_bundles_2026-12-05/02_ai_labels_need_verification/manifest.json`
   - `dataset_bundles_2026-12-05/02_ai_labels_need_verification/provenance.json`
   - `labels/expansion_review_2026-12-06.json`
   - `report/manual_gt_2026-12-09/decisions.json`
   - `report/manual_gt_2026-12-09/review.json`

   Round2 khóa cả `report/notion_taxonomy_2026-12-06/review.json` và `dataset_v2/dataset.json`, nên không sửa được câu chữ trong ledger `labels/notion_taxonomy_review_2026-12-06.json` mà không kéo theo việc ký lại.

Ngoài ra chữ "AI" trong **source contract thật** và tên dự án bị hack (ví dụ `AITradeHubContract.sol`, các file Uniswap vendored) là dữ liệu gốc, **không được sửa**.

## Trạng thái trước đó — 2026-12-06

Independent review sau đó đã được xử lý: PR #1 đóng không merge; review PR #2 chuyển vào `report/semantic_review_2026-12-06/PR_REVIEW.md`; README PR #2/#3 được thống nhất. PR #2 vẫn 36 mẫu / 55 vị trí; PR #3 bổ sung late delete SpankChain, hiện 11 mẫu / 24 vị trí. Nhánh test remote chưa xóa được do DNS; local checkout của user được giữ nguyên.

User đã cung cấp hai báo cáo độc lập cho 22 + 33 mẫu, sau đó yêu cầu triển khai đề xuất và tạo PR để review. Phần lịch sử bên dưới giữ nguyên nội dung tại thời điểm ghi; các câu “đang chờ rà 33”, “chưa xuất báo cáo” và nhãn đề xuất cũ không còn mô tả trạng thái mới nhất.

- Baseline dữ liệu: `1e9a20a54884a1d934fd1d2bfa08338572a5ee3a`. Nhánh đề xuất: `review/semantic-proposal-2026-12-06`, base PR: `review/dataset-bundles-2026-12-05`.
- Đã đối chiếu tĩnh cả 55 mẫu. Bộ đề xuất riêng có **36 mẫu / 55 vị trí**: 17 từ final cũ + 19 từ chênh lệch 22. Đây là đề xuất chưa được người dùng duyệt, không phải 36 mẫu đã chạy thành công PoC.
- **19 mẫu chưa xuất vào đề xuất**: 4 thiếu binding lịch sử, 10 chờ taxonomy, 3 cần xử lý dòng và taxonomy, 2 không nhận nhãn access_control hiện tại (SATX, BIGFI).
- Đầu đọc: [report/semantic_review_2026-12-06/README.txt](report/semantic_review_2026-12-06/README.txt). Quyết định 55 mẫu ở `labels/semantic_review_2026-12-06.json`; policy đề xuất ở `labels/taxonomy_policy_2026-12-06.json`. Hai file này là input của `_tools/build_semantic_proposal.py`.
- GT riêng: `dataset_bundles_2026-12-05/01_verified/ground_truth_proposed_36.json`. Đường dẫn source tính từ thư mục JSON, trỏ tới source snapshot hiện có. Manifest riêng ghi hash và giới hạn bằng chứng.
- Một số tinh chỉnh so với ghi chú cũ: AUR giữ 572 + 576; Parity chỉ 222; Poolz chọn 1194; Sonne chọn 1481; Akutar có hai lỗi 602–603 và 617. XBridge chỉ xuất nhánh 1328 được PoC hỗ trợ; 1330–1331 là nhánh liên quan chỉ đọc source. Bancor 522/535 cũng chỉ là phát hiện source bổ sung, chưa có PoC kèm theo cho hai hàm này.
- HPAY/XBridge có block + proxy trong báo cáo riêng, nhưng chỉ có ghi chú lịch sử ở phần dưới, không có raw RPC response lưu lại. Giữ confidence medium; không biến ghi chú thành receipt xác minh mới. `uses_implementation` của manifest gốc giữ nguyên ý nghĩa chọn source.
- Orion/Omni/Nomad/SNOOD vẫn thiếu binding. Hai truy vấn read-only cho Nomad/SNOOD thất bại DNS; chi tiết ở `binding_attempts.json`, không được tính là bằng chứng source sai hay binding thành công.
- Không sửa source, final.json, hai snapshot GT, manifest/inventory hoặc ledger promotion cũ. Không compile lại, không replay exploit, không gọi `promote_final.py`, không merge. Các kết quả compile dùng lại hồ sơ đúng hash và flags.
- Test workflow feedback nằm riêng ở PR #1, nhánh `test/pr-feedback-2026-12-06`; không đưa hai file test Markdown vào PR dataset.

## Ghi chú lịch sử, giữ để truy vết

# RESUME — rà soát dataset DeFiHackLabs, 22 mẫu có nhãn header

Lưu theo yêu cầu user ngày 2026-12-05 để tiếp tục ở phiên sau. Snapshot code/dữ liệu nền: `1e9a20a54884a1d934fd1d2bfa08338572a5ee3a`. Đây là ghi chú bàn giao và kết quả rà tĩnh đã ghi nhận, không phải chứng nhận nhãn cuối cùng.

## 1. Đọc phần này trước khi tiếp tục

- User đang tự rà tay 33 mẫu trong final. User sẽ đưa kết quả của bên khác để so sánh với kết quả rà 22 mẫu của reviewer.
- Chỉ rà soát source/nhãn. User đã sửa rõ: **không cần replay PoC**; sau đó reviewer xác nhận không chạy lại compile trong phạm vi này.
- Không tự promote 19 mẫu, không tự gộp thành 52/55 mẫu đã chắc chắn. Giữ các đề xuất tách khỏi GT đang dùng cho tới khi đối chiếu.
- Trong lượt rà 22 mẫu: không chạy PoC, không chạy compile, không sửa source/GT/manifest/inventory. Chỉ đọc source/Notion/PoC đã lưu, kiểm tra hash/dòng và truy vấn read-only binding lịch sử của HPAY/XBridge.
- Trước khi có resume này, kết quả 22 mẫu chỉ có trong chat và bộ nhớ phiên. **Chưa có XLSX/JSON báo cáo 22 mẫu hay GT body mới được xuất.** Resume này lưu lại kết quả để không mất khi quay lại.
- Công cụ lưu artifact của skill validation bị lỗi `argument.toWellFormed is not a function`, sau đó `Transport closed`. Đây là lỗi lưu report, không phải bằng chứng các mẫu thất bại. Resume được lưu trực tiếp theo yêu cầu mới của user; không giả định đã có scan ID hay scan artifact thành công.
- Không tự chạy compiler hoặc `promote_final.py` khi chỉ được yêu cầu rà; promotion có bước compile bắt buộc.

## 2. Workspace và Git

- Workspace: `/home/plam/Downloads/defi-dataset`.
- Git repository thật: `/home/plam/Downloads/defi-dataset/DeFiHackLabs-dataset`. Workspace ngoài không phải Git repo làm việc.
- Repository: https://github.com/phuclam1908/DeFiHackLabs-dataset
- Branch: `review/dataset-bundles-2026-12-05`.
- HEAD kiểm tra khi lưu resume: `1e9a20a54884a1d934fd1d2bfa08338572a5ee3a`.
- Commit này đã push từ lượt trước; main được xác nhận khi push vẫn là `464affed98f1eef93894936e95a9dd19551d4b6a`; **chưa merge**.
- Trước khi lưu resume, working tree nested repo sạch. Resume và đường dẫn từ HANDOFF là thay đổi local mới, chưa commit/push trong yêu cầu lưu này.
- Bản resume giống nhau ở workspace root và Git repo. Tất cả đường dẫn dữ liệu bên dưới tính từ root của từng bản, không tính từ thư mục _tools.
- Không spawn agent/sub-agent khi chưa có yêu cầu rõ ràng của user hoặc instruction áp dụng.

## 3. Các bộ dữ liệu đang có

Thư mục chung: `dataset_bundles_2026-12-05/`.

| Bộ | Số ID / GT | Ghi chú |
|---|---:|---|
| 01_verified | 55 ID | Các view chồng lấp; không cộng số contract ba GT |
| 01_verified/final.json | 33 | User tự rà tay; chưa sửa trong lượt rà 22 |
| 01_verified/ground_truth_body_only.json | 33 | Snapshot body-only |
| 01_verified/ground_truth_with_declarations.json | 55 | Gồm 33 mẫu và 22 mẫu đang rà |
| 02_ai_labels_need_verification | 101 | Nhãn chưa kiểm chứng |
| 03_missing_evidence_manual_review | 109 | Đã gồm 8 hold target/category từ lượt trước |
| 04_no_ground_truth | 41 | GT rỗng; không phải contract an toàn |
| 05_excluded_reference | 7 | Target cũ/bản đã vá, GT rỗng |

Phân bổ độc lập: 313 ID = 307 địa chỉ gốc + 6 target thay thế. 33/55 là các view hiện có, không có nghĩa đã xác minh ngữ nghĩa toàn bộ.

**Ba hold mới SpaceGodzilla/MBC/BIGFI vẫn đang nằm trong bản GT 55 hiện có. Chưa chuyển sang bộ 03, chưa thêm cờ vào manifest, chưa loại khỏi snapshot.** Không nhầm với 8 hold đã xử lý từ lượt trước.

SHA-256 GT nền để phát hiện thay đổi:

| File trong 01_verified | SHA-256 |
|---|---|
| final.json | `6973bf2975172ebd4a2b287cb47c42ba37a42fe90dae8d1fc8d79307972a25ac` |
| ground_truth_body_only.json | `2e0e162ec33e0bc33c239bb203f86aac3316b40d915644f76176fd51a97ffe19` |
| ground_truth_with_declarations.json | `26eeeb2a0329baf6756b5f7139aeb13e9fb10a7dcbf694d8152360168d01ed8b` |

## 4. Kết quả rà 22 mẫu

Tập mẫu = ID trong GT 55 trừ ID trong final 33, đối chiếu bằng chain/address, không dùng basename.

- Đúng 22 contract: 20 access_control và 2 reentrancy.
- Có 25 vị trí nhãn cũ: 22 header + 3 body. Predy đã có hai body marker, SELLC đã có một body marker.
- **19 mẫu** được ủng hộ bằng rà tĩnh và có dòng body đề xuất.
- **3 mẫu** giữ review category: SpaceGodzilla, MBC, BIGFI.
- 22/22 source hash khớp manifest và hồ sơ compile đã có. Các dòng đề xuất của cả 22 đều trong đúng file và ngoài header.
- Đây là xác minh hồ sơ compile cũ theo source hash, không phải kết quả compile mới. Không có exploit nào được chạy.
- Hai mẫu reentrancy là PredyFinance và GoodDollar.
- Mọi dòng trong bảng là số dòng **1-based trong source flatten hiện tại**, không phải số dòng trong file gốc trước flatten.
- Dòng đề xuất cho ba mẫu deferred chỉ là vị trí để đối chiếu, **chưa phải label category được duyệt**.
- Bộ 33/GT 55 giữ nguyên sau khi kiểm tra. Không có commit/push thêm từ phần rà source này.

| # | Dự án | ID chain/address | Dòng GT cũ | Body đề xuất | Trạng thái |
|---:|---|---|---|---|---|
| 1 | PredyFinance | `arb_0x7b8b944ab2f24c829504a7a6d70fce5298f2147c.sol` | 7175, 7194, 7217 | 7194, 7217 | Ủng hộ tĩnh; chưa promote |
| 2 | TSURU | `base_0x75ac62ea5d058a7f88f0c3a5f8f73195277c93da.sol` | 1845 | 1854, 1858 | Ủng hộ tĩnh; chưa promote |
| 3 | GYMNetwork | `bsc_0x0288fba0bf19072d30490a0f3c81cd9b0634258a.sol` | 1866 | 1868 | Ủng hộ tĩnh; chưa promote |
| 4 | SpaceGodzilla | `bsc_0x2287c04a15bb11ad1358ba5702c1c95e2d13a5e0.sol` | 1230 | 1233 | GIỮ REVIEW CATEGORY |
| 5 | SellToken01 | `bsc_0x274b3e185c9c8f4ddef79cb9a8dc0d94f73a7675.sol` | 547, 562 | 562 | Ủng hộ tĩnh; chưa promote |
| 6 | MBC | `bsc_0x4e87880a72f6896e7e0a635a5838ffc89b13bd17.sol` | 1260 | 1263 | GIỮ REVIEW CATEGORY |
| 7 | AurumNodePool (AUR) | `bsc_0x70678291bddfd95498d1214be368e19e882f7614.sol` | 575 | 576 | Ủng hộ tĩnh; chưa promote |
| 8 | NGFS | `bsc_0xa608985f5b40cdf6862bec775207f84280a91e3a.sol` | 1165 | 1132, 1169 | Ủng hộ tĩnh; chưa promote |
| 9 | BIGFI | `bsc_0xd3d4b46db01c006fb165879f343fc13174a1ceeb.sol` | 830 | 952, 953 | GIỮ REVIEW CATEGORY |
| 10 | Rikkei Finance | `bsc_0xd55f01b4b51b7f48912cd8ca3cdd8070a1a9dba5.sol` | 2916 | 2917 | Ủng hộ tĩnh; chưa promote |
| 11 | HPAY | `bsc_0xe9bc03ef08e991a99f1bd095a8590499931dcc30.sol` | 3749 | 3750, 3751 | Ủng hộ tĩnh; chưa promote |
| 12 | SafeMoon | `bsc_0xeb11a0a0bef1ac028b8c2d4cd64138dd5938ca7a.sol` | 1734 | 1735 | Ủng hộ tĩnh; chưa promote |
| 13 | SushiSwap | `eth_0x044b75f554b886a065b9567891e45c79542d7357.sol` | 953 | 1209, 1241 | Ủng hộ tĩnh; chưa promote |
| 14 | DODO | `eth_0x051ebd717311350f1684f89335bed4abd083a2b6.sol` | 1425 | 1427, 1428 | Ủng hộ tĩnh; chưa promote |
| 15 | XBridge | `eth_0x354cca2f55dde182d36fe34d673430e226a3cb8c.sol` | 1298 | 1328, 1330, 1331 | Ủng hộ tĩnh; chưa promote |
| 16 | Uerii | `eth_0x418c24191ae947a78c99fdc0e45a1f96afb254be.sol` | 490 | 491 | Ủng hộ tĩnh; chưa promote |
| 17 | GoodDollar | `eth_0x4a37a8d7cdb43d89b4dbd7ecfaeaf9bd39e24929.sol` | 8556 | 8579, 8589 | Ủng hộ tĩnh; chưa promote |
| 18 | Sandbox LAND | `eth_0x50f5474724e0ee42d9a4e711ccfb275809fd6d4a.sol` | 545 | 546, 547 | Ủng hộ tĩnh; chưa promote |
| 19 | Bancor Protocol | `eth_0x5f58058c0ec971492166763c8c22632b583f667f.sol` | 548 | 549 | Ủng hộ tĩnh; chưa promote |
| 20 | Parity | `eth_0x863df6bfa4469f3ead0be8f9f2aae51c91a907b4.sol` | 220 | 221, 222 | Ủng hộ tĩnh; chưa promote |
| 21 | Templedao | `eth_0xd2869042e12a3506100af1d192b5b04d65137941.sol` | 1170 | 1171, 1172 | Ủng hộ tĩnh; chưa promote |
| 22 | 88mph | `eth_0xf0b7de03134857391d8d43ed48e20edf21461097.sol` | 1092 | 1097 | Ủng hộ tĩnh; chưa promote |

### Các điểm cần chú ý khi đối chiếu

1. **NGFS:** `reserveMultiSync` có guard ở 1166. Root là bootstrap quyền ở 1132, rồi set library ở 1062 và tăng balance ở 1169. Không mô tả sai là hàm mint thiếu guard hoàn toàn.
2. **SushiSwap:** 953 là tham số route. Chỉ dời sang wrapper 955 không thể hiện lỗi. Cần đối chiếu `lastCalledPool = pool` ở 1209 và `safeTransferFrom` ở 1241.
3. **Predy:** giữ body marker 7194/7217, bỏ header 7175; `supply` có nonReentrant nhưng trade không mở guard chung, nên callback vẫn vào supply được.
4. **SELLC:** 562 đã là body và là allowlist write; không cần tự di chuyển dòng này, chỉ bỏ header 547.
5. **SpaceGodzilla/MBC:** lỗi tiêu treasury và thao túng liquidity có chứng cứ; chưa chốt access_control là taxonomy đầy đủ/chắc chắn. Không coi việc hàm public tự nó là đủ chứng minh missing authorization.
6. **BIGFI:** public burn gọi với msg.sender; root accounting so/trừ nominal value với reflected `_rOwned`, rồi trừ `_tTotal`. Cần review category thay vì kế thừa nhãn từ chữ public.
7. **Parity:** xét theo library và trạng thái lịch sử 2017; không suy kết luận từ SELFDESTRUCT trên EVM hiện tại.

## 5. Binding lịch sử mới quan sát cho HPAY/XBridge

Các giá trị bên dưới được đọc trực tiếp qua RPC read-only ở lượt rà trước. Không gửi transaction, không chạy PoC. Các raw response chưa được lưu thành file riêng vì công cụ artifact lỗi; đây là ghi chú kết quả đã quan sát trong chat, không giả thành log raw.

### HPAY

- Chain: BSC, block `22280853` (`0x153fa95`).
- Proxy trong PoC: `0xf8bc1434f3c5a7af0be18c00c675f7b034a002f0`.
- Endpoint đã trả kết quả: `https://bsc-mainnet.public.blastapi.io`, HTTP User-Agent `Mozilla/5.0`.
- `eth_getStorageAt(proxy, 0x360894a13ba1a3210667c828492db98dca3e2076cc3735a920a3ca505d382bbc, block)` trả implementation `0xe9bc03ef08e991a99f1bd095a8590499931dcc30`, khớp source đang lưu.
- `eth_getCode` implementation tại block đó: 12583 bytes.
- SHA-256 code bytes: `509ecb72d8d6cc5f60b7a81099f829e80027c5125a825b679d2889054d4b3550`.

### XBridge

- Chain: Ethereum, block `19723700` (`0x12cf5b4`).
- Proxy trong PoC: `0x47ddb6a433b76117a98fbeab5320d8b67d468e31`.
- Endpoint đã trả kết quả: `https://eth.drpc.org`, HTTP User-Agent `Mozilla/5.0`.
- EIP-1967 slot trả zero, nhưng proxy có getter implementation riêng. **Slot zero không chứng minh source sai.**
- `eth_call({to: proxy, data: "0x5c60da1b"}, block)` gọi `implementation()` trả `0x354cca2f55dde182d36fe34d673430e226a3cb8c`, khớp source đang lưu.
- Proxy có 1516 bytes; implementation có 21623 bytes tại block đó.
- SHA-256 implementation code bytes: `0555e9041185d06c8f2d481cd0b5926d8566086144e708dffd2a26ed278a88c9`.

Các endpoint publicnode và một số request không có User-Agent phù hợp trả HTTP 403. Không diễn giải các lỗi HTTP này thành sai target. Chưa làm reproducible bytecode equality giữa toàn bộ compiled output và runtime cho hai source này.

## 6. Bằng chứng có thể đọc lại

- [GT 55](dataset_bundles_2026-12-05/01_verified/ground_truth_with_declarations.json), [final 33](dataset_bundles_2026-12-05/01_verified/final.json), [manifest](dataset_bundles_2026-12-05/01_verified/manifest.json).
- [Compile report đang có](dataset_bundles_2026-12-05/01_verified/compile_report.csv).
- [Inputs Notion/PoC đã lưu](smartbugs_format/notion_marked_evidence/inputs.json).
- [Provenance](smartbugs_format/notion_marked_evidence/provenance.json).
- [External verification 20](smartbugs_format/notion_marked_evidence/external_verification_20.json) và response cache gz kèm theo: historical binding GYM/Predy, các target phục hồi SafeMoon/GoodDollar.
- [Restoration](smartbugs_format/notion_marked_evidence/restoration.json).
- [8 hold đã xử lý ở lượt trước](report/reverification_2026-12-05/semantic_review.json).
- [Excel phân bổ đang có](dataset_bundles_2026-12-05/all_bundles.xlsx), [Excel bộ review](dataset_bundles_2026-12-05/03_missing_evidence_manual_review/missing_evidence.xlsx).
- Bằng chứng ngoài đã đọc để đối chiếu taxonomy: [Numen / SpaceGodzilla](https://www.numencyber.com/spacegodzilla-attack-event-analysis/), [phân tích MBC](https://autosaida.github.io/DeFiHackAnalysis/2022/221129_MBC/). Các bài này không thay cho phân tích source.

## 7. Các sửa đã có trong commit 1e9a20a

- Evaluator dùng chain/address; giữ basename source gốc. Basename mơ hồ phải báo lỗi, không ghi đè mất mẫu.
- `_tools/evaluation_identity.py`, `evaluate_function.py`, `evaluate_identity_safe.py`, `EVALUATION.md`; adapter bên ngoài mới test bằng evaluator giả tương thích, chưa có evaluate.py thật của user để integration test.
- Promotion đổi category dọn source/inventory cũ nếu không còn GT tham chiếu, giữ backup, rollback khi validation thất bại.
- Đã chuyển 8 mẫu khỏi bộ 01 sang 03: MidasCapital, Cream Finance, Hundred Finance, SafeDollar (target/incident); Platypusdefi, Visor Finance, UPS, RedKeysCoin (category).
- Đã gỡ 6 ZIP trùng và file editor tạm rỗng khỏi repo; bản ZIP local có thể vẫn nằm ở workspace report và đã được tái tạo ở lượt sửa trước.
- Các kiểm tra của lượt sửa trước: **70/70 unit tests, compile 55/55**. Đây không phải test/compile chạy lại trong lượt rà 22.
- Các snapshot Notion 69/combined 71 và workbook ban đầu là lịch sử annotation; còn các vấn đề ngữ nghĩa đã biết, không dùng trực tiếp như chứng nhận lỗi.
- Quy ước bắt buộc: `contracts/<category>/<chain>/<address>/<OriginalName>.sol`; `name` là tên file gốc, ID nội bộ là chain/address. Không đổi file .sol về address để né trùng tên.

## 8. Việc tiếp theo khi user quay lại

1. Đọc resume này và kiểm tra HEAD/GT hash còn khớp. Nếu khác, đối chiếu diff; không ghi đè công việc mới.
2. Nhận kết quả rà tay 33 mẫu và kết quả bên khác cho 22 mẫu. So theo ID chain/address, category, root cause, root location và source hash; không chỉ so basename hoặc điểm dòng tuyệt đối.
3. Đối chiếu 19 đề xuất, nhất là NGFS/Sushi/Predy/GoodDollar; xác định khác biệt thật với khác biệt giữa wrapper, control và sink.
4. Chốt taxonomy SpaceGodzilla/MBC/BIGFI; giữ bằng chứng phản biện, không ép category để đạt số lượng.
5. Chỉ sau khi thống nhất mới cập nhật GT/inventory/manifest/receipt. Nếu user vẫn chỉ yêu cầu rà, chưa chạy promotion/compile.
6. Xuất báo cáo so sánh và GT đề xuất riêng khi user yêu cầu; hiện **chưa có file báo cáo 22 mẫu độc lập ngoài resume này**.
7. Giữ branch review, không merge main khi chưa được yêu cầu.

## 9. Chi tiết từng assessment để không phải khôi phục từ chat

Các đoạn dưới là bản ghi của kết luận tĩnh đã trả trong chat, không phải thực thi exploit hay chứng nhận đã được người dùng duyệt.

### 1. PredyFinance

- ID: `arb_0x7b8b944ab2f24c829504a7a6d70fce5298f2147c.sol`.
- Source hiện có: [PredyPool.sol](dataset_bundles_2026-12-05/01_verified/snapshots/with_declarations/contracts/reentrancy/arb/0x7b8b944ab2f24c829504a7a6d70fce5298f2147c/PredyPool.sol:7194).
- Category hiện tại: `reentrancy`.
- Kết luận tĩnh: reportable — ủng hộ claim tĩnh; chưa xác nhận cuối cùng/promotion. Confidence trong bản rà: high.
- Claim: Cross-function reentrancy trong trade/callback.
- Input / entrypoint: Caller của trade điều khiển callback và có thể đăng ký pair.
- Control / counterevidence: initializeLock/onlyByLocker bảo vệ settlement nhưng trade không mở nonReentrant guard dùng chung với supply.
- Sink / tác động: Callback gọi take rồi supply để nhận LP trong khi finalizeLock chỉ nhìn số dư đã được trả lại.
- Đường gọi: trade -> TradeLogic.trade -> callTradeAfterCallback -> predyTradeAfterCallback -> take/supply -> withdraw.
- Dòng gốc: 7175, 7194, 7217. Dòng body đề xuất: 7194, 7217.
- Điều kiện: Pair được phép đăng ký và callback đủ điều kiện locker; dùng source/library lịch sử đã được binding.
- Lưu ý: Giữ hai body marker đã có; bỏ riêng signature 7175. supply có nonReentrant không chặn lần vào đầu tiên từ trade chưa khóa guard.
- Notion: https://web3sec.notion.site/3ce17881b4e645e7a750d24ea58afb89
- PoC chỉ đọc source, không chạy: https://github.com/SunWeb3Sec/DeFiHackLabs/blob/main/src/test/2024-05/PredyFinance_exp.sol
- SHA-256 source: `d5365be434940efc428a4b42be4486846c9c4d5513263502910c48d6828bd046`.

### 2. TSURU

- ID: `base_0x75ac62ea5d058a7f88f0c3a5f8f73195277c93da.sol`.
- Source hiện có: [TSURUWrapper.sol](dataset_bundles_2026-12-05/01_verified/snapshots/with_declarations/contracts/access_control/base/0x75ac62ea5d058a7f88f0c3a5f8f73195277c93da/TSURUWrapper.sol:1854).
- Category hiện tại: `access_control`.
- Kết luận tĩnh: reportable — ủng hộ claim tĩnh; chưa xác nhận cuối cùng/promotion. Confidence trong bản rà: high.
- Claim: Callback ERC1155 cho phép mint không nhận tài sản.
- Input / entrypoint: Caller không phải erc1155Contract tự truyền from/id/amount.
- Control / counterevidence: Check id hợp lệ và nonReentrant không xác thực caller; nhánh 1854 chỉ return với caller hợp lệ.
- Sink / tác động: 1858 _safeMint(from, amount * ERC1155_RATIO).
- Đường gọi: onERC1155Received -> nhánh caller lạ -> _safeMint -> bán token.
- Dòng gốc: 1845. Dòng body đề xuất: 1854, 1858.
- Điều kiện: id đúng tokenID; amount không overflow.
- Lưu ý: Đây là lỗi xác thực callback, không phải reentrancy.
- Notion: https://web3sec.notion.site/c62ed2fc87ed44ff8d564655f328dc00
- PoC chỉ đọc source, không chạy: https://github.com/SunWeb3Sec/DeFiHackLabs/blob/main/src/test/2024-05/TSURU_exp.sol
- SHA-256 source: `26aeeb20cac3267dd07c867d23bae71c538a853fc861492bdbc7785622d47632`.

### 3. GYMNetwork

- ID: `bsc_0x0288fba0bf19072d30490a0f3c81cd9b0634258a.sol`.
- Source hiện có: [GymSinglePool.sol](dataset_bundles_2026-12-05/01_verified/snapshots/with_declarations/contracts/access_control/bsc/0x0288fba0bf19072d30490a0f3c81cd9b0634258a/GymSinglePool.sol:1868).
- Category hiện tại: `access_control`.
- Kết luận tĩnh: reportable — ủng hộ claim tĩnh; chưa xác nhận cuối cùng/promotion. Confidence trong bản rà: high.
- Claim: Ghi credit deposit không có tiền nạp hoặc caller tin cậy.
- Input / entrypoint: Caller tự chọn _depositAmount và _from.
- Control / counterevidence: isPoolActive không phải access control; entry không có onlyBank.
- Sink / tác động: _autoDeposit cộng credit tại 1981 mà không transfer token vào; withdraw trả token tại 2058.
- Đường gọi: depositFromOtherContract -> _autoDeposit -> withdraw.
- Dòng gốc: 1866. Dòng body đề xuất: 1868.
- Điều kiện: Pool đang hoạt động và có tài sản; điều kiện unlock/time đạt.
- Lưu ý: Proxy 0xa898... binding lịch sử tới 0x0288... đã có trong external_verification_20; không dùng bản đã vá 0xb131....
- Notion: https://web3sec.notion.site/a1adc840b441461a8fabe4c6ecd53cd8
- PoC chỉ đọc source, không chạy: https://github.com/SunWeb3Sec/DeFiHackLabs/blob/main/src/test/2022-06/Gym_2_exp.sol
- SHA-256 source: `c084cd38fe65f8f40e7be360cb8a37f96bfa0d353237922d9e1884d2818b8147`.

### 4. SpaceGodzilla

- ID: `bsc_0x2287c04a15bb11ad1358ba5702c1c95e2d13a5e0.sol`.
- Source hiện có: [SpaceGodzilla.sol](dataset_bundles_2026-12-05/01_verified/snapshots/with_declarations/contracts/access_control/bsc/0x2287c04a15bb11ad1358ba5702c1c95e2d13a5e0/SpaceGodzilla.sol:1233).
- Category hiện tại: `access_control`.
- Kết luận tĩnh: deferred — chưa chốt category. Confidence trong bản rà: medium.
- Claim: Public treasury liquidity operation, category cần chốt.
- Input / entrypoint: Bất kỳ caller nào gọi swapAndLiquifyStepv1 sau khi dịch chuyển giá pool.
- Control / counterevidence: Không có caller guard; min amounts bằng 0 ở helper; còn có lỗi logic định lượng liquidity theo toàn bộ balances.
- Sink / tác động: addLiquidityUsdt tiêu tài sản contract, tạo điều kiện arbitrage.
- Đường gọi: swap -> swapAndLiquifyStepv1 -> addLiquidityUsdt -> swap ngược.
- Dòng gốc: 1230. Dòng body đề xuất: 1233.
- Điều kiện: Treasury có balances và pool cho phép thao túng giá.
- Lưu ý: Lỗi kinh tế có chứng cứ; chưa coi tag access_control là kết luận taxonomy chắc chắn. Numen mô tả root cause ở logic thêm cả hai token vào pool sai tỷ lệ.
- Notion: https://web3sec.notion.site/25b8a47d86024ad6819c9a959cdc91bb
- PoC chỉ đọc source, không chạy: https://github.com/SunWeb3Sec/DeFiHackLabs/blob/main/src/test/2022-07/SpaceGodzilla_exp.sol
- SHA-256 source: `a6901a06eb9882e7b607b58ddc92d7dcded2e268386ba16140815f97cdaffcd7`.

### 5. SellToken01

- ID: `bsc_0x274b3e185c9c8f4ddef79cb9a8dc0d94f73a7675.sol`.
- Source hiện có: [StakingRewards.sol](dataset_bundles_2026-12-05/01_verified/snapshots/with_declarations/contracts/access_control/bsc/0x274b3e185c9c8f4ddef79cb9a8dc0d94f73a7675/StakingRewards.sol:562).
- Category hiện tại: `access_control`.
- Kết luận tĩnh: reportable — ủng hộ claim tĩnh; chưa xác nhận cuối cùng/promotion. Confidence trong bản rà: high.
- Claim: Public addLiquidity tự ghi token vào allowlist.
- Input / entrypoint: Attacker cung cấp _token và token1 do mình điều khiển.
- Control / counterevidence: listToken dùng như cổng tin cậy trong sell nhưng ghi true qua public addLiquidity.
- Sink / tác động: Bán token/pair giả để rút token1 từ treasury tại 585.
- Đường gọi: addLiquidity -> listToken[_token]=true -> sell -> transfer token1.
- Dòng gốc: 547, 562. Dòng body đề xuất: 562.
- Điều kiện: Attacker tạo/điều khiển token/pair đáp ứng các lệnh router trong PoC.
- Lưu ý: 562 đã là body marker; bỏ signature 547, không tự di chuyển marker 562.
- Notion: https://web3sec.notion.site/c30d3fce9e13476ea116137aefcf3a10
- PoC chỉ đọc source, không chạy: https://github.com/SunWeb3Sec/DeFiHackLabs/blob/main/src/test/2023-05/SELLC_exp.sol
- SHA-256 source: `65e86cc1aad82b45bbff36adb3d01f5ec1ad6deada70ced46d032ea3c4852810`.

### 6. MBC

- ID: `bsc_0x4e87880a72f6896e7e0a635a5838ffc89b13bd17.sol`.
- Source hiện có: [MBC.sol](dataset_bundles_2026-12-05/01_verified/snapshots/with_declarations/contracts/access_control/bsc/0x4e87880a72f6896e7e0a635a5838ffc89b13bd17/MBC.sol:1263).
- Category hiện tại: `access_control`.
- Kết luận tĩnh: deferred — chưa chốt category. Confidence trong bản rà: medium.
- Claim: Liquidity helper public với business logic flaw.
- Input / entrypoint: Caller tùy ý chọn thời điểm kích hoạt helper trong trạng thái giá bị thao túng.
- Control / counterevidence: Không có caller guard; helper dùng toàn bộ balances và min amounts 0.
- Sink / tác động: Chi treasury qua addLiquidity rồi attacker arbitrage.
- Đường gọi: swap -> swapAndLiquifyStepv1 -> addLiquidityUsdt -> swap ngược.
- Dòng gốc: 1260. Dòng body đề xuất: 1263.
- Điều kiện: Contract còn treasury balances và LP đủ thanh khoản.
- Lưu ý: Notion tự ghi cả Business Logic Flaw và Access Control; chưa có định nghĩa taxonomy repo đủ rõ để chốt một tag access_control như ground truth duy nhất.
- Notion: https://web3sec.notion.site/f6db9bb68bb94381bc1063e9a9c3f88c
- PoC chỉ đọc source, không chạy: https://github.com/SunWeb3Sec/DeFiHackLabs/blob/main/src/test/2022-11/MBC_ZZSH_exp.sol
- SHA-256 source: `005907ac7bc3d175376b59e92cd46adffe5ffcbbbf3d740a631401ff0dc66f1c`.

### 7. AurumNodePool (AUR)

- ID: `bsc_0x70678291bddfd95498d1214be368e19e882f7614.sol`.
- Source hiện có: [AurumNodePool.sol](dataset_bundles_2026-12-05/01_verified/snapshots/with_declarations/contracts/access_control/bsc/0x70678291bddfd95498d1214be368e19e882f7614/AurumNodePool.sol:576).
- Category hiện tại: `access_control`.
- Kết luận tĩnh: reportable — ủng hộ claim tĩnh; chưa xác nhận cuối cùng/promotion. Confidence trong bản rà: high.
- Claim: Setter reward không hạn chế caller.
- Input / entrypoint: Caller truyền _rewardPerDay.
- Control / counterevidence: changeRewardPerNode thiếu onlyOwner trong khi các setter quản trị lân cận có onlyOwner.
- Sink / tác động: rewardPerDay mới đi vào tính reward tại 502 và claimNodeReward.
- Đường gọi: changeRewardPerNode -> getReward/claimNodeReward.
- Dòng gốc: 575. Dòng body đề xuất: 576.
- Điều kiện: Có node và đủ điều kiện claim; chọn reward không overflow và có backing.
- Lưu ý: Không chỉ label header 575; write ảnh hưởng quyền lợi nằm 576.
- Notion: https://web3sec.notion.site/d11884eb7b164178b6bd70801fd639f9
- PoC chỉ đọc source, không chạy: https://github.com/SunWeb3Sec/DeFiHackLabs/blob/main/src/test/2022-11/AUR_exp.sol
- SHA-256 source: `1bff7ff1b462f5effd35cc85051c50f0d92a4b868da23422312af8fb9e681f05`.

### 8. NGFS

- ID: `bsc_0xa608985f5b40cdf6862bec775207f84280a91e3a.sol`.
- Source hiện có: [NGFSToken.sol](dataset_bundles_2026-12-05/01_verified/snapshots/with_declarations/contracts/access_control/bsc/0xa608985f5b40cdf6862bec775207f84280a91e3a/NGFSToken.sol:1132).
- Category hiện tại: `access_control`.
- Kết luận tĩnh: reportable — ủng hộ claim tĩnh; chưa xác nhận cuối cùng/promotion. Confidence trong bản rà: high.
- Claim: Chiếm quyền bootstrap rồi mint qua function có guard.
- Input / entrypoint: Caller đầu tiên của delegateCallReserves chiếm _uniswapV2Proxy.
- Control / counterevidence: 1130 chỉ kiểm tra one-time flag, không xác thực owner; setProxySync và reserveMultiSync có guard nhưng quyền có thể bị chiếm.
- Sink / tác động: 1132 set proxy; 1062 set library; 1169 tăng balance.
- Đường gọi: delegateCallReserves -> setProxySync -> reserveMultiSync -> swap.
- Dòng gốc: 1165. Dòng body đề xuất: 1132, 1169.
- Điều kiện: uniswapV2Dele chưa được thiết lập ở trạng thái bị tấn công.
- Lưu ý: Không kết luận reserveMultiSync thiếu guard: require đúng là có ở 1166. Cần sửa root location và mô tả chuỗi gọi.
- Notion: https://web3sec.notion.site/747796b0721e42a1be35729deeeadae9
- PoC chỉ đọc source, không chạy: https://github.com/SunWeb3Sec/DeFiHackLabs/blob/main/src/test/2024-04/NGFS_exp.sol
- SHA-256 source: `655cecf2c4f93a6b3139517200ffd6c617055878f894ea6eac9c514da3aa372b`.

### 9. BIGFI

- ID: `bsc_0xd3d4b46db01c006fb165879f343fc13174a1ceeb.sol`.
- Source hiện có: [DxBurnToken.sol](dataset_bundles_2026-12-05/01_verified/snapshots/with_declarations/contracts/access_control/bsc/0xd3d4b46db01c006fb165879f343fc13174a1ceeb/DxBurnToken.sol:952).
- Category hiện tại: `access_control`.
- Kết luận tĩnh: deferred — chưa chốt category. Confidence trong bản rà: medium.
- Claim: Reflection accounting sai đơn vị, tag access_control chưa được chứng minh.
- Input / entrypoint: Caller burn lượng nominal _value.
- Control / counterevidence: Public burn truyền msg.sender; _burn so sánh/sub nominal value với reflected _rOwned và trừ _tTotal.
- Sink / tác động: Thay đổi tỷ lệ reflection, balance pool và giá sau sync.
- Đường gọi: burn -> _burn -> tokenFromReflection/_getRate -> pair.sync -> swap.
- Dòng gốc: 830. Dòng body đề xuất: 952, 953.
- Điều kiện: Attacker có reflected balance vượt kiểm tra và điều kiện AMM như PoC.
- Lưu ý: Không đủ căn cứ nói public burn tự nó là missing access control. Root accounting ở 951-953; chưa tự gán arithmetic vì còn cần định nghĩa taxonomy.
- Notion: https://web3sec.notion.site/f91fe4168c59469fb5f5deefc9e00af0
- PoC chỉ đọc source, không chạy: https://github.com/SunWeb3Sec/DeFiHackLabs/blob/main/src/test/2023-03/BIGFI_exp.sol
- SHA-256 source: `18b43ae318657f54486f8a3669fdd9095071d3af968a5c86bde336453639b921`.

### 10. Rikkei Finance

- ID: `bsc_0xd55f01b4b51b7f48912cd8ca3cdd8070a1a9dba5.sol`.
- Source hiện có: [SimplePriceOracle.sol](dataset_bundles_2026-12-05/01_verified/snapshots/with_declarations/contracts/access_control/bsc/0xd55f01b4b51b7f48912cd8ca3cdd8070a1a9dba5/SimplePriceOracle.sol:2917).
- Category hiện tại: `access_control`.
- Kết luận tĩnh: reportable — ủng hộ claim tĩnh; chưa xác nhận cuối cùng/promotion. Confidence trong bản rà: high.
- Claim: Thay price feed không có quyền quản trị.
- Input / entrypoint: Caller tùy ý chọn rToken và địa chỉ oracle.
- Control / counterevidence: Setter external không có owner/admin guard.
- Sink / tác động: oracleData[rToken] được thay rồi getUnderlyingPrice đọc feed giả.
- Đường gọi: setOracleData -> getUnderlyingPrice -> borrow.
- Dòng gốc: 2916. Dòng body đề xuất: 2917.
- Điều kiện: Thị trường lending đang dùng oracle đó và tài sản có thể được vay.
- Lưu ý: Bằng chứng body trực tiếp là assignment 2917.
- Notion: https://web3sec.notion.site/a46226e2ada841299d2c661cef49f496
- PoC chỉ đọc source, không chạy: https://github.com/SunWeb3Sec/DeFiHackLabs/blob/main/src/test/2022-04/Rikkei_exp.sol
- SHA-256 source: `2a59042a2aa95ee85114b4c18dcf963583defaa7442f832f4e1045385bd06a4a`.

### 11. HPAY

- ID: `bsc_0xe9bc03ef08e991a99f1bd095a8590499931dcc30.sol`.
- Source hiện có: [MintableAutoCompundRelockBonus.sol](dataset_bundles_2026-12-05/01_verified/snapshots/with_declarations/contracts/access_control/bsc/0xe9bc03ef08e991a99f1bd095a8590499931dcc30/MintableAutoCompundRelockBonus.sol:3750).
- Category hiện tại: `access_control`.
- Kết luận tĩnh: reportable — ủng hộ claim tĩnh; chưa xác nhận cuối cùng/promotion. Confidence trong bản rà: high.
- Claim: Thay token stake/reward để rút tài sản thật.
- Input / entrypoint: Caller setToken sang token giả rồi đổi lại HPAY.
- Control / counterevidence: setToken public không có role guard.
- Sink / tác động: configuration.stakingToken/rewardsToken được các hàm stake/withdraw sử dụng.
- Đường gọi: setToken(fake) -> stake -> setToken(HPAY) -> withdraw.
- Dòng gốc: 3749. Dòng body đề xuất: 3750, 3751.
- Điều kiện: Proxy có balances, attacker nạp token giả và đủ điều kiện withdraw.
- Lưu ý: Đã đọc EIP-1967 slot của proxy 0xf8bc... tại block 22280853, kết quả đúng source 0xe9bc...; implementation có code 12583 bytes ở block đó.
- Notion: https://web3sec.notion.site/f821d5a061f34404bb2e262a87cda4d9
- PoC chỉ đọc source, không chạy: https://github.com/SunWeb3Sec/DeFiHackLabs/blob/main/src/test/2022-10/HPAY_exp.sol
- SHA-256 source: `4382fa78aebe3823a69a8fd61e2d4e8350f1a3cbdbabd712968eb7480d54a844`.

### 12. SafeMoon

- ID: `bsc_0xeb11a0a0bef1ac028b8c2d4cd64138dd5938ca7a.sol`.
- Source hiện có: [Safemoon.sol](dataset_bundles_2026-12-05/01_verified/snapshots/with_declarations/contracts/access_control/bsc/0xeb11a0a0bef1ac028b8c2d4cd64138dd5938ca7a/Safemoon.sol:1735).
- Category hiện tại: `access_control`.
- Kết luận tĩnh: reportable — ủng hộ claim tĩnh; chưa xác nhận cuối cùng/promotion. Confidence trong bản rà: high.
- Claim: Public burn cho phép hủy token của địa chỉ tùy ý.
- Input / entrypoint: Caller truyền from và amount.
- Control / counterevidence: burn không có kiểm tra owner/allowance; modifier onlyWhitelistMint chỉ nằm ở mint.
- Sink / tác động: _tokenTransfer(from, bridgeBurnAddress, amount, 0, false).
- Đường gọi: burn(pool,amount) -> sync -> swap.
- Dòng gốc: 1734. Dòng body đề xuất: 1735.
- Điều kiện: Đủ balance ở from và trạng thái pool lịch sử.
- Lưu ý: Dùng đúng implementation lịch sử đã phục hồi 0xeb11..., không dùng implementation mới nhất.
- Notion: https://web3sec.notion.site/fa3c3cffd3254c0181ae3f9cd640890b
- PoC chỉ đọc source, không chạy: https://github.com/SunWeb3Sec/DeFiHackLabs/blob/main/src/test/2023-03/safeMoon_exp.sol
- SHA-256 source: `0caa6dedc7832391f843c5815c58c8aac59f07457bb399ccaaac31ae64c4a213`.

### 13. SushiSwap

- ID: `eth_0x044b75f554b886a065b9567891e45c79542d7357.sol`.
- Source hiện có: [RouteProcessor2.sol](dataset_bundles_2026-12-05/01_verified/snapshots/with_declarations/contracts/access_control/eth/0x044b75f554b886a065b9567891e45c79542d7357/RouteProcessor2.sol:1209).
- Category hiện tại: `access_control`.
- Kết luận tĩnh: reportable — ủng hộ claim tĩnh; chưa xác nhận cuối cùng/promotion. Confidence trong bản rà: high.
- Claim: Route giả thao túng pool được tin cậy rồi rút allowance của victim.
- Input / entrypoint: route chứa pool do attacker chọn, callback giả có tokenIn/from tùy ý.
- Control / counterevidence: Guard 1234 chỉ so caller với lastCalledPool được set từ route không xác thực.
- Sink / tác động: 1241 safeTransferFrom(from, msg.sender, amount).
- Đường gọi: processRoute -> swapUniV3 -> lastCalledPool=pool -> callback -> safeTransferFrom(victim).
- Dòng gốc: 953. Dòng body đề xuất: 1209, 1241.
- Điều kiện: Victim đã approve router và có balance; attacker tạo route/pool giả.
- Lưu ý: 953 là tham số; dời sang 955 chỉ là wrapper và không thể hiện root cause. lock của processRoute không giải quyết callback authentication.
- Notion: https://web3sec.notion.site/f2829a332a7c420eb625c70022ac5613
- PoC chỉ đọc source, không chạy: https://github.com/SunWeb3Sec/DeFiHackLabs/blob/main/src/test/2023-04/Sushi_Router_exp.sol
- SHA-256 source: `4f4036d3223613d35d1531ed63eff41153fa4f619e8735a8d9646493579f8042`.

### 14. DODO

- ID: `eth_0x051ebd717311350f1684f89335bed4abd083a2b6.sol`.
- Source hiện có: [DVM.sol](dataset_bundles_2026-12-05/01_verified/snapshots/with_declarations/contracts/access_control/eth/0x051ebd717311350f1684f89335bed4abd083a2b6/DVM.sol:1427).
- Category hiện tại: `access_control`.
- Kết luận tĩnh: reportable — ủng hộ claim tĩnh; chưa xác nhận cuối cùng/promotion. Confidence trong bản rà: high.
- Claim: Reinitialize pool token trong flash-loan callback.
- Input / entrypoint: Caller truyền baseTokenAddress/quoteTokenAddress mới.
- Control / counterevidence: init external không có initialized hoặc role guard; khác-token validation không ngăn re-init.
- Sink / tác động: Ghi lại _BASE_TOKEN_/_QUOTE_TOKEN_ để repayment kiểm tra tài sản khác.
- Đường gọi: flashLoan -> attacker callback -> init(fake tokens) -> repayment check.
- Dòng gốc: 1425. Dòng body đề xuất: 1427, 1428.
- Điều kiện: Pool có khoản vay hoạt động và fake tokens đáp ứng checks sau init.
- Lưu ý: Body assignments là vị trí cụ thể của boundary bị phá.
- Notion: https://web3sec.notion.site/41a4545d548f4b7a8e75471c1295afee
- PoC chỉ đọc source, không chạy: https://github.com/SunWeb3Sec/DeFiHackLabs/blob/main/src/test/2021-03/dodo_flashloan_exp.sol
- SHA-256 source: `e28acdf89a473139ce75ea2aa937d50c5b3ed3196898229293231c0e09b5b00d`.

### 15. XBridge

- ID: `eth_0x354cca2f55dde182d36fe34d673430e226a3cb8c.sol`.
- Source hiện có: [XBridge4.sol](dataset_bundles_2026-12-05/01_verified/snapshots/with_declarations/contracts/access_control/eth/0x354cca2f55dde182d36fe34d673430e226a3cb8c/XBridge4.sol:1328).
- Category hiện tại: `access_control`.
- Kết luận tĩnh: reportable — ủng hộ claim tĩnh; chưa xác nhận cuối cùng/promotion. Confidence trong bản rà: high.
- Claim: Relist với chain tùy ý ghi đè global token owner.
- Input / entrypoint: Caller chọn base/corresponding tokens và chain IDs chưa dùng.
- Control / counterevidence: Uniqueness check scoped theo chain pair, nhưng _tokenOwner chỉ scoped theo token.
- Sink / tác động: Ghi _tokenOwner thành msg.sender rồi qua guard withdrawTokens ở 1520.
- Đường gọi: listToken -> overwrite _tokenOwner -> withdrawTokens.
- Dòng gốc: 1298. Dòng body đề xuất: 1328, 1330, 1331.
- Điều kiện: Trả listing fee, pair chain IDs còn trống, token không bị cấm withdraw và proxy có tài sản.
- Lưu ý: EIP-1967 slot bằng 0 không đủ kết luận sai binding. implementation() selector 0x5c60da1b của proxy 0x47dd... tại block 19723700 trả 0x354cca..., đúng source; code impl tồn tại 21623 bytes.
- Notion: https://web3sec.notion.site/85c42ed99ac64a75acd64c13def54b84
- PoC chỉ đọc source, không chạy: https://github.com/SunWeb3Sec/DeFiHackLabs/blob/main/src/test/2024-04/XBridge_exp.sol
- SHA-256 source: `d248ae3f45e998bca2c7bd36033ff6f0a5de9ff3f6a76a7fd778cdb1133c4e1a`.

### 16. Uerii

- ID: `eth_0x418c24191ae947a78c99fdc0e45a1f96afb254be.sol`.
- Source hiện có: [Token.sol](dataset_bundles_2026-12-05/01_verified/snapshots/with_declarations/contracts/access_control/eth/0x418c24191ae947a78c99fdc0e45a1f96afb254be/Token.sol:491).
- Category hiện tại: `access_control`.
- Kết luận tĩnh: reportable — ủng hộ claim tĩnh; chưa xác nhận cuối cùng/promotion. Confidence trong bản rà: high.
- Claim: Mint token không hạn chế caller.
- Input / entrypoint: Bất kỳ caller gọi mint nhiều lần.
- Control / counterevidence: Không có minter role/cap/rate control trong mint.
- Sink / tác động: _mint(msg.sender, 100000000000000000).
- Đường gọi: mint -> sell minted tokens.
- Dòng gốc: 490. Dòng body đề xuất: 491.
- Điều kiện: Có thị trường/balance để đổi token sau mint.
- Lưu ý: Tác động dựa trên token đang được giao dịch; không suy kết luận chỉ từ tên hàm.
- Notion: https://web3sec.notion.site/b96a3407da09492f92033c7e5b1286eb
- PoC chỉ đọc source, không chạy: https://github.com/SunWeb3Sec/DeFiHackLabs/blob/main/src/test/2022-10/Uerii_exp.sol
- SHA-256 source: `b64e0af21f703372dfb4410dcf7287aa4fb61a5e8329410bee7e0baa53e8d367`.

### 17. GoodDollar

- ID: `eth_0x4a37a8d7cdb43d89b4dbd7ecfaeaf9bd39e24929.sol`.
- Source hiện có: [GoodFundManager.sol](dataset_bundles_2026-12-05/01_verified/snapshots/with_declarations/contracts/reentrancy/eth/0x4a37a8d7cdb43d89b4dbd7ecfaeaf9bd39e24929/GoodFundManager.sol:8579).
- Category hiện tại: `reentrancy`.
- Kết luận tĩnh: reportable — ủng hộ claim tĩnh; chưa xác nhận cuối cùng/promotion. Confidence trong bản rà: high.
- Claim: Untrusted staking callback thay đổi reserve trước khi tính interest.
- Input / entrypoint: Caller chọn _stakingContracts chứa contract độc hại.
- Control / counterevidence: collectInterest không khóa toàn bộ hoạt động reserve/callback; external staking không được xác thực.
- Sink / tác động: 8579 external call cho reentry buy vào reserve; 8589 mintUBI dùng startingCDAIBalance chụp trước callback.
- Đường gọi: collectInterest -> malicious collectUBIInterest -> reserve/GDX.buy -> mintUBI tính balance delta.
- Dòng gốc: 8556. Dòng body đề xuất: 8579, 8589.
- Điều kiện: Có vốn cho reserve buy và trạng thái market maker/roles như PoC.
- Lưu ý: Cross-contract reentrancy; không cần callback gọi lại chính collectInterest. Đã có binding source lịch sử trong evidence 20.
- Notion: https://web3sec.notion.site/e6a56f740c554977af4f9b3a67ba8619
- PoC chỉ đọc source, không chạy: https://github.com/SunWeb3Sec/DeFiHackLabs/blob/main/src/test/2023-12/GoodDollar_exp.sol
- SHA-256 source: `a7bf596d16bb3f63ea97ad81a93474415bcda2a946e79de63ff8bcc83dc2b4dc`.

### 18. Sandbox LAND

- ID: `eth_0x50f5474724e0ee42d9a4e711ccfb275809fd6d4a.sol`.
- Source hiện có: [Land.sol](dataset_bundles_2026-12-05/01_verified/snapshots/with_declarations/contracts/access_control/eth/0x50f5474724e0ee42d9a4e711ccfb275809fd6d4a/Land.sol:546).
- Category hiện tại: `access_control`.
- Kết luận tĩnh: reportable — ủng hộ claim tĩnh; chưa xác nhận cuối cùng/promotion. Confidence trong bản rà: high.
- Claim: Public burn tin hai tham số cùng do attacker chọn.
- Input / entrypoint: Caller chọn from, owner và id.
- Control / counterevidence: require(from == owner) không so caller/ownerOf(id); các checks của burnFrom bị bypass bằng gọi _burn trực tiếp.
- Sink / tác động: 547 ghi _owners[id], 548 giảm số NFT của from.
- Đường gọi: direct _burn(victim,victim,id) -> destroy NFT/counter.
- Dòng gốc: 545. Dòng body đề xuất: 546, 547.
- Điều kiện: NFT tồn tại; PoC còn cho thấy lặp trên cùng id làm sai counter.
- Lưu ý: Không bị đánh lừa bởi chữ require hoặc tiền tố _ của tên hàm.
- Notion: https://web3sec.notion.site/9dfaffe3934f449ab0c2eec8a6c785d1
- PoC chỉ đọc source, không chạy: https://github.com/SunWeb3Sec/DeFiHackLabs/blob/main/src/test/2022-02/Sandbox_exp.sol
- SHA-256 source: `8726884007d69dea1872dcb535a0081c4b11c319a021fcccb7ceadca621f8b95`.

### 19. Bancor Protocol

- ID: `eth_0x5f58058c0ec971492166763c8c22632b583f667f.sol`.
- Source hiện có: [BancorNetwork.sol](dataset_bundles_2026-12-05/01_verified/snapshots/with_declarations/contracts/access_control/eth/0x5f58058c0ec971492166763c8c22632b583f667f/BancorNetwork.sol:549).
- Category hiện tại: `access_control`.
- Kết luận tĩnh: reportable — ủng hộ claim tĩnh; chưa xác nhận cuối cùng/promotion. Confidence trong bản rà: high.
- Claim: Public transferFrom helper sử dụng allowance của nạn nhân.
- Input / entrypoint: Caller chọn token, _from, _to, _value.
- Control / counterevidence: safeTransferFrom public không xác thực _from == caller/role; execute chỉ kiểm tra call thành công.
- Sink / tác động: Token transferFrom chạy dưới quyền spender của Bancor.
- Đường gọi: safeTransferFrom -> execute -> token.transferFrom(victim, attacker).
- Dòng gốc: 548. Dòng body đề xuất: 549.
- Điều kiện: Victim đã approve Bancor và còn balance.
- Lưu ý: Allowance là từ victim cấp cho Bancor, không phải cấp riêng cho caller bất kỳ.
- Notion: https://web3sec.notion.site/924d19d0a5c643cbb777f0c4cf100a2e
- PoC chỉ đọc source, không chạy: https://github.com/SunWeb3Sec/DeFiHackLabs/blob/main/src/test/2020-06/Bancor_exp.sol
- SHA-256 source: `6e75058860f68e6743e2db1841ad9db85d7d7c6190e52dc0201e04aa7dc4a908`.

### 20. Parity

- ID: `eth_0x863df6bfa4469f3ead0be8f9f2aae51c91a907b4.sol`.
- Source hiện có: [WalletLibrary.sol](dataset_bundles_2026-12-05/01_verified/snapshots/with_declarations/contracts/access_control/eth/0x863df6bfa4469f3ead0be8f9f2aae51c91a907b4/WalletLibrary.sol:221).
- Category hiện tại: `access_control`.
- Kết luận tĩnh: reportable — ủng hộ claim tĩnh; chưa xác nhận cuối cùng/promotion. Confidence trong bản rà: high.
- Claim: Khởi tạo trực tiếp library chưa có owner rồi kill.
- Input / entrypoint: Caller đầu tiên truyền owner/required/daylimit.
- Control / counterevidence: only_uninitialized chỉ ngăn lần sau, không bảo vệ instance library chưa được khởi tạo.
- Sink / tác động: initMultiowned set caller thành owner ở 110-111; kill tại 227.
- Đường gọi: initWallet -> initMultiowned -> kill.
- Dòng gốc: 220. Dòng body đề xuất: 221, 222.
- Điều kiện: Library instance chưa khởi tạo ở block 4501735, quyền kill sau takeover.
- Lưu ý: Đánh giá theo trạng thái và semantics lịch sử 2017 trong PoC, không suy từ SELFDESTRUCT trên chain hiện nay.
- Notion: https://web3sec.notion.site/92c833cc1c87420c86172374e99da428
- PoC chỉ đọc source, không chạy: https://github.com/SunWeb3Sec/DeFiHackLabs/blob/main/src/test/2017-11/Parity_kill_exp.sol
- SHA-256 source: `714c5421f72cf8cf48ee01c97e83f43b5b216f0ccc79023f7ed6658cdc456457`.

### 21. Templedao

- ID: `eth_0xd2869042e12a3506100af1d192b5b04d65137941.sol`.
- Source hiện có: [StaxLPStaking.sol](dataset_bundles_2026-12-05/01_verified/snapshots/with_declarations/contracts/access_control/eth/0xd2869042e12a3506100af1d192b5b04d65137941/StaxLPStaking.sol:1171).
- Category hiện tại: `access_control`.
- Kết luận tĩnh: reportable — ủng hộ claim tĩnh; chưa xác nhận cuối cùng/promotion. Confidence trong bản rà: high.
- Claim: Tin oldStaking tùy ý và ghi stake không nhận token.
- Input / entrypoint: Caller chọn oldStaking giả và amount.
- Control / counterevidence: migrateStake không xác thực oldStaking; onlyMigrator ở migrateWithdraw không bảo vệ entrypoint này.
- Sink / tác động: 1172 _applyStake(msg.sender, amount).
- Đường gọi: migrateStake(attacker,amount) -> fake migrateWithdraw no-op -> credit -> withdrawAll.
- Dòng gốc: 1170. Dòng body đề xuất: 1171, 1172.
- Điều kiện: Contract có LP để trả và điều kiện withdraw được thỏa mãn.
- Lưu ý: Có historical deployment evidence cho đúng địa chỉ/block.
- Notion: https://web3sec.notion.site/f5e0efb872754102b82731745b102ba3
- PoC chỉ đọc source, không chạy: https://github.com/SunWeb3Sec/DeFiHackLabs/blob/main/src/test/2022-10/Templedao_exp.sol
- SHA-256 source: `d7e7c6a876037b7da874efc20778108b801cbbc33bc05da58ec71b7c7df8057d`.

### 22. 88mph

- ID: `eth_0xf0b7de03134857391d8d43ed48e20edf21461097.sol`.
- Source hiện có: [NFT.sol](dataset_bundles_2026-12-05/01_verified/snapshots/with_declarations/contracts/access_control/eth/0xf0b7de03134857391d8d43ed48e20edf21461097/NFT.sol:1097).
- Category hiện tại: `access_control`.
- Kết luận tĩnh: reportable — ủng hộ claim tĩnh; chưa xác nhận cuối cùng/promotion. Confidence trong bản rà: high.
- Claim: Re-init thay owner NFT contract.
- Input / entrypoint: Caller truyền newOwner.
- Control / counterevidence: init external không có initializer/role guard; _transferOwnership chỉ kiểm tra nonzero.
- Sink / tác động: Ghi owner mới, sau đó caller có thể gọi onlyOwner mint/burn.
- Đường gọi: init -> _transferOwnership -> burn/mint.
- Dòng gốc: 1092. Dòng body đề xuất: 1097.
- Điều kiện: newOwner khác 0; NFT đang tồn tại và caller chọn chính mình.
- Lưu ý: Dòng 1097 là hành động đổi quyền; code import _transferOwnership ở 378-381 xác nhận không có guard ẩn.
- Notion: https://web3sec.notion.site/36e81a49ab014865a7e4455d0e422a05
- PoC chỉ đọc source, không chạy: https://github.com/SunWeb3Sec/DeFiHackLabs/blob/main/src/test/2021-06/88mph_exp.sol
- SHA-256 source: `80118f528c58100774280dadbd36bc6ec13be21c38393fde623a58faa577890c`.
