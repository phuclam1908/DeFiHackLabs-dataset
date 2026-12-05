# PR Review — `test/pr-feedback-2026-12-06`

- **Branch:** `test/pr-feedback-2026-12-06`
- **Commit được rà:** `f71d685` (`Add a Markdown fixture for testing PR feedback updates`)
- **Phạm vi diff:** chỉ thêm `pr-workflow-test.md` (+9 dòng); xác nhận không thay đổi dataset, ground truth hay `manifest.json`.

## Nhận xét chi tiết cho `pr-workflow-test.md`

1. **`pr-workflow-test.md:5` (`1. Commit thêm file .md vào nhánh của PR.`):**
   - Nên ghi rõ tên file review quy ước (ví dụ `PR_REVIEW.md`) và quy tắc chỉ `git add` đúng file review để tránh lỡ tay commit các file local chưa sẵn sàng (`HANDOFF_README.md`, `RESUME.md`).
2. **`pr-workflow-test.md:6` (`2. Ghi yêu cầu chỉnh sửa trong comment hoặc review.`):**
   - Với luồng **cách B** (commit file review lên cùng nhánh thay vì comment bằng `gh`), nên bổ sung cách đánh dấu đã xử lý — ví dụ dùng checkbox `- [ ]` / `- [x]` hoặc xóa file `PR_REVIEW.md` trước khi merge vào `main`.
3. **`pr-workflow-test.md:9` (`Bộ dữ liệu và các ground truth hiện có không thay đổi...`):**
   - Nội dung rõ ràng và khớp với diff của commit `f71d685`.

## Checklist thử sửa theo review

- [ ] Cập nhật mục 1 & 2 trong `pr-workflow-test.md` (nếu bạn muốn thử vòng phản hồi ngược lại).
- [ ] Xóa `PR_REVIEW.md` và `pr-workflow-test.md` (hoặc đóng PR test) sau khi thử xong để giữ sạch nhánh chính.
