# Rà tay 265 ID: 114 đủ bằng chứng GT tĩnh

Đã đối chiếu riêng từng ID với claim Notion đã lưu, PoC, source/hàm liên quan, guards, điều kiện và quan hệ target. **114/265 ID đủ checklist bằng chứng tĩnh sau các sửa nhãn được ghi rõ; 151 ID chưa đủ.** Đây là kết quả một lượt đọc của reviewer, chưa có reviewer độc lập và chưa chạy lại PoC.

Đọc [Excel](review_265.xlsx) hoặc [catalog 265 ID](CATALOG.md). Danh sách sử dụng được ở mức rà tĩnh: [ready_114.csv](ready_114.csv). Phần còn thiếu: [not_ready_151.csv](not_ready_151.csv). Mỗi kết luận có số dòng source/PoC, hash, điều kiện và lý do trong [review.json](review.json).

## Các số không được gộp lẫn

| Phạm vi | Số ID | Ý nghĩa |
|---|---:|---|
| Đã rà | 265 | Mỗi ID có một quyết định viết riêng; không chuyển tự động từ status cũ |
| Đủ checklist GT tĩnh | **114** | Đủ chuỗi bằng chứng và một claim được source hỗ trợ theo các điều kiện đã ghi |
| Claim được source hỗ trợ nhưng hồ sơ chưa đủ | 26 | Thường thiếu Notion, locator/link hoặc liên kết target; chưa nằm trong 114 |
| Claim chưa được xác định đủ | 120 | Có khoảng trống về version, component, quyền, cơ chế hoặc compile |
| Claim bị source hiện giữ bác bỏ | 5 | Bác claim cụ thể, không khẳng định contract an toàn |
| Chưa đạt checklist dataset | **151** | 26 + 120 + 5 |

Trong 114 ID có **116 finding**, **150 vị trí cấp hàm/modifier**, thuộc **112 nhóm PoC tạm thời**. Akutar và LPMine mỗi contract được tách hai cơ chế. Số ID/source không phải số vụ độc lập; Rubic có hai target và THB có hai component cùng PoC.

`source_claim_verdict=confirmed` trong báo cáo nghĩa là **claim được bằng chứng tĩnh hỗ trợ**, không phải `dataset_v2.review_status=confirmed`. Các receipt duyệt độc lập trong v2 vẫn trống. Quy trình mới không tự ký tên người dùng hoặc tự tạo reviewer thứ hai.

## Checklist dùng để chốt 114

1. Có snapshot Notion với locator hàm/câu lệnh cụ thể. Nội dung sai được giữ như claim ban đầu và ghi phần sửa, không coi Notion là nguồn đúng tuyệt đối.
2. Có GitHub PoC và đối chiếu được liên kết. DPC có lỗi ngày ở anchor README; đã đối chiếu tên, source/function và test tương ứng, giữ nguyên URL gốc cùng ghi chú sửa.
3. Có đúng file source/hash, metadata compiler và bản ghi compile thành công gắn với hash đó. Không chạy compiler mới trong lượt này.
4. Đối chiếu target source với PoC ở mức bằng chứng đang giữ: address literal trực tiếp hoặc receipt proxy/facet lịch sử. Mức này chưa chứng minh compiled-bytecode/runtime equality.
5. Đọc hàm/guard và đường liên quan đủ để hỗ trợ cơ chế, category, vị trí và điều kiện. Chỉ có một lệnh `call`, một hàm public, một phép chia hoặc một callback không tự động là lỗi.
6. Phân biệt root ở một target với logic cần nhiều deployment. THB có [graph hai protocol component và receiver fixture](component_cases.json). Những nhóm còn thiếu component không được tính đủ chỉ vì có một file flatten dài.

Với mẫu bị chặn bởi thiếu artifact bắt buộc, báo cáo chốt **dataset chưa đủ**; không nhận là đã audit toàn bộ mọi đường code của mẫu đó. Phạm vi là kiểm claim đã cung cấp, không tìm mọi lỗ hổng trong từng contract.

Lượt này đọc text/code trong snapshot Notion; chưa đọc nội dung các ảnh. Những mẫu được tính đủ có locator và bằng chứng text/code đáp ứng checklist; các cờ ảnh chưa đọc vẫn được giữ trong audit, không suy nội dung ảnh.

## Bộ 33 cũ và proposal 160

**28/33** mẫu lịch sử đủ checklist tĩnh này. Năm mẫu chưa đủ đều cần hoàn thiện hồ sơ multi-contract:

| ID trong catalog | Project | Thiếu để chốt |
|---:|---|---|
| 15 | CAROLProtocol | Token/pool/router và callback → reserve/LP accounting |
| 76 | PancakeBunny | Vault/minter/calculator và quan hệ deployment lịch sử |
| 153 | Orion Protocol | Exchange/module, delegate context và deposit credit trong swap |
| 162 | Omni NFT | Pool/NToken và cập nhật collateral quanh NFT callback |
| 217 | Rari Capital | cToken/Comptroller, stale debt và exitMarket |

Trong proposal 160 của PR #4, **110 ID** đủ sau rà, **50 ID** chưa đủ. Có **4 ID ngoài proposal 160** được khôi phục vào danh sách tĩnh:

- **69 THB_Roulette:** reward mint không có auth, khác với presale trả tiền và airdrop/marketing chỉ owner. Giữ cùng case với House_Wallet; không loại thành negative vì trùng vụ.
- **106 BIGFI:** lỗi reflection/nominal accounting, thay cho giải thích sai “public burn thiếu quyền”.
- **118 Gangsterfinance:** cùng source bytes với TokenVault khác không chứng minh cùng incident; có Notion/PoC riêng và lỗi thời điểm phân phối reward.
- **128 SATX:** nhánh bot transfer bị fall-through sang transfer thứ hai; đổi sang business logic.

Các số này là kết quả của profile mới. Không lấy `114 - 33` hoặc `160 - 114` làm danh sách thêm/bỏ bộ final. **Source, final33 và GT nền được giữ nguyên.**

## Những sửa đáng chú ý

Có 13 thay đổi primary category so với proposal trước, gồm bốn mẫu trước chưa có category:

| Project | Trước | Sau rà |
|---|---|---|
| RL Token | price_manipulation | business_logic_flaw — reward theo LP balance hiện tại |
| NeverFall | sandwich | price_manipulation — định giá LP từ balance pair |
| THB_Roulette | Chưa export | access_control |
| ULME | price_manipulation | access_control — caller chọn account bị trừ allowance |
| BIGFI | Chưa export | miscalculation |
| Gangsterfinance | Chưa export | business_logic_flaw |
| SATX | Chưa export | business_logic_flaw |
| Swapos | math | miscalculation — đồng nhất lớp sai scale invariant với Uranium/Nimbus |
| Nomad | uninitialized | business_logic_flaw — chấp nhận default zero root |
| PeapodsFinance | insufficient_validation | reentrancy — đồng nhất cơ chế flash/bond với Barley |
| Alkimiya | math | under_overflow — narrowing cast uint128 |
| HundredFinance | math | rounding — floor số shares phải burn |
| Sonne | precision | rounding — cùng sai hướng làm tròn shares |

Các category gốc của Notion/proposal vẫn truy được qua audit; profile `manual-static-evidence-v1` chỉ mô tả nhãn sau review. `under_overflow` gồm unchecked modular arithmetic và narrowing cast; `rounding` dùng cho sai hướng làm tròn; `miscalculation` dùng cho sai công thức/đại lượng. Giữ lời giải thích cơ chế cùng category để tránh coi các nhãn rộng là tương đương hoàn toàn.

Một số mô tả cần sửa dù category không đổi:

- **DxSale:** `DXLOCKERLP` trong source là public mapping. PoC gọi getter rồi log “Drained”, không chứng minh rút tiền. Claim backdoor/key compromise không được source/PoC này xác nhận.
- **Chainge/FIL314:** nội dung Notion chứa code của contract khác; có PoC không sửa được lỗi mapping này.
- **AAVE Repay Adapter:** có Augustus registry check, có post-swap checks và failure revert. Claim được hỗ trợ là residual allowance/cross-asset calldata sau các call thành công, không phải allowance tồn tại sau transaction revert.
- **LQDX:** LP và refund trả về victim account, nên claim là forced conversion/deposit. PoC tự cấp allowance cho victim trong setup; giữ loại case `alert_poc_demonstration`, không nhận là historical drain đã được chứng minh.
- **Alkimiya:** phần bị truncate là `sharesMinted` accounting; ERC1155 thực sự mint full shares. Notion đã mô tả ngược hai đại lượng.
- **Aztec Connect:** đã kiểm tra cả effective offset của masked load, vùng header hash, ceil số chunk và giới hạn settlement loop; không chỉ dựa vào việc có tên `numTxs` trong code.
- **Public multicall/Settler và scheduled BY burn:** chưa chốt code-vulnerability GT chỉ từ việc hàm public/call tùy ý. Cần định nghĩa đúng approval/custody hoặc tokenomics security boundary.

## File GT để dùng/review

[reviewed_function_gt.json](reviewed_function_gt.json) chứa 114 source ID, 116 finding và 150 vị trí ở cấp hàm/modifier. Mỗi finding có category, cơ chế, điều kiện, đúng path/hash và span trong source; Akutar/LPMine đã tách hai cơ chế.

Các `representative_evidence_lines` là dòng bằng chứng để người đọc kiểm tra, **không tự động là statement GT**. Modifier `setExchange` của Auctus được ghi là modifier; không biến nó thành function entrypoint. Muốn chấm statement-level cần duyệt riêng role root/sink/context và vị trí thực thi; các exports statement ứng viên cũ vẫn nằm riêng trong v2.

Đường dẫn source tính từ repo root. Clone repo để dùng; file JSON không mang theo toàn bộ Solidity dependency. Chưa phát hành train/test split; giữ các component cùng PoC và các nhóm source clone cùng phía khi chia sau này.

## Tái lập báo cáo

```sh
python3 -B _tools/build_manual_gt_review.py --check
```

Exporter đọc [decisions.json](decisions.json), xác nhận đúng 265 quyết định, hash của mọi source/PoC, locator, số lượng và outputs trong [manifest](manifest.json). Nó **không tự quyết định một mẫu đúng/sai từ status cũ**. Bỏ `--check` chỉ để sinh lại các bảng từ quyết định đã viết.

Kết quả kiểm artifact ở [validation_results.json](validation_results.json). Đây là kiểm exporter/coverage/hash, không được mô tả thành một lượt kiểm chứng exploit. 49 unit test của PR #5 trước đó vẫn là kết quả riêng của code/workflow ở revision đã ghi.
