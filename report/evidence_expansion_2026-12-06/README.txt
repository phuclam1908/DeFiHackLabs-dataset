RÀ SOÁT MỞ RỘNG — BẰNG CHỨNG VÀ ĐỀ XUẤT, 2026-12-06

Baseline: 1e9a20a54884a1d934fd1d2bfa08338572a5ee3a.
Scope thêm: 251 ID = 101 nhãn chưa kiểm chứng + 109 manual review + 41 chưa có GT.
55 ID đã rà ở PR #2 được tham chiếu riêng; 7 ID reference vẫn loại riêng.
Không cộng các view GT chồng lấp thành số contract độc lập.

ĐỌC ĐÂU

- summary.json: số lượng hiện tại, phân chia section không cộng trùng.
- inventory.csv / inventory.json: đủ 313 ID và matrix bằng chứng. Cột có
  cache/compile/hash là kiểm tra kỹ thuật, không phải chứng nhận lỗ hổng.
- reviewed_cases.json: chỉ những mẫu đã được reviewer đọc source/PoC và
  đánh giá root, sink, control, precondition, phản chứng, category, binding.
- labels/expansion_review_2026-12-06.json (từ repository root): quyết định
  rà tay có thể chỉnh sửa theo review; mọi mẫu có review_request riêng.
- inputs.json.gz: snapshot portable của 283 PoC, 222 trang Notion và metadata
  cho 313 ID, lấy từ cache công khai đã tải. Không crawl hoặc gọi API mới.
  241 ID có trang Notion, 72 không có trang Notion cache. 313/313 ID có PoC
  khớp Git blob trong cached tree 8a2b37f17377c1c7584cfbe63621dbe01200cfaf.
  Một PoC/trang có thể hỗ trợ nhiều ID, không cộng số file thành số contract.
- dataset_bundles_2026-12-05/ground_truth_expansion_proposed.json: export
  riêng chỉ cho disposition=proposed, đúng source, body lines, PoC đã đọc,
  category có căn cứ và compile cũ đúng hash/version/flags. Đây là đề xuất
  CHƯA ĐƯỢC NGƯỜI DÙNG DUYỆT; không phải final hoặc receipt promotion.
  path tính từ dataset_bundles_2026-12-05, giữ cây source của bucket cũ.
  Folder category có thể là nhãn kế thừa (RedKeys còn ở arithmetic); category
  đề xuất nằm trong vulnerabilities của JSON, chưa di chuyển source vật lý.
- proposal_manifest.json: hash input/decision/GT và giới hạn của export.

Ý NGHĨA SECTION

prior_55_in_PR2: đã có hồ sơ riêng ở PR #2, không rà đếm thêm lần nữa.
excluded_reference: target cũ/bản đã vá, không đưa vào đề xuất dương tính.
awaiting_static_review: có source/nhãn ứng viên để bắt đầu rà, chưa kết luận.
needs_target_or_flattened_labels: có raw source, chưa có primary flattened
  source và nhãn câu lệnh được bind; không hiểu là hoàn toàn không có source.
proposed: được ủng hộ qua đường gọi tĩnh đã đọc, còn chờ reviewer.
hold_binding: chưa nối caller/proxy/module tới source đúng tại block.
hold_category: lỗi/PoC có căn cứ nhưng category hoặc vai trò root chưa chốt.
hold_source: source mục tiêu hoặc phiên bản cần làm rõ/thay thế.
hold_compile: claim có căn cứ tĩnh nhưng thiếu compile pass cho đúng source;
  không đồng nghĩa source chắc chắn compile lỗi hoặc claim sai.
hold_poc_path: chưa nối được toàn bộ đường gọi với PoC supplied.
reject_current_claim: có phản chứng đối với nhãn hiện tại; không phải safe.

QUY ƯỚC BẰNG CHỨNG

Source giữ nguyên, hash so manifest của đúng bucket và metadata primary.
PoC được kiểm tra SHA-256 + Git blob + tree đã cache, không khẳng định phiên
bản upstream hiện tại giống cache. Có URL không tự được tính là có nội dung.
notion_page_available cũng không có nghĩa đã có marker Notion đúng câu lệnh.
Địa chỉ literal trong header PoC không tự chứng minh binding implementation.
Mỗi kết luận reviewed_cases nêu đường gọi cụ thể và phần chưa được chứng minh.

Saved compile chỉ tham chiếu khi source hash/version/flags đúng. Inventory
phân biệt passed, failed/missing compiler và không có row cho exact source;
không gọi failed/missing compiler là đã compile mới hoặc source chắc chắn sai.
Không có compile/replay exploit mới trong đợt này. Không tự đổi source/nhãn
bucket gốc, final, manifest, inventory cũ hoặc main; proposal nằm riêng.

Arithmetic đề xuất dùng over/underflow, precision/rounding và scale invariant
AMM. Accounting/oracle/reward/reflection cần quyết định taxonomy riêng.
Access control cần đường vượt authorization cụ thể, không chỉ public helper.
Bad randomness cần entropy/selection có thể dự đoán hoặc điều khiển gắn với
security impact; ghi rõ trường hợp RNG game và airdrop overwrite khác nhau.
Một transaction không tự quyết định front_running/sandwich/slippage.

REVIEW VÀ CHỈNH SỬA

Mỗi mẫu reviewed có review_request, missing_evidence và next_action. Reviewer
kiểm tra source hash + vị trí root/sink + control + PoC anchors + category.
Ghi comment PR hoặc commit PR_REVIEW.md vào đúng nhánh PR.

Lịch yêu cầu: kiểm tra commit/comment mỗi 10 phút đến 08:00 2026-12-06 +07.
Thực tế chỉ ghi nhận 3 lần vào 03:59, 04:09 và 04:19. Không có bằng chứng
kiểm tra liên tục từ sau 04:19 đến 08:00; lịch này chưa thực hiện đầy đủ.
monitor_observations.jsonl và monitoring_receipt.json lưu đúng quan sát và
lần đối chiếu PR cuối lúc 09:46. Đã dừng rà thêm khi phát hiện quá deadline;
chỉ đóng gói các mẫu đã đọc. Không coi hết thời gian/không comment là approval.

Chạy từ repository root, không cần cache bên ngoài sau khi đã capture:

python3 -B _tools/build_expansion_review.py --check
python3 -B -m unittest discover -s tests -p test_expansion_review.py -v

Builder không compile/replay/network; --check không ghi file. Input capture
script có cờ --cache-root và từ chối overwrite snapshot; không cần chạy lại
khi reviewer chỉ sửa decision ledger. Các bộ cũ dùng verify.py không --compile.

Đợt đầu ưu tiên random-selection/gambling và callback/initialization có PoC
rõ. Số đã đọc ngữ nghĩa nằm ở summary, không dùng 313 như số đã rà source sâu.

FOLLOW-UP THEO INDEPENDENT REVIEW

SpankChain xuất [421, 427]: token.transfer callback và late channel delete.
Đề xuất mở rộng vẫn 11 mẫu, nay 24 vị trí; 36 mẫu PR #2 không đổi. Tổng
hai PR là 47 ID / 79 vị trí đề xuất, chưa phải approved/final GT.

Policy tại labels/expansion_taxonomy_policy_2026-12-06.json chấp nhận hai
nhóm bad_randomness: predictable game outcome và predictable airdrop
recipient kết hợp balance overwrite. FFIST/Utopia giữ cả selection và
overwrite làm joint root cause; hash/XOR/public transfer riêng lẻ không đủ.
Mỗi mẫu lưu kind, attacker control, impact và selection/overwrite lines.
Đây là quy ước dataset đề xuất, không khẳng định phân loại DASP duy nhất;
đánh giá chỉ RNG game có thể lọc loại airdrop bằng kind đã ghi.

Parity tháng7/2017 giữ confidence medium. parity_library_probe.json ghi
đúng kết quả probe read-only; không có runtime equality mới được xác nhận
và không nâng confidence. RedKeys vẫn dùng category bad_randomness trong
JSON, nhưng source giữ folder arithmetic cũ. Chỉ workflow promotion có
review/compile receipt mới di chuyển source; proposal không tự đổi folder.

README hai PR hiện giống nhau để tránh conflict khi tích hợp hai thứ tự;
kiểm tra thực tế được ghi trong integration validation.
