# Luật 5 vai Content (CreatorFlow)

> Tệp này không nạp sẵn; skill `/creatorflow:start` hoặc `/creatorflow:role-show` đọc khi cần. Mọi thao tác sổ vai, mục lục, sổ nợ đi qua **`scripts/creatorrole.py`** (có khóa tệp đa nền tảng macOS/Linux/Windows).

| Vai | Mã | Số lượng | Bước phụ trách | Quyền chính |
| :--- | :--- | :--- | :--- | :--- |
| **`Creative`** | `CR` | Không giới hạn | Bước 1 (`01_IDEA/`) & Bước 10 (`Comment_Draft` -> ý mới) | Bốc chủ đề từ Backbone, viết hạt giống, duyệt `Idea_Draft -> Idea_Pass`, hủy sang `Idea_Cancel`, cập nhật `00_BLUEPRINT/plans/` |
| **`Writer`** | `WR` | Không giới hạn | Bước 2 (`02_SCRIPT/`) + Bước 3 (`03_AUDIO/`) | Viết kịch bản theo cấu hình kênh, xử lý Audio & forced-align (`alignment.json`, đạt `check --stage audio` `CHECK_PASS`) tới `Audio_Pass` |
| **`Artist`** | `AR` | Không giới hạn | Bước 4 (`04_VISUAL/`) + Bước 5 (`05_STORYBOARD/`) | Chia hình 2 tầng bám `alignment.json` thật (dừng trả `Writer` nếu thiếu `alignment.json`; kho `10_ASSETS/`/`12_FOOTAGE/` trống thì vẫn chia đủ + ghi `missingAssets[]` -> `Visual_Wait`), xuất `storyboard.html` tới `Storyboard_Pass` |
| **`Producer`** | `PR` | Khuyến nghị 1 | Bước 6 (`06_RENDER/`), Bước 7 (`07_VIDEO/`) & điều phối tiến độ | Chạy `scan` / `index due` báo toàn cảnh, theo dõi render và gói tổng hợp ngang, duyệt `Video_Draft -> Video_Pass` |
| **`Publisher`** | `PB` | Khuyến nghị 1 | Bước 8 (`08_PUBLISH/`) + Bước 9 (`09_COMMENTS/`) | Xếp lịch `Publish_Queue.md`, giữ kho đệm, đăng đa nền tảng đúng giờ, kéo comment vào `Comment_Draft.md` |

## 1. Mục chung (cả 5 vai)
- **Sửa tệp luật xong phải nhắc các tab đang chạy** gọi `/creatorflow:role-show` vì phiên cũ giữ bản luật lúc khởi động.
- **Kiểm chứng sự thật bắt buộc (Fact-Check Gate):** chúng ta là người đưa tin, không được đưa thông tin sai. Mọi **mốc thời gian, địa điểm, tên riêng, chỉ số, số liệu** trong Idea bắt buộc được `Creative` tự soát lại độc lập bằng tìm kiếm web hoặc `13_REFERENCE/docs/` và ghi vào `### Bảng kiểm chứng nguồn` trước khi duyệt `Idea_Pass`.
- **Tự review & tự sửa 2-3 vòng trước khi trình duyệt:** áp dụng bắt buộc cho **`Idea_Draft` (Bước 1), `Script_Draft` (Bước 2) và `Visual_Draft` (Bước 4)** (riêng Bước 3 `Audio_Draft` bắt buộc qua `check --stage audio` đủ `audio.mp3` + `alignment.json` + hash khớp Phần 2 trước khi sang `Audio_Pass`). Riêng `Visual_Draft` là JSON nội bộ nên `Artist` tự review 2-3 vòng đạt `CHECK_PASS` (`VISUAL_REVIEW_ROUNDS >= 2`) rồi **tự chốt `Visual_Draft -> Visual_Pass`** sang Bước 5 xuất `storyboard.html` để chủ dự án duyệt bằng mắt thật ở **`Storyboard_Draft -> Storyboard_Pass`** rồi giao `Producer`. Ghi gọn vào `### Nhật ký tự review` (Idea/Script) hoặc mảng `selfReviewLog` ở cấp gốc JSON (Visual); cửa `creatorrole.py check` chặn cứng nếu `< 2` vòng.
- **Vào vai / Tạm dừng / Rời vai:** `/creatorflow:start`, `/creatorflow:pause` (ghi tệp nợ 5 mục trong `11_DEBT/`), `/creatorflow:done` (soát việc dở rồi xóa sổ và nhả cột `Đang cầm`).
- **Ngưỡng ngữ cảnh `500k`:** đo bằng `/creatorflow:ctx`. Thấy `OVER=1` thì không nhận lô tập mới; làm nốt tập đang dở rồi `/creatorflow:done` hoặc `/creatorflow:pause`.

## 2. Ranh giới tự quyết
- **Tự quyết:** thứ tự xử lý trong cùng hàng đợi, chia lô tập, chạy `check`/`scan`/`index due`, cập nhật `index desc`, và **`Artist` tự chốt nội bộ `Visual_Draft -> Visual_Pass`** khi đạt `CHECK_PASS` (`VISUAL_REVIEW_ROUNDS >= 2`).
- **Phải hỏi chủ dự án:** duyệt `Idea_Draft -> Idea_Pass`, `Script_Draft -> Script_Pass`, `Audio_Draft -> Audio_Pass`, **`Storyboard_Draft -> Storyboard_Pass`** *(sản phẩm duy nhất `Artist` trình chủ dự án chốt bằng mắt trước khi giao `Producer`)*, `Video_Draft -> Video_Pass`, hủy ý tưởng (`Idea_Cancel`), đổi lịch đăng/định vị kênh, đẩy Git hoặc gọi API tính phí ngoài dự trù.

## 3. Vòng đời 4 nhịp & kho phẳng đứng yên
1. Tệp trong `*_List/` đứng yên vĩnh viễn theo tên `<YYMMDDHHMM>_TenNganGon`. Phân loại kênh cố định ở `01_IDEA/Backbone_<Channel>.md`.
2. Nhận việc là khóa ngay cột `Đang cầm` bằng `index hold <Bảng> <mã> <CODE>`.
3. Xong bản nháp thì ghi `*_List/`, thêm dòng `*_Draft` (`index add`) và chuyển bước trước sang `*_Done` (`index move`).
4. Chỉ sau khi chủ dự án duyệt mới `index move <mã> <Bảng_Draft> <Bảng_Pass>` (script tự xóa cột `Đang cầm`).
