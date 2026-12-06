ĐỀ XUẤT SAU RÀ SOURCE–LINE–POC, 2026-12-06

Baseline: 1e9a20a54884a1d934fd1d2bfa08338572a5ee3a
Phạm vi: 55 mẫu của 01_verified, gồm final 33 + phần chênh 22.
Phương pháp: đọc source flatten, Notion/provenance, PoC lưu trong inputs.json,
manifest và bằng chứng lịch sử đã lưu. Đối chiếu phản hồi độc lập của user.
Không chạy exploit hoặc compiler mới. Đây là đề xuất CHƯA ĐƯỢC NGƯỜI DÙNG DUYỆT.

KẾT QUẢ KHÔNG CỘNG TRÙNG

36 mẫu / 55 vị trí đề xuất: 17 từ final cũ + 19 từ phần chênh 22.
  access_control 19; reentrancy 6; arithmetic 8; bad_randomness 2; DoS 1.
19 mẫu chưa xuất vào GT đề xuất:
  4 hold_binding: Orion Protocol, Omni NFT, Nomad Bridge, SNOOD.
  10 hold_taxonomy: PancakeHunny, RL Token, PancakeBunny, CS Token, DYNA,
     DPC, Zeed Finance, NeverFall, SpaceGodzilla, MBC.
  3 hold_lines_and_taxonomy: HEALTH, Cover Protocol, Burner.
  2 reject_current_category: SATX, BIGFI. Không nhận access_control hiện tại;
     chưa tạo category thay thế, không kết luận hai contract an toàn.
SNOOD còn vướng taxonomy, nhưng chỉ được đếm một lần trong hold_binding.

CÁC FILE ĐỂ REVIEW (đường dẫn dưới đây tính từ repository root)

1. report/semantic_review_2026-12-06/review.csv
   Bảng tra 55 mẫu: ID chain/address, category, dòng cũ/mới, root/sink,
   root cause, static call path, phản chứng, thiếu bằng chứng và việc tiếp theo.
2. report/semantic_review_2026-12-06/review.json
   Chi tiết 55 mẫu: câu lệnh source ở đúng số dòng, anchor PoC và số dòng PoC,
   nhãn Notion gốc riêng biệt, hash source/PoC/Git blob, hồ sơ compile đúng hash,
   quan hệ caller/proxy/module với block và mức bằng chứng.
3. report/semantic_review_2026-12-06/pending_review.json
   19 mẫu chờ xử lý. Không thuộc export 36.
4. labels/semantic_review_2026-12-06.json
   Quyết định rà tĩnh do assistant đề xuất và SHA-256 input nền đã khóa.
5. labels/taxonomy_policy_2026-12-06.json
   Quy ước category đề xuất để reviewer duyệt hoặc sửa.
6. dataset_bundles_2026-12-05/01_verified/ground_truth_proposed_36.json
   Đúng schema SmartBugs 5 trường. path tính từ thư mục JSON này, tham chiếu
   source snapshots/with_declarations hiện có; tên source gốc giữ nguyên.
   Khi sao chép GT đi nơi khác phải mang theo cây source hoặc rebase path.
7. dataset_bundles_2026-12-05/01_verified/proposal_manifest_2026-12-06.json
   Hash GT/source/input, chính sách và bằng chứng bổ sung; không phải receipt
   promotion. Manifest gốc, final, snapshot và inventory giữ nguyên.
8. report/semantic_review_2026-12-06/binding_attempts.json
   Hai lần thử eth_getStorageAt thất bại DNS cho Nomad/SNOOD. Không có kết quả
   RPC thành công mới; Orion/Omni cần chuỗi module/token, không đoán một slot.

QUY ƯỚC VÀ ĐIỂM CẦN REVIEW

- Arithmetic ở export gồm over/underflow, precision/rounding và sai scale
  invariant AMM. Phạm vi này rộng hơn overflow/underflow của DASP-3 gốc.
  Accounting, reward allocation/double-counting, reflection và oracle đang
  hold, chờ quy ước thống nhất; không khẳng định chúng không thể thuộc một
  category arithmetic mở rộng. crawl.py hiện có mapping rộng hơn profile này.
- Một transaction không tự chứng minh hay bác bỏ front_running. NeverFall,
  Burner, SpaceGodzilla và MBC được giữ lại để chốt quy ước MEV/slippage.
- SATX: thiếu return sau 986 rồi chuyển tiếp 1025. BIGFI: burn chỉ dùng
  msg.sender, lỗi liên quan đơn vị reflection/accounting ở _burn. Hai mẫu
  không được xuất dưới nhãn access_control kế thừa.
- Cover: claimRewards updatePool trước khi copy pool; 696/703/704 không
  chứng minh stale cache. bonusToken đọc sau update nên 729 cũng không phải
  dòng stale. Deposit copy tại 716 trước update; dùng bản sao tại 723/728.
- HEALTH: kiểm tra chu kỳ tại 794, chỉ cộng một chu kỳ tại 800; side effect
  đốt pair/sync có thể lặp. Transfer 0 tự nó không phải lỗ hổng.
- Burner: PoC gọi cả nhánh ETH 1347 và ERC20 1354. Test cấp vốn qua vm.deal,
  không triển khai flashloan 70 ETH thật trong code test.
- AUR: hai setter 572/576 đều được PoC sử dụng. Akutar: hai test độc lập
  hỗ trợ push-refund DoS 602/603 và khóa tiền dự án 617. Nhãn bổ sung do rà
  source/PoC được ghi rõ nguồn gốc, không gán ngược thành marker Notion.
- Poolz: chọn phép cộng overflow 1194, giữ call site 1158 làm context.
  Sonne: chọn redeem rounding 1481; biểu thức exchange rate 1246/1247 là
  context. Parity: chọn chiếm owner 222, không lấy daylimit 221 làm lỗi owner.
- XBridge: chỉ xuất nhánh equal-token 1328 được PoC hỗ trợ; 1330/1331 là
  nhánh source liên quan. Bancor: xuất safeTransferFrom 549; safeApprove 522
  và safeTransfer 535 chỉ ghi nhận source, chưa có PoC supplied cho hai hàm.
- MetaDragon: nhánh 978 và ngữ cảnh thực thi 979/1117/1118. Không lấy comment
  require bị bỏ ở 1116 làm câu lệnh thực thi. XSURGE sell có guard nhưng
  callback vẫn vào receive -> purchase, không phải gọi lại sell.
- NGFS: reserveMultiSync có guard thật tại 1166. Root là ghi proxy không
  guard ở delegateCallReserves 1132, sink 1169. SushiSwap: không giữ tham số
  wrapper 953; chọn lastCalledPool 1209 và callback transferFrom 1241.

GIỚI HẠN BẰNG CHỨNG SOURCE VÀ BINDING

55/55 source khớp manifest, provenance và hồ sơ compile đã lưu (solc_ok=1,
cùng version/flags). 55/55 PoC khớp SHA-256 và Git blob/tree SHA đã lưu.
Khớp hash và anchor là toàn vẹn snapshot, không phải bằng chứng exploit chạy
thành công hay source triển khai ở mọi block đều trùng snapshot.

GYM/Predy/SafeMoon/GoodDollar/Bunny/Uranium/Rari/Hundred có hồ sơ lịch sử
ext20 đã lưu; review.json giữ các quan sát có địa chỉ/block. HPAY/XBridge
chỉ có ghi chú RPC lịch sử ở RESUME.md, chưa giữ raw response; confidence
medium, không có xác minh on-chain mới. Bốn binding còn thiếu vẫn hold.
uses_implementation của manifest gốc nói cách chọn source, không đại diện
cho việc vụ hack có proxy hay không; không tự đổi cờ này.

GT không khẳng định liệt kê mọi lỗi. Root và sink là vị trí định vị theo
đường gọi tĩnh; sự hiện diện của một marker PoC không tự chứng minh toàn bộ
root cause. Reviewer cần đọc cùng source/call path và các proof_gap đã ghi.

CHẠY KIỂM TRA (offline, từ repository root)

python3 -B _tools/build_semantic_proposal.py --check
python3 -B -m unittest discover -s tests -p test_semantic_proposal.py -v
python3 -B dataset_bundles_2026-12-05/01_verified/verify.py

Builder kiểm tra hash input/source/PoC, schema, identity, body lines, marker
và phân bổ 36/19. --check so byte, không ghi file. Bỏ --check chỉ ghi sáu
file export/report riêng, không promote. Không gọi promote_final.py vì lệnh
đó có bước compile bắt buộc. Không cần mạng hay API key cho ba lệnh trên.
Kết quả test được báo trong PR; verification.json ghi các kiểm tra kỹ thuật,
không giả lập approval hay kết quả compile/exploit mới.

Cập nhật theo review commit b656e1d: Swapos giữ 468/469/470 cho đồng nhất
Uranium/Nimbus. Peer RPC report lưu nguyên ở peer_historical_bindings.json;
đánh giá riêng ở peer_binding_assessment.json. HPAY decimal/hex block lệch;
Orion receipt log chưa thay thế full binding tại fork. Chưa đóng bốn hold.

Cập nhật theo independent review PR #1/#2/#3:
- Review cũ được dời vào report/semantic_review_2026-12-06/PR_REVIEW.md;
  không còn PR_REVIEW.md trong root của nhánh này.
- README hai PR dùng nội dung kết hợp giống nhau để tích hợp theo hai thứ tự.
- Giữ nguyên 36 mẫu / 55 vị trí và bốn binding hold; các checkbox binding
  là follow-up ngoài export hiện tại, không tự biến summary thành raw proof.
