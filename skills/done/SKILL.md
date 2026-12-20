---
name: done
description: >-
  Rời vai CreatorFlow: soát tập đang cầm và việc dở (cảnh báo chuyển sang /creatorflow:pause nếu còn dở),
  xóa dòng Active-Role.md và nhả toàn bộ cột Đang cầm. Dùng khi user gõ "/creatorflow:done", "rời vai", hoặc "đóng tab".
---

# done: Rời vai Content (CreatorFlow)

Viết tiếng Việt, không dùng em dash `U+2014` và không dùng ký hiệu biển cấm đỏ `U+26D4`.

1. Chạy `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/creatorrole.py" show` tìm `<ROLE> <CODE> <TS>`. Không thấy thì báo "Phiên này chưa vào vai" và dừng.
2. Chạy `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/creatorrole.py" held <CODE>` và `git status --short`. Nếu còn tập đang cầm hoặc việc viết dở, liệt kê và hỏi qua `AskUserQuestion`: dùng `/creatorflow:pause` (ghi nợ trước) hay vẫn `/creatorflow:done` (rời ngay).
3. Chạy `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/creatorrole.py" off <CODE> <TS>`, trả lời dòng đầu `Tôi là <ROLE> <CODE> lúc <TS>, đã rời vai` kèm số ô `Đang cầm` đã nhả.
