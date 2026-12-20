---
name: newprojectcontent
description: >-
  Khởi tạo kho nội dung 14 thư mục chuẩn CreatorFlow (00_BLUEPRINT đến 13_REFERENCE), cấu hình kênh mẫu,
  bảng mục lục rỗng, AGENTS.md, .gitignore và đăng ký vào creatorflow-projects.json.
---

# newprojectcontent: Khởi tạo kho Content mới (CreatorFlow)

1. Hỏi người dùng 3 thông tin qua `AskUserQuestion` nếu chưa cung cấp: đường dẫn thư mục đích, tên dự án và danh sách mã kênh (ví dụ `channel_a,channel_b`).
2. Chạy:
   ```bash
   python3 "${CLAUDE_PLUGIN_ROOT}/scripts/creatorrole.py" init "<target_dir>" --name "<ProjectName>" --channels "<ch1,ch2>" --register
   ```
3. Báo lại cây 14 thư mục đã dựng, hướng dẫn điền `00_BLUEPRINT/Master_Blueprint.md` và `00_BLUEPRINT/channels/*.json`, rồi mở phiên mới tại thư mục dự án gõ `/creatorflow:start`.
