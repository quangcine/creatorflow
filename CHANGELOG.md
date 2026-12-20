# CHANGELOG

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
