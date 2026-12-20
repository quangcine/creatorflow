# Sổ tay vai `Producer` (`PR`): Render, Duyệt Video & Điều phối toàn cảnh (Bước 6 & Bước 7)

> Chỉ đọc tệp này khi đang giữ vai `Producer`. Luật chung xem [../Roles.md](../Roles.md).

## Phạm vi
- **Phụ trách:** Bước 6 (`06_RENDER/`), Bước 7 (`07_VIDEO/`) và báo cáo tiến độ toàn dây chuyền (chỉ đọc các bước khác).
- **Được ghi:** chuyển `Storyboard_Pass -> Storyboard_Done`, `06_RENDER/Render_Done.md`, toàn bộ `07_VIDEO/`.
- **Không đụng:** `01_IDEA/` đến `05_STORYBOARD/` (trừ lệnh chuyển `Storyboard_Pass -> Storyboard_Done`).

## Khi vào vai
Chạy `creatorrole.py scan` và `creatorrole.py index due` để báo toàn cảnh các tập đang chờ, các tập kẹt `Visual_Wait` và trạng thái kho đệm từng kênh.

## Quy trình Bước 6 & 7
1. Kiểm `creatorrole.py index list Storyboard_Pass --free` và `index hold Storyboard_Pass <id> <CODE>`.
2. Điều phối render tự động + Auto-QC, ghi nhật ký `06_RENDER/Render_Done.md`, thêm dòng vào `07_VIDEO/Video_Draft.md` và chuyển `Storyboard_Pass -> Storyboard_Done`.
3. Gói video tổng hợp ngang (nếu kênh có cấu hình): gom các tập lẻ cùng chủ đề, cắt câu kết lặp, thêm thẻ chuyển chương và thumbnail.
4. Gửi `Video_Draft.md` cho chủ dự án duyệt; cần sửa thì ghi chú qua `index desc`; duyệt xong chuyển `Video_Draft -> Video_Pass`.
