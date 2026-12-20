---
name: review
description: >-
  Tự review và tự sửa 2-3 vòng liên tiếp (QC tự động, Fact-Check Gate, rà thực chiến TTS/Hook/trùng tập kề cận)
  cho Ý tưởng (Bước 1), Kịch bản thoại (Bước 2) và JSON chia hình (Bước 4) bằng creatorrole.py check trước khi
  trình chủ dự án duyệt vòng chốt từ Draft sang Pass.
---

# review: Vòng lặp tự review & tự sửa 2-3 vòng (CreatorFlow)

Không đẩy bản nháp thô cho chủ dự án làm người bắt lỗi đầu tiên. Luôn tự chạy **2-3 vòng review và tự sửa liên tiếp** (bắt buộc cho `Idea_Draft` và được `creatorrole.py check --stage idea` chặn cứng nếu `< 2` vòng; khuyến nghị cho `Script_Draft` và `Visual_Draft`).

## A. Vòng lặp 3 vòng cho Ý tưởng (Bước 1 - `Idea_Draft`)

### Vòng 1: Kiểm máy (`check`) + Fact-Check độc lập + Tự sửa
1. Chạy cửa kiểm bằng máy:
   ```bash
   python3 "${CLAUDE_PLUGIN_ROOT}/scripts/creatorrole.py" check <episode_id> --channel <channel> --stage idea
   ```
   *(Kiểm đủ 6 mục, bảng `### Bảng kiểm chứng nguồn` không còn dòng `Chưa kiểm`/`TBD`, mục `### Nhật ký tự review` đạt `IDEA_REVIEW_ROUNDS >= 2`, Hook, CTA/từ khóa cấm, trùng Backbone.)*
2. **Fact-Check bắt buộc:** tự kiểm độc lập lại từng **mốc thời gian, địa điểm, tên riêng, chỉ số và số liệu** trong Mục 2 bằng tìm kiếm web hoặc `13_REFERENCE/docs/` (không tin trí nhớ), tách bạch *ý tưởng/bằng sáng chế đầu tiên* với *sản phẩm thương mại đầu tiên*, cập nhật vào `### Bảng kiểm chứng nguồn`; dữ kiện chưa xác minh thì bỏ hoặc ghi rõ hỏi chủ dự án.
3. Tự sửa toàn bộ lỗi Vòng 1 ngay trong tệp `01_IDEA/Idea_List/<id>.md`.

### Vòng 2: Rà thực chiến sản xuất & Chống giẫm chân series + Tự sửa
1. **Mật độ tên riêng nước ngoài cho TTS:** dàn ý thoại chỉ giữ 1-2 tên mang tính biểu tượng; tên phụ/đầy đủ dồn vào Mục 2 để tránh vấp/ngọng giọng đọc AI.
2. **Lực Hook 3 giây:** kéo nghịch lý mạnh nhất lên ngay câu Hook (`<= hookMaxWords`), tránh lối viết học thuật giấu điểm đắt giá về cuối.
3. **Chống giẫm chân tập kề cận (`STT -2 .. +2`):** dùng `grep`/`sed` đọc vài dòng quanh tập hiện tại trong `Backbone_<Channel>.md` để tránh ăn lẹm khái niệm của tập trước/sau trong cùng Chương.
4. **Tính khả thi dựng hình & độ gọn Mục 5-6:** bối cảnh/cơ chế phải dựng minh họa được rõ ràng; Mục 5-6 giữ gọn 3-5 gạch đầu dòng. Tự sửa toàn bộ lỗi Vòng 2 ngay trong tệp Idea.

### Vòng 3: Khóa đồng bộ chéo, ghi nhật ký & Chốt máy
1. Rà đồng bộ từ Mục 1 đến Mục 6 sau các lần sửa.
2. Ghi gọn từng vòng vào mục con **`### Nhật ký tự review`** trong Mục 6:
   ```markdown
   ### Nhật ký tự review
   - **Vòng 1 (CHECK + Fact-Check):** <lỗi bắt được & đã sửa gì, hoặc Đạt>
   - **Vòng 2 (Thực chiến TTS / Hook / Chống trùng tập kề cận / Dựng hình):** <lỗi bắt được & đã sửa gì, hoặc Đạt>
   - **Vòng 3 (Đồng bộ chéo & Chốt máy):** <khóa đồng bộ, kết quả CHECK_PASS>
   ```
3. Chạy lại `creatorrole.py check <episode_id> --channel <channel> --stage idea` tới khi đạt `CHECK_PASS` (`IDEA_REVIEW_ROUNDS >= 2`).
4. Cập nhật ghi chú hàng đợi:
   ```bash
   python3 "${CLAUDE_PLUGIN_ROOT}/scripts/creatorrole.py" index desc Idea_Draft <episode_id> --value "Đã tự review <n> vòng - CHECK_PASS - Chờ chốt"
   ```

## B. Kịch bản (Bước 2) & Chia hình (Bước 4)

Chạy `check <episode_id> --channel <channel> --stage <script|visual|all>` trước khi đọc mắt, sau đó tự rà 2 vòng:
- **Kịch bản:** câu chuyện mở đầu thật, nhịp đọc TTS, mật độ tên riêng, quy tắc thương hiệu -> tự sửa -> chạy lại `CHECK_PASS`.
- **Chia hình:** kiểm `12_FOOTAGE/by_idea/<id>/`, không có đường dẫn `13_REFERENCE/`, đủ tài nguyên SFX/3D -> tự sửa -> chạy lại `CHECK_PASS`.

## C. Ranh giới tự sửa vs hỏi chủ dự án

- **Tự sửa ngay:** lỗi chính tả/khuôn, ký tự cấm, nguồn Fact-Check thật, mật độ tên riêng TTS, làm sắc câu Hook đúng ý gốc, khoanh ranh giới tránh trùng tập kề cận, thu gọn Mục 5-6.
- **Dừng lại hỏi chủ dự án:** đổi định vị kênh, đổi đề tài cốt lõi khỏi Backbone, dữ kiện lịch sử còn tranh cãi lớn, hoặc đề xuất hủy tập sang `Idea_Cancel`.

## D. Báo cáo 4 phần & Xin duyệt vòng chốt

1. **Số vòng đã tự review** (kèm `CHECK_PASS` và số liệu đo được).
2. **Lỗi đã phát hiện theo từng vòng** (`Vòng 1`, `Vòng 2`, `Vòng 3`).
3. **Đã tự sửa những gì** (kèm tóm tắt nguồn Fact-Check ở Bước 1).
4. **Xin duyệt vòng chốt:** mời chủ dự án **Duyệt chuyển sang `<Bảng_Pass>`** hoặc **Comment sửa thêm**.

Chỉ sau khi chủ dự án duyệt mới gọi `index move <episode_id> <Bảng_Draft> <Bảng_Pass>`.
