05_excluded_reference
Target cũ hoặc phiên bản đã vá; lưu đối chiếu, không dùng làm mẫu lỗi

ID mẫu: 7. Ground truth: ground_truth.json (0 contract).
Mỗi path trong JSON tính từ thư mục chứa JSON và trỏ đúng file .sol. Source là explorer của địa chỉ source; PoC nằm trong provenance/Excel.
Source được copy nguyên bytes; không đổi dòng hoặc tự đánh lại nhãn. Một nhóm category có thể được gộp các dòng nhưng giữ nguyên mọi cặp (category, line).
Python 3.10+: python3 verify.py
Compile (chỉ dùng compiler đã cài): python3 verify.py --compile
Các file JSON chỉ có đúng schema SmartBugs; metadata, compiler settings và trạng thái bằng chứng nằm ngoài GT trong manifest/provenance.
Ground truth = [] là chưa có nhãn; không diễn giải thành contract an toàn. Các bộ AI/review không phải nhãn đã verified.
Giới hạn: xác minh snapshot tĩnh, chưa replay exploit, chưa xác minh toàn bộ taxonomy. Bản thân việc compile không chứng minh có lỗ hổng.

Kết quả compile snapshot theo source hash: {'missing_compiler': 1, 'passed': 6}. Đây là kết quả lần verify trước; xem prior_compile_report.csv.
