---
name: review
description: >-
  Kiểm tra chất lượng tự động (QC) và soát sự thật bắt buộc (Fact-Check Gate) cho Ý tưởng (Bước 1),
  Kịch bản thoại (Bước 2) và JSON chia hình (Bước 4) bằng creatorrole.py check trước khi xin duyệt Draft sang Pass.
---

# review: Kiểm QC, Fact-Check & Soát biên tập (CreatorFlow)

1. Chạy cửa kiểm bằng máy trước khi đọc bằng mắt:
   ```bash
   python3 "${CLAUDE_PLUGIN_ROOT}/scripts/creatorrole.py" check <episode_id> --channel <channel> --stage <idea|script|visual|all>
   ```
   *(Mặc định `--stage auto`: có script/visual thì kiểm script/visual, chưa có thì kiểm `idea`.)*
2. Nếu `CHECK_FAIL`: sửa toàn bộ lỗi báo cáo rồi chạy lại tới khi `CHECK_PASS`.
3. **Soát bắt buộc theo giai đoạn:**
   - **Ý tưởng (Bước 1 - Fact-Check Gate):** tự kiểm độc lập lại từng **mốc thời gian, địa điểm, tên riêng, chỉ số và số liệu** trong Mục 2 bằng tìm kiếm web hoặc `13_REFERENCE/docs/` (không tin trí nhớ), cập nhật rõ vào `### Bảng kiểm chứng nguồn`; dữ kiện chưa xác minh thì bỏ hoặc ghi rõ hỏi chủ dự án. Rà nhanh 3 câu biên tập (sức hút 3s, câu chuyện mở đầu thật, đất dựng hình).
   - **Kịch bản (Bước 2):** câu chuyện mở đầu, nhịp đọc, quy tắc thương hiệu.
   - **Chia hình (Bước 4):** kiểm `12_FOOTAGE/by_idea/<id>/`, không có đường dẫn `13_REFERENCE/`.
4. Báo kết quả (kèm tóm tắt nguồn Fact-Check ở Bước 1) và chỉ gọi `index move <id> <Bảng_Draft> <Bảng_Pass>` sau khi chủ dự án duyệt.
