---
name: role-show
description: >-
  Nạp lại luật 5 vai CreatorFlow (Roles.md), xem sổ vai đang hoạt động và đọc lại sổ tay của đúng vai mình giữ.
  Dùng ngay sau khi compact ngữ cảnh hoặc sau khi cập nhật luật.
---

# role-show: Nạp lại luật vai (CreatorFlow)

1. Chạy `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/creatorrole.py" show`.
2. Đọc `${CLAUDE_PLUGIN_ROOT}/rulebook/Roles.md`.
3. Nếu đang giữ vai, đọc đúng 1 sổ tay tương ứng trong `rulebook/roles/` (hoặc `00_BLUEPRINT/roles/` nếu dự án có bản tùy biến) và kiểm `held <CODE>`.
