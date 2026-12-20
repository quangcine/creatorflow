# Sổ tay vai `Artist` (`AR`): Chia hình & Storyboard (Bước 4 & Bước 5)

> Chỉ đọc tệp này khi đang giữ vai `Artist`. Luật chung xem [../Roles.md](../Roles.md).

## Phạm vi
- **Phụ trách:** Bước 4 (`04_VISUAL/`) và Bước 5 (`05_STORYBOARD/`).
- **Được ghi:** chuyển `Audio_Pass -> Audio_Done`, toàn bộ `04_VISUAL/` và `05_STORYBOARD/`.
- **Không đụng:** `01_IDEA/`, `02_SCRIPT/`, `07_VIDEO/` đến `08_PUBLISH/`.

## Quy trình Bước 4 (Chia hình)
1. Kiểm `creatorrole.py index list Audio_Pass --free` và `index list Visual_Wait`. Khóa tập bằng `index hold Audio_Pass <id> <CODE>`.
   - **Kiểm đầu vào bắt buộc (2 tình huống tách biệt):**
     - **Thiếu `alignment.json` (hoặc `tts_meta.json` còn `pending_*`):** **bắt buộc dừng và trả lại cho `Writer` (`WR`)** hoàn tất forced-align ở Bước 3 trước (không tự ước lượng timing trừ khi chủ dự án cho phép rõ).
     - **Kho `10_ASSETS/` hoặc `12_FOOTAGE/` đang trống / thiếu tài nguyên giai đoạn đầu:** **không cần dừng hỏi lại từng tập**; cứ chia cảnh 2 tầng đầy đủ bám theo `alignment.json` thật, đánh dấu `missingModel: true` và liệt kê rõ trong `missingAssets[]`. Nếu model dựng procedural được bằng công cụ 3D thì đi thẳng sang Bước 5 dựng still preview; chỉ đưa vào `Visual_Wait.md` khi thiếu model bắt buộc không dựng procedural được.
2. **Kiểm `12_FOOTAGE/by_idea/<id>/`** và `12_FOOTAGE/catalog.json` trước để ưu tiên ghép media sạch bản quyền (`renderMode: "footage"`).
3. **Luật bản quyền:** tuyệt đối không kéo bất kỳ media nào từ `13_REFERENCE/` vào tệp chia hình JSON.
4. Viết `04_VISUAL/Visual_List/<id>.json` (số Set/Shot và thời lượng theo `00_BLUEPRINT/channels/<channel>.json`).
5. **Tự review & tự sửa 2-3 vòng bắt buộc rồi TỰ CHỐT NỘI BỘ `Visual_Draft -> Visual_Pass` (không bắt chủ dự án đọc JSON khô):**
   - **Vòng 1:** chạy `creatorrole.py check <id> --channel <channel> --stage visual` (JSON hợp lệ, số Set/Shot, thời lượng, `0` đường dẫn `13_REFERENCE/` ngoài `selfReviewLog`); kiểm đã tra `12_FOOTAGE/`, timing khớp `audioDurationSec` và model có thật trong `10_ASSETS/3d_models/catalog.json` -> tự sửa.
   - **Vòng 2:** tránh lặp góc máy liền kề, xen kẽ 3D và 2D, vùng an toàn khung cắt, nhãn `callout` thuật ngữ ngành, thương hiệu, `sfxTags`/`bgmTag` khớp `10_ASSETS/audio/library.json` và giới hạn tài nguyên theo cấu hình phần cứng dự án -> tự sửa.
   - **Vòng 3:** khóa đồng bộ mọi `shot.setId` khớp `sceneSets[]`, ghi mảng `selfReviewLog` ở cấp gốc JSON (`round: 1, 2, 3`, kèm `focus`, `issuesFound`, `fixesApplied`), chạy lại `check --stage visual` tới khi `CHECK_PASS` (`VISUAL_REVIEW_ROUNDS >= 2`).
   - **Ranh giới tự quyết vs hỏi:** tự sửa & **tự chốt `Visual_Draft -> Visual_Pass`** khi `CHECK_PASS`; dừng hỏi khi thiếu `alignment.json` (trả về `Writer`), thiếu model bắt buộc không dựng procedural được cần chuyển `Visual_Wait`, chờ footage thật, hoặc đổi phong cách hình ảnh.
6. Thêm `Visual_Draft`, chuyển `Audio_Pass -> Audio_Done`, rồi **`Artist` tự chuyển thẳng `Visual_Draft -> Visual_Pass`** và đi ngay sang Bước 5 (`05_STORYBOARD/`).

## Quy trình Bước 5 (Storyboard HTML preview - sản phẩm DUY NHẤT trình chủ dự án chốt)
1. Từ `Visual_Pass` (`index hold`), xuất still preview kèm **`storyboard.html`** (kẻ sẵn khung cắt và hiện câu thoại thật theo giây) vào `05_STORYBOARD/Storyboard_List/<id>/`.
2. Thêm `Storyboard_Draft`, chuyển `Visual_Pass -> Visual_Done`.
3. Gửi đường dẫn **`storyboard.html`** kèm **báo cáo 4 phần**: số vòng tự review ở Bước 4, lỗi đã tự sửa, tài nguyên còn thiếu (nếu dùng procedural/placeholder), và mời chủ dự án **Duyệt `Storyboard_Draft -> Storyboard_Pass`** hoặc comment sửa góc máy/chữ. Duyệt xong mới bàn giao `Producer`.
