01_verified
Annotation đã đối chiếu; không có cờ category cần review trong lần rà soát hiện tại

ID mẫu: 63. Ground truth: ground_truth_with_declarations.json (63 contract), ground_truth_body_only.json (40 contract), final.json (40 contract).
Mỗi path trong JSON tính từ thư mục chứa JSON và trỏ đúng file .sol. Source là explorer của địa chỉ source; PoC nằm trong provenance/Excel.
Cấu trúc source: contracts/<category>/<chain>/<address>/<tên_file_gốc>.sol. name trong GT giữ nguyên tên file; khóa nội bộ trong manifest dùng chain+address để tránh nhầm các file trùng tên.
Source được copy nguyên bytes; không đổi dòng hoặc tự đánh lại nhãn. Một nhóm category có thể được gộp các dòng nhưng giữ nguyên mọi cặp (category, line).
Python 3.10+: python3 verify.py
Compile (chỉ dùng compiler đã cài): python3 verify.py --compile
Các file JSON chỉ có đúng schema SmartBugs; metadata, compiler settings và trạng thái bằng chứng nằm ngoài GT trong manifest/provenance.
Ground truth = [] là chưa có nhãn; không diễn giải thành contract an toàn. Các bộ AI/review không phải nhãn đã verified.
Giới hạn: xác minh snapshot tĩnh, chưa replay exploit, chưa xác minh toàn bộ taxonomy. Bản thân việc compile không chứng minh có lỗ hổng.

final.json khởi tạo bằng 40 mẫu body-only, để cập nhật dần. Hai ground_truth_* là snapshot 40/63, không tự cập nhật theo final.
Source riêng: final.json dùng contracts/ (40 file); bản body-only dùng snapshots/body_only/contracts/ (40); bản có khai báo dùng snapshots/with_declarations/contracts/ (63). Không quét gộp ba cây source khi chấm một GT.
63 mẫu chỉ có nghĩa đã đối chiếu annotation và không có 6 cờ category của review hiện tại; không tuyên bố đã review lại mọi category.
Chạy: python3 verify.py --compile --gt final.json
Mẫu receipt: review_receipt.example.json. Ghi source hash, source address, compiler, reviewer và bằng chứng; chỉ bật checks sau review thật.
Bổ sung sau review: python3 promote_final.py --review review_receipt.json --dry-run; sau đó bỏ --dry-run để cập nhật final và ledger, giữ bản backup.
