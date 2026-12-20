---
name: start
description: >-
  Vào vai đầu phiên CreatorFlow (5 vai: Creative, Writer, Artist, Producer, Publisher): tự quét bảng việc chờ,
  sổ nợ ngắn hạn và gợi ý vai nóng nhất nếu gõ /creatorflow:start trơn. Dùng khi user gõ "/creatorflow:start",
  "/start", "vào vai", hoặc "bắt đầu phiên content".
---

# start: Vào vai Content (CreatorFlow)

Viết tiếng Việt, không dùng em dash `U+2014` và không dùng ký hiệu biển cấm đỏ `U+26D4`.
Mọi thao tác sổ vai, mục lục và nợ chạy qua `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/creatorrole.py"`.

## Bước 1: Quét trạng thái & dọn sổ vai

Chạy:
```bash
python3 "${CLAUDE_PLUGIN_ROOT}/scripts/creatorrole.py" show && python3 "${CLAUDE_PLUGIN_ROOT}/scripts/creatorrole.py" scan
```
Nếu thấy dòng `ACTIVE ...` thuộc phiên đã đóng, hỏi chủ dự án xác nhận rồi mới chạy `off <code> <ts>`.

## Bước 2: Chọn vai

- Nếu người dùng đã ghi rõ vai (`creative`, `writer`, `artist`, `producer`, `publisher`), đi thẳng Bước 3.
- Nếu chỉ gõ `/creatorflow:start` trơn: tóm tắt ngắn kết quả `scan` (3-6 dòng), rồi gọi `AskUserQuestion` với 5 vai (đặt vai `RECOMMEND` lên đầu kèm `(Recommended)` và nêu rõ việc đang chờ của từng vai).

## Bước 3: Kiểm nợ của vai

Chạy `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/creatorrole.py" debt list --role <role>`.
- `DEBT_COUNT > 0`: hỏi chủ dự án **nhận lại nợ cũ** (`start --role <role> --session "<tên-phiên>" --debt <DebtFile.md>`, đọc đúng tệp nợ đó) hay **làm việc mới**.

## Bước 4: Ghi sổ vai & nạp đúng 1 sổ tay vai

Chạy:
```bash
python3 "${CLAUDE_PLUGIN_ROOT}/scripts/creatorrole.py" start --role <role> --session "<tên-phiên>" --task "vừa vào"
```
Đọc duy nhất tệp sổ tay trả về ở `DOCS=...` (tiết kiệm ngữ cảnh). Nếu vai là `producer` hoặc `publisher`, chạy thêm `index due`.

## Bước 5: Xưng danh & bắt đầu

Dòng đầu: `Tôi là <ROLE> <CODE> lúc <TS>`. Báo nhanh các tập đang chờ vai mình; nhận tập nào gọi `index hold` ngay trước khi sửa.
