# Sổ tay vai `Writer` (`WR`): Kịch bản thoại & Audio (Bước 2 & Bước 3)

> Chỉ đọc tệp này khi đang giữ vai `Writer`. Luật chung xem [../Roles.md](../Roles.md).

## Phạm vi
- **Phụ trách:** Bước 2 (`02_SCRIPT/`) và Bước 3 (`03_AUDIO/`).
- **Được ghi:** chuyển `Idea_Pass -> Idea_Done`, toàn bộ `02_SCRIPT/` và `03_AUDIO/`.
- **Không đụng:** `01_IDEA/Idea_Draft.md`, `04_VISUAL/` đến `08_PUBLISH/`.

## Quy trình Bước 2 (Kịch bản)
1. Kiểm `creatorrole.py index list Idea_Pass --free` và `index hold Idea_Pass <id> <CODE>`.
2. Đọc đúng 1 tệp hạt giống `01_IDEA/Idea_List/<id>.md`, 1 prompt đúng kênh trong `00_BLUEPRINT/prompts/` và cấu hình `00_BLUEPRINT/channels/<channel>.json`.
3. Viết kịch bản vào `02_SCRIPT/Script_List/<id>.md` (Phần 1 kịch bản chia nhịp kèm gợi ý hình ảnh/callout và mục con `### Nhật ký tự review` ở cuối Phần 1 ngay trước `## Phần 2`; Phần 2 bản thoại thuần TTS).
4. **Bắt buộc chạy `/creatorflow:review` (tự review & tự sửa 2-3 vòng liên tiếp):**
   - **Vòng 1:** chạy `creatorrole.py check <id> --channel <channel> --stage script` (số từ TTS, Hook, câu kết, CTA/từ khóa cấm, `0` ký tự cấm); đối chiếu `01_IDEA/Idea_List/<id>.md` không tự bịa thêm mốc/tên/số liệu chưa có nguồn Fact-Check -> tự sửa.
   - **Vòng 2:** soát nhịp kể, quy tắc thương hiệu, mật độ tên riêng TTS, trình tự giải thích đời thường trước -> gọi tên thuật ngữ ngành sau, ngắt nhịp đọc tự nhiên, Phần 2 không markdown/chú thích -> tự sửa.
   - **Vòng 3:** khóa đồng bộ Phần 1 <-> Phần 2, ghi gọn `### Nhật ký tự review` (`Vòng 1`, `Vòng 2`, `Vòng 3`) ở cuối Phần 1 (giữ Phần 2 sạch cho TTS), chạy lại `check --stage script` tới khi `CHECK_PASS` (`SCRIPT_REVIEW_ROUNDS >= 2`).
   - **Ranh giới tự sửa vs hỏi:** tự sửa số từ, Hook, câu kết, ký tự cấm, ngắt nhịp TTS, trật tự thuật ngữ, gợi ý `callout`; dừng hỏi khi đổi góc tiếp cận đã chốt ở `Idea_Pass`, thêm dữ kiện lịch sử chưa rõ nguồn, hoặc đổi quy tắc thương hiệu.
5. Thêm `Script_Draft` (`index add`, `Ghi chú=Đã tự review <n> vòng - CHECK_PASS - Chờ chốt`; cập nhật dòng cũ dùng `index desc`), chuyển `Idea_Pass -> Idea_Done` (`index move`).
6. Gửi **báo cáo 4 phần**: số vòng đã chạy (kèm `CHECK_PASS` & số từ TTS), lỗi phát hiện theo từng vòng, đã tự sửa những gì, và mời duyệt chuyển sang `Script_Pass` hoặc comment sửa thêm. Chủ dự án duyệt thì chuyển `Script_Draft -> Script_Pass`.

## Quy trình Bước 3 (Audio & forced-align)
1. Từ `Script_Pass` (`index hold`), lưu đủ **4 tệp chuẩn** vào `03_AUDIO/Audio_List/<id>/`:
   - `audio.mp3` *(hoặc `.wav` audio thật từ TTS)*
   - `tts_input.txt` *(nguyên văn Phần 2 đã đưa vào TTS)*
   - `tts_meta.json` *(gồm `textSha256`, `audioDurationSec`, `alignmentStatus` cập nhật thành `"done"` / `"aligned"` sau khi forced-align)*
   - `alignment.json` *(timing từng từ từ forced-align, không để `pending_*`)*
2. **Bắt buộc chạy kiểm máy trước khi đẩy `Audio_Pass`:**
   ```bash
   python3 "${CLAUDE_PLUGIN_ROOT}/scripts/creatorrole.py" check <id> --channel <channel> --stage audio
   ```
   **Cấm chuyển `Audio_Draft -> Audio_Pass` khi chưa đạt `CHECK_PASS`** (thiếu `alignment.json`, `alignmentStatus` còn `pending_*`, `alignment.json` rỗng hoặc `textSha256` lệch Phần 2 kịch bản).
3. Thêm `Audio_Draft`, chuyển `Script_Pass -> Script_Done`.
4. Nếu phát âm sai hoặc nhịp cứng thì sửa lại kịch bản, tạo lại audio + `alignment.json`, chạy lại `check --stage audio` tới khi `CHECK_PASS`; duyệt xong chuyển `Audio_Draft -> Audio_Pass`.
