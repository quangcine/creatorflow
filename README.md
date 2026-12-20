# creatorflow

Plugin chạy **quy trình 5 vai sản xuất nội dung** (`Creative`, `Writer`, `Artist`, `Producer`, `Publisher`) trên kho Content của bạn cho **Claude Code** và **Antigravity (Gemini)**: ý tưởng thành kịch bản, kịch bản thành audio, chia hình, storyboard, render, duyệt video, xếp lịch đăng đa nền tảng và vòng lặp đọc bình luận.

Có sẵn **sổ vai có khóa tệp**, **mục lục 10 bước đứng yên**, **cửa kiểm QC tự động**, **đo ngữ cảnh token** và **sổ nợ bàn giao phiên** để nhiều tab AI chạy song song không bao giờ giẫm chân nhau.

**Dành cho ai.** Creator, đội sản xuất video đa kênh, studio dùng AI để chạy nhà máy nội dung dài hạn qua nhiều phiên mỗi ngày.

## Vấn đề nó giải

- Mở 1 tab xuyên suốt cho cả nhà máy: đầy ngữ cảnh nhanh, tốn tiền đọc đi đọc lại mà AI không nhớ rõ đang ở vai nào.
- Mở nhiều tab cùng lúc nhưng không có khóa: hai tab cùng bốc 1 tập, ghi đè bảng mục lục hoặc sửa mất trạng thái.
- Tắt máy hay hết ngữ cảnh giữa chừng: việc dở mất dấu, phiên sau phải hỏi lại từ đầu.
- Kịch bản và chia hình duyệt bằng mắt dễ lọt lỗi (quá dài, thiếu câu kết, lọt đường dẫn tham khảo có bản quyền).

## Lợi ích, và cơ chế mang lại

- **Mỗi tab 1 vai, cực nhẹ context:** gõ `/creatorflow:start`, script tự quét việc đang chờ và gợi ý vai nóng nhất; vào vai nào chỉ đọc đúng **1** sổ tay ngắn của vai đó trong `rulebook/roles/`.
- **Chạy song song không giẫm chân:** `scripts/creatorrole.py` dùng khóa tệp đa nền tảng (`fcntl` trên macOS/Linux, `msvcrt` trên Windows); cột `Đang cầm` ở mục lục khóa cứng tập đang làm.
- **Việc dở không mất:** `/creatorflow:pause` ghi tệp nợ 5 mục và 1 dòng sổ nợ; `/creatorflow:start` lần sau nhắc nợ cũ trước tiên.
- **QC bằng máy trước khi đọc mắt:** `/creatorflow:review` chạy `creatorrole.py check` đo số từ, độ dài Hook, ký tự cấm, số Set/Shot, thời lượng và chặn đường dẫn `13_REFERENCE/`.

## Flow là gì

- **Năm vai cố định:**
  - `Creative` (`CR`): Bước 1 (`01_IDEA/`) và Bước 10 (chuyển đề xuất comment thành ý mới).
  - `Writer` (`WR`): Bước 2 (`02_SCRIPT/`) và Bước 3 (`03_AUDIO/`).
  - `Artist` (`AR`): Bước 4 (`04_VISUAL/`) và Bước 5 (`05_STORYBOARD/`).
  - `Producer` (`PR`): Bước 6 (`06_RENDER/`), Bước 7 (`07_VIDEO/`) và báo cáo toàn cảnh nhà máy.
  - `Publisher` (`PB`): Bước 8 (`08_PUBLISH/`) và Bước 9 (`09_COMMENTS/`).
- **8 lệnh chính:**
  - `/creatorflow:start`: quét bảng việc chờ, nợ đang mở, gợi ý và vào vai.
  - `/creatorflow:done`: soát việc dở, xóa dòng sổ vai, nhả toàn bộ ô `Đang cầm`.
  - `/creatorflow:pause`: ghi tệp nợ 5 mục vào `11_DEBT/`, rà lại chống sót rồi rời vai.
  - `/creatorflow:review`: chạy vòng lặp **tự review & tự sửa 2-3 vòng bắt buộc** cho cả 3 cửa nháp (`Idea_Draft`, `Script_Draft`, `Visual_Draft`) bằng `creatorrole.py check --stage idea|script|visual`, chặn cứng nếu dưới 2 vòng (`### Nhật ký tự review` hoặc `selfReviewLog`), trước khi gửi báo cáo 4 phần xin duyệt `Draft -> Pass`.
  - `/creatorflow:ctx`: đo token ngữ cảnh phiên hiện tại so với hạn mức `500k`.
  - `/creatorflow:role-show`: nạp lại luật vai sau khi compact ngữ cảnh.
  - `/creatorflow:newprojectcontent`: khởi tạo kho Content 14 thư mục chuẩn (`00_BLUEPRINT/` đến `13_REFERENCE/`).
  - `/creatorflow:update-creatorflow`: kéo bản mới từ GitHub cho Antigravity (giữ nguyên bản chuyển đổi).
- **Script lõi:** `scripts/creatorrole.py` (Python 3 thuần stdlib, không cần cài thư viện ngoài, chạy cả macOS, Linux và Windows 11).

## Yêu cầu

- **Python 3.9+** (chạy `scripts/creatorrole.py`).
- **Git** (cài, cập nhật plugin và quản lý lịch sử kho Content).

## Cài cho Claude Code

```bash
claude plugin marketplace add quangcine/creatorflow
claude plugin install creatorflow@creatorflow
```

Hoặc gõ trực tiếp trong phiên Claude Code:

```text
/plugin marketplace add quangcine/creatorflow
/plugin install creatorflow@creatorflow
```

Mở phiên Claude Code mới để plugin có hiệu lực.

## Cài cho Antigravity (Gemini)

Tải và chạy script đồng bộ để cài plugin trực tiếp vào `~/.gemini/config/plugins/creatorflow`:

```bash
curl -fsSL https://raw.githubusercontent.com/quangcine/creatorflow/main/scripts/sync-from-github.py -o /tmp/sync-creatorflow.py
python3 /tmp/sync-creatorflow.py
```

Các bản cập nhật sau chỉ cần gọi skill `update-creatorflow`.

## Khởi tạo dự án Content mới & Khai báo `creatorflow-projects.json`

Chạy `/creatorflow:newprojectcontent` (hoặc gọi thẳng CLI):

```bash
python3 scripts/creatorrole.py init ~/MyContentStudio --name MyContentStudio --channels channel_a,channel_b --register
```

Script dựng trọn cây **14 thư mục phẳng đứng yên** (`00_BLUEPRINT/` đến `13_REFERENCE/`), cấu hình mẫu 2 kênh, mục lục rỗng `*_Draft`/`*_Pass`/`*_Done`/`Visual_Wait`/`Publish_Queue`/`Short_Debt_Index`, `AGENTS.md`, `CLAUDE.md`, `.gitignore`, và thêm đường dẫn vào `~/.claude/creatorflow-projects.json` (và `~/.gemini/creatorflow-projects.json` nếu dùng Antigravity):

```json
{
  "MyContentStudio": "~/MyContentStudio"
}
```

## Một ngày làm việc

1. Mở tab mới tại thư mục dự án, gõ **`/creatorflow:start`**: script tự quét bảng việc chờ và gợi ý vai nóng nhất (ví dụ kho đang trống sẽ gợi ý `Creative`; có `Idea_Pass` sẽ gợi ý `Writer`).
2. Vào vai nào, AI chỉ đọc đúng 1 sổ tay vai đó trong `rulebook/roles/`, khóa `Đang cầm` rồi xử lý từng lô 3-5 tập.
3. Gõ **`/creatorflow:review`** để máy tự kiểm số từ, Hook, ký tự cấm, Set/Shot và chặn đường dẫn `13_REFERENCE/` trước khi bạn duyệt lên `*_Pass`.
4. Hết giờ hoặc `/creatorflow:ctx` báo `OVER=1` thì gõ **`/creatorflow:pause`** (ghi nợ cho phiên sau); xong sạch việc thì gõ **`/creatorflow:done`** để rời vai.

## Bốn sơ đồ

**1. `/creatorflow:start` tự quét việc chờ & chọn vai.**

```mermaid
flowchart TD
  S(["/creatorflow:start"]) --> R[/"Đọc Active-Role.md, nợ mở và các bảng chờ"/]
  R --> Q{"Đã gõ kèm tên vai?"}
  Q -->|"Có"| D{"Có nợ cũ của vai?"}
  Q -->|"Không"| REC["Gợi ý vai nóng nhất (hậu kỳ trước, trống thì Creative)"]
  REC --> PICK["Hỏi người dùng chọn 1 trong 5 vai"] --> D
  D -->|"Có"| DT{"Nhận nợ cũ?"}
  DT -->|"Có"| TAKE["Khóa nợ, đọc đúng 1 tệp nợ và 1 sổ tay vai"]
  DT -->|"Không"| NEW["Ghi Active-Role.md, đọc đúng 1 sổ tay vai"]
  D -->|"Không"| NEW
  TAKE --> WORK(["Xưng danh và bắt đầu làm việc"])
  NEW --> WORK
```

**2. Phân quyền đọc/ghi 5 vai (chạy song song không đụng tệp).**

```mermaid
flowchart LR
  CR["Creative (CR)\n01_IDEA + Bước 10"] -->|"Idea_Pass"| WR["Writer (WR)\n02_SCRIPT + 03_AUDIO"]
  WR -->|"Audio_Pass"| AR["Artist (AR)\n04_VISUAL + 05_STORYBOARD"]
  AR -->|"Storyboard_Pass"| PR["Producer (PR)\n06_RENDER + 07_VIDEO"]
  PR -->|"Video_Pass"| PB["Publisher (PB)\n08_PUBLISH + 09_COMMENTS"]
  PB -.->|"Comment_Draft (GĐ 2)"| CR
```

**3. Vòng đời 10 bước & kho phẳng đứng yên.**

```mermaid
flowchart LR
  I(["Ý tưởng"]) --> ID[/"Idea_Draft"/] --> IP[/"Idea_Pass"/] --> SD[/"Script_Draft"/] --> SP[/"Script_Pass"/]
  SP --> AD[/"Audio_Draft"/] --> AP[/"Audio_Pass"/] --> VD[/"Visual_Draft"/] --> VP[/"Visual_Pass"/]
  VP --> SBD[/"Storyboard_Draft"/] --> SBP[/"Storyboard_Pass"/] --> VID[/"Video_Draft"/] --> VIP[/"Video_Pass"/]
  VIP --> PQ[/"Publish_Queue"/] --> PDN[/"Publish_Done"/] -.-> CD[/"Comment_Draft"/] -.-> ID
  VD -.->|"Thiếu model 3D"| VW[/"Visual_Wait"/]
```

**4. Rời vai: `/creatorflow:done` và `/creatorflow:pause`.**

```mermaid
flowchart TD
  DONE(["/creatorflow:done"]) --> DQ{"Còn tập Đang cầm / việc dở?"}
  DQ -->|"Không"| OFF["Xóa dòng Active-Role.md, nhả cột Đang cầm"] --> OUT(["Đã rời vai"])
  DQ -->|"Có"| ASK["Cảnh báo, hỏi có dùng /creatorflow:pause không?"]
  ASK -->|"Có"| PAUSE(["/creatorflow:pause"])
  ASK -->|"Không"| OFF
  PAUSE --> W["Viết tệp nợ 5 mục trong 11_DEBT/"] --> R["Rà lại chống sót"] --> OFF
```

## Xem thêm

- Quy trình cho **dự án lập trình App** (2 vai Leader / Planner): https://github.com/quangcine/roleflow

## Giấy phép

MIT, xem `LICENSE`.
