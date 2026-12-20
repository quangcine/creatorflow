# CHANGELOG

## 0.1.5 (2026-12-21)

- Cập nhật ranh giới duyệt cho `Artist`: Bước 4 (`Visual_Draft`) là JSON nội bộ, `Artist` tự review 2-3 vòng đạt `CHECK_PASS` và **tự chốt `Visual_Draft -> Visual_Pass`** sang Bước 5; **`storyboard.html` (`Storyboard_Draft`)** là sản phẩm duy nhất `Artist` trình chủ dự án duyệt bằng mắt thật trước khi giao `Producer`.
- Sửa lỗi báo nhầm `VISUAL_FORBIDDEN_REF` trong `scripts/creatorrole.py`: bỏ qua trường `selfReviewLog` khi quét chuỗi `13_REFERENCE` trong JSON chia cảnh.

## 0.1.4 (2026-12-21)

- Bổ sung cửa kiểm tự động **`creatorrole.py check --stage audio`** chặn cứng đẩy thiếu sang `Audio_Pass`: kiểm `audio.mp3`/`.wav` không rỗng, `tts_meta.json` không còn `pending_*`, `alignment.json` JSON hợp lệ không rỗng và `textSha256` khớp Phần 2 kịch bản.
- Chuẩn hóa **4 tệp đầu ra Bước 3** trong `rulebook/roles/writer.md`, `rulebook/Roles.md` và skill `review`.
- Làm rõ **2 tình huống đầu vào cho `Artist`** trong `rulebook/roles/artist.md`: thiếu `alignment.json` phải dừng trả `Writer`; kho `10_ASSETS/`/`12_FOOTAGE/` trống giai đoạn đầu vẫn chia đủ 2 tầng + ghi `missingAssets[]` -> `Visual_Wait`.

## 0.1.3 (2026-12-21)

- Mở rộng **vòng lặp tự review & tự sửa 2-3 vòng bắt buộc** từ `Idea_Draft` sang cả **`Script_Draft` (Bước 2)** và **`Visual_Draft` (Bước 4)** trong `rulebook/Roles.md`, `rulebook/roles/writer.md`, `rulebook/roles/artist.md` và skill `review`.
- Nâng cấp `scripts/creatorrole.py check`: tách gọn `extract_tts_section()` dừng trước `### Nhật ký tự review` / `## Phần 3` (tránh làm sai số từ TTS), thêm kiểm `SCRIPT_REVIEW_ROUNDS` / `SCRIPT_MIN_2_REVIEWS_REQUIRED` (Markdown) và `VISUAL_REVIEW_ROUNDS` / `VISUAL_MIN_2_REVIEWS_REQUIRED` (mảng `selfReviewLog` ở cấp gốc JSON, bỏ qua dict rỗng).

## 0.1.2 (2026-12-21)

- Bổ sung **vòng lặp tự review & tự sửa 2-3 vòng bắt buộc** trước khi trình chủ dự án duyệt chốt (Vòng 1: `check` + Fact-Check độc lập; Vòng 2: mật độ tên riêng TTS, lực Hook 3s, chống giẫm chân tập kề cận `STT -2 .. +2`, tính khả thi dựng hình; Vòng 3: khóa đồng bộ chéo, ghi `### Nhật ký tự review` và chốt `CHECK_PASS`).
- Nâng cấp `creatorrole.py check --stage idea` in `IDEA_REVIEW_ROUNDS=<n>` và chặn cứng `IDEA_MIN_2_REVIEWS_REQUIRED` khi thiếu mục `### Nhật ký tự review` hoặc có dưới 2 vòng khác nhau.
- Chuẩn hóa **ranh giới tự sửa vs hỏi chủ dự án**, cập nhật `index desc` và **báo cáo 4 phần** trong `rulebook/Roles.md`, `rulebook/roles/creative.md` và skill `review`.

## 0.1.1 (2026-12-21)

- Bổ sung **khuôn chuẩn 6 mục** cho tệp Idea Draft trong `rulebook/roles/creative.md` (giữ Mục 5 và 6 gọn 3-5 gạch đầu dòng).
- Bổ sung **Cổng Fact-Check bắt buộc** (tự kiểm lại mốc thời gian, địa điểm, tên riêng, chỉ số, số liệu qua `### Bảng kiểm chứng nguồn` trước khi xin duyệt `Idea_Pass`) trong `Roles.md`, `creative.md` và skill `review`.
- Nâng cấp `creatorrole.py check` hỗ trợ **`--stage auto|idea|script|visual|all`**: kiểm 6 mục Idea, bảng kiểm chứng nguồn không còn dòng `Chưa kiểm`/`TBD`, Hook, CTA/từ khóa cấm (bỏ qua dòng nhắc luật) và kiểm trùng tiêu đề trong `Backbone_*.md`.

## 0.1.0 (2026-12-21)

- Phát hành bản đầu tiên **CreatorFlow**: quy trình 5 vai sản xuất nội dung (`Creative`, `Writer`, `Artist`, `Producer`, `Publisher`).
- Bộ công cụ `scripts/creatorrole.py` (Python stdlib, khóa tệp đa nền tảng macOS/Windows): quản lý sổ vai `Active-Role.md`, tự quét hàng đợi `scan`, khóa/chuyển dòng mục lục (`index list --free`, `hold`, `release`, `add`, `move`, `desc`, `due`), sổ nợ ngắn hạn (`debt`), kiểm QC tự động (`check`), đo ngữ cảnh (`ctx`), và khởi tạo kho 14 thư mục mới (`init`).
- Bộ 8 skill: `start`, `done`, `pause`, `review`, `ctx`, `role-show`, `newprojectcontent`, `update-creatorflow`.
- Bộ luật và 5 sổ tay chi tiết riêng trong `rulebook/` giúp vào vai nào chỉ nạp đúng 1 sổ tay ngắn gọn, tiết kiệm tối đa ngữ cảnh.
- Kèm `scripts/sync-from-github.py` đồng bộ và chuyển đổi tự động sang plugin Antigravity (Gemini).
