# Kho Content (vận hành bằng CreatorFlow 5 vai)

> Kho nội dung thuần quản lý theo quy trình 10 bước phẳng đứng yên của **CreatorFlow**.
> Các tab mới mở gõ `/creatorflow:start` (hoặc `/start` khi dùng skill cục bộ) để tự quét việc đang chờ và chọn vai.

## 5 vai trò

| Vai | Mã | Bước phụ trách | Quyền GHI |
| :--- | :--- | :--- | :--- |
| **`Creative`** | `CR` | Bước 1 (`01_IDEA/`) & Bước 10 (`Comment_Draft` -> ý mới) | `01_IDEA/`, `00_BLUEPRINT/plans/` |
| **`Writer`** | `WR` | Bước 2 (`02_SCRIPT/`) + Bước 3 (`03_AUDIO/`) | `Idea_Pass -> Idea_Done`, `02_SCRIPT/`, `03_AUDIO/` |
| **`Artist`** | `AR` | Bước 4 (`04_VISUAL/`) + Bước 5 (`05_STORYBOARD/`) | `Audio_Pass -> Audio_Done`, `04_VISUAL/`, `05_STORYBOARD/` |
| **`Producer`** | `PR` | Bước 6 (`06_RENDER/`), Bước 7 (`07_VIDEO/`) & tiến độ tổng thể | `Storyboard_Pass -> Storyboard_Done`, `06_RENDER/`, `07_VIDEO/` |
| **`Publisher`** | `PB` | Bước 8 (`08_PUBLISH/`) + Bước 9 (`09_COMMENTS/`) | `Video_Pass -> Video_Done`, `08_PUBLISH/`, `09_COMMENTS/` |

## Quy ước bắt buộc

- **Kho phẳng đứng yên:** mọi tệp/thư mục trong `*_List/` không di chuyển khi đổi trạng thái; đặt tên `<YYMMDDHHMM>_TenNganGon`.
- **Không sửa tay mục lục:** mọi thao tác sổ vai (`Active-Role.md`), mục lục `*_Draft`/`*_Pass`/`*_Done`/`Visual_Wait`/`Publish_Queue` và sổ nợ `11_DEBT/` đều chạy qua `creatorrole.py`.
- **Tiết kiệm ngữ cảnh:** vào vai nào chỉ đọc đúng **1** sổ tay vai đó; không đọc `*_Done.md` hay `*_Cancel.md` (ngoại lệ duy nhất: `Publisher` Bước 9 đọc `08_PUBLISH/Publish_Done.md`); không quét trọn thư mục `*_List/`.
- **Ranh giới media:** `12_FOOTAGE/` chỉ chứa ảnh/clip sạch bản quyền đưa vào video; `13_REFERENCE/` chỉ để đọc tham khảo, tuyệt đối không đưa vào render.
- **Ký tự cấm:** không dùng em dash `U+2014` và không dùng ký hiệu biển cấm đỏ `U+26D4`.
