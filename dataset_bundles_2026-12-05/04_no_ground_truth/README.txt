04_no_ground_truth
Chưa có nhãn ground truth; không phải mẫu âm tính/contract an toàn

ID mẫu: 41. Ground truth: ground_truth.json (0 contract).
Mỗi path trong JSON tính từ thư mục chứa JSON và trỏ đúng file .sol. Source là explorer của địa chỉ source; PoC nằm trong provenance/Excel.
Cấu trúc source: contracts/<category>/<chain>/<address>/<tên_file_gốc>.sol. name trong GT giữ nguyên tên file; khóa nội bộ trong manifest dùng chain+address để tránh nhầm các file trùng tên.
Chấm điểm: không dùng name/basename làm khóa. Dùng evaluate_identity_safe.py --evaluate-py /path/evaluate.py --gt <GT.json> [các cờ evaluator gốc]. Kết quả cần path/chain+address hoặc evaluation_manifest.json; basename trùng sẽ báo lỗi.
Source được copy nguyên bytes; không đổi dòng hoặc tự đánh lại nhãn. Một nhóm category có thể được gộp các dòng nhưng giữ nguyên mọi cặp (category, line).
Python 3.10+: python3 verify.py
Compile (chỉ dùng compiler đã cài): python3 verify.py --compile
Các file JSON chỉ có đúng schema SmartBugs; metadata, compiler settings và trạng thái bằng chứng nằm ngoài GT trong manifest/provenance.
Ground truth = [] là chưa có nhãn; không diễn giải thành contract an toàn. Các bộ chưa kiểm chứng/review không phải nhãn đã verified.
Giới hạn: xác minh snapshot tĩnh, chưa replay exploit, chưa xác minh toàn bộ taxonomy. Bản thân việc compile không chứng minh có lỗ hổng.

41 mẫu này vẫn có source/config một phần (có thể chỉ proxy) hoặc Vyper; thiếu nhãn/đúng implementation. Sheet Skipped_187 chứa riêng các dòng ngoài 307 hồ sơ, có thể không có source hoặc địa chỉ; không tự tạo source/GT cho các dòng đó.
