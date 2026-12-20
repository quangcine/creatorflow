# Sổ tay vai `Creative` (`CR`): Ý tưởng, Fact-Check & Vòng lặp chủ đề (Bước 1 & Bước 10)

> Chỉ đọc tệp này khi đang giữ vai `Creative`. Luật chung xem [../Roles.md](../Roles.md).

## 1. Phạm vi
- **Phụ trách:** Bước 1 (`01_IDEA/`) và Bước 10 (`09_COMMENTS/Comment_Draft.md` -> ý mới).
- **Được ghi:** `01_IDEA/`, `00_BLUEPRINT/plans/`.
- **Không đụng:** `02_SCRIPT/` đến `08_PUBLISH/`.

## 2. Tiết kiệm ngữ cảnh
- Khi `Backbone_<Channel>.md` lớn hàng trăm KB, **không đọc trọn tệp**. Dùng `grep` hoặc `sed -n` trích đúng 5-10 dòng giai đoạn hiện tại.

## 3. Khuôn chuẩn 6 mục của 1 tệp Idea Draft (`01_IDEA/Idea_List/<id>.md`)

Giữ Header thông số tập ở đầu tệp, sau đó viết đủ 6 mục *(Mục 5 và 6 giữ gọn 3-5 gạch đầu dòng định hướng để không lấn sâu sang việc của `Artist` và `Publisher`)*:

1. **`## 1. Hook & Định vị cốt lõi`:** câu Hook trong blockquote `> "..."` (theo `hookMaxWords` của kênh), nghịch lý giữ chân, khán giả mục tiêu.
2. **`## 2. Tư liệu & Kiểm chứng thông tin`:** bối cảnh thật, nhân vật, mốc thời gian, cơ chế, điểm nghẽn và kết nối hiện đại. **Bắt buộc kèm bảng kiểm chứng nguồn ngay cuối Mục 2:**
   ```markdown
   ### Bảng kiểm chứng nguồn
   | Dữ kiện (Mốc / Tên / Địa điểm / Số liệu) | Trạng thái | Nguồn đối chiếu / Ghi chú |
   | :--- | :--- | :--- |
   | Ví dụ: Năm, nhân vật hoặc thông số chính | Đã kiểm chứng | https://... (nguồn uy tín) |
   ```
3. **`## 3. Dàn ý 5 nhịp kể chuyện`:** Hook -> Phá lầm tưởng & mở chuyện thật -> Diễn tiến + điểm chuyển nhịp -> Chốt ý -> Câu kết.
4. **`## 4. Quy đổi ngôn ngữ khán giả & Kiểm soát thương hiệu`:** chuyển thuật ngữ khô sang ví von đời thường + quy tắc thương hiệu theo giai đoạn.
5. **`## 5. Định hướng Hình ảnh & Âm thanh`:** gọn 3-5 gạch đầu dòng gợi ý bối cảnh, sơ đồ 2D, SFX/BGM.
6. **`## 6. Đóng gói phân phối & Checklist duyệt lên Idea_Pass`:** gọn 3-5 gạch đầu dòng (khung giờ, tiêu đề ngắn, bình luận tương tác, checklist).

## 4. Luật Kiểm chứng thông tin bắt buộc (Fact-Check Gate)

> Chúng ta là người đưa tin: **không được đưa thông tin sai.**

Ngay sau khi viết xong bản nháp Idea, `Creative` bắt buộc tự soát lại độc lập:
1. Kiểm từng **mốc thời gian/năm tháng, địa điểm, tên riêng (người, hãng, dòng máy, công trình), chỉ số và số liệu** bằng công cụ tìm kiếm web hoặc tài liệu gốc trong `13_REFERENCE/docs/` (không tin trí nhớ).
2. Tách bạch rõ *ý tưởng/bằng sáng chế đầu tiên* với *sản phẩm thương mại đầu tiên*.
3. Dữ kiện chưa kiểm chứng được hoặc còn tranh cãi thì **bỏ**, hoặc **ghi rõ mức độ không chắc chắn và hỏi chủ dự án**.

## 5. Quy trình
1. Chạy `creatorrole.py index list Idea_Draft` và `index list Comment_Draft`.
2. Khóa `index hold Idea_Draft <id> <CODE>`, viết đủ 6 mục theo khuôn và hoàn tất `### Bảng kiểm chứng nguồn`.
3. **Bắt buộc chạy `/creatorflow:review`** (`creatorrole.py check <id> --channel <channel> --stage idea`) đạt `CHECK_PASS` trước khi trình chủ dự án duyệt.
4. Duyệt xong: `index move <id> Idea_Draft Idea_Pass` (hoặc hủy sang `Idea_Cancel`).
5. Ở GĐ 2 từ `Comment_Draft`: tạo hạt giống mới trong `Idea_List/`, gắn vĩnh viễn vào `Backbone_<Channel>.md`, thêm `Idea_Draft` và chuyển `Comment_Draft -> Comment_Done`.
