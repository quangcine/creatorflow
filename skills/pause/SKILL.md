---
name: pause
description: >-
  Tạm dừng vai CreatorFlow: ghi tệp nợ ngắn hạn 5 mục vào 11_DEBT/Short_Debt_List/ và Short_Debt_Index.md,
  rà lại chống sót rồi nhả cột Đang cầm và rời vai để phiên sau /creatorflow:start nhận tiếp.
---

# pause: Ghi nợ rồi rời vai (CreatorFlow)

Viết tiếng Việt, không dùng em dash `U+2014` và không dùng ký hiệu biển cấm đỏ `U+26D4`.

1. Chạy `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/creatorrole.py" show`, `held <CODE>` và `git status --short`.
2. Nếu không còn việc dở, hỏi qua `AskUserQuestion`: chuyển sang `/creatorflow:done` hay vẫn ghi nợ.
3. Tạo tệp nháp tạm theo đúng 5 tiêu đề: `## Việc dở`, `## Tập đang cầm`, `## Tệp đã chạm chưa commit`, `## Bước tiếp theo`, `## Câu đang chờ chủ dự án`, rồi chạy:
   ```bash
   python3 "${CLAUDE_PLUGIN_ROOT}/scripts/creatorrole.py" debt write --role <role> --code <CODE> --slug <Slug> --task "<tóm tắt>" --session "<tên-phiên>" --body <đường-dẫn-nháp>
   ```
4. Đọc lại trọn tệp nợ vừa tạo đối chiếu với `git status --short` và `held <CODE>`, bổ sung chỗ sót nếu cần.
5. Chạy `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/creatorrole.py" off <CODE> <TS>` rồi báo dòng đầu `Tôi là <ROLE> <CODE> lúc <TS>, đã ghi nợ và rời vai` kèm đường dẫn tệp nợ.
