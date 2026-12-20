---
name: update-creatorflow
description: >-
  Cập nhật plugin CreatorFlow cho Gemini (Antigravity) trực tiếp từ https://github.com/quangcine/creatorflow
  và tự động chuyển đổi tên tool tương thích.
---

# update-creatorflow: Cập nhật CreatorFlow từ GitHub

1. Chạy:
   ```bash
   python3 "${CLAUDE_PLUGIN_ROOT}/scripts/sync-from-github.py"
   ```
2. Báo phiên bản cũ -> mới, mã commit, số lượng skill và kết quả kiểm ký tự cấm.
3. Nhắc người dùng mở phiên mới hoặc chạy `role-show` để nạp bản luật mới nhất.
