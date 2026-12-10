# HANDOFF: Dataset lỗ hổng smart contract từ DeFiHackLabs

> **Cập nhật 2026-12-10 — rà soát độc lập PR #4/#5.** Đọc [RESUME](RESUME.md) mục đầu trước. PR #4 và #5 đang **OPEN và chưa từng được review bởi ai** (review tự động không chạy được vì hết quota, 0 comment); #5 có base là branch của #4 nên phải merge #4 trước. Local lệch commit SHA với remote nhưng **tree SHA giống hệt**, đừng force push. Kiểm chứng đạt: 4/4 builder `--check`, **119/119 test**, baseline 3/3 hash nguyên vẹn, 0 file `.sol` bị sửa. Kiểm độc lập bằng parser tự viết: 328/328 vị trí statement là code thật, 114/114 source hash khớp, 150/150 `start_line` là khai báo hàm đúng tên, 224/224 dòng bằng chứng trong span, 0 mẫu defeated/not-ready lọt vào GT. Rà ngữ nghĩa 8 contract trên source: tất cả claim đúng; **P1 `unchecked_low_level_calls` đã được giải quyết** (Rico `vat.sol:1039` và Auctus `ACOWriter.sol:271` đều có kiểm tra kết quả call → nhãn cũ sai, đã đổi đúng). **Hai việc phải quyết:** (1) taxonomy đã rời DASP — 62/114 mẫu đổi category, profile 18 loại, policy ghi rõ không tương thích DASP, xung đột mục tiêu gốc; (2) `statement_proposed.smartbugs.json` 160 mẫu chứa **50 mẫu chưa đủ chuẩn** → nên dùng phần giao **110 mẫu / 215 vị trí**. formal confirmed vẫn **0**. Không compile/replay/promote/commit trong lượt rà này.

> **Cập nhật 2026-12-06:** đã rà tĩnh 55 mẫu trên baseline `1e9a20a`; xuất **36 mẫu / 55 vị trí đề xuất**, giữ **19 mẫu chờ xử lý** ngoài export. Đây là đề xuất chưa duyệt. Đọc [hướng dẫn mới](report/semantic_review_2026-12-06/README.txt), [bảng 55 mẫu](report/semantic_review_2026-12-06/review.csv), [RESUME](RESUME.md) và policy ở `labels/taxonomy_policy_2026-12-06.json`. Source, final 33 mẫu, hai snapshot và manifest/inventory cũ giữ nguyên; không compile lại, replay exploit hay promote. Những nhận định “chưa rà toàn bộ 33/55” bên dưới là lịch sử trước lần rà mới này.

> **Trạng thái sau review commit f4ac3f9:** `01_verified/final.json` và body-only còn **33**; bản có khai báo còn **55**. Đã đưa 8 mẫu có vấn đề target/category sang bộ 03, tăng lên **109**; bộ chưa kiểm chứng **101**, chưa có GT **41**, reference **7**. Bốn target đang sai/chưa ràng buộc bị chặn promotion bằng ID cũ. Danh sách và evidence: [semantic_review.json](report/reverification_2026-12-05/semantic_review.json); [Excel hiện tại](dataset_bundles_2026-12-05/all_bundles.xlsx). Các snapshot 69/71 và workbook thống kê ban đầu là lịch sử annotation/source, vẫn chứa các vấn đề ngữ nghĩa; không diễn giải thành chứng nhận lỗi. **Chưa kiểm chứng ngữ nghĩa đầy đủ cho 33/55 mẫu còn lại.**

> **Tên file và chấm điểm:** file `.sol` giữ tên gốc trong `contracts/<category>/<chain>/<address>/`. Name có thể trùng; [evaluation adapter](_tools/EVALUATION.md) dùng chain/address và từ chối basename mơ hồ. Promotion đổi category dọn file/inventory cũ nếu không còn GT tham chiếu, lưu backup và rollback khi validation thất bại. Hai snapshot được giữ khi cập nhật final. Compiler và các kiểm tra hiện tại nằm trong `dataset_bundles_2026-12-05/validation_report.json`.

> **Cập nhật 2026-12-05 — verify lại:** Bộ Notion **69 contract / 91 vị trí**, hai mẫu PoC bổ sung, bộ gộp **71 contract / 93 vị trí**. Đạt toàn vẹn/tái lập snapshot, 45/45 test, compile 71/71, replay offline 20/20 hồ sơ và runtime UraniumPair. Còn review category: ít nhất 4/6 mẫu `unchecked_low_level_calls` có kiểm tra kết quả call tại vị trí gán nhãn; 24/91 vị trí Notion ở phần khai báo/tham số hàm. Legacy: 222 mẫu compile đạt, Premia lỗi, 43 mẫu thiếu compiler chưa được thử trong lần này. Chưa replay exploit hoặc truy vấn RPC/explorer mới. [Báo cáo hiện tại](report/reverification_2026-12-05/review.json).

> **Lịch sử bàn giao 2026-12-04:** Giữ nguyên 52 mẫu strict, khôi phục 11 mapping và thay target/source/compiler lịch sử cho 6 mẫu. GYM `0xb131…` đã vá bị loại khỏi ba bộ xuất mới; hai bộ legacy giữ nguyên. Hai mẫu BYToken/BabyDogeCoin02 xuất riêng; 58 request/response gốc vẫn replay trên `excluded_initial_20.json`. Peer-review lần bàn giao: reviewer A approve #34, reviewer B approve #35. Hồ sơ tại `smartbugs_format/notion_marked_evidence/RESTORATION.md` và `restoration.json`.

> Tài liệu bàn giao để người tiếp nhận tiếp tục dự án. Đọc hết file này trước khi chạy bất cứ thứ gì.
> Cập nhật lần cuối: 2026-12-06. Khối cập nhật mới ở đầu tài liệu và RESUME phản ánh trạng thái đề xuất hiện tại; các mục bên dưới giữ ngữ cảnh những phiên trước.

---

## 0. TL;DR

- **Mục tiêu:** xây dataset smart contract có lỗ hổng thật, lấy từ các vụ hack DeFi, theo cách làm của [HelayLiu/AccessControlVulnerabilities](https://github.com/HelayLiu/AccessControlVulnerabilities/tree/main/datasets/DeFiHackLabsCVEs). Kèm ground truth theo **đúng format `vulnerabilities.json` của SmartBugs-curated**; file mẫu của user nằm ở `C:\HK4\ĐACN+NCKH\smartbugs-curated\vulnerabilities.json`.
- **Ba nguồn dữ liệu:**
  - Notion (*DeFi Hacks Analysis – Root Cause Analysis*): cho biết **lỗi ở đâu**.
  - GitHub [SunWeb3Sec/DeFiHackLabs](https://github.com/SunWeb3Sec/DeFiHackLabs): cho biết **contract nào** (địa chỉ + chain).
  - Etherscan API V2: cung cấp **source code**.
- **Hiện có:**
  - 325 dòng contract (283 vụ hack) với source đầy đủ.
  - 187 dòng bị bỏ qua, tương ứng 166 vụ.
  - Bộ chính: [`smartbugs_format/vulnerabilities_notion_marked.json`](smartbugs_format/vulnerabilities_notion_marked.json), **69 contract / 91 vị trí / 71 nhóm category**.
  - Hai mẫu PoC bổ sung xuất riêng; bộ gộp có 71 contract. Hai bộ legacy 266 / 148 contract giữ nguyên; bộ 72 mẫu trước clean được lưu trong `smartbugs_format/notion_marked_evidence/original.json`.
- **Thư mục làm việc:** repository root (`.`); dữ liệu chính, tài liệu trạng thái và bản sao hồ sơ rà soát được đồng bộ sang `DeFiHackLabs-dataset/`.
- **Repo công khai:** https://github.com/phuclam1908/DeFiHackLabs-dataset. Các sửa đổi bàn giao nằm trên branch `review/dataset-bundles-2026-12-05`; chưa merge main.
- **Trạng thái kiểm chứng ngày 2026-12-05:** toàn vẹn/tái lập đạt; 45/45 test, compile bộ gộp 71/71; replay offline 20/20 hồ sơ. 71 trang Notion, 71 PoC, 77 cặp config/response Etherscan khớp cache. Runtime UraniumPair khớp bytecode lịch sử đã lưu. Chưa chạy lại exploit PoC hoặc phân loại lại category; chưa truy vấn RPC/explorer mới và chưa chạy lại Slither.

### 0.1 Việc còn mở sau verify ngày 2026-12-05

1. **P0/P1 — Target/category bổ sung:** 8 mẫu MidasCapital, Cream Finance, Hundred Finance, SafeDollar, Platypusdefi, Visor Finance, UPS, RedKeysCoin bị giữ ở bộ 03; xem semantic_review.json. Bốn target đầu phải tìm source mục tiêu đúng; bốn mẫu sau phải review lại category.
2. **P1 — Review taxonomy:** Auctus, Dexible, Rico và Dough Finance mang nhãn `unchecked_low_level_calls` nhưng kiểm tra kết quả call ngay sau dòng được gán nhãn. Pipeline gộp `Call/Delegatecall` và `Arbitrary call` vào category này. Cần review cả 6 mẫu trước khi chấm DASP theo category; chưa đổi nhãn tự động.
3. **P2 — Chốt cách chấm vị trí:** Notion có 24/91 vị trí ở khai báo/tham số hàm, 67/91 trong thân hàm; bộ gộp là 25/93 và 68/93. Mapping truy về được annotation, nhưng độ chi tiết không đồng nhất ở cấp câu lệnh. Xem [bảng vị trí](report/reverification_2026-12-05/notion_locations.csv).
4. **P2 — Compile legacy:** 223/266 mẫu đã được thử trong lần này: 222 đạt, Premia `arb_0x45df…` lỗi flatten/compile. 43 mẫu còn lại thiếu 19 phiên bản solc; tải bổ sung thất bại do DNS. Không dùng số 265/266 trong report cũ như kết quả compile mới.
5. **Độ phủ và kiểm chứng tiếp:** bộ đã clean có 7/9 category, thiếu `time_manipulation` và `short_addresses`; exploit chưa replay, category chưa được review toàn bộ.

Hồ sơ: [review](report/reverification_2026-12-05/review.json), [summary](report/reverification_2026-12-05/summary.json), [compile](report/reverification_2026-12-05/compile_report.csv), [findings](report/reverification_2026-12-05/findings.csv). Kiểm tra chạy tại workspace; hai lệnh `--check` cũng đạt trên bản repository và các file chung khớp hash. Report khóa snapshot trước lần cập nhật tài liệu này; source, nhãn, metadata và bằng chứng cũ giữ nguyên.

Audit legacy có 6 cảnh báo `gt_file_thua` cho đúng 6 source lịch sử mới đang được dùng trong bộ đã clean; đây là giới hạn phạm vi của audit cũ. Bốn cảnh báo Slither được đọc từ report cũ, chưa chạy lại Slither trong lần verify này.

---

## 1. Yêu cầu gốc của user (giữ nguyên tinh thần)

1. Lọc các vụ thuộc 9 loại lỗi chính:
   `unchecked low level calls, reentrancy, time manipulation, short addresses, front running, denial of service, bad randomness, arithmetic, access control`.
2. Tạo CSV với cột 1 là tên contract, cột 2 là loại lỗi, cột 3 là root cause.
3. Mở trang root cause để xem **dòng nào lỗi**.
4. Mở link PoC trên GitHub và chỉ lấy contract lỗi, tức dòng `// Vulnerable Contract : 0x…`.
5. Crawl source từ Etherscan và tạo **mỗi loại lỗi một folder**.

Các yêu cầu bổ sung sau đó:
- Contract chỉ có bytecode (chưa verify) thì **bỏ qua**.
- Cột dòng lỗi **chỉ chứa số**.
- Tách **2 cột**: dòng lỗi (`vuln_lines`) và dòng của chuỗi tấn công (`attack_chain_lines`).
- Có **1 `summary.csv` tổng** và **1 `summary.csv` trong mỗi folder loại lỗi**.
- Dùng thêm repo `src/test`, vì repo đầy đủ hơn Notion, và làm càng chi tiết, chính xác càng tốt.
- Làm ground truth theo format SmartBugs.
- Push source và ground truth lên repo `phuclam1908/DeFiHackLabs-dataset`.

### Sở thích và lưu ý về user
- User nói tiếng Việt và thích giải thích ngắn gọn, cụ thể, có ví dụ (thường dùng NGFS làm ví dụ).
- **Không tự ý chạy việc lớn** như crawl lại toàn bộ hay sửa dữ liệu hàng loạt khi chưa báo trước. User từng phản ứng khi bị crawl lại mà không được báo.
- Khi user chỉ hỏi thì chỉ trả lời, không tự làm.
- User quan tâm nhất đến độ **"chắc chắn"** của nhãn: có đầy đủ source, có dòng lỗi cụ thể do nguồn chỉ ra, và có PoC.

---

## 2. Ba nguồn: lấy gì, lấy bằng cách nào

```
Notion ──(link PoC)──► GitHub ──(địa chỉ + chain)──► Etherscan
"lỗi ở đâu"             "contract nào"                 "source code"
```

### 2.1 Notion
Trang được render bằng JavaScript, nên **WebFetch/curl chỉ nhận được trang rỗng**. Cách đã dùng: mở trang trong trình duyệt (built-in browser), rồi chạy JS gọi API nội bộ của Notion. Kết quả lưu vào `_cache/`.

- `POST /api/v3/queryCollection` trả về cả bảng (734 vụ, ngày mới nhất 20260617).
  - collection `a6d2accd-2bb6-46ea-bd12-1fefca097d98`
  - view `46715906-19bd-4b2a-b16a-15256e4fbba1`
  - Mã cột trong schema: Type = `8b2\``, POC = `G=g;`, Title = `cuF\`, Lost = `l<we`, Date = `pgnd`, Root cause = `title`.
- `POST /api/v3/loadPageChunk` (theo pageId) trả về chi tiết một vụ gồm các mục: Root cause, *Vulnerable code snippet*, Attack tx, Analysis.
- Có hai cách Notion chỉ ra dòng lỗi:
  - Dấu `<-- vulnerable point` trong block code. Script đang dùng cách này, cho ra `line_source = notion_marked`.
  - Link `…/address/0x…#code#L575`. Script **chưa** dùng cách này (xem mục 9).
- Ngoài ra Notion đôi khi có link `address/0x…#code`, được dùng làm địa chỉ dự phòng (`notion_code_link`).

### 2.2 GitHub (DeFiHackLabs)
- Danh sách vụ lấy từ `README.md` và `past/<năm>/README.md`, theo dạng tiêu đề `### YYYYMMDD Name - Type`.
- File PoC tải qua `https://raw.githubusercontent.com/SunWeb3Sec/DeFiHackLabs/main/src/test/...`.
- Cây thư mục lấy qua API `git/trees`, dùng khi link trong README bị hỏng.
- Header của PoC chứa địa chỉ: `// Vulnerable Contract : https://bscscan.com/address/0x…`.
  - Domain cho biết chain (`bscscan.com` → bsc).
  - Nếu không có domain thì lấy chain từ `vm.createSelectFork("bsc", …)`.
- **GitHub KHÔNG có source của contract bị hack.** PoC là code tấn công (bài test Foundry).
- **GitHub gần như không chỉ dòng lỗi.** Chỉ 10/306 PoC có `#L…` hoặc ghi `lines N-M`.

### 2.3 Etherscan API V2
```
https://api.etherscan.io/v2/api?chainid=<id>&module=contract&action=getsourcecode&address=<addr>&apikey=<KEY>
```
- Các chainid: eth 1, bsc 56, arb 42161, base 8453, poly 137, opt 10, avax 43114, linea 59144, gnosis 100.
- Trường `SourceCode` có 3 dạng, script xử lý cả 3: một file, JSON nhiều file, và `{{standard-json}}`.
- `SourceCode` rỗng nghĩa là contract chưa verify, nên bỏ qua (ghi vào `skipped.csv`).
- `Proxy == "1"` thì tải thêm source của `Implementation` vào thư mục con `implementation/`.

---

## 3. Mapping giữa các nguồn (trong `crawl.py`)

### 3.1 Notion ↔ README/PoC
Thứ tự thử:
1. Theo blob path của link PoC trên Notion.
2. Theo basename hoặc `file_key` trong cây thư mục repo.
3. Theo README: cùng tên và ngày lệch không quá 3 ngày. Thứ tự ưu tiên: khớp hoàn toàn (3 điểm) > tên chứa nhau (2 điểm) > difflib ≥ 0.75 và **dãy chữ số trong tên phải bằng nhau**.
4. Nếu cùng ngày chỉ có 1 ứng viên, **chỉ ghép khi** trang Notion trùng địa chỉ hoặc tên với PoC, hoặc số tiền mất lệch không quá 10% (`same_loss/usd_amount`).

Các bug đã sửa ở bước này (đừng để tái phát):
- YYDS bị ghép nhầm với DPC.
- SellToken01 bị ghép nhầm với SellToken03.
- Link README của 1inch trỏ `…SettlementHack.sol` trong khi file thật là `…sol_exp.sol`.
- Lỗi chính tả LuckeyTiger.
- Denaria bị ghép nhầm với PerpPair.

Các vụ **chỉ có trên repo** (74 contract) vẫn được lấy, với loại lỗi lấy từ tiêu đề README.

### 3.2 Lấy địa chỉ (cột `address_source`, theo thứ tự ưu tiên)
| Nguồn | Mô tả | Số contract |
|---|---|---|
| `poc_header` | dòng `// Vulnerable Contract :` | 195 |
| `notion_code_link` | link `address/0x…#code` trên Notion | 61 |
| `manual_override` | `labels/address_overrides.csv` (35 dòng) | 20 |
| `poc_header_other` | nhãn khác ở header (`Victim :`, `token :`…) | 20 |
| `poc_body_name_match` | hằng địa chỉ trong PoC có tên biến trùng tên dự án | 29 |

Sau đó **lọc bỏ địa chỉ hạ tầng** (PancakePair, UniswapV3Pool, WETH9, Vault, router, USDT…).

### 3.3 Lấy dòng lỗi (cột `line_source`, theo thứ tự ưu tiên)
`notion_marked` > `root_cause_text` (tìm tên hàm trong mô tả root cause) > `poc_description` (tìm tên hàm trong comment PoC) > nhãn tay.

Dòng lỗi là **dòng khai báo `function X(`**. Cột `attack_chain_*` chứa các hàm mà PoC gọi, được giữ **riêng**, không gộp vào `vuln_lines`.

Lọc loại lỗi bằng regex. Lưu ý regex reentrancy là `(?<!non)re-?entr`, để không bắt nhầm chữ `nonReentrant`. Các vụ slippage được xếp vào `front_running`.

---

## 4. Cấu trúc thư mục

```
C:\Users\nguye\Documents\defi-dataset\
├── crawl.py                 # pipeline chính, chỉ dùng stdlib
├── run_crawl.bat            # set ETHERSCAN_API_KEY rồi chạy: python -u crawl.py > crawl.log   ⚠ CHỨA API KEY
├── crawl.log
├── summary.csv              # 325 dòng, 25 cột (mục 5)
├── skipped.csv              # 187 vụ bị bỏ qua + lý do
├── CLAUDE.md                # ghi chú bàn giao cũ (theo từng phiên)
├── README.md
├── _cache/                  # cache JSON, tên file = sha1(key). Key: "notion:collection", "notion:page:<uuid>",
│                            #   "github:tree", "github:<path>" -> {"t": text}, "etherscan:<chainid>:<addr>"
├── access_control/ arithmetic/ reentrancy/ unchecked_low_level_calls/
│   front_running/ bad_randomness/ denial_of_service/ time_manipulation/
│   ├── summary.csv          # summary riêng của loại này
│   └── <chain>@<address>/   # source gốc từ Etherscan: các file .sol + config.json (+ implementation/)
├── labels/
│   ├── manual_labels.csv    # 185 dòng nhãn tay (mục 6)
│   └── address_overrides.csv# 35 dòng sửa địa chỉ
├── report/                  # unverified(108) no_address(42) no_poc(28) unsupported_chain(5) infra_filtered(4)
│                            # coverage_audit.csv audit_issues.csv audit_missing.csv
├── smartbugs_format/
│   ├── vulnerabilities.json                 # GT đầy đủ (266 contract / 421 nhãn)
│   ├── vulnerabilities_high_confidence.json # GT chắc chắn (148 / 182), đúng y format SmartBugs
│   ├── vulnerabilities_notion_marked.json   # chỉ dòng Notion đánh dấu (72 / 87)
│   ├── compile_report.csv                   # solc OK 265/266 (Premia arb_0x45df… lỗi)
│   └── dataset/<category>/<chain>_<address>.sol   # source đã làm phẳng; "path" trong JSON tính từ smartbugs_format/
├── _tools/
│   ├── build_smartbugs_gt.py   # build GT; tuỳ chọn --only-notion-marked / --high-confidence / --no-manual
│   ├── audit_dataset.py        # kiểm tra toàn vẹn dữ liệu -> report/audit_issues.csv
│   ├── check_compile.py        # solc-select + slither; --only, -j, --out
│   ├── evaluate_function.py, label_context.py
│   └── *_before_*.py           # các bản backup trước khi sửa
├── run_check_compile_new.bat
├── prepare_repo.bat         # robocopy các phần cần public sang Documents\DeFiHackLabs-dataset, rồi git init/commit
└── push_repo.bat            # git push -u origin main (log ra push.log)
```

**Đặt tên dễ nhầm:** source gốc dùng `<chain>@<address>` (là folder), còn file làm phẳng dùng `<chain>_<address>.sol` (là file).

---

## 5. `summary.csv` (25 cột)

`contract_name, vuln_type, root_cause, root_cause_detail, vuln_function, vuln_lines, vuln_files, attack_chain_functions, attack_chain_lines, attack_chain_files, chain, address, date, project, lost, compiler, proxy, implementation, source, readme_type, address_source, line_source, folder, poc_url, notion_url`

- `vuln_lines` và `vuln_files` là số dòng trong **file gốc** từ Etherscan (ví dụ NGFS: 521 trong `NGFSToken.sol`). Nhiều giá trị ngăn cách bằng `;`.
- `source` có giá trị `notion+readme` (251 dòng) hoặc `readme` (74 dòng, chỉ có trên repo).
- Một contract có thể xuất hiện ở nhiều dòng nếu thuộc nhiều loại lỗi (325 dòng ứng với 307 contract duy nhất).
- **Nhãn tay KHÔNG nằm trong `vuln_lines`.** Chúng chỉ được gộp vào khi build GT.

Thống kê:
- Theo loại: access_control 113, arithmetic 91, reentrancy 57, unchecked_low_level_calls 38, front_running 17, bad_randomness 7, denial_of_service 1, time_manipulation 1, short_addresses 0.
- Theo chain: eth 141, bsc 124, arb 18, poly 17, base 14, opt 6, avax 3, linea 1, gnosis 1.
- Theo `line_source`: notion_marked 74, root_cause_text 70, poc_description 33, trống 148 (trong đó phần lớn đã có nhãn tay).

---

## 6. Nhãn tay: `labels/manual_labels.csv`

Cột: `vuln_type, chain, address, project, status, vuln_function, vuln_file, vuln_line, confidence, reason`.

- **Nhãn được gán bằng rà soát tĩnh tự động, chưa có chuyên gia kiểm định.** Mỗi nhãn được gán sau khi đọc root cause, đọc PoC và đọc source; lý do ghi trong cột `reason`.
- `status`:
  - `labeled`: 80 high, 25 medium.
  - `wrong_address`: 39, địa chỉ đã được sửa trong `address_overrides.csv`.
  - `impl_unverified`: 24.
  - `vyper`: 4.
  - `rug_pull`: 3.
  - `no_code_bug`: 4.
  - `unclear`: 6.
- `confidence`:
  - `high`: root cause, PoC và code đều khớp nhau.
  - `medium`: còn điểm chưa chắc, ví dụ lỗi gốc ở contract khác, nhiều hàm phối hợp, hoặc loại lỗi trên Notion không khớp hẳn với code.

Còn khoảng 44–45 contract **không có dòng lỗi**: 24 impl_unverified, 6 unclear, 4 vyper, 4 no_code_bug, 3 rug_pull, 3 wrong_address.

---

## 7. Ground truth (định dạng SmartBugs-curated)

Build bằng `python _tools/build_smartbugs_gt.py [--high-confidence | --only-notion-marked | --no-manual]`.

Các bước của script:
1. Đọc `summary.csv` và nhãn tay (`status = labeled`).
2. **Làm phẳng** source: lấy closure các import của file lỗi, sắp xếp topo, rồi nối lại. Trước mỗi file chèn header `// File: <path>`.
3. `rename_symbols`: đổi tên các định nghĩa trùng nhau (contract, cùng constant/type/struct/enum/error ở cấp file). **Không** đổi tên free function và event, vì overload là hợp lệ. Alias được map theo đồ thị import (hàm `mapped()` có memo).
4. Đổi số dòng sang file đã làm phẳng và tính `function_range`. Ví dụ NGFS: 521 → 1165; TSURU: 1844 → 1845 (lệch 1 vì dòng header chèn thêm).
5. Gộp các loại lỗi của cùng một contract vào một entry.

| File | Gồm các nhãn | Contract / nhãn | Trường |
|---|---|---|---|
| `vulnerabilities.json` | tất cả (notion_marked 72, root_cause_text 63, poc_description 30, manual 101 contract) | 266 / 421 | format SmartBugs + trường phụ (`project, date, contract_name, chain, address, functions, line_source, address_source, flatten_conflict, compiler`, và `function_range` trong mỗi vuln) |
| `vulnerabilities_high_confidence.json` | notion_marked (72) + manual **high** (76) | 148 / 182 | **chỉ** `name, path, pragma, source, vulnerabilities[{lines, category}]` |
| `vulnerabilities_notion_marked.json` | chỉ notion_marked | 72 / 87 | giống file đầy đủ |

**Bộ "chắc chắn"** theo định nghĩa của user (đầy đủ source + biên dịch được + dòng do nguồn chỉ rõ + có PoC) là **72 contract** (`vulnerabilities_notion_marked.json`). Có thể mở rộng lên khoảng **92** nếu đọc thêm link `#L` trên Notion và GitHub (mục 9).

Phân bố của 72: access_control 27, arithmetic 21, reentrancy 12, unchecked_low_level_calls 5, front_running 4, bad_randomness 2, denial_of_service 1.

`evaluate.py` của user có `LINE_TOLERANCE = 1`.

---

## 8. Môi trường chạy và các bẫy kỹ thuật

- **VM của agent (Linux, `device_bash`) bị chặn truy cập Etherscan và Notion,** nhưng vào được GitHub raw. Vì vậy:
  - Phần crawl chạy bằng **Python trên Windows** của user, thông qua `.bat`.
  - Agent dùng computer use để double-click file `.bat` trong Explorer (chỉ có quyền click với Explorer/cmd, không gõ phím được).
  - Notion lấy qua built-in browser bằng `javascript_tool`.
- `crawl.py` có cache. Chạy lại **không gọi lại API** cho những thứ đã cache. Muốn lấy dữ liệu mới thì xoá đúng file cache (sha1 của key).
- `device_commit_files` cache theo `stagedPath`. Khi ghi đè cần stage dưới tên mới, rồi `cp` trên device, rồi kiểm tra md5.
- Tiến trình chạy nền trong `device_bash` bị kill khi lệnh kết thúc. `pkill -f` phải dùng pattern kiểu `[p]ython3` để không tự kill chính shell của nó.
- Excel khoá file CSV khi đang mở. `write_csv` sẽ chuyển sang ghi file có timestamp.
- Push GitHub từ agent bị 403. Phải push bằng git trên máy user (`push_repo.bat`).
- Premia (`arb_0x45df…`) **không biên dịch được** do overload của PRB-Math sau khi đổi tên. Đã ghi rõ trong compile_report và README.

### ⚠ Bảo mật
- `run_crawl.bat` chứa **Etherscan API key**. **Không bao giờ** push, publish hay in key này ra. Key đã được loại khỏi repo. Đã khuyên user rotate key.

---

## 9. Lịch sử việc còn dở / đề xuất trước clean

Danh sách dưới đây ghi lại trạng thái trước lần clean tháng 12; một số mục đã hoàn thành trong phạm vi bộ Notion. Việc còn mở hiện tại được ghi ở mục 0.1.

1. **Sửa trường `source` trong GT.**
   - Hiện tại `source` đang là link PoC trên GitHub. Điều này sai ý nghĩa: trong SmartBugs, `source` là nơi lấy contract.
   - Nên đổi thành link explorer, ví dụ `https://etherscan.io/address/<addr>#code` (bscscan / arbiscan / basescan / polygonscan / optimistic.etherscan / snowtrace / lineascan / gnosisscan tuỳ chain).
   - Thêm trường riêng `poc` cho link GitHub. Riêng file high_confidence thì chỉ đổi `source`, giữ đúng format gốc.
2. **Bỏ lệch 1 dòng do header `// File:`.** Với contract chỉ có 1 file thì không chèn header, để số dòng trùng với Etherscan. Hoặc cân nhắc bỏ header cho mọi file.
3. **Đọc link `#L<số>` để mở rộng bộ "chắc chắn" lên khoảng 92 contract.**
   - Notion: 17 vụ có `#L` nhưng không có dấu đánh dấu, ví dụ FDP Token (#L575, nhãn tay đang là 571), Sheep, EFVault, LW, Paraluni, RevertFinance, Cream, SafeDollar, PancakeBunny, Thunder Brawl, CowSwap, Bacon, Omni, Ragnarok, BabySwap…
   - GitHub: 3 vụ (EHX/JAY/CloberDEX có `#L`; EtherFiAtomicQueue và BitBay có ghi `lines N-M`).
   - Link `#F<n>#L<m>` trỏ vào file thứ n trên giao diện Etherscan. Cần map sang đúng file rồi đổi số dòng sang file đã làm phẳng.
   - Kiểm tra trường hợp lệch: HundredFinance (Notion có `#L123`, GT đang ghi 624 trong CToken.sol, cần xem lại).
4. **Gộp nhãn tay vào `summary.csv`** (`line_source = manual`, thêm cột `confidence`) để file tổng đầy đủ.
5. Gán nhãn cho khoảng 44 contract còn thiếu dòng (đa số là impl_unverified, không làm được).
6. Loại Premia khỏi GT khi chạy tool đánh giá, hoặc viết lại cách flatten cho nó.
7. Sau mỗi lần sửa, làm lần lượt:
   - Chạy `_tools/audit_dataset.py`.
   - Chạy `run_check_compile_new.bat` nếu GT thay đổi.
   - Chạy `prepare_repo.bat`, rồi `push_repo.bat`.
   - Cập nhật `CLAUDE.md` và file này.

---

## 10. Quy trình chạy lại từ đầu (tham khảo)

```bat
:: Trên Windows, trong C:\Users\nguye\Documents\defi-dataset
run_crawl.bat                                   :: crawl (dùng cache) -> summary.csv, skipped.csv, report/, folder theo loại
python _tools\build_smartbugs_gt.py             :: -> smartbugs_format\vulnerabilities.json + dataset\
python _tools\build_smartbugs_gt.py --high-confidence
python _tools\build_smartbugs_gt.py --only-notion-marked
python _tools\audit_dataset.py                  :: -> report\audit_issues.csv
run_check_compile_new.bat                       :: -> smartbugs_format\compile_report.csv (cần solc-select, slither)
prepare_repo.bat && push_repo.bat               :: đồng bộ sang repo và push
```

Muốn cập nhật vụ hack mới từ Notion:
1. Lấy lại `notion:collection` và các `notion:page:*` mới qua trình duyệt, ghi vào `_cache/` bằng đúng key.
2. Xoá cache `github:tree` và README để lấy bản mới.
3. Chạy lại crawl.
4. **Báo user trước khi làm.**

---

## 11. Số liệu kiểm toán (coverage)

- Tổng cộng 994 vụ, chia ra:
  - 544 vụ ngoài 9 loại lỗi.
  - 283 vụ có trong `summary.csv`.
  - 1 vụ đã được gộp.
  - 166 vụ bị bỏ qua.
- Không có vụ nào thuộc 9 loại lỗi bị bỏ sót.
- Danh sách bị bỏ qua (187 dòng):
  - 108 chưa verify.
  - 42 không có địa chỉ.
  - 28 không có PoC.
  - 5 chain không hỗ trợ.
  - 4 là contract hạ tầng.
- Repo đã push ở commit `464affe` (5550 file).
