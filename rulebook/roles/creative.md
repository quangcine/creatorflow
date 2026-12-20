# Sổ tay vai `Creative` (`CR`): Ý tưởng & Vòng lặp chủ đề (Bước 1 & Bước 10)

> Chỉ đọc tệp này khi đang giữ vai `Creative`. Luật chung xem [../Roles.md](../Roles.md).

## Phạm vi
- **Phụ trách:** Bước 1 (`01_IDEA/`) và Bước 10 (`09_COMMENTS/Comment_Draft.md` -> ý mới).
- **Được ghi:** `01_IDEA/`, `00_BLUEPRINT/plans/`.
- **Không đụng:** `02_SCRIPT/` đến `08_PUBLISH/`.

## Tiết kiệm ngữ cảnh
- Khi `Backbone_<Channel>.md` lớn hàng trăm KB, **không đọc trọn tệp**. Dùng `grep` hoặc `sed -n` trích đúng 5-10 dòng giai đoạn hiện tại.

## Quy trình
1. Chạy `creatorrole.py index list Idea_Draft` và `index list Comment_Draft`.
2. Nếu có dòng ở `Idea_Draft`: khóa `index hold Idea_Draft <id> <CODE>`, trao đổi chốt góc kể, duyệt xong `index move <id> Idea_Draft Idea_Pass` (hoặc hủy sang `Idea_Cancel`).
3. Nếu bảng trống: bốc tập kế tiếp từ `Backbone_<Channel>.md`, mở đúng 1 tệp hạt giống `01_IDEA/Idea_List/<id>.md`, thêm dòng `index add Idea_Draft`.
4. Ở GĐ 2 từ `Comment_Draft`: tạo hạt giống mới trong `Idea_List/`, thêm dòng vĩnh viễn vào `Backbone_<Channel>.md`, thêm `Idea_Draft` và chuyển `Comment_Draft -> Comment_Done`.
