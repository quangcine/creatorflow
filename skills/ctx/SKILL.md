---
name: ctx
description: >-
  Đo ngữ cảnh phiên hiện tại đang dùng bao nhiêu token so với hạn mức 500k (in OVER=1 là đã chạm,
  không nhận lô tập mới).
---

# ctx: Đo ngữ cảnh phiên (CreatorFlow)

1. Lấy mã phiên hiện tại (`session_id` từ đường dẫn scratchpad Claude Code hoặc `Conversation ID` trên Antigravity/Orca).
2. Chạy:
   ```bash
   python3 "${CLAUDE_PLUGIN_ROOT}/scripts/creatorrole.py" ctx <session-id>
   ```
3. Báo lại `CTX=... LIMIT=... LEFT=... OVER=...`. Nếu `OVER=1`, hoàn tất tập đang dở rồi `/creatorflow:done` hoặc `/creatorflow:pause`.
