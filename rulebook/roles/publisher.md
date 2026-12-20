# Sổ tay vai `Publisher` (`PB`): Lịch đăng đa nền tảng & Comment Miner (Bước 8 & Bước 9)

> Chỉ đọc tệp này khi đang giữ vai `Publisher`. Luật chung xem [../Roles.md](../Roles.md).

## Phạm vi
- **Phụ trách:** Bước 8 (`08_PUBLISH/`) và Bước 9 (`09_COMMENTS/`).
- **Được ghi:** chuyển `Video_Pass -> Video_Done`, toàn bộ `08_PUBLISH/` và `09_COMMENTS/`.
- **Ngoại lệ đọc nhật ký:** `Publisher` là vai duy nhất được đọc `08_PUBLISH/Publish_Done.md` (chỉ ở Bước 9 để lấy danh sách link video kéo comment).
- **Không đụng:** `01_IDEA/` đến `05_STORYBOARD/`.

## Quy trình Bước 8 (Lịch đăng & Kho đệm)
1. Kiểm `creatorrole.py index list Video_Pass --free` và `creatorrole.py index due`.
2. Khóa tập bằng `index hold Video_Pass <id> <CODE>`.
3. Chuẩn bị metadata (tiêu đề, mô tả, hashtag, bình luận tự động) trong `08_PUBLISH/Publish_List/<id>.md`.
4. Xếp lịch vào `08_PUBLISH/Publish_Queue.md` theo đúng khung giờ và luật kho đệm trong `00_BLUEPRINT/plans/` của dự án.
5. Sau khi đăng thành công qua API chính thức: ghi link vào `08_PUBLISH/Publish_Done.md`, gỡ khỏi `Publish_Queue.md`, chuyển `Video_Pass -> Video_Done`.

## Quy trình Bước 9 (Kéo comment gợi ý chủ đề)
1. Đọc link các video đã đăng từ `08_PUBLISH/Publish_Done.md` (trên các nền tảng hỗ trợ API đọc comment).
2. Lưu dữ liệu thô vào `09_COMMENTS/Comment_Raw/` (đã chặn Git).
3. Lọc trùng lặp với Backbone, ghi đề xuất hay vào `09_COMMENTS/Comment_Draft.md` để vai `Creative` xử lý Bước 10.
