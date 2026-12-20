# CHANGELOG

## 0.1.0 (2026-12-21)

- Phát hành bản đầu tiên **CreatorFlow**: quy trình 5 vai sản xuất nội dung (`Creative`, `Writer`, `Artist`, `Producer`, `Publisher`).
- Bộ công cụ `scripts/creatorrole.py` (Python stdlib, khóa tệp đa nền tảng macOS/Windows): quản lý sổ vai `Active-Role.md`, tự quét hàng đợi `scan`, khóa/chuyển dòng mục lục (`index list --free`, `hold`, `release`, `add`, `move`, `desc`, `due`), sổ nợ ngắn hạn (`debt`), kiểm QC tự động (`check`), đo ngữ cảnh (`ctx`), và khởi tạo kho 14 thư mục mới (`init`).
- Bộ 8 skill: `start`, `done`, `pause`, `review`, `ctx`, `role-show`, `newprojectcontent`, `update-creatorflow`.
- Bộ luật và 5 sổ tay chi tiết riêng trong `rulebook/` giúp vào vai nào chỉ nạp đúng 1 sổ tay ngắn gọn, tiết kiệm tối đa ngữ cảnh.
- Kèm `scripts/sync-from-github.py` đồng bộ và chuyển đổi tự động sang plugin Antigravity (Gemini).
