# Phân loại nội bộ 0.1.0

Danh sách kế thừa `dataset_v2/policy.json`. Cột tiếng Việt diễn giải để tra cứu.
Không đổi mã theo thư mục. Giá trị null biểu thị chưa phân loại. Bản này giữ
nguyên mã gốc, chưa có bảng quy đổi được duyệt sang DASP.

| Mã | Nghĩa |
|---|---|
| access_control | Phân quyền |
| arbitrary_call | Phạm vi lời gọi tùy ý |
| bad_randomness | Chất lượng nguồn ngẫu nhiên |
| business_logic_flaw | Quy tắc nghiệp vụ |
| dos | Khả năng duy trì dịch vụ |
| insufficient_validation | Kiểm tra dữ liệu hoặc điều kiện chưa đủ |
| math | Toán học nói chung |
| miscalculation | Sai công thức tính |
| misconfiguration | Cấu hình sai |
| precision | Mất độ chính xác biểu diễn |
| price_manipulation | Thao túng giá |
| reentrancy | Tái nhập |
| rounding | Quy tắc làm tròn |
| sandwich | Thứ tự giao dịch kiểu sandwich |
| slippage | Trượt giá |
| under_overflow | Tràn số dưới hoặc trên |
| uninitialized | Chưa khởi tạo |
| time_manipulation | Thao túng thời gian |

Khi các mã gần nghĩa, giữ category của từng nguồn và ghi lý do phân xử.
Ví dụ, tách quy tắc làm tròn khỏi độ chính xác biểu diễn và sai công thức.
Không suy ra loại cụ thể từ mã tổng quát `math` khi thiếu bằng chứng.
Xem [các bất đồng hiện tại](metadata/category_conflicts.csv).
