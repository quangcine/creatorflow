# Chi tiết quy ước CreatorFlow

## 1. Cây 14 thư mục chuẩn của mỗi kho Content

| Thư mục | Vai trò |
| :--- | :--- |
| `00_BLUEPRINT/` | Hiến pháp kênh (`Master_Blueprint.md`), kế hoạch (`plans/`), cấu hình máy đọc (`channels/*.json`), prompts (`prompts/`) |
| `01_IDEA/` | Kho xương sống `Backbone_<Channel>.md`, mục lục `Idea_Draft/Pass/Done/Cancel` và `Idea_List/` |
| `02_SCRIPT/` | Kịch bản thoại, `Script_Draft/Pass/Done` và `Script_List/` |
| `03_AUDIO/` | Audio lồng tiếng, dữ liệu timing từng từ, `Audio_Draft/Pass/Done` và `Audio_List/` |
| `04_VISUAL/` | Bản chia hình JSON, `Visual_Draft/Pass/Wait/Done` và `Visual_List/` |
| `05_STORYBOARD/` | Still preview & `storyboard.html`, `Storyboard_Draft/Pass/Done` và `Storyboard_List/` |
| `06_RENDER/` | Đầu ra render tự động và nhật ký `Render_Done.md` |
| `07_VIDEO/` | Video nháp chờ duyệt (`Video_Draft/Pass/Done`) và `Video_List/` |
| `08_PUBLISH/` | Hàng đợi hẹn giờ `Publish_Queue.md`, nhật ký `Publish_Done.md` và `Publish_List/` |
| `09_COMMENTS/` | Comment thô (`Comment_Raw/`, chặn Git), đề xuất `Comment_Draft.md`, nhật ký `Comment_Done.md` |
| `10_ASSETS/` | Kho dùng chung (model 3D, SFX/BGM, nhận diện thương hiệu) |
| `11_DEBT/` | Sổ nợ ngắn hạn (`Short_Debt_Index.md`, `Short_Debt_List/`) |
| `12_FOOTAGE/` | Ảnh/clip thật **sạch bản quyền** được phép đưa vào video (`warehouse/`, `events/`, `archive/`, `by_idea/`, `catalog.json`) |
| `13_REFERENCE/` | Tài liệu tham khảo bên ngoài (`inbox/`, `channels/`, `docs/`, `visual_refs/`); **không bao giờ tự render** |

## 2. Cấu hình kênh (`00_BLUEPRINT/channels/<channel>.json`)

Script `creatorrole.py check` đọc động các trường cấu hình ngay trong `00_BLUEPRINT/channels/<channel>.json` của từng dự án:
- `videoSpec.wordCountRange`: `[minWords, maxWords]` (mặc định `[350, 520]`)
- `videoSpec.hookMaxWords`: số từ tối đa cho câu mở đầu (mặc định `19`)
- `videoSpec.sceneSetsRange`: `[minSets, maxSets]` (mặc định `[5, 8]`)
- `videoSpec.targetShotsRange`: `[minShots, maxShots]` (mặc định `[30, 50]`)
- `forbiddenTopics`: mảng từ khóa cấm theo kênh (tùy chọn)
- `forbiddenCtaPatterns`: mảng regex CTA cấm (tùy chọn)
- `closingLine`: câu kết cố định để kiểm tra (tùy chọn)

## 3. Khai báo dự án (`creatorflow-projects.json`)

Khi làm việc với nhiều kho Content trên cùng một máy, `creatorrole.py` dò gốc dự án theo thứ tự:
1. Cờ `--root <đường-dẫn>`.
2. Thư mục cha gần nhất có cả `00_BLUEPRINT/` và `01_IDEA/`.
3. Khớp sâu nhất trong biến môi trường `CREATORFLOW_PROJECTS`, `~/.gemini/creatorflow-projects.json` hoặc `~/.claude/creatorflow-projects.json`.
