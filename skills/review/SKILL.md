---
name: review
description: >-
  Kiểm tra chất lượng tự động (QC) cho kịch bản thoại (Bước 2) và JSON chia hình (Bước 4) bằng creatorrole.py check
  trước khi soát biên tập và xin duyệt Draft sang Pass.
---

# review: Kiểm QC tự động & Soát biên tập (CreatorFlow)

1. Chạy cửa kiểm bằng máy trước khi đọc bằng mắt:
   ```bash
   python3 "${CLAUDE_PLUGIN_ROOT}/scripts/creatorrole.py" check <episode_id> --channel <channel>
   ```
2. Nếu `CHECK_FAIL`: sửa toàn bộ lỗi báo cáo rồi chạy lại tới khi `CHECK_PASS`.
3. Soát biên tập nhanh (câu chuyện mở đầu, nhịp đọc, kiểm `12_FOOTAGE/by_idea/<id>/`, không có đường dẫn `13_REFERENCE/`).
4. Báo kết quả và chỉ gọi `index move <id> <Bảng_Draft> <Bảng_Pass>` sau khi chủ dự án duyệt.
