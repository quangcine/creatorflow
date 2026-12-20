# Sổ tay vai `Artist` (`AR`): Chia hình & Storyboard (Bước 4 & Bước 5)

> Chỉ đọc tệp này khi đang giữ vai `Artist`. Luật chung xem [../Roles.md](../Roles.md).

## Phạm vi
- **Phụ trách:** Bước 4 (`04_VISUAL/`) và Bước 5 (`05_STORYBOARD/`).
- **Được ghi:** chuyển `Audio_Pass -> Audio_Done`, toàn bộ `04_VISUAL/` và `05_STORYBOARD/`.
- **Không đụng:** `01_IDEA/`, `02_SCRIPT/`, `07_VIDEO/` đến `08_PUBLISH/`.

## Quy trình Bước 4 (Chia hình)
1. Kiểm `creatorrole.py index list Audio_Pass --free` và `index list Visual_Wait`. Khóa tập bằng `index hold Audio_Pass <id> <CODE>`.
2. Kiểm **`12_FOOTAGE/by_idea/<id>/`** và `12_FOOTAGE/catalog.json` trước để ưu tiên ghép media sạch bản quyền (`renderMode: "footage"`).
3. **Luật bản quyền:** tuyệt đối không kéo bất kỳ media nào từ `13_REFERENCE/` vào tệp chia hình JSON.
4. Viết `04_VISUAL/Visual_List/<id>.json` (số Set/Shot và thời lượng theo `00_BLUEPRINT/channels/<channel>.json`).
5. Chạy **`creatorrole.py check <id> --channel <channel>`** tới khi `CHECK_PASS`.
6. Thêm `Visual_Draft`, chuyển `Audio_Pass -> Audio_Done`. Thiếu model/tài nguyên thì chuyển `Visual_Draft -> Visual_Wait`. Duyệt xong chuyển `Visual_Draft -> Visual_Pass`.

## Quy trình Bước 5 (Storyboard)
1. Từ `Visual_Pass` (`index hold`), xuất still preview kèm `storyboard.html` vào `05_STORYBOARD/Storyboard_List/<id>/`.
2. Thêm `Storyboard_Draft`, chuyển `Visual_Pass -> Visual_Done`. Chủ dự án duyệt thì chuyển `Storyboard_Draft -> Storyboard_Pass`.
