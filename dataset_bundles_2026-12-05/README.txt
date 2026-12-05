Các bộ SmartBugs theo thống kê địa chỉ ngày 2026-12-05

01_verified: 63 ID mẫu; {'ground_truth_with_declarations.json': 63, 'ground_truth_body_only.json': 40, 'final.json': 40}
02_ai_labels_need_verification: 101 ID mẫu; {'ground_truth_ai_candidates.json': 101}
03_missing_evidence_manual_review: 101 ID mẫu; {'ground_truth_review_candidates.json': 101}
04_no_ground_truth: 41 ID mẫu; {'ground_truth.json': 0}
05_excluded_reference: 7 ID mẫu; {'ground_truth.json': 0}

Tổng phân bổ độc lập: 313 ID = 307 địa chỉ gốc + 6 target thay thế. Hai GT 40/63 và final là các góc nhìn chồng lấp trong cùng bộ 63, không cộng số contract của ba file.
final chính: 01_verified/final.json. Các bộ AI/review/no-GT/excluded không tự gộp vào final.
Source .sol có path tương đối từ JSON. PoC được lưu riêng; source trong GT là explorer của đúng source address/config. Metadata compiler ở manifest.json.
63/40 là mức bằng chứng tĩnh theo review hiện tại, chưa replay exploit hoặc phân loại lại toàn bộ taxonomy.
