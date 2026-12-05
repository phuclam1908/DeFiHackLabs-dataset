# Thử luồng cập nhật PR

PR này dùng để thử việc đọc file Markdown và cập nhật lại cùng nhánh.

1. Commit yêu cầu vào file `PR_REVIEW.md` trên nhánh của PR. Khi dùng Git ở local, chạy `git add -- PR_REVIEW.md` để chỉ stage file review; kiểm tra `git diff --cached --name-only` trước khi commit để tránh kèm các thay đổi đang dở như `HANDOFF_README.md` hoặc `RESUME.md`.
2. Ghi mỗi yêu cầu trong `PR_REVIEW.md` bằng checkbox `- [ ]`. Khi đã sửa và kiểm tra, đổi thành `- [x]` rồi ghi commit xử lý. Bạn cũng có thể ghi yêu cầu trong comment hoặc review của PR.
3. Nhắn trong cuộc trò chuyện để bắt đầu lượt xử lý.

Sau khi thử xong, xóa `PR_REVIEW.md` và `pr-workflow-test.md` trước khi merge, hoặc đóng PR test.

Bộ dữ liệu và các ground truth hiện có không thay đổi trong PR test này.
