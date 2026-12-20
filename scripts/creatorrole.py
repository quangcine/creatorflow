#!/usr/bin/env python3
"""CreatorFlow CLI: 5-role workflow, index tables, QC gate, context meter, and scaffolding."""

from __future__ import annotations

import argparse
import contextlib
import datetime as dt
import glob
import hashlib
import json
import os
import pathlib
import re
import sys
import tempfile
from typing import Dict, Iterator, List, Optional, Tuple

GMT7 = dt.timezone(dt.timedelta(hours=7))
SCRIPT_DIR = pathlib.Path(__file__).resolve().parent
PLUGIN_ROOT = SCRIPT_DIR.parent

ROLE_SPECS: Dict[str, Dict[str, object]] = {
    "creative": {
        "prefix": "CR",
        "display": "Creative",
        "playbook": "rulebook/roles/creative.md",
        "queues": ["Idea_Draft", "Comment_Draft"],
    },
    "writer": {
        "prefix": "WR",
        "display": "Writer",
        "playbook": "rulebook/roles/writer.md",
        "queues": ["Idea_Pass", "Script_Draft", "Script_Pass", "Audio_Draft"],
    },
    "artist": {
        "prefix": "AR",
        "display": "Artist",
        "playbook": "rulebook/roles/artist.md",
        "queues": ["Audio_Pass", "Visual_Draft", "Visual_Pass", "Visual_Wait", "Storyboard_Draft"],
    },
    "producer": {
        "prefix": "PR",
        "display": "Producer",
        "playbook": "rulebook/roles/producer.md",
        "queues": ["Storyboard_Pass", "Video_Draft"],
    },
    "publisher": {
        "prefix": "PB",
        "display": "Publisher",
        "playbook": "rulebook/roles/publisher.md",
        "queues": ["Video_Pass", "Publish_Queue"],
    },
}

ROLE_ORDER = ["creative", "writer", "artist", "producer", "publisher"]
RECOMMEND_PRIORITY = [
    ("publisher", ["Video_Pass", "Publish_Queue"]),
    ("producer", ["Storyboard_Pass", "Video_Draft"]),
    ("artist", ["Audio_Pass", "Visual_Draft", "Visual_Pass", "Storyboard_Draft"]),
    ("writer", ["Idea_Pass", "Script_Draft", "Script_Pass", "Audio_Draft"]),
    ("creative", ["Idea_Draft", "Comment_Draft"]),
]

INDEX_FILES: Dict[str, Dict[str, Optional[str]]] = {
    "Idea_Draft": {"path": "01_IDEA/Idea_Draft.md", "key": "Mã Idea", "holder": "Đang cầm"},
    "Idea_Pass": {"path": "01_IDEA/Idea_Pass.md", "key": "Mã Idea", "holder": "Đang cầm"},
    "Idea_Done": {"path": "01_IDEA/Idea_Done.md", "key": "Mã Idea", "holder": None},
    "Idea_Cancel": {"path": "01_IDEA/Idea_Cancel.md", "key": "Mã Idea", "holder": None},
    "Script_Draft": {"path": "02_SCRIPT/Script_Draft.md", "key": "Mã tập", "holder": "Đang cầm"},
    "Script_Pass": {"path": "02_SCRIPT/Script_Pass.md", "key": "Mã tập", "holder": "Đang cầm"},
    "Script_Done": {"path": "02_SCRIPT/Script_Done.md", "key": "Mã tập", "holder": None},
    "Audio_Draft": {"path": "03_AUDIO/Audio_Draft.md", "key": "Mã tập", "holder": "Đang cầm"},
    "Audio_Pass": {"path": "03_AUDIO/Audio_Pass.md", "key": "Mã tập", "holder": "Đang cầm"},
    "Audio_Done": {"path": "03_AUDIO/Audio_Done.md", "key": "Mã tập", "holder": None},
    "Visual_Draft": {"path": "04_VISUAL/Visual_Draft.md", "key": "Mã tập", "holder": "Đang cầm"},
    "Visual_Pass": {"path": "04_VISUAL/Visual_Pass.md", "key": "Mã tập", "holder": "Đang cầm"},
    "Visual_Wait": {"path": "04_VISUAL/Visual_Wait.md", "key": "Mã tập", "holder": None},
    "Visual_Done": {"path": "04_VISUAL/Visual_Done.md", "key": "Mã tập", "holder": None},
    "Storyboard_Draft": {"path": "05_STORYBOARD/Storyboard_Draft.md", "key": "Mã tập", "holder": "Đang cầm"},
    "Storyboard_Pass": {"path": "05_STORYBOARD/Storyboard_Pass.md", "key": "Mã tập", "holder": "Đang cầm"},
    "Storyboard_Done": {"path": "05_STORYBOARD/Storyboard_Done.md", "key": "Mã tập", "holder": None},
    "Render_Done": {"path": "06_RENDER/Render_Done.md", "key": "Mã tập", "holder": None},
    "Video_Draft": {"path": "07_VIDEO/Video_Draft.md", "key": "Mã tập / Gói", "holder": "Đang cầm"},
    "Video_Pass": {"path": "07_VIDEO/Video_Pass.md", "key": "Mã tập / Gói", "holder": "Đang cầm"},
    "Video_Done": {"path": "07_VIDEO/Video_Done.md", "key": "Mã tập / Gói", "holder": None},
    "Publish_Queue": {"path": "08_PUBLISH/Publish_Queue.md", "key": "Mã tập / Gói", "holder": None},
    "Publish_Done": {"path": "08_PUBLISH/Publish_Done.md", "key": "Mã tập / Gói", "holder": None},
    "Comment_Draft": {"path": "09_COMMENTS/Comment_Draft.md", "key": "Mã file đề xuất", "holder": None},
    "Comment_Done": {"path": "09_COMMENTS/Comment_Done.md", "key": "Mã Idea tạo ra", "holder": None},
}

LIVE_QUEUES = [
    "Idea_Draft",
    "Idea_Pass",
    "Script_Draft",
    "Script_Pass",
    "Audio_Draft",
    "Audio_Pass",
    "Visual_Draft",
    "Visual_Pass",
    "Visual_Wait",
    "Storyboard_Draft",
    "Storyboard_Pass",
    "Video_Draft",
    "Video_Pass",
    "Publish_Queue",
    "Comment_Draft",
]

REQUIRED_DEBT_SECTIONS = [
    "## Việc dở",
    "## Tập đang cầm",
    "## Tệp đã chạm chưa commit",
    "## Bước tiếp theo",
    "## Câu đang chờ chủ dự án",
]

ACTIVE_ROLE_HEADER = [
    "# Active-Role: Sổ vai đang hoạt động (cục bộ, không đẩy Git)",
    "",
    "> Quản lý tự động bởi CreatorFlow (`scripts/creatorrole.py`). Không sửa tay.",
    "",
    "| Mã | Vai | Lúc vào | Phiên | Việc đang làm |",
    "| :--- | :--- | :--- | :--- | :--- |",
]

DATE_AUTO_COLUMNS = {
    "Ngày Pass",
    "Ngày Done",
    "Ngày huỷ",
    "Ngày vào Wait",
    "Ngày đăng",
    "Ngày xử lý",
}

COLUMN_ALIASES: Dict[str, List[str]] = {
    "Mã Idea": ["Mã Idea", "Mã tập", "Mã tập / Gói", "Mã file đề xuất"],
    "Mã tập": ["Mã tập", "Mã Idea", "Mã tập / Gói"],
    "Mã tập / Gói": ["Mã tập / Gói", "Mã tập", "Mã Idea"],
    "Tệp": ["Tệp", "Thư mục"],
    "Thư mục": ["Thư mục", "Tệp"],
    "Kênh": ["Kênh", "Kênh (theo Backbone)"],
    "Kênh (theo Backbone)": ["Kênh (theo Backbone)", "Kênh"],
    "Thời lượng (s)": ["Thời lượng (s)"],
    "Số Set / Shot": ["Số Set / Shot"],
    "Loại": ["Loại"],
    "Ghi chú": ["Ghi chú"],
}

DEBT_INDEX_REL = "11_DEBT/Short_Debt_Index.md"
DEBT_DIR_REL = "11_DEBT/Short_Debt_List"
ACTIVE_ROLE_REL = "Active-Role.md"
LOCK_REL = ".creatorrole.lock"


@contextlib.contextmanager
def file_lock(root: pathlib.Path) -> Iterator[None]:
    """Cross-platform exclusive lock preventing concurrent index mutations."""
    lock_path = root / LOCK_REL
    lock_path.parent.mkdir(parents=True, exist_ok=True)
    with open(lock_path, "a+", encoding="utf-8") as handle:
        if os.name == "nt":
            import msvcrt

            handle.seek(0)
            msvcrt.locking(handle.fileno(), msvcrt.LK_LOCK, 1)
            try:
                yield
            finally:
                handle.seek(0)
                msvcrt.locking(handle.fileno(), msvcrt.LK_UNLCK, 1)
        else:
            import fcntl

            fcntl.flock(handle.fileno(), fcntl.LOCK_EX)
            try:
                yield
            finally:
                fcntl.flock(handle.fileno(), fcntl.LOCK_UN)


def now_gmt7() -> dt.datetime:
    return dt.datetime.now(GMT7)


def now_ts() -> str:
    return now_gmt7().strftime("%y%m%d%H%M")


def today_iso() -> str:
    return now_gmt7().strftime("%Y-%m-%d")


def sanitize_cell(value: str) -> str:
    return value.replace("|", "/").replace("\r", " ").replace("\n", " ").strip()


def normalize_key(value: str) -> str:
    return value.strip().strip("`").strip()


def atomic_write(path: pathlib.Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp_name = tempfile.mkstemp(prefix=".tmp_", suffix=path.suffix, dir=str(path.parent))
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as handle:
            handle.write(content)
        os.replace(tmp_name, path)
    except Exception:
        if os.path.exists(tmp_name):
            os.unlink(tmp_name)
        raise


def load_json_map(path: pathlib.Path) -> Dict[str, str]:
    if not path.exists():
        return {}
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        return data if isinstance(data, dict) else {}
    except ValueError:
        return {}


def resolve_project_root(explicit_root: Optional[str]) -> pathlib.Path:
    if explicit_root:
        return pathlib.Path(explicit_root).expanduser().resolve()

    cwd = pathlib.Path.cwd().resolve()
    for candidate in [cwd, *cwd.parents]:
        if (candidate / "00_BLUEPRINT").is_dir() and (candidate / "01_IDEA").is_dir():
            return candidate

    env_path = os.environ.get("CREATORFLOW_PROJECTS")
    roots: Dict[str, str] = {}
    if env_path:
        roots.update(load_json_map(pathlib.Path(env_path).expanduser()))
    else:
        home = pathlib.Path.home()
        for rel in (".claude/creatorflow-projects.json", ".gemini/creatorflow-projects.json"):
            roots.update(load_json_map(home / rel))

    matches: List[Tuple[int, pathlib.Path]] = []
    for _, raw in roots.items():
        p = pathlib.Path(raw).expanduser().resolve()
        try:
            cwd.relative_to(p)
            matches.append((len(p.parts), p))
        except ValueError:
            continue
    if matches:
        matches.sort(key=lambda item: item[0], reverse=True)
        return matches[0][1]

    raise ValueError("PROJECT_NOT_FOUND")


def split_md_row(line: str) -> List[str]:
    stripped = line.strip()
    if stripped.startswith("|"):
        stripped = stripped[1:]
    if stripped.endswith("|"):
        stripped = stripped[:-1]
    return [cell.strip() for cell in stripped.split("|")]


def format_md_row(cells: List[str]) -> str:
    return "| " + " | ".join(sanitize_cell(c) for c in cells) + " |"


def is_separator_row(line: str) -> bool:
    stripped = line.strip()
    if not stripped.startswith("|"):
        return False
    cells = split_md_row(stripped)
    return all(bool(re.match(r"^:?-{2,}:?$", c.replace(" ", ""))) for c in cells if c != "")


def parse_md_table(path: pathlib.Path) -> Tuple[List[str], int, List[str], List[List[str]], List[str]]:
    lines = path.read_text(encoding="utf-8").splitlines()
    header_idx = -1
    for i in range(len(lines) - 1):
        if lines[i].strip().startswith("|") and is_separator_row(lines[i + 1]):
            header_idx = i
            break
    if header_idx < 0:
        raise ValueError(f"TABLE_NOT_FOUND {path}")
    headers = split_md_row(lines[header_idx])
    data_start = header_idx + 2
    data_end = data_start
    rows: List[List[str]] = []
    while data_end < len(lines) and lines[data_end].strip().startswith("|"):
        cells = split_md_row(lines[data_end])
        if len(cells) < len(headers):
            cells.extend([""] * (len(headers) - len(cells)))
        elif len(cells) > len(headers):
            cells = cells[: len(headers)]
        rows.append(cells)
        data_end += 1
    return lines[:data_start], header_idx, headers, rows, lines[data_end:]


def write_md_table(path: pathlib.Path, before: List[str], rows: List[List[str]], after: List[str]) -> None:
    out_lines = list(before)
    for row in rows:
        out_lines.append(format_md_row(row))
    out_lines.extend(after)
    atomic_write(path, "\n".join(out_lines) + "\n")


def parse_set_args(pairs: Optional[List[str]]) -> Dict[str, str]:
    result: Dict[str, str] = {}
    for pair in pairs or []:
        if "=" not in pair:
            raise ValueError(f"BAD_SET_ARG {pair}")
        k, v = pair.split("=", 1)
        result[k.strip()] = v.strip()
    return result


def resolve_role(raw: str) -> str:
    low = raw.strip().lower()
    if low in ROLE_SPECS:
        return low
    for key, spec in ROLE_SPECS.items():
        if low == str(spec["prefix"]).lower() or low == str(spec["display"]).lower():
            return key
    raise ValueError(f"UNKNOWN_ROLE {raw}")


def get_active_rows(root: pathlib.Path) -> Tuple[List[str], List[List[str]], List[str]]:
    path = root / ACTIVE_ROLE_REL
    if not path.exists():
        return list(ACTIVE_ROLE_HEADER), [], []
    before, _, _, rows, after = parse_md_table(path)
    return before, rows, after


def allocate_role_code(role: str, rows: List[List[str]]) -> str:
    prefix = str(ROLE_SPECS[role]["prefix"])
    used = {normalize_key(r[0]) for r in rows}
    idx = 1
    while f"{prefix}{idx}" in used:
        idx += 1
    return f"{prefix}{idx}"


def extract_debt_filename(cell: str) -> str:
    match = re.search(r"([A-Za-z0-9_.-]+\.md)", cell)
    return match.group(1) if match else normalize_key(cell)


def update_debt_file_status(debt_path: pathlib.Path, status_line: str) -> None:
    if not debt_path.exists():
        return
    lines = debt_path.read_text(encoding="utf-8").splitlines()
    replaced = False
    for idx, line in enumerate(lines):
        if line.startswith("- **Trạng thái:**"):
            lines[idx] = f"- **Trạng thái:** {status_line}"
            replaced = True
            break
    if not replaced and len(lines) >= 2:
        lines.insert(2, f"- **Trạng thái:** {status_line}")
    atomic_write(debt_path, "\n".join(lines) + "\n")


def require_index(name: str) -> Dict[str, Optional[str]]:
    if name not in INDEX_FILES:
        raise ValueError(f"UNKNOWN_INDEX {name}")
    return INDEX_FILES[name]


def cmd_show(root: pathlib.Path) -> int:
    _, rows, _ = get_active_rows(root)
    print(f"ROOT={root}")
    print(f"ACTIVE_COUNT={len(rows)}")
    for r in rows:
        print(f"ACTIVE {r[0]}\t{r[1]}\t{r[2]}\t{r[3]}\t{r[4]}")
    return 0


def cmd_debt_list(root: pathlib.Path, role_filter: Optional[str]) -> int:
    debt_index = root / DEBT_INDEX_REL
    if not debt_index.exists():
        print("DEBT_COUNT 0")
        return 0
    _, _, headers, rows, _ = parse_md_table(debt_index)
    col_map = {h: i for i, h in enumerate(headers)}
    wanted_role = resolve_role(role_filter) if role_filter else None
    matched: List[Tuple[str, str, str, str, str, str]] = []
    for r in rows:
        status = r[col_map["Trạng thái"]] if "Trạng thái" in col_map else ""
        if status.startswith("Đã xong") or status.startswith("Đã đóng"):
            continue
        role_cell = r[col_map["Vai"]] if "Vai" in col_map else ""
        if wanted_role:
            try:
                row_role = resolve_role(role_cell)
            except ValueError:
                row_role = role_cell.lower()
            if row_role != wanted_role:
                continue
        tc = r[col_map["Timecode"]] if "Timecode" in col_map else ""
        item = r[col_map["Mã tập / Việc"]] if "Mã tập / Việc" in col_map else ""
        file_cell = r[col_map["Tệp nợ"]] if "Tệp nợ" in col_map else ""
        holder = r[col_map["Phiên giữ"]] if "Phiên giữ" in col_map else ""
        note = r[col_map["Ghi chú"]] if "Ghi chú" in col_map else ""
        matched.append((tc, role_cell, item, extract_debt_filename(file_cell), status, f"{holder}|{note}"))
    print(f"DEBT_COUNT {len(matched)}")
    for tc, role_cell, item, fn, status, extra in matched:
        print(f"DEBT {fn}\t{role_cell}\t{tc}\t{item}\t{status}\t{extra}")
    return 0


def cmd_scan(root: pathlib.Path) -> int:
    _, active_rows, _ = get_active_rows(root)
    print(f"ROOT={root}")
    print(f"ACTIVE_COUNT {len(active_rows)}")
    for r in active_rows:
        print(f"ACTIVE {r[0]}\t{r[1]}\t{r[2]}\t{r[3]}\t{r[4]}")

    debt_index = root / DEBT_INDEX_REL
    open_debts_by_role: Dict[str, int] = {k: 0 for k in ROLE_ORDER}
    open_debts: List[Tuple[str, str, str, str]] = []
    if debt_index.exists():
        _, _, headers, d_rows, _ = parse_md_table(debt_index)
        cmap = {h: i for i, h in enumerate(headers)}
        for r in d_rows:
            st = r[cmap["Trạng thái"]] if "Trạng thái" in cmap else ""
            if st.startswith("Đã xong") or st.startswith("Đã đóng"):
                continue
            r_role = r[cmap["Vai"]] if "Vai" in cmap else ""
            fn = extract_debt_filename(r[cmap["Tệp nợ"]] if "Tệp nợ" in cmap else "")
            item = r[cmap["Mã tập / Việc"]] if "Mã tập / Việc" in cmap else ""
            open_debts.append((fn, r_role, item, st))
            try:
                open_debts_by_role[resolve_role(r_role)] += 1
            except ValueError:
                pass
    print(f"DEBT_OPEN {len(open_debts)}")
    for fn, r_role, item, st in open_debts:
        print(f"DEBT {fn}\t{r_role}\t{item}\t{st}")

    queue_counts: Dict[str, int] = {}
    total_waiting = 0
    for qname in LIVE_QUEUES:
        spec = INDEX_FILES[qname]
        qpath = root / str(spec["path"])
        if not qpath.exists():
            queue_counts[qname] = 0
            continue
        _, _, headers, qrows, _ = parse_md_table(qpath)
        queue_counts[qname] = len(qrows)
        if not qrows:
            continue
        total_waiting += len(qrows)
        key_idx = headers.index(str(spec["key"])) if spec["key"] in headers else 0
        holder_col = spec["holder"]
        holder_idx = headers.index(holder_col) if holder_col and holder_col in headers else -1
        items: List[str] = []
        for qr in qrows[:8]:
            key_val = normalize_key(qr[key_idx])
            if holder_idx >= 0 and qr[holder_idx]:
                items.append(f"{key_val}({qr[holder_idx]})")
            else:
                items.append(key_val)
        more = f", +{len(qrows) - 8}" if len(qrows) > 8 else ""
        print(f"QUEUE {qname} {len(qrows)} [{', '.join(items)}{more}]")

    if total_waiting == 0:
        print("PIPELINE_EMPTY=1")

    for rkey in ROLE_ORDER:
        spec = ROLE_SPECS[rkey]
        qlist = [str(q) for q in spec["queues"]]  # type: ignore[index]
        count = sum(queue_counts.get(q, 0) for q in qlist)
        parts = [f"{q}={queue_counts.get(q, 0)}" for q in qlist if queue_counts.get(q, 0) > 0]
        summary = ", ".join(parts) if parts else "trống"
        print(f"ROLE_LOAD {rkey} {count} {open_debts_by_role[rkey]} {summary}")

    rec_role = "creative"
    rec_reason = "chưa có việc chờ ở bước sau; bắt đầu bốc tập mới từ Backbone"
    debt_candidates = [rk for rk, _ in RECOMMEND_PRIORITY if open_debts_by_role.get(rk, 0) > 0]
    if debt_candidates:
        rec_role = debt_candidates[0]
        rec_reason = f"đang có {open_debts_by_role[rec_role]} tệp nợ dở chờ nhận lại"
    else:
        for rk, qs in RECOMMEND_PRIORITY:
            hits = [f"{q}={queue_counts.get(q, 0)}" for q in qs if queue_counts.get(q, 0) > 0]
            if hits:
                rec_role = rk
                rec_reason = f"có việc đang chờ ở bước sâu nhất ({', '.join(hits)})"
                break
    print(f"RECOMMEND {rec_role} {rec_reason}")
    return 0


def _debt_take_unlocked(root: pathlib.Path, filename: str, session: str) -> int:
    debt_index = root / DEBT_INDEX_REL
    before, _, headers, rows, after = parse_md_table(debt_index)
    cmap = {h: i for i, h in enumerate(headers)}
    target_fn = extract_debt_filename(filename)
    for r in rows:
        if extract_debt_filename(r[cmap["Tệp nợ"]]) == target_fn:
            status = r[cmap["Trạng thái"]]
            if status.startswith("Đang nhận"):
                print(f"ALREADY_TAKEN {target_fn} {r[cmap['Phiên giữ']]}")
                return 1
            if status.startswith("Đã xong") or status.startswith("Đã đóng"):
                print(f"DEBT_CLOSED {target_fn}")
                return 1
            r[cmap["Trạng thái"]] = "Đang nhận"
            r[cmap["Phiên giữ"]] = session
            write_md_table(debt_index, before, rows, after)
            update_debt_file_status(root / DEBT_DIR_REL / target_fn, f"Đang nhận bởi {session} lúc {now_ts()}")
            print(f"TAKEN {DEBT_DIR_REL}/{target_fn}")
            return 0
    print(f"DEBT_NOT_FOUND {target_fn}")
    return 1


def cmd_debt_take(root: pathlib.Path, filename: str, session: str) -> int:
    with file_lock(root):
        return _debt_take_unlocked(root, filename, session)


def cmd_debt_return(root: pathlib.Path, filename: str) -> int:
    with file_lock(root):
        debt_index = root / DEBT_INDEX_REL
        before, _, headers, rows, after = parse_md_table(debt_index)
        cmap = {h: i for i, h in enumerate(headers)}
        target_fn = extract_debt_filename(filename)
        for r in rows:
            if extract_debt_filename(r[cmap["Tệp nợ"]]) == target_fn:
                r[cmap["Trạng thái"]] = "Chờ nhận"
                r[cmap["Phiên giữ"]] = ""
                write_md_table(debt_index, before, rows, after)
                update_debt_file_status(root / DEBT_DIR_REL / target_fn, "Chờ nhận")
                print(f"RETURNED {target_fn}")
                return 0
        print(f"DEBT_NOT_FOUND {target_fn}")
        return 1


def cmd_debt_close(root: pathlib.Path, filename: str) -> int:
    with file_lock(root):
        debt_index = root / DEBT_INDEX_REL
        before, _, headers, rows, after = parse_md_table(debt_index)
        cmap = {h: i for i, h in enumerate(headers)}
        target_fn = extract_debt_filename(filename)
        for r in rows:
            if extract_debt_filename(r[cmap["Tệp nợ"]]) == target_fn:
                r[cmap["Trạng thái"]] = f"Đã xong ({today_iso()})"
                r[cmap["Phiên giữ"]] = ""
                write_md_table(debt_index, before, rows, after)
                update_debt_file_status(root / DEBT_DIR_REL / target_fn, f"Đã xong ({today_iso()})")
                print(f"CLOSED {target_fn}")
                return 0
        print(f"DEBT_NOT_FOUND {target_fn}")
        return 1


def cmd_debt_write(
    root: pathlib.Path,
    role_raw: str,
    code: str,
    slug: str,
    task: str,
    session: str,
    body_path: pathlib.Path,
) -> int:
    role = resolve_role(role_raw)
    if not re.match(r"^[A-Za-z0-9_]+$", slug):
        print(f"INVALID_SLUG {slug}")
        return 1
    if not body_path.exists():
        print(f"BODY_NOT_FOUND {body_path}")
        return 1
    body = body_path.read_text(encoding="utf-8")
    missing = [sec for sec in REQUIRED_DEBT_SECTIONS if sec not in body]
    if missing:
        print(f"BODY_MISSING_SECTIONS {' | '.join(missing)}")
        return 1
    with file_lock(root):
        ts = now_ts()
        display = str(ROLE_SPECS[role]["display"])
        filename = f"Debt_{ts}_{display}_{slug}.md"
        rel_path = f"{DEBT_DIR_REL}/{filename}"
        full_path = root / rel_path
        if full_path.exists():
            print(f"DEBT_FILE_EXISTS {rel_path}")
            return 1
        header = "\n".join(
            [
                f"# {filename}",
                "",
                "- **Trạng thái:** Chờ nhận",
                f"- **Vai / Mã / Lúc ghi:** {display} / `{code}` / `{ts}`",
                f"- **Phiên ghi:** {session}",
                f"- **Tóm tắt:** {task}",
                "",
            ]
        )
        atomic_write(full_path, header + body.strip() + "\n")

        debt_index = root / DEBT_INDEX_REL
        before, _, headers, rows, after = parse_md_table(debt_index)
        cmap = {h: i for i, h in enumerate(headers)}
        new_row = [""] * len(headers)
        if "Timecode" in cmap:
            new_row[cmap["Timecode"]] = ts
        if "Vai" in cmap:
            new_row[cmap["Vai"]] = display
        if "Mã tập / Việc" in cmap:
            new_row[cmap["Mã tập / Việc"]] = task
        if "Tệp nợ" in cmap:
            new_row[cmap["Tệp nợ"]] = f"[{filename}](Short_Debt_List/{filename})"
        if "Trạng thái" in cmap:
            new_row[cmap["Trạng thái"]] = "Chờ nhận"
        if "Phiên giữ" in cmap:
            new_row[cmap["Phiên giữ"]] = ""
        if "Ghi chú" in cmap:
            new_row[cmap["Ghi chú"]] = f"từ `{code}`"
        rows.append(new_row)
        write_md_table(debt_index, before, rows, after)
        print(f"DEBT_WRITTEN {rel_path}")
        return 0


def cmd_start(root: pathlib.Path, role_raw: str, session: str, task: str, debt_file: Optional[str]) -> int:
    role = resolve_role(role_raw)
    if not session.strip():
        print("MISSING_SESSION")
        return 1
    spec = ROLE_SPECS[role]
    display = str(spec["display"])
    playbook_path = PLUGIN_ROOT / str(spec["playbook"])
    local_playbook = root / "00_BLUEPRINT/roles" / f"{role}.md"
    docs = str(local_playbook if local_playbook.exists() else playbook_path)

    with file_lock(root):
        taken_debt: Optional[str] = None
        if debt_file:
            debt_index = root / DEBT_INDEX_REL
            _, _, headers, d_rows, _ = parse_md_table(debt_index)
            cmap = {h: i for i, h in enumerate(headers)}
            target_fn = extract_debt_filename(debt_file)
            found = False
            for r in d_rows:
                if extract_debt_filename(r[cmap["Tệp nợ"]]) == target_fn:
                    found = True
                    try:
                        debt_role = resolve_role(r[cmap["Vai"]])
                    except ValueError:
                        debt_role = ""
                    if debt_role != role:
                        print(f"DEBT_ROLE_MISMATCH {target_fn} expected={debt_role} got={role}")
                        return 1
                    break
            if not found:
                print(f"DEBT_NOT_FOUND {target_fn}")
                return 1
            rc = _debt_take_unlocked(root, target_fn, session)
            if rc != 0:
                return rc
            taken_debt = f"{DEBT_DIR_REL}/{target_fn}"

        before, rows, after = get_active_rows(root)
        code = allocate_role_code(role, rows)
        ts = now_ts()
        final_task = task.strip() if task.strip() else (f"nhận nợ {pathlib.Path(taken_debt).name}" if taken_debt else "vừa vào")
        rows.append([code, display, ts, session.strip(), final_task])
        write_md_table(root / ACTIVE_ROLE_REL, before, rows, after)
        print(f"ROLE={display} CODE={code} TS={ts} DOCS={docs}")
        if taken_debt:
            print(f"DEBT_TAKEN={taken_debt}")
        return 0


def cmd_note(root: pathlib.Path, code: str, ts: str, task: str) -> int:
    with file_lock(root):
        path = root / ACTIVE_ROLE_REL
        if not path.exists():
            print("NOT_FOUND")
            return 1
        before, rows, after = get_active_rows(root)
        updated = 0
        for r in rows:
            if normalize_key(r[0]) == code and normalize_key(r[2]) == ts:
                r[4] = task
                updated += 1
        if updated == 0:
            print("NOT_FOUND")
            return 1
        write_md_table(path, before, rows, after)
        print(f"UPDATED {updated}")
        return 0


def release_all_holds(root: pathlib.Path, code: str) -> int:
    released = 0
    target = normalize_key(code)
    for spec in INDEX_FILES.values():
        holder_col = spec["holder"]
        if not holder_col:
            continue
        path = root / str(spec["path"])
        if not path.exists():
            continue
        before, _, headers, rows, after = parse_md_table(path)
        if holder_col not in headers:
            continue
        h_idx = headers.index(holder_col)
        changed = False
        for r in rows:
            if normalize_key(r[h_idx]) == target:
                r[h_idx] = ""
                released += 1
                changed = True
        if changed:
            write_md_table(path, before, rows, after)
    return released


def cmd_off(root: pathlib.Path, code: str, ts: str) -> int:
    with file_lock(root):
        path = root / ACTIVE_ROLE_REL
        removed = 0
        if path.exists():
            before, rows, after = get_active_rows(root)
            kept: List[List[str]] = []
            for r in rows:
                if normalize_key(r[0]) == code and normalize_key(r[2]) == ts:
                    removed += 1
                else:
                    kept.append(r)
            if removed > 0:
                write_md_table(path, before, kept, after)
        released = release_all_holds(root, code)
        print(f"REMOVED {removed}")
        print(f"RELEASED_HOLDS {released}")
        return 0


def cmd_held(root: pathlib.Path, code: str) -> int:
    target = normalize_key(code)
    hits: List[str] = []
    for name, spec in INDEX_FILES.items():
        holder_col = spec["holder"]
        if not holder_col:
            continue
        path = root / str(spec["path"])
        if not path.exists():
            continue
        _, _, headers, rows, _ = parse_md_table(path)
        if holder_col not in headers:
            continue
        h_idx = headers.index(holder_col)
        k_idx = headers.index(str(spec["key"])) if spec["key"] in headers else 0
        for r in rows:
            if normalize_key(r[h_idx]) == target:
                hits.append(f"HELD {name}\t{normalize_key(r[k_idx])}\t{' | '.join(r)}")
    print(f"HELD_COUNT {len(hits)}")
    for h in hits:
        print(h)
    return 0


def cmd_index_list(root: pathlib.Path, name: str, free_only: bool) -> int:
    spec = require_index(name)
    path = root / str(spec["path"])
    _, _, headers, rows, _ = parse_md_table(path)
    holder_col = spec["holder"]
    if free_only and holder_col and holder_col in headers:
        h_idx = headers.index(holder_col)
        rows = [r for r in rows if not normalize_key(r[h_idx])]
    print(f"INDEX {name} PATH={spec['path']}")
    print("HEADERS\t" + "\t".join(headers))
    print(f"ROW_COUNT {len(rows)}")
    for r in rows:
        print("ROW\t" + "\t".join(r))
    return 0


def cmd_index_hold(root: pathlib.Path, name: str, item_id: str, code: str) -> int:
    with file_lock(root):
        spec = require_index(name)
        holder_col = spec["holder"]
        if not holder_col:
            print(f"NO_HOLDER_COLUMN {name}")
            return 1
        path = root / str(spec["path"])
        before, _, headers, rows, after = parse_md_table(path)
        k_idx = headers.index(str(spec["key"]))
        h_idx = headers.index(holder_col)
        target = normalize_key(item_id)
        for r in rows:
            if normalize_key(r[k_idx]) == target:
                current = normalize_key(r[h_idx])
                if current and current != code:
                    print(f"ALREADY_HELD {current}")
                    return 1
                r[h_idx] = code
                write_md_table(path, before, rows, after)
                print(f"HELD_OK {name} {target} {code}")
                return 0
        print(f"ITEM_NOT_FOUND {name} {target}")
        return 1


def cmd_index_release(root: pathlib.Path, name: str, item_id: str) -> int:
    with file_lock(root):
        spec = require_index(name)
        holder_col = spec["holder"]
        if not holder_col:
            print(f"NO_HOLDER_COLUMN {name}")
            return 1
        path = root / str(spec["path"])
        before, _, headers, rows, after = parse_md_table(path)
        k_idx = headers.index(str(spec["key"]))
        h_idx = headers.index(holder_col)
        target = normalize_key(item_id)
        for r in rows:
            if normalize_key(r[k_idx]) == target:
                r[h_idx] = ""
                write_md_table(path, before, rows, after)
                print(f"RELEASED_OK {name} {target}")
                return 0
        print(f"ITEM_NOT_FOUND {name} {target}")
        return 1


def cmd_index_desc(root: pathlib.Path, name: str, item_id: str, value: str) -> int:
    with file_lock(root):
        spec = require_index(name)
        path = root / str(spec["path"])
        before, _, headers, rows, after = parse_md_table(path)
        if "Ghi chú" not in headers:
            print(f"NO_NOTE_COLUMN {name}")
            return 1
        k_idx = headers.index(str(spec["key"]))
        n_idx = headers.index("Ghi chú")
        target = normalize_key(item_id)
        for r in rows:
            if normalize_key(r[k_idx]) == target:
                r[n_idx] = value
                write_md_table(path, before, rows, after)
                print(f"DESC_UPDATED {name} {target}")
                return 0
        print(f"ITEM_NOT_FOUND {name} {target}")
        return 1


def cmd_index_add(root: pathlib.Path, name: str, pairs: Optional[List[str]]) -> int:
    with file_lock(root):
        spec = require_index(name)
        overrides = parse_set_args(pairs)
        path = root / str(spec["path"])
        before, _, headers, rows, after = parse_md_table(path)
        key_col = str(spec["key"])
        k_idx = headers.index(key_col)
        key_val = normalize_key(overrides.get(key_col, ""))
        if not key_val:
            print(f"MISSING_KEY {key_col}")
            return 1
        for r in rows:
            if normalize_key(r[k_idx]) == key_val:
                print(f"ALREADY_EXISTS {name} {key_val}")
                return 1
        new_row = [""] * len(headers)
        for i, col in enumerate(headers):
            if col in overrides:
                new_row[i] = overrides[col]
            elif col in DATE_AUTO_COLUMNS:
                new_row[i] = today_iso()
        rows.append(new_row)
        write_md_table(path, before, rows, after)
        print(f"ADDED {name} {key_val}")
        return 0


def cmd_index_move(
    root: pathlib.Path,
    item_id: str,
    from_name: str,
    to_name: str,
    pairs: Optional[List[str]],
    keep_source: bool,
) -> int:
    with file_lock(root):
        src_spec = require_index(from_name)
        dst_spec = require_index(to_name)
        overrides = parse_set_args(pairs)
        src_path = root / str(src_spec["path"])
        dst_path = root / str(dst_spec["path"])

        s_before, _, s_headers, s_rows, s_after = parse_md_table(src_path)
        s_key_idx = s_headers.index(str(src_spec["key"]))
        target = normalize_key(item_id)

        matched_idx = -1
        for idx, r in enumerate(s_rows):
            if normalize_key(r[s_key_idx]) == target:
                matched_idx = idx
                break
        if matched_idx < 0:
            print(f"ITEM_NOT_FOUND {from_name} {target}")
            return 1

        src_map = {s_headers[i]: s_rows[matched_idx][i] for i in range(len(s_headers))}
        d_before, _, d_headers, d_rows, d_after = parse_md_table(dst_path)
        d_key_idx = d_headers.index(str(dst_spec["key"]))

        new_row = [""] * len(d_headers)
        for i, col in enumerate(d_headers):
            if col in overrides:
                new_row[i] = overrides[col]
            elif col == "Đang cầm":
                new_row[i] = ""
            elif col in DATE_AUTO_COLUMNS:
                new_row[i] = today_iso()
            else:
                val = ""
                for alias in COLUMN_ALIASES.get(col, [col]):
                    if alias in src_map and src_map[alias]:
                        val = src_map[alias]
                        break
                new_row[i] = val

        dst_key_val = normalize_key(new_row[d_key_idx])
        for r in d_rows:
            if normalize_key(r[d_key_idx]) == dst_key_val:
                print(f"ALREADY_EXISTS {to_name} {dst_key_val}")
                return 1

        d_rows.append(new_row)
        write_md_table(dst_path, d_before, d_rows, d_after)
        if not keep_source:
            s_rows.pop(matched_idx)
            write_md_table(src_path, s_before, s_rows, s_after)
        print(f"MOVED {target} {from_name} {to_name}")
        return 0


def parse_schedule_dt(raw: str) -> Optional[dt.datetime]:
    cleaned = normalize_key(raw)
    for fmt in ("%Y-%m-%d %H:%M", "%Y-%m-%dT%H:%M", "%Y-%m-%d"):
        try:
            return dt.datetime.strptime(cleaned, fmt).replace(tzinfo=GMT7)
        except ValueError:
            continue
    return None


def cmd_index_due(root: pathlib.Path) -> int:
    now = now_gmt7()
    due_count = 0
    buffer_counts: Dict[str, int] = {}

    pub_path = root / str(INDEX_FILES["Publish_Queue"]["path"])
    if pub_path.exists():
        _, _, headers, rows, _ = parse_md_table(pub_path)
        cmap = {h: i for i, h in enumerate(headers)}
        for r in rows:
            item_id = normalize_key(r[cmap["Mã tập / Gói"]]) if "Mã tập / Gói" in cmap else ""
            channel = normalize_key(r[cmap["Kênh"]]) if "Kênh" in cmap else "unknown"
            sched = r[cmap["Lịch đăng (GMT+7)"]] if "Lịch đăng (GMT+7)" in cmap else ""
            status = r[cmap["Trạng thái"]] if "Trạng thái" in cmap else ""
            if status.startswith("Kho đệm"):
                buffer_counts[channel] = buffer_counts.get(channel, 0) + 1
                print(f"BUFFER_HOLD {item_id}\t{channel}\t{sched}")
                continue
            if status.startswith("Lỗi API"):
                due_count += 1
                print(f"API_ERROR {item_id}\t{channel}\t{sched}")
                continue
            sched_dt = parse_schedule_dt(sched)
            if sched_dt is None:
                print(f"UPCOMING {item_id}\t{channel}\t{sched}\t{status}")
                continue
            if sched_dt <= now:
                due_count += 1
                print(f"DUE {item_id}\t{channel}\t{sched}")
            elif (sched_dt - now) <= dt.timedelta(minutes=30):
                due_count += 1
                print(f"DRAFT_SOON {item_id}\t{channel}\t{sched}")
            else:
                print(f"UPCOMING {item_id}\t{channel}\t{sched}\t{status}")

    for ch in sorted(buffer_counts):
        print(f"BUFFER {ch}={buffer_counts[ch]}")

    wait_count = 0
    wait_path = root / str(INDEX_FILES["Visual_Wait"]["path"])
    if wait_path.exists():
        _, _, headers, rows, _ = parse_md_table(wait_path)
        cmap = {h: i for i, h in enumerate(headers)}
        for r in rows:
            wait_count += 1
            item_id = normalize_key(r[cmap["Mã tập"]]) if "Mã tập" in cmap else ""
            missing = r[cmap["Tài nguyên đang thiếu"]] if "Tài nguyên đang thiếu" in cmap else ""
            print(f"WAIT {item_id}\t{missing}")

    print(f"DUE_COUNT {due_count} WAIT_COUNT {wait_count}")
    return 0


def find_session_log(session_id: str) -> Optional[pathlib.Path]:
    home = pathlib.Path.home()
    patterns = [
        str(home / "Library/Application Support/orca/agy-sessions/*/brain" / session_id / ".system_generated/logs/transcript.jsonl"),
        str(home / ".gemini/antigravity/brain" / session_id / ".system_generated/logs/transcript.jsonl"),
        str(home / ".claude/projects/*" / f"{session_id}.jsonl"),
    ]
    for pat in patterns:
        hits = glob.glob(pat)
        if hits:
            return pathlib.Path(hits[0])
    return None


def read_last_token_count(log_path: pathlib.Path) -> Optional[int]:
    size = log_path.stat().st_size
    for tail_bytes in (2 << 20, 16 << 20, size):
        with open(log_path, "rb") as handle:
            handle.seek(max(0, size - tail_bytes))
            lines = handle.read().decode("utf-8", "ignore").splitlines()
        for line in reversed(lines):
            if "input_tokens" not in line:
                continue
            try:
                entry = json.loads(line)
            except ValueError:
                continue
            if entry.get("type") == "PLANNER_RESPONSE" and "input_tokens" in entry:
                return int(entry.get("input_tokens", 0)) + int(entry.get("cache_read_tokens", 0))
            msg = entry.get("message")
            if isinstance(msg, dict) and entry.get("type") == "assistant":
                usage = msg.get("usage")
                if isinstance(usage, dict) and "input_tokens" in usage:
                    return (
                        int(usage.get("input_tokens", 0))
                        + int(usage.get("cache_read_input_tokens", 0))
                        + int(usage.get("cache_creation_input_tokens", 0))
                    )
        if tail_bytes >= size:
            break
    return None


def cmd_ctx(session_id: str, limit: int, log_file: Optional[str]) -> int:
    log_path = pathlib.Path(log_file).expanduser().resolve() if log_file else find_session_log(session_id)
    if not log_path or not log_path.exists():
        print(f"CTX_SESSION_NOT_FOUND {session_id}")
        return 1
    used = read_last_token_count(log_path)
    if used is None:
        print(f"CTX_NO_TOKEN_DATA {log_path}")
        return 1
    print(f"CTX={used} LIMIT={limit} LEFT={limit - used} OVER={1 if used >= limit else 0}")
    return 0


def extract_tts_section(text: str) -> str:
    match = re.search(
        r"^##+\s*Phần\s*2[^\n]*\n(.*?)(?=^##+\s*(?:Nhật ký tự review|Phần\s*3)|\Z)",
        text,
        flags=re.IGNORECASE | re.MULTILINE | re.DOTALL,
    )
    return match.group(1).strip() if match else text.strip()


def first_sentence(text: str) -> str:
    cleaned = re.sub(r"^#+\s+.*$", "", text, flags=re.MULTILINE).strip()
    cleaned = re.sub(r"\s+", " ", cleaned)
    parts = re.split(r"[?!\.]\s+", cleaned, maxsplit=1)
    return parts[0].strip() if parts else cleaned


def extract_section(text: str, section_num: int) -> str:
    pattern = rf"^##\s+{section_num}\.[^\n]*\n(.*?)(?=^##\s+\d+\.|\Z)"
    match = re.search(pattern, text, flags=re.MULTILINE | re.DOTALL)
    return match.group(1).strip() if match else ""


def extract_idea_hook(full_txt: str, sec1: str) -> str:
    bq = re.search(r"^>\s*(.+)$", sec1, flags=re.MULTILINE)
    if bq:
        return bq.group(1).strip().strip('"').strip("'")
    title = re.search(r"^#\s+(.+)$", full_txt, flags=re.MULTILINE)
    return title.group(1).strip().strip('"').strip("'") if title else ""


def strip_rule_reminder_lines(text: str) -> str:
    kept: List[str] = []
    skip_tokens = ("không lấy ví dụ", "không làm mảng", "ràng buộc phạm vi", "tuyệt đối không")
    for line in text.splitlines():
        low = line.lower()
        if line.strip().startswith("- [ ]") or any(tok in low for tok in skip_tokens):
            continue
        kept.append(line)
    return "\n".join(kept)


def count_markdown_review_rounds(text: str) -> int:
    review_match = re.search(
        r"^##+\s+Nhật ký tự review[^\n]*\n(.*?)(?=^##+\s|\Z)",
        text,
        flags=re.MULTILINE | re.DOTALL | re.IGNORECASE,
    )
    if not review_match:
        return 0
    return len(set(re.findall(r"(?i)(?:vòng|round)\s*([1-9])", review_match.group(1))))


def count_visual_review_rounds(data: object) -> int:
    if not isinstance(data, dict):
        return 0
    entries = data.get("selfReviewLog")
    if not isinstance(entries, list):
        return 0
    detail_keys = ("focus", "issuesFound", "fixesApplied", "summary", "note")
    distinct_rounds = set()
    for item in entries:
        if isinstance(item, dict):
            has_detail = any(isinstance(item.get(k), str) and item[k].strip() for k in detail_keys)
            if not has_detail:
                continue
            raw_round = item.get("round")
            if isinstance(raw_round, int) and not isinstance(raw_round, bool) and 1 <= raw_round <= 9:
                distinct_rounds.add(str(raw_round))
            elif isinstance(raw_round, str):
                match = re.search(r"([1-9])", raw_round)
                if match:
                    distinct_rounds.add(match.group(1))
        elif isinstance(item, str) and item.strip():
            for digit in re.findall(r"(?i)(?:vòng|round)\s*([1-9])", item):
                distinct_rounds.add(digit)
    return len(distinct_rounds)


def _is_timed_entry(item: object) -> bool:
    if not isinstance(item, dict):
        return False
    return any(
        item.get(k) is not None
        for k in ("start", "end", "startSec", "endSec", "startMs", "endMs", "t0", "t1", "offsets", "timestamps")
    )


def count_alignment_entries(data: object) -> int:
    if isinstance(data, list):
        return sum(1 for item in data if _is_timed_entry(item))
    if not isinstance(data, dict):
        return 0
    if isinstance(data.get("words"), list):
        return sum(1 for item in data["words"] if _is_timed_entry(item))
    for key in ("segments", "transcription"):
        items = data.get(key)
        if not isinstance(items, list):
            continue
        word_count = 0
        seg_count = 0
        for seg in items:
            if not isinstance(seg, dict):
                continue
            nested = seg.get("words") if isinstance(seg.get("words"), list) else seg.get("tokens")
            if isinstance(nested, list) and nested:
                word_count += sum(1 for w in nested if _is_timed_entry(w))
            elif _is_timed_entry(seg):
                seg_count += 1
        return word_count if word_count > 0 else seg_count
    return 0


def check_audio(
    root: pathlib.Path,
    target: str,
    ch_cfg: Dict[str, object],
    failures: List[str],
    warnings: List[str],
) -> None:
    audio_dir = root / "03_AUDIO/Audio_List" / target
    if not audio_dir.is_dir():
        failures.append(f"AUDIO_DIR_NOT_FOUND {audio_dir}")
        return

    meta_path = audio_dir / "tts_meta.json"
    meta: Dict[str, object] = {}
    if not meta_path.is_file():
        failures.append("AUDIO_META_MISSING")
    else:
        try:
            loaded = json.loads(meta_path.read_text(encoding="utf-8"))
            meta = loaded if isinstance(loaded, dict) else {}
        except ValueError as exc:
            failures.append(f"AUDIO_META_INVALID_JSON {exc}")

    audio_path: Optional[pathlib.Path] = None
    for key in ("audioFile", "expectedAudioFile"):
        raw = meta.get(key)
        if isinstance(raw, str) and raw.strip():
            cand = audio_dir / raw.strip()
            if cand.is_file():
                audio_path = cand
                break
    if audio_path is None:
        for fn in ("audio.mp3", "audio.wav", "audio.m4a"):
            cand = audio_dir / fn
            if cand.is_file():
                audio_path = cand
                break
    if audio_path is None:
        for pat in ("*.mp3", "*.wav", "*.m4a"):
            matches = sorted(audio_dir.glob(pat))
            if matches:
                audio_path = matches[0]
                break
    if audio_path is None or audio_path.stat().st_size == 0:
        failures.append("AUDIO_FILE_MISSING")
    else:
        print(f"AUDIO_FILE={audio_path.name} SIZE={audio_path.stat().st_size}")

    align_name = str(meta.get("expectedAlignmentFile") or "alignment.json").strip() or "alignment.json"
    align_path = audio_dir / align_name
    if not align_path.is_file():
        failures.append("AUDIO_ALIGNMENT_MISSING")
    else:
        try:
            align_data = json.loads(align_path.read_text(encoding="utf-8"))
        except ValueError as exc:
            failures.append(f"AUDIO_ALIGNMENT_INVALID_JSON {exc}")
        else:
            entries = count_alignment_entries(align_data)
            print(f"AUDIO_ALIGN_ENTRIES={entries}")
            if entries == 0:
                failures.append("AUDIO_ALIGNMENT_EMPTY")

    if meta:
        align_status = str(meta.get("alignmentStatus", "")).strip()
        if not align_status or align_status.lower().startswith("pending"):
            failures.append(f"AUDIO_ALIGNMENT_PENDING status={align_status or 'empty'}")

        dur = meta.get("audioDurationSec")
        if isinstance(dur, (int, float)) and not isinstance(dur, bool) and dur > 0:
            vspec = ch_cfg.get("videoSpec") if isinstance(ch_cfg.get("videoSpec"), dict) else {}
            dmin, dmax = (120, 180)
            if (
                isinstance(vspec, dict)
                and isinstance(vspec.get("durationSecRange"), list)
                and len(vspec["durationSecRange"]) == 2
            ):
                dmin, dmax = int(vspec["durationSecRange"][0]), int(vspec["durationSecRange"][1])
            print(f"AUDIO_DURATION_SEC={float(dur):.2f} RANGE=[{dmin},{dmax}]")
            if float(dur) < dmin or float(dur) > dmax:
                warnings.append(f"AUDIO_DURATION_OUTSIDE_RANGE {float(dur):.2f} outside [{dmin},{dmax}]")

        meta_hash = str(meta.get("textSha256", "")).strip().lower()
        script_path = root / "02_SCRIPT/Script_List" / f"{target}.md"
        if meta_hash and script_path.is_file():
            p2 = extract_tts_section(script_path.read_text(encoding="utf-8")).replace("\r\n", "\n")
            h_no_nl = hashlib.sha256(p2.encode("utf-8")).hexdigest()
            h_with_nl = hashlib.sha256((p2 + "\n").encode("utf-8")).hexdigest()
            if meta_hash in (h_no_nl, h_with_nl):
                print("AUDIO_HASH_MATCH=OK")
            else:
                failures.append("AUDIO_TEXT_HASH_MISMATCH script_changed_since_tts")


def check_idea(
    root: pathlib.Path,
    target: str,
    channel: Optional[str],
    ch_cfg: Dict[str, object],
    failures: List[str],
    warnings: List[str],
) -> None:
    idea_path = root / "01_IDEA/Idea_List" / f"{target}.md"
    full_txt = idea_path.read_text(encoding="utf-8")
    if "\u2014" in full_txt:
        failures.append("IDEA_FORBIDDEN_CHAR em dash U+2014")
    if "\u26d4" in full_txt:
        failures.append("IDEA_FORBIDDEN_CHAR no-entry sign U+26D4")
    if "Chỉ nằm ở Backbone" in full_txt:
        failures.append("IDEA_STILL_SEED not expanded into 6-section Idea Draft")

    missing_sections = [n for n in range(1, 7) if not re.search(rf"^##\s+{n}\.", full_txt, flags=re.MULTILINE)]
    if missing_sections:
        failures.append(f"IDEA_MISSING_SECTIONS {missing_sections}")

    sec1 = extract_section(full_txt, 1)
    sec2 = extract_section(full_txt, 2)
    vspec = ch_cfg.get("videoSpec") if isinstance(ch_cfg.get("videoSpec"), dict) else {}
    hook_max = int(vspec.get("hookMaxWords", 19)) if isinstance(vspec, dict) else 19
    hook = extract_idea_hook(full_txt, sec1)
    hook_words = len(re.findall(r"\S+", hook))
    print(f"IDEA_HOOK_WORDS={hook_words} MAX={hook_max}")
    if hook_words == 0:
        failures.append("IDEA_HOOK_MISSING")
    elif hook_words > hook_max:
        failures.append(f"IDEA_HOOK_TOO_LONG {hook_words} > {hook_max}")

    sec2_lines = sec2.splitlines()
    table_header_idx = -1
    for i in range(len(sec2_lines) - 1):
        if sec2_lines[i].strip().startswith("|") and is_separator_row(sec2_lines[i + 1]):
            hdr_low = sec2_lines[i].lower()
            if "nguồn" in hdr_low and "trạng thái" in hdr_low:
                table_header_idx = i
                break
    if table_header_idx < 0:
        failures.append("IDEA_MISSING_FACT_CHECK_TABLE")
    else:
        fact_rows: List[str] = []
        j = table_header_idx + 2
        while j < len(sec2_lines) and sec2_lines[j].strip().startswith("|"):
            fact_rows.append(sec2_lines[j])
            j += 1
        print(f"FACT_CHECK_ROWS={len(fact_rows)}")
        if not fact_rows:
            failures.append("IDEA_EMPTY_FACT_CHECK_TABLE")
        for idx, row_line in enumerate(fact_rows, start=1):
            row_low = row_line.lower()
            if "chưa kiểm" in row_low or re.search(r"\btbd\b", row_low):
                failures.append(f"IDEA_UNVERIFIED_FACT row={idx}")

    # Verify at least 2 distinct self-review rounds in '### Nhật ký tự review'
    review_count = count_markdown_review_rounds(full_txt)
    print(f"IDEA_REVIEW_ROUNDS={review_count}")
    if review_count < 2:
        failures.append(f"IDEA_MIN_2_REVIEWS_REQUIRED found={review_count}")

    filtered_low = strip_rule_reminder_lines(full_txt).lower()
    cta_pats = ch_cfg.get("forbiddenCtaPatterns")
    if isinstance(cta_pats, list):
        for pat in cta_pats:
            if isinstance(pat, str) and re.search(pat, filtered_low):
                failures.append(f"IDEA_FORBIDDEN_CTA matched /{pat}/")
    topics = ch_cfg.get("forbiddenTopics")
    if isinstance(topics, list):
        for kw in topics:
            if isinstance(kw, str) and kw.lower() in filtered_low:
                failures.append(f"IDEA_FORBIDDEN_TOPIC '{kw}'")

    # Cross-check Backbone membership & duplicate questions
    bb_files = sorted((root / "01_IDEA").glob("Backbone_*.md"))
    if bb_files:
        found_in_bb = False
        target_title = ""
        all_titles: Dict[str, List[str]] = {}
        for bb in bb_files:
            for line in bb.read_text(encoding="utf-8").splitlines():
                if not re.match(r"^\|\s*\d+\s*\|", line):
                    continue
                parts = split_md_row(line)
                if len(parts) >= 6:
                    ep_idx = 4 if len(parts) >= 7 else 3
                    q_idx = len(parts) - 1
                    ep_id = normalize_key(parts[ep_idx])
                    q_norm = re.sub(r"\s+", " ", parts[q_idx].strip().lower())
                    all_titles.setdefault(q_norm, []).append(ep_id)
                    if ep_id == target:
                        found_in_bb = True
                        target_title = q_norm
        if not found_in_bb:
            warnings.append("IDEA_NOT_IN_BACKBONE")
        elif target_title and len(set(all_titles.get(target_title, []))) > 1:
            failures.append(f"IDEA_DUPLICATE_IN_BACKBONE {all_titles[target_title]}")


def cmd_check(root: pathlib.Path, episode_id: str, channel: Optional[str], stage: str = "auto") -> int:
    target = normalize_key(episode_id)
    idea_path = root / "01_IDEA/Idea_List" / f"{target}.md"
    script_path = root / "02_SCRIPT/Script_List" / f"{target}.md"
    audio_dir = root / "03_AUDIO/Audio_List" / target
    visual_path = root / "04_VISUAL/Visual_List" / f"{target}.json"
    audio_has_artifacts = audio_dir.is_dir() and any(
        (audio_dir / fn).exists() for fn in ("audio.mp3", "audio.wav", "tts_meta.json", "alignment.json")
    )
    failures: List[str] = []
    warnings: List[str] = []
    checked_any = False

    ch_cfg: Dict[str, object] = {}
    if channel:
        cfg_file = root / "00_BLUEPRINT/channels" / f"{channel}.json"
        if cfg_file.exists():
            ch_cfg = json.loads(cfg_file.read_text(encoding="utf-8"))

    vspec = ch_cfg.get("videoSpec") if isinstance(ch_cfg.get("videoSpec"), dict) else {}

    run_idea = stage in ("idea", "all") or (
        stage == "auto"
        and not script_path.exists()
        and not audio_has_artifacts
        and not visual_path.exists()
        and idea_path.exists()
    )
    run_script = stage in ("script", "all") or (stage == "auto" and script_path.exists())
    run_audio = stage in ("audio", "all") or (stage == "auto" and audio_has_artifacts)
    run_visual = stage in ("visual", "all") or (stage == "auto" and visual_path.exists())

    if run_idea and idea_path.exists():
        checked_any = True
        check_idea(root, target, channel, ch_cfg, failures, warnings)
    elif stage == "idea" and not idea_path.exists():
        failures.append(f"IDEA_FILE_NOT_FOUND {idea_path}")
        checked_any = True

    if run_script and script_path.exists():
        checked_any = True
        full_txt = script_path.read_text(encoding="utf-8")
        if "\u2014" in full_txt:
            failures.append("SCRIPT_FORBIDDEN_CHAR em dash U+2014")
        if "\u26d4" in full_txt:
            failures.append("SCRIPT_FORBIDDEN_CHAR no-entry sign U+26D4")
        tts = extract_tts_section(full_txt)
        words = re.findall(r"\S+", tts)
        wmin, wmax = (350, 520)
        if isinstance(vspec, dict) and isinstance(vspec.get("wordCountRange"), list) and len(vspec["wordCountRange"]) == 2:
            wmin, wmax = int(vspec["wordCountRange"][0]), int(vspec["wordCountRange"][1])
        print(f"SCRIPT_WORDS={len(words)} RANGE=[{wmin},{wmax}]")
        if len(words) < wmin or len(words) > wmax:
            failures.append(f"SCRIPT_WORD_COUNT {len(words)} outside [{wmin},{wmax}]")

        hook = first_sentence(tts)
        hook_words = len(re.findall(r"\S+", hook))
        hook_max = int(vspec.get("hookMaxWords", 19)) if isinstance(vspec, dict) else 19
        print(f"HOOK_WORDS={hook_words} MAX={hook_max}")
        if hook_words > hook_max:
            failures.append(f"HOOK_TOO_LONG {hook_words} > {hook_max}")

        low_tts = tts.lower()
        cta_pats = ch_cfg.get("forbiddenCtaPatterns")
        if isinstance(cta_pats, list):
            for pat in cta_pats:
                if isinstance(pat, str) and re.search(pat, low_tts):
                    failures.append(f"FORBIDDEN_CTA matched /{pat}/")
        topics = ch_cfg.get("forbiddenTopics")
        if isinstance(topics, list):
            for kw in topics:
                if isinstance(kw, str) and kw.lower() in low_tts:
                    failures.append(f"FORBIDDEN_TOPIC '{kw}'")
        closing = str(ch_cfg.get("closingLine", "")).strip()
        if closing:
            key_tail = closing.replace('"', "").replace("'", "").lower()[:28]
            if key_tail not in low_tts.replace('"', "").replace("'", ""):
                warnings.append("CLOSING_LINE_NOT_EXACT")
        script_rounds = count_markdown_review_rounds(full_txt)
        print(f"SCRIPT_REVIEW_ROUNDS={script_rounds}")
        if script_rounds < 2:
            failures.append(f"SCRIPT_MIN_2_REVIEWS_REQUIRED found={script_rounds}")
    elif stage == "script" and not script_path.exists():
        failures.append(f"SCRIPT_FILE_NOT_FOUND {script_path}")
        checked_any = True

    if run_audio and (audio_dir.is_dir() or stage == "audio"):
        checked_any = True
        check_audio(root, target, ch_cfg, failures, warnings)

    if run_visual and visual_path.exists():
        checked_any = True
        raw_json = visual_path.read_text(encoding="utf-8")
        parse_ok = False
        try:
            data = json.loads(raw_json)
            parse_ok = True
        except ValueError as exc:
            failures.append(f"VISUAL_INVALID_JSON {exc}")
            data = {}
        if parse_ok and isinstance(data, dict):
            ref_scan_blob = json.dumps(
                {k: v for k, v in data.items() if k != "selfReviewLog"},
                ensure_ascii=False,
            )
        else:
            ref_scan_blob = raw_json
        if "13_REFERENCE" in ref_scan_blob:
            failures.append("VISUAL_FORBIDDEN_REF contains 13_REFERENCE path")
        smin, smax = (5, 8)
        shmin, shmax = (30, 50)
        if isinstance(vspec, dict):
            if isinstance(vspec.get("sceneSetsRange"), list) and len(vspec["sceneSetsRange"]) == 2:
                smin, smax = int(vspec["sceneSetsRange"][0]), int(vspec["sceneSetsRange"][1])
            if isinstance(vspec.get("targetShotsRange"), list) and len(vspec["targetShotsRange"]) == 2:
                shmin, shmax = int(vspec["targetShotsRange"][0]), int(vspec["targetShotsRange"][1])
        sets = data.get("sceneSets") if isinstance(data, dict) else None
        shots = data.get("shots") if isinstance(data, dict) else None
        if isinstance(sets, list):
            print(f"SCENE_SETS={len(sets)} RANGE=[{smin},{smax}]")
            if not (smin <= len(sets) <= smax):
                failures.append(f"SCENE_SETS_OUT_OF_RANGE {len(sets)}")
        else:
            failures.append("VISUAL_MISSING_SCENE_SETS")
        if isinstance(shots, list):
            print(f"SHOTS={len(shots)} RANGE=[{shmin},{shmax}]")
            if not (shmin <= len(shots) <= shmax):
                failures.append(f"SHOTS_OUT_OF_RANGE {len(shots)}")
            for s in shots:
                if isinstance(s, dict) and "startSec" in s and "endSec" in s:
                    dur = float(s["endSec"]) - float(s["startSec"])
                    if dur <= 0 or dur > 8:
                        failures.append(f"SHOT_BAD_DURATION {s.get('shotId','?')}={dur:.2f}s")
                    elif dur < 2.5 or dur > 5.5:
                        warnings.append(f"SHOT_DURATION_SOFT_WARN {s.get('shotId','?')}={dur:.2f}s")
        else:
            failures.append("VISUAL_MISSING_SHOTS")
        visual_rounds = count_visual_review_rounds(data)
        print(f"VISUAL_REVIEW_ROUNDS={visual_rounds}")
        if visual_rounds < 2:
            failures.append(f"VISUAL_MIN_2_REVIEWS_REQUIRED found={visual_rounds}")
    elif stage == "visual" and not visual_path.exists():
        failures.append(f"VISUAL_FILE_NOT_FOUND {visual_path}")
        checked_any = True

    if not checked_any:
        print(f"CHECK_NO_FILES {target}")
        return 1
    for w in warnings:
        print(f"WARN {w}")
    for f in failures:
        print(f"FAIL {f}")
    if failures:
        print(f"CHECK_FAIL {target} errors={len(failures)} warnings={len(warnings)}")
        return 1
    print(f"CHECK_PASS {target} warnings={len(warnings)}")
    return 0


def cmd_init(target_dir: str, name: str, channels_csv: str, register: bool) -> int:
    root = pathlib.Path(target_dir).expanduser().resolve()
    channels = [c.strip() for c in channels_csv.split(",") if c.strip()] or ["channel_a", "channel_b"]

    dirs = [
        "00_BLUEPRINT/plans",
        "00_BLUEPRINT/channels",
        "00_BLUEPRINT/prompts",
        "01_IDEA/Idea_List",
        "02_SCRIPT/Script_List",
        "03_AUDIO/Audio_List",
        "04_VISUAL/Visual_List",
        "05_STORYBOARD/Storyboard_List",
        "06_RENDER/Render_List",
        "07_VIDEO/Video_List",
        "08_PUBLISH/Publish_List",
        "09_COMMENTS/Comment_Raw",
        "10_ASSETS/3d_models",
        "10_ASSETS/audio",
        "10_ASSETS/brand",
        "11_DEBT/Short_Debt_List",
        "12_FOOTAGE/warehouse",
        "12_FOOTAGE/events",
        "12_FOOTAGE/archive",
        "12_FOOTAGE/by_idea",
        "13_REFERENCE/inbox",
        "13_REFERENCE/channels",
        "13_REFERENCE/docs",
        "13_REFERENCE/visual_refs",
    ]
    for d in dirs:
        p = root / d
        p.mkdir(parents=True, exist_ok=True)
        gk = p / ".gitkeep"
        if not gk.exists():
            gk.write_text("", encoding="utf-8")

    table_templates = {
        "01_IDEA/Idea_Draft.md": "# Idea_Draft: Ý tưởng chờ duyệt (Bước 1)\n\n| Mã Idea | Tệp | Kênh (theo Backbone) | Nguồn | Đang cầm | Ghi chú |\n| :--- | :--- | :--- | :--- | :--- | :--- |\n",
        "01_IDEA/Idea_Pass.md": "# Idea_Pass: Ý tưởng đã duyệt (Sẵn sàng sang Bước 2)\n\n| Mã Idea | Tệp | Kênh (theo Backbone) | Ngày Pass | Đang cầm | Ghi chú |\n| :--- | :--- | :--- | :--- | :--- | :--- |\n",
        "01_IDEA/Idea_Done.md": "# Idea_Done: Nhật ký ý tưởng đã chuyển thành kịch bản\n\n| Mã Idea | Tệp | Kênh | Ngày Done | Kịch bản tương ứng | Ghi chú |\n| :--- | :--- | :--- | :--- | :--- | :--- |\n",
        "01_IDEA/Idea_Cancel.md": "# Idea_Cancel: Ý tưởng đã huỷ\n\n| Mã Idea | Tệp | Kênh | Ngày huỷ | Lý do |\n| :--- | :--- | :--- | :--- | :--- |\n",
        "02_SCRIPT/Script_Draft.md": "# Script_Draft: Kịch bản nháp chờ duyệt (Bước 2)\n\n| Mã tập | Tệp | Kênh | Số từ TTS | Đang cầm | Ghi chú |\n| :--- | :--- | :--- | :--- | :--- | :--- |\n",
        "02_SCRIPT/Script_Pass.md": "# Script_Pass: Kịch bản đã duyệt (Sẵn sàng sang Bước 3)\n\n| Mã tập | Tệp | Kênh | Ngày Pass | Đang cầm | Ghi chú |\n| :--- | :--- | :--- | :--- | :--- | :--- |\n",
        "02_SCRIPT/Script_Done.md": "# Script_Done: Nhật ký kịch bản đã tạo Audio\n\n| Mã tập | Tệp | Kênh | Ngày Done | Audio tương ứng | Ghi chú |\n| :--- | :--- | :--- | :--- | :--- | :--- |\n",
        "03_AUDIO/Audio_Draft.md": "# Audio_Draft: Audio nháp chờ nghe duyệt (Bước 3)\n\n| Mã tập | Thư mục | Kênh | Thời lượng (s) | Hash TTS | Đang cầm | Ghi chú |\n| :--- | :--- | :--- | :--- | :--- | :--- | :--- |\n",
        "03_AUDIO/Audio_Pass.md": "# Audio_Pass: Audio đã duyệt (Sẵn sàng sang Bước 4)\n\n| Mã tập | Thư mục | Kênh | Thời lượng (s) | Ngày Pass | Đang cầm | Ghi chú |\n| :--- | :--- | :--- | :--- | :--- | :--- | :--- |\n",
        "03_AUDIO/Audio_Done.md": "# Audio_Done: Nhật ký audio đã chuyển chia hình\n\n| Mã tập | Thư mục | Kênh | Thời lượng (s) | Ngày Done | Ghi chú |\n| :--- | :--- | :--- | :--- | :--- | :--- |\n",
        "04_VISUAL/Visual_Draft.md": "# Visual_Draft: Chia hình nháp chờ duyệt (Bước 4)\n\n| Mã tập | Tệp | Kênh | Số Set / Shot | Đang cầm | Ghi chú |\n| :--- | :--- | :--- | :--- | :--- | :--- |\n",
        "04_VISUAL/Visual_Pass.md": "# Visual_Pass: Chia hình đã duyệt (Sẵn sàng sang Bước 5)\n\n| Mã tập | Tệp | Kênh | Số Set / Shot | Ngày Pass | Đang cầm | Ghi chú |\n| :--- | :--- | :--- | :--- | :--- | :--- |\n",
        "04_VISUAL/Visual_Wait.md": "# Visual_Wait: Tập chờ bổ sung tài nguyên\n\n| Mã tập | Tệp | Kênh | Tài nguyên đang thiếu | Ngày vào Wait | Ghi chú |\n| :--- | :--- | :--- | :--- | :--- | :--- |\n",
        "04_VISUAL/Visual_Done.md": "# Visual_Done: Nhật ký chia hình đã chụp Storyboard\n\n| Mã tập | Tệp | Kênh | Số Set / Shot | Ngày Done | Ghi chú |\n| :--- | :--- | :--- | :--- | :--- | :--- |\n",
        "05_STORYBOARD/Storyboard_Draft.md": "# Storyboard_Draft: Storyboard chờ duyệt (Bước 5)\n\n| Mã tập | Thư mục | Kênh | Số ảnh still | Đang cầm | Ghi chú |\n| :--- | :--- | :--- | :--- | :--- | :--- |\n",
        "05_STORYBOARD/Storyboard_Pass.md": "# Storyboard_Pass: Storyboard đã duyệt (Sẵn sàng Bước 6)\n\n| Mã tập | Thư mục | Kênh | Ngày Pass | Đang cầm | Ghi chú |\n| :--- | :--- | :--- | :--- | :--- | :--- |\n",
        "05_STORYBOARD/Storyboard_Done.md": "# Storyboard_Done: Nhật ký Storyboard đã render\n\n| Mã tập | Thư mục | Kênh | Ngày Done | Ghi chú |\n| :--- | :--- | :--- | :--- | :--- |\n",
        "06_RENDER/Render_Done.md": "# Render_Done: Nhật ký render tự động (Bước 6)\n\n| Mã tập | Thư mục | Kênh | Thời gian render | Kết quả QC | Ngày Done |\n| :--- | :--- | :--- | :--- | :--- | :--- |\n",
        "07_VIDEO/Video_Draft.md": "# Video_Draft: Video nháp chờ duyệt (Bước 7)\n\n| Mã tập / Gói | Loại | Thư mục | Kênh | Tệp video | Thumbnail (16:9) | Đang cầm | Ghi chú |\n| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |\n",
        "07_VIDEO/Video_Pass.md": "# Video_Pass: Video đã duyệt (Sẵn sàng Bước 8)\n\n| Mã tập / Gói | Loại | Thư mục | Kênh | Ngày Pass | Đang cầm | Ghi chú |\n| :--- | :--- | :--- | :--- | :--- | :--- | :--- |\n",
        "07_VIDEO/Video_Done.md": "# Video_Done: Nhật ký video đã đăng\n\n| Mã tập / Gói | Loại | Thư mục | Kênh | Ngày Done | Ghi chú |\n| :--- | :--- | :--- | :--- | :--- | :--- |\n",
        "08_PUBLISH/Publish_Queue.md": "# Publish_Queue: Hàng đợi hẹn giờ đăng (Bước 8)\n\n| Mã tập / Gói | Loại | Kênh | Lịch đăng (GMT+7) | Nền tảng | Trạng thái | Tệp metadata | Ghi chú |\n| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |\n",
        "08_PUBLISH/Publish_Done.md": "# Publish_Done: Nhật ký đã đăng đa nền tảng (Bước 8)\n\n| Mã tập / Gói | Loại | Tệp metadata | Kênh | Ngày đăng | YouTube | Facebook | Instagram | TikTok | Threads | Ghi chú |\n| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |\n",
        "09_COMMENTS/Comment_Draft.md": "# Comment_Draft: Đề xuất chủ đề mới từ comment (Bước 9 & 10)\n\n| STT | Kênh | Câu hỏi gợi ý | Mã file đề xuất | Cụm 3D | Số comment / Nguồn | Ghi chú |\n| :--- | :--- | :--- | :--- | :--- | :--- | :--- |\n",
        "09_COMMENTS/Comment_Done.md": "# Comment_Done: Nhật ký đề xuất đã xử lý\n\n| Ngày xử lý | Kênh | Đề xuất | Trạng thái | Mã Idea tạo ra |\n| :--- | :--- | :--- | :--- | :--- |\n",
        "11_DEBT/Short_Debt_Index.md": "# Short_Debt_Index: Sổ nợ & bàn giao phiên dở\n\n| Timecode | Vai | Mã tập / Việc | Tệp nợ | Trạng thái | Phiên giữ | Ghi chú |\n| :--- | :--- | :--- | :--- | :--- | :--- | :--- |\n",
        "12_FOOTAGE/catalog.json": '{\n  "schemaVersion": 1,\n  "licenseRule": "copyright-clean-only",\n  "items": []\n}\n',
        "10_ASSETS/3d_models/catalog.json": '{\n  "schemaVersion": 1,\n  "assets": []\n}\n',
        "10_ASSETS/audio/library.json": '{\n  "schemaVersion": 1,\n  "sfx": [],\n  "bgm": []\n}\n',
        "00_BLUEPRINT/Master_Blueprint.md": f"# Master Blueprint: {name}\n\n> Điền mục tiêu kênh, giọng điệu, quy tắc thương hiệu và lịch đăng của dự án tại đây.\n",
        "CLAUDE.md": "@AGENTS.md\n",
    }
    for rel, content in table_templates.items():
        fp = root / rel
        if not fp.exists():
            atomic_write(fp, content)

    for ch in channels:
        bb = root / f"01_IDEA/Backbone_{ch}.md"
        if not bb.exists():
            atomic_write(bb, f"# Backbone_{ch}: Kho chủ đề xương sống kênh `{ch}`\n\n| STT | Giai đoạn | Làn | Mã Idea | Tệp | Câu hỏi |\n| :--- | :--- | :--- | :--- | :--- | :--- |\n")
        cfg = root / f"00_BLUEPRINT/channels/{ch}.json"
        if not cfg.exists():
            sample = {
                "schemaVersion": 1,
                "channelId": ch,
                "displayName": ch,
                "closingLine": "",
                "forbiddenTopics": [],
                "forbiddenCtaPatterns": [],
                "videoSpec": {
                    "durationSecRange": [120, 180],
                    "wordCountRange": [350, 520],
                    "hookMaxWords": 19,
                    "sceneSetsRange": [5, 8],
                    "targetShotsRange": [30, 50],
                },
            }
            atomic_write(cfg, json.dumps(sample, ensure_ascii=False, indent=2) + "\n")

    agents_tmpl = PLUGIN_ROOT / "templates/AGENTS.md"
    if agents_tmpl.exists() and not (root / "AGENTS.md").exists():
        atomic_write(root / "AGENTS.md", agents_tmpl.read_text(encoding="utf-8"))

    gi_tmpl = PLUGIN_ROOT / "templates/gitignore.template"
    if gi_tmpl.exists() and not (root / ".gitignore").exists():
        atomic_write(root / ".gitignore", gi_tmpl.read_text(encoding="utf-8"))

    if register:
        home = pathlib.Path.home()
        for rel in (".claude/creatorflow-projects.json", ".gemini/creatorflow-projects.json"):
            reg_path = home / rel
            data = load_json_map(reg_path)
            data[name] = str(root)
            atomic_write(reg_path, json.dumps(data, ensure_ascii=False, indent=2) + "\n")

    print(f"INIT_OK {root} CHANNELS={','.join(channels)} REGISTERED={1 if register else 0}")
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="CreatorFlow 5-role content workflow CLI")
    parser.add_argument("--root", default=None, help="Explicit path to content workspace root")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_init = sub.add_parser("init", help="Scaffold a new 14-folder content workspace")
    p_init.add_argument("target_dir")
    p_init.add_argument("--name", required=True)
    p_init.add_argument("--channels", default="channel_a,channel_b")
    p_init.add_argument("--register", action="store_true")

    sub.add_parser("show", help="Show active roles in Active-Role.md")
    sub.add_parser("scan", help="Scan waiting queues and debts, recommend next role")

    p_start = sub.add_parser("start", help="Claim a role and record in Active-Role.md")
    p_start.add_argument("--role", required=True)
    p_start.add_argument("--session", required=True)
    p_start.add_argument("--task", default="")
    p_start.add_argument("--debt", default=None)

    p_note = sub.add_parser("note", help="Update active role task text")
    p_note.add_argument("code")
    p_note.add_argument("ts")
    p_note.add_argument("task")

    p_off = sub.add_parser("off", help="Leave role and release all holds")
    p_off.add_argument("code")
    p_off.add_argument("ts")

    p_held = sub.add_parser("held", help="List all rows held by role code")
    p_held.add_argument("code")

    p_ctx = sub.add_parser("ctx", help="Measure token context usage for a session ID")
    p_ctx.add_argument("session_id")
    p_ctx.add_argument("--limit", type=int, default=500000)
    p_ctx.add_argument("--log-file", default=None)

    p_check = sub.add_parser("check", help="Run automated QC checks on idea, script, audio, and visual JSON")
    p_check.add_argument("episode_id")
    p_check.add_argument("--channel", default=None)
    p_check.add_argument("--stage", choices=["auto", "idea", "script", "audio", "visual", "all"], default="auto")

    p_index = sub.add_parser("index", help="Manage Draft/Pass/Done/Queue index tables")
    idx_sub = p_index.add_subparsers(dest="idx_cmd", required=True)

    pi_list = idx_sub.add_parser("list")
    pi_list.add_argument("name")
    pi_list.add_argument("--free", action="store_true")

    pi_hold = idx_sub.add_parser("hold")
    pi_hold.add_argument("name")
    pi_hold.add_argument("item_id")
    pi_hold.add_argument("code")

    pi_rel = idx_sub.add_parser("release")
    pi_rel.add_argument("name")
    pi_rel.add_argument("item_id")

    pi_desc = idx_sub.add_parser("desc")
    pi_desc.add_argument("name")
    pi_desc.add_argument("item_id")
    pi_desc.add_argument("--value", required=True)

    pi_add = idx_sub.add_parser("add")
    pi_add.add_argument("name")
    pi_add.add_argument("--set", dest="sets", action="append", default=[])

    pi_move = idx_sub.add_parser("move")
    pi_move.add_argument("item_id")
    pi_move.add_argument("from_name")
    pi_move.add_argument("to_name")
    pi_move.add_argument("--set", dest="sets", action="append", default=[])
    pi_move.add_argument("--keep-source", action="store_true")

    idx_sub.add_parser("due", help="Check due Publish_Queue slots and Visual_Wait items")

    p_debt = sub.add_parser("debt", help="Manage short-term debt files in 11_DEBT/")
    debt_sub = p_debt.add_subparsers(dest="debt_cmd", required=True)

    pd_list = debt_sub.add_parser("list")
    pd_list.add_argument("--role", default=None)

    pd_write = debt_sub.add_parser("write")
    pd_write.add_argument("--role", required=True)
    pd_write.add_argument("--code", required=True)
    pd_write.add_argument("--slug", required=True)
    pd_write.add_argument("--task", required=True)
    pd_write.add_argument("--session", required=True)
    pd_write.add_argument("--body", required=True)

    pd_take = debt_sub.add_parser("take")
    pd_take.add_argument("filename")
    pd_take.add_argument("--session", required=True)

    pd_ret = debt_sub.add_parser("return")
    pd_ret.add_argument("filename")

    pd_close = debt_sub.add_parser("close")
    pd_close.add_argument("filename")

    return parser


def main(argv: Optional[List[str]] = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    try:
        if args.cmd == "init":
            return cmd_init(args.target_dir, args.name, args.channels, args.register)
        if args.cmd == "ctx":
            return cmd_ctx(args.session_id, args.limit, args.log_file)

        root = resolve_project_root(args.root)
        if args.cmd == "show":
            return cmd_show(root)
        if args.cmd == "scan":
            return cmd_scan(root)
        if args.cmd == "start":
            return cmd_start(root, args.role, args.session, args.task, args.debt)
        if args.cmd == "note":
            return cmd_note(root, args.code, args.ts, args.task)
        if args.cmd == "off":
            return cmd_off(root, args.code, args.ts)
        if args.cmd == "held":
            return cmd_held(root, args.code)
        if args.cmd == "check":
            return cmd_check(root, args.episode_id, args.channel, args.stage)
        if args.cmd == "index":
            if args.idx_cmd == "list":
                return cmd_index_list(root, args.name, args.free)
            if args.idx_cmd == "hold":
                return cmd_index_hold(root, args.name, args.item_id, args.code)
            if args.idx_cmd == "release":
                return cmd_index_release(root, args.name, args.item_id)
            if args.idx_cmd == "desc":
                return cmd_index_desc(root, args.name, args.item_id, args.value)
            if args.idx_cmd == "add":
                return cmd_index_add(root, args.name, args.sets)
            if args.idx_cmd == "move":
                return cmd_index_move(root, args.item_id, args.from_name, args.to_name, args.sets, args.keep_source)
            if args.idx_cmd == "due":
                return cmd_index_due(root)
        if args.cmd == "debt":
            if args.debt_cmd == "list":
                return cmd_debt_list(root, args.role)
            if args.debt_cmd == "write":
                return cmd_debt_write(root, args.role, args.code, args.slug, args.task, args.session, pathlib.Path(args.body))
            if args.debt_cmd == "take":
                return cmd_debt_take(root, args.filename, args.session)
            if args.debt_cmd == "return":
                return cmd_debt_return(root, args.filename)
            if args.debt_cmd == "close":
                return cmd_debt_close(root, args.filename)
    except ValueError as exc:
        print(str(exc))
        return 1
    return 1


if __name__ == "__main__":
    sys.exit(main())
