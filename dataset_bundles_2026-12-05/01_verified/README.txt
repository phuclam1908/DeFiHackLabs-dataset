01_verified
Annotation đã đối chiếu, đã lọc các vấn đề đã biết; chưa kiểm chứng ngữ nghĩa toàn bộ

ID mẫu: 55. Ground truth: ground_truth_with_declarations.json (55 contract), ground_truth_body_only.json (33 contract), final.json (33 contract).
Mỗi path trong JSON tính từ thư mục chứa JSON và trỏ đúng file .sol. Source là explorer của địa chỉ source; PoC nằm trong provenance/Excel.
Cấu trúc source: contracts/<category>/<chain>/<address>/<tên_file_gốc>.sol. name trong GT giữ nguyên tên file; khóa nội bộ trong manifest dùng chain+address để tránh nhầm các file trùng tên.
Chấm điểm: không dùng name/basename làm khóa. Dùng evaluate_identity_safe.py --evaluate-py /path/evaluate.py --gt <GT.json> [các cờ evaluator gốc]. Kết quả cần path/chain+address hoặc evaluation_manifest.json; basename trùng sẽ báo lỗi.
Source được copy nguyên bytes; không đổi dòng hoặc tự đánh lại nhãn. Một nhóm category có thể được gộp các dòng nhưng giữ nguyên mọi cặp (category, line).
Python 3.10+: python3 verify.py
Compile (chỉ dùng compiler đã cài): python3 verify.py --compile
Các file JSON chỉ có đúng schema SmartBugs; metadata, compiler settings và trạng thái bằng chứng nằm ngoài GT trong manifest/provenance.
Ground truth = [] là chưa có nhãn; không diễn giải thành contract an toàn. Các bộ chưa kiểm chứng/review không phải nhãn đã verified.
Giới hạn: xác minh snapshot tĩnh, chưa replay exploit, chưa xác minh toàn bộ taxonomy. Bản thân việc compile không chứng minh có lỗ hổng.

final.json khởi tạo bằng 33 mẫu body-only, để cập nhật dần. Hai ground_truth_* là snapshot 33/55, không tự cập nhật theo final.
Source riêng: final.json dùng contracts/ (33 file); bản body-only dùng snapshots/body_only/contracts/ (33); bản có khai báo dùng snapshots/with_declarations/contracts/ (55). Không quét gộp ba cây source khi chấm một GT.
Đã loại 6 cờ category cũ và 8 mẫu có vấn đề target/category bổ sung. 33/55 là mức bằng chứng tĩnh sau lọc; chưa chứng nhận ngữ nghĩa của toàn bộ mẫu còn lại.
Chạy: python3 verify.py --compile --gt final.json
Mẫu receipt: review_receipt.example.json. Ghi source hash, source address, compiler, reviewer và bằng chứng; chỉ bật checks sau review thật.
Bổ sung sau review: python3 promote_final.py --review review_receipt.json --dry-run; sau đó bỏ --dry-run để cập nhật final và ledger, giữ bản backup.
