---
name: review
description: >-
  Tự review và tự sửa 2-3 vòng liên tiếp bắt buộc (QC tự động, Fact-Check Gate, cổng Audio forced-align,
  rà thực chiến TTS/Hook/chống trùng tập kề cận/nhịp cắt/bản quyền media) cho Ý tưởng (Bước 1),
  Kịch bản thoại (Bước 2), Audio (Bước 3) và JSON chia cảnh (Bước 4) bằng creatorrole.py check trước khi
  trình chủ dự án duyệt vòng chốt từ Draft sang Pass.
---

# review: Vòng lặp tự review & tự sửa 2-3 vòng bắt buộc (CreatorFlow)

Không đẩy bản nháp thô cho chủ dự án làm người bắt lỗi đầu tiên. Bắt buộc tự chạy **2-3 vòng review và tự sửa liên tiếp** cho **cả 3 giai đoạn: `Idea_Draft`, `Script_Draft` và `Visual_Draft`**. Cửa `creatorrole.py check` chặn cứng nếu `< 2` vòng (`IDEA_REVIEW_ROUNDS`, `SCRIPT_REVIEW_ROUNDS`, `VISUAL_REVIEW_ROUNDS`).

## A. Vòng lặp 3 vòng cho Ý tưởng (Bước 1 - `Idea_Draft`)

### Vòng 1: Kiểm máy (`check`) + Fact-Check độc lập + Tự sửa
1. Chạy:
   ```bash
   python3 "${CLAUDE_PLUGIN_ROOT}/scripts/creatorrole.py" check <episode_id> --channel <channel> --stage idea
   ```
   *(Kiểm đủ 6 mục, bảng `### Bảng kiểm chứng nguồn` không còn dòng `Chưa kiểm`/`TBD`, mục `### Nhật ký tự review` đạt `IDEA_REVIEW_ROUNDS >= 2`, Hook, CTA/từ khóa cấm, trùng Backbone.)*
2. **Fact-Check bắt buộc:** tự kiểm độc lập lại từng **mốc thời gian, địa điểm, tên riêng, chỉ số và số liệu** trong Mục 2 bằng tìm kiếm web hoặc `13_REFERENCE/docs/` (không tin trí nhớ), tách bạch *ý tưởng/bằng sáng chế đầu tiên* với *sản phẩm thương mại đầu tiên*, cập nhật vào `### Bảng kiểm chứng nguồn`; dữ kiện chưa xác minh thì bỏ hoặc ghi rõ hỏi chủ dự án.
3. Tự sửa toàn bộ lỗi Vòng 1 ngay trong tệp `01_IDEA/Idea_List/<id>.md`.

### Vòng 2: Rà thực chiến sản xuất & Chống giẫm chân series + Tự sửa
1. **Mật độ tên riêng nước ngoài & thuật ngữ ngành cho TTS:** dàn ý thoại chỉ giữ 1-2 tên mang tính biểu tượng (tên phụ dồn vào Mục 2) và 1-2 thuật ngữ cốt lõi theo trình tự **giải thích đời thường trước -> gọi tên sau**.
2. **Lực Hook 3 giây:** kéo nghịch lý mạnh nhất lên ngay câu Hook (`<= hookMaxWords`), tránh lối viết học thuật giấu điểm đắt giá về cuối.
3. **Chống giẫm chân tập kề cận (`STT -2 .. +2`):** dùng `grep`/`sed` đọc vài dòng quanh tập hiện tại trong `Backbone_<Channel>.md` để tránh ăn lẹm khái niệm của tập trước/sau trong cùng Chương.
4. **Tính khả thi dựng hình & độ gọn Mục 5-6:** bối cảnh/cơ chế phải dựng minh họa được rõ ràng; Mục 5-6 giữ gọn 3-5 gạch đầu dòng. Tự sửa toàn bộ lỗi Vòng 2 ngay trong tệp Idea.

### Vòng 3: Khóa đồng bộ chéo, ghi nhật ký & Chốt máy
1. Rà đồng bộ từ Mục 1 đến Mục 6 sau các lần sửa.
2. Ghi gọn từng vòng vào mục con **`### Nhật ký tự review`** trong Mục 6 (`Vòng 1`, `Vòng 2`, `Vòng 3`).
3. Chạy lại `creatorrole.py check <episode_id> --channel <channel> --stage idea` tới khi `CHECK_PASS` (`IDEA_REVIEW_ROUNDS >= 2`).
4. Cập nhật ghi chú: `creatorrole.py index desc Idea_Draft <episode_id> --value "Đã tự review <n> vòng - CHECK_PASS - Chờ chốt"`.

## B. Vòng lặp 3 vòng cho Kịch bản (Bước 2 - `Script_Draft`)

### Vòng 1: Kiểm máy (`check`) + Đối chiếu Fact-Check + Tự sửa
1. Chạy:
   ```bash
   python3 "${CLAUDE_PLUGIN_ROOT}/scripts/creatorrole.py" check <episode_id> --channel <channel> --stage script
   ```
   *(Kiểm số từ TTS, Hook, câu kết, CTA/từ khóa cấm, `0` ký tự cấm, `SCRIPT_REVIEW_ROUNDS >= 2`.)*
2. Đối chiếu `01_IDEA/Idea_List/<id>.md` để không tự thêm mốc/tên/số liệu chưa có nguồn Fact-Check (chi tiết mới phải kiểm nguồn thật trước). Tự sửa lỗi Vòng 1.

### Vòng 2: Nhịp kể, thuật ngữ ngành & thực chiến TTS + Tự sửa
1. Kiểm câu chuyện mở đầu thật, nhịp chuyển ý, quy tắc thương hiệu theo tài liệu kênh.
2. Kiểm 1-2 thuật ngữ ngành cốt lõi đúng trình tự **giải thích đời thường trước -> gọi tên sau**, kèm gợi ý nhãn `callout` ở Phần 1.
3. Đọc nhẩm Phần 2 soát vấp TTS (mật độ tên riêng nước ngoài, cách đọc số, ngắt câu tự nhiên, không markdown/ngoặc). Tự sửa lỗi Vòng 2.

### Vòng 3: Khóa đồng bộ Phần 1 <-> Phần 2, ghi nhật ký & Chốt máy
1. Đối chiếu đồng bộ Phần 1 và Phần 2 sau khi sửa.
2. Ghi gọn **`### Nhật ký tự review`** (`Vòng 1`, `Vòng 2`, `Vòng 3`) ở **cuối Phần 1 (ngay trước `## Phần 2`)** để giữ Phần 2 sạch 100% cho TTS.
3. Chạy lại `check --stage script` tới khi `CHECK_PASS` (`SCRIPT_REVIEW_ROUNDS >= 2`).
4. Cập nhật ghi chú: `creatorrole.py index desc Script_Draft <episode_id> --value "Đã tự review <n> vòng - CHECK_PASS - Chờ chốt"`.

## C. Kiểm cổng Audio (Bước 3 - `Audio_Draft`)

1. Chạy cửa kiểm tự động (bắt buộc trước khi đẩy `Audio_Draft -> Audio_Pass`):
   ```bash
   python3 "${CLAUDE_PLUGIN_ROOT}/scripts/creatorrole.py" check <episode_id> --channel <channel> --stage audio
   ```
2. Phải đạt **`CHECK_PASS`**: có `audio.mp3`/`.wav` không rỗng, `alignment.json` JSON hợp lệ có mảng timing từng từ (`AUDIO_ALIGN_ENTRIES > 0`), `tts_meta.json` không còn `alignmentStatus: "pending_*"`, và `AUDIO_HASH_MATCH=OK` (hash Phần 2 khớp `02_SCRIPT/Script_List/<id>.md`).
3. **Cấm chuyển `Audio_Draft -> Audio_Pass`** khi chưa đạt `CHECK_PASS`.

## D. Vòng lặp 3 vòng cho Chia cảnh (Bước 4 - `Visual_Draft`)

### Vòng 1: Kiểm máy (`check`) + Bản quyền media + Timing & Catalog + Tự sửa
1. Chạy:
   ```bash
   python3 "${CLAUDE_PLUGIN_ROOT}/scripts/creatorrole.py" check <episode_id> --channel <channel> --stage visual
   ```
   *(Kiểm cú pháp JSON, số Set/Shot, thời lượng từng shot, `0` đường dẫn `13_REFERENCE/`, `VISUAL_REVIEW_ROUNDS >= 2`.)*
2. Kiểm đã tra `12_FOOTAGE/by_idea/<id>/` và `12_FOOTAGE/catalog.json`; timing `startSec`/`endSec` khớp `audioDurationSec`; model 3D tồn tại trong `10_ASSETS/3d_models/catalog.json` (thiếu thì gắn cờ thiếu). Tự sửa lỗi Vòng 1.

### Vòng 2: Nhịp cắt, vùng an toàn, `callout`, thương hiệu & âm thanh + Tự sửa
1. Tránh lặp 2 shot liền kề cùng góc máy trong 1 bối cảnh; xen kẽ 3D và 2D.
2. Kiểm vùng an toàn khung cắt, `callout` thuật ngữ ngành đúng giây gọi tên, `brandPlacement` đúng giai đoạn, `sfxTags`/`bgmTag` khớp `10_ASSETS/audio/library.json` và giới hạn tài nguyên phần cứng dự án. Tự sửa lỗi Vòng 2.

### Vòng 3: Khóa đồng bộ `sceneSets` <-> `shots`, ghi `selfReviewLog` & Chốt máy
1. Kiểm mọi `shot.setId` (khi `renderMode: "3d"`) khớp `sceneSets[]`.
2. Ghi mảng **`selfReviewLog`** ở cấp gốc JSON (tối thiểu 2 phần tử khác vòng, khuyến nghị 3):
   ```json
   "selfReviewLog": [
     { "round": 1, "focus": "CHECK + bản quyền + timing + catalog", "issuesFound": "...", "fixesApplied": "..." },
     { "round": 2, "focus": "Nhịp cắt + vùng an toàn + callout + SFX", "issuesFound": "...", "fixesApplied": "..." },
     { "round": 3, "focus": "Đồng bộ setId + CHECK_PASS", "issuesFound": "...", "fixesApplied": "..." }
   ]
   ```
3. Chạy lại `check --stage visual` tới khi `CHECK_PASS` (`VISUAL_REVIEW_ROUNDS >= 2`).
4. **Tự chốt nội bộ `Visual_Draft -> Visual_Pass` rồi sang thẳng Bước 5 (`storyboard.html`):** đạt `CHECK_PASS` (`VISUAL_REVIEW_ROUNDS >= 2`), cập nhật `index desc Visual_Draft <episode_id> --value "Đã tự review <n> vòng - CHECK_PASS - Tự chốt sang Storyboard"`, gọi `index move <episode_id> Visual_Draft Visual_Pass` và dựng `storyboard.html` (`Storyboard_Draft`). Chỉ dừng báo `Visual_Wait` khi thiếu model bắt buộc không dựng procedural được.

## E. Ranh giới tự sửa vs hỏi chủ dự án

- **Tự sửa ngay (riêng `Visual_Draft` tự chốt sang `Visual_Pass`):** lỗi chính tả/khuôn/JSON, ký tự cấm, nguồn Fact-Check thật, số từ TTS, độ dài Hook, câu kết, mật độ tên riêng TTS, trật tự thuật ngữ, khoanh ranh giới tránh trùng tập kề cận, thu gọn Mục 5-6, số Set/Shot, thời lượng, lặp góc máy, sót `callout`/`brandPlacement`/`sfxTags`, dính `13_REFERENCE/`, lệch `setId`.
- **Dừng lại hỏi chủ dự án:** đổi định vị kênh, đổi đề tài cốt lõi khỏi Backbone, đổi góc tiếp cận đã chốt ở `Idea_Pass`, dữ kiện lịch sử còn tranh cãi lớn, đề xuất hủy tập sang `Idea_Cancel`, thiếu `alignment.json` (trả về `Writer`), thiếu model bắt buộc không dựng procedural được cần chuyển `Visual_Wait`, chờ bổ sung footage thật, đổi phong cách hình ảnh.

## F. Báo cáo 4 phần & Xin duyệt vòng chốt

*(Riêng `Artist` chỉ gửi báo cáo này ở **Bước 5 kèm đường dẫn `storyboard.html`**, không dừng hỏi duyệt JSON ở Bước 4.)*

1. **Số vòng đã tự review** (kèm `CHECK_PASS` và số liệu đo được).
2. **Lỗi đã phát hiện theo từng vòng** (`Vòng 1`, `Vòng 2`, `Vòng 3`).
3. **Đã tự sửa những gì** (kèm tóm tắt nguồn Fact-Check ở Bước 1, số từ TTS ở Bước 2, hoặc số Set/Shot, model procedural/thiếu & đường dẫn `storyboard.html` ở Bước 5).
4. **Xin duyệt vòng chốt:** mời chủ dự án **Duyệt chuyển sang `<Bảng_Pass>`** (`Idea_Pass`, `Script_Pass`, **`Storyboard_Pass`** bàn giao `Producer`, hoặc `Visual_Wait` nếu thiếu model) hoặc **Comment sửa thêm**.

Chỉ sau khi chủ dự án duyệt mới gọi `index move <episode_id> <Bảng_Draft> <Bảng_Pass>`.
