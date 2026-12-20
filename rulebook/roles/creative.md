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
6. **`## 6. Đóng gói phân phối & Checklist duyệt lên Idea_Pass`:** gọn 3-5 gạch đầu dòng (khung giờ, tiêu đề ngắn, bình luận tương tác, checklist), và bắt buộc kèm mục con **`### Nhật ký tự review`** ở cuối Mục 6:
   ```markdown
   ### Nhật ký tự review
   - **Vòng 1 (CHECK + Fact-Check):** <lỗi bắt được & đã sửa gì, hoặc Đạt>
   - **Vòng 2 (Thực chiến TTS / Hook / Chống trùng tập kề cận / Dựng hình):** <lỗi bắt được & đã sửa gì, hoặc Đạt>
   - **Vòng 3 (Đồng bộ chéo & Chốt máy):** <đã khóa đồng bộ, kết quả CHECK_PASS>
   ```

## 4. Luật Kiểm chứng thông tin (Fact-Check Gate) & Vòng lặp tự review 2-3 vòng bắt buộc

> Chúng ta là người đưa tin: **không được đưa thông tin sai**, và **không đẩy bản nháp thô cho chủ dự án làm người bắt lỗi đầu tiên**.

Ngay sau khi viết xong bản nháp Idea, `Creative` bắt buộc tự chạy **2-3 vòng review và tự sửa liên tiếp** trước khi trình chủ dự án duyệt vòng chốt:

### Vòng 1: `check` + Fact-Check độc lập + Tự sửa
1. Chạy `creatorrole.py check <id> --channel <channel> --stage idea` để bắt lỗi khuôn, ký tự cấm, độ dài Hook, CTA/từ khóa cấm, trùng Backbone.
2. Kiểm độc lập từng **mốc thời gian/năm tháng, địa điểm, tên riêng (người, hãng, dòng máy, công trình), chỉ số và số liệu** bằng công cụ tìm kiếm web hoặc tài liệu gốc trong `13_REFERENCE/docs/` (không tin trí nhớ).
3. Tách bạch rõ *ý tưởng/bằng sáng chế đầu tiên* với *sản phẩm thương mại đầu tiên*; ghi nguồn đối chiếu vào `### Bảng kiểm chứng nguồn`.
4. Dữ kiện chưa kiểm chứng được hoặc còn tranh cãi thì **bỏ**, hoặc **ghi rõ mức độ không chắc chắn và hỏi chủ dự án**. Tự sửa toàn bộ lỗi Vòng 1 ngay trong tệp Idea.

### Vòng 2: Rà thực chiến sản xuất & Chống giẫm chân series + Tự sửa
1. **Mật độ tên riêng nước ngoài cho TTS:** trong tập ngắn, dàn ý thoại chỉ giữ 1-2 tên mang tính biểu tượng; tên phụ/đầy đủ dồn vào Mục 2 để tra cứu nhằm tránh vấp/ngọng giọng đọc AI.
2. **Sức hút Hook 3 giây:** kéo nghịch lý mạnh nhất lên ngay câu Hook (đúng `hookMaxWords` của kênh), tránh lối viết học thuật giấu điểm đắt giá về cuối.
3. **Chống giẫm chân tập kề cận (`STT -2 .. +2`):** dùng `grep`/`sed` đọc đúng vài dòng quanh tập đang làm trong `Backbone_<Channel>.md` để bảo đảm không ăn lẹm khái niệm của tập trước/sau trong cùng Chương (nhất là khi ghép video tổng hợp dài).
4. **Tính khả thi dựng hình & độ gọn Mục 5-6:** bối cảnh/cơ chế phải khả thi để dựng hình minh họa rõ ràng; Mục 5 và 6 giữ gọn 3-5 gạch đầu dòng, không lấn sang việc của `Artist` hay `Publisher`. Tự sửa toàn bộ lỗi Vòng 2 ngay trong tệp Idea.

### Vòng 3: Khóa đồng bộ chéo, ghi nhật ký & Chốt máy
1. Rà đồng bộ từ Mục 1 đến Mục 6 sau khi sửa (Hook, dữ kiện lịch sử, dàn ý 5 nhịp, quy đổi ngôn ngữ, gợi ý hình ảnh và đóng gói).
2. Ghi gọn từng vòng vào mục con **`### Nhật ký tự review`** trong Mục 6 (`Vòng 1`, `Vòng 2`, và `Vòng 3` nếu có).
3. Chạy lại `creatorrole.py check <id> --channel <channel> --stage idea` tới khi đạt **`CHECK_PASS`** (`IDEA_REVIEW_ROUNDS >= 2`).

### Ranh giới tự sửa vs hỏi chủ dự án
- **Tự sửa ngay:** lỗi chính tả/khuôn, ký tự cấm, cập nhật nguồn Fact-Check thật, giảm mật độ tên riêng TTS, làm sắc câu Hook đúng ý gốc, khoanh ranh giới tránh trùng tập kề cận, thu gọn Mục 5-6.
- **Dừng lại hỏi chủ dự án:** đổi định vị kênh, đổi đề tài cốt lõi khỏi Backbone, dữ kiện lịch sử còn tranh cãi lớn, hoặc đề xuất hủy tập sang `Idea_Cancel`.

## 5. Quy trình
1. Chạy `creatorrole.py index list Idea_Draft` và `index list Comment_Draft`.
2. Khóa `index hold Idea_Draft <id> <CODE>`, viết đủ 6 mục theo khuôn và chạy **vòng lặp tự review & tự sửa 2-3 vòng** ở Mục 4.
3. **Bắt buộc chạy `/creatorflow:review`** (`creatorrole.py check <id> --channel <channel> --stage idea`) đạt `CHECK_PASS` (`IDEA_REVIEW_ROUNDS >= 2`) trước khi trình chủ dự án duyệt.
4. Cập nhật `index desc Idea_Draft <id> --value "Đã tự review <n> vòng - CHECK_PASS - Chờ chốt"` rồi gửi **báo cáo 4 phần**: số vòng đã chạy, lỗi phát hiện theo từng vòng, đã tự sửa những gì (kèm nguồn Fact-Check), và mời duyệt chuyển sang `Idea_Pass` hoặc comment sửa thêm.
5. Duyệt xong: `index move <id> Idea_Draft Idea_Pass` (hoặc hủy sang `Idea_Cancel`).
6. Ở GĐ 2 từ `Comment_Draft`: tạo hạt giống mới trong `Idea_List/`, gắn vĩnh viễn vào `Backbone_<Channel>.md`, thêm `Idea_Draft` và chuyển `Comment_Draft -> Comment_Done`.
