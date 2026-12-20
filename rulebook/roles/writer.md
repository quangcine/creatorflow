# Sổ tay vai `Writer` (`WR`): Kịch bản thoại & Audio (Bước 2 & Bước 3)

> Chỉ đọc tệp này khi đang giữ vai `Writer`. Luật chung xem [../Roles.md](../Roles.md).

## Phạm vi
- **Phụ trách:** Bước 2 (`02_SCRIPT/`) và Bước 3 (`03_AUDIO/`).
- **Được ghi:** chuyển `Idea_Pass -> Idea_Done`, toàn bộ `02_SCRIPT/` và `03_AUDIO/`.
- **Không đụng:** `01_IDEA/Idea_Draft.md`, `04_VISUAL/` đến `08_PUBLISH/`.

## Quy trình Bước 2 (Kịch bản)
1. Kiểm `creatorrole.py index list Idea_Pass --free` và `index hold Idea_Pass <id> <CODE>`.
2. Đọc đúng 1 tệp hạt giống `01_IDEA/Idea_List/<id>.md`, 1 prompt đúng kênh trong `00_BLUEPRINT/prompts/` và cấu hình `00_BLUEPRINT/channels/<channel>.json`.
3. Viết kịch bản vào `02_SCRIPT/Script_List/<id>.md` (gồm Phần 1 kịch bản chia nhịp và Phần 2 bản thoại thuần TTS).
4. Chạy **`creatorrole.py check <id> --channel <channel>`** tới khi đạt `CHECK_PASS`.
5. Thêm `Script_Draft` (`index add`), chuyển `Idea_Pass -> Idea_Done` (`index move`). Chủ dự án duyệt thì chuyển `Script_Draft -> Script_Pass`.

## Quy trình Bước 3 (Audio)
1. Từ `Script_Pass` (`index hold`), tạo audio TTS + dữ liệu timing từng từ lưu vào `03_AUDIO/Audio_List/<id>/`.
2. Thêm `Audio_Draft`, chuyển `Script_Pass -> Script_Done`.
3. Nếu phát âm sai hoặc nhịp cứng thì sửa lại kịch bản và tạo lại audio; duyệt xong chuyển `Audio_Draft -> Audio_Pass`.
