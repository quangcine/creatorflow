#!/usr/bin/env python3
"""
Sync and convert https://github.com/quangcine/creatorflow (Claude Code plugin)
into a native Antigravity (Gemini) plugin at ~/.gemini/config/plugins/creatorflow.
"""

from __future__ import annotations

import json
import os
import re
import shutil
import subprocess

REPO_URL = os.environ.get("CREATORFLOW_REPO", "https://github.com/quangcine/creatorflow.git")
BRANCH = os.environ.get("CREATORFLOW_BRANCH", "main")
HOME = os.path.expanduser("~")
CACHE_DIR = os.path.join(HOME, ".gemini", "cache", "creatorflow-upstream")
DST = os.path.join(HOME, ".gemini", "config", "plugins", "creatorflow")


def adapt_text(txt: str) -> str:
    txt = txt.replace("${CLAUDE_PLUGIN_ROOT}", DST)
    txt = txt.replace("$CLAUDE_PLUGIN_ROOT", DST)
    txt = txt.replace("AskUserQuestion", "ask_question")
    txt = txt.replace("~/.claude/creatorflow-projects.json", "~/.gemini/creatorflow-projects.json")
    txt = re.sub(r"`Read`", "`read_file`", txt)
    txt = re.sub(r"`Edit`", "`edit_file`", txt)
    txt = re.sub(r"`Write`", "`write_file`", txt)
    txt = re.sub(r"`Bash`", "`run_command`", txt)
    txt = txt.replace("\u2014", " - ")
    txt = txt.replace("\u26d4", "khong ")
    return txt


def fetch_upstream() -> tuple[str, str]:
    os.makedirs(os.path.dirname(CACHE_DIR), exist_ok=True)
    if os.path.isdir(os.path.join(CACHE_DIR, ".git")):
        subprocess.check_call(["git", "-C", CACHE_DIR, "fetch", "origin", BRANCH, "--depth", "5"], stdout=subprocess.DEVNULL)
        subprocess.check_call(["git", "-C", CACHE_DIR, "reset", "--hard", f"origin/{BRANCH}"], stdout=subprocess.DEVNULL)
    else:
        if os.path.exists(CACHE_DIR):
            shutil.rmtree(CACHE_DIR)
        subprocess.check_call(["git", "clone", "--depth", "5", "-b", BRANCH, REPO_URL, CACHE_DIR], stdout=subprocess.DEVNULL)
    commit = subprocess.check_output(["git", "-C", CACHE_DIR, "rev-parse", "--short", "HEAD"], text=True).strip()
    meta_path = os.path.join(CACHE_DIR, ".claude-plugin", "plugin.json")
    version = "0.1.0"
    if os.path.exists(meta_path):
        with open(meta_path, encoding="utf-8") as handle:
            version = json.load(handle).get("version", version)
    return version, commit


def copy_tree_adapted(src_dir: str, dst_dir: str) -> None:
    for root, _, files in os.walk(src_dir):
        rel_root = os.path.relpath(root, src_dir)
        out_root = os.path.join(dst_dir, rel_root) if rel_root != "." else dst_dir
        os.makedirs(out_root, exist_ok=True)
        for fn in sorted(files):
            sp = os.path.join(root, fn)
            dp = os.path.join(out_root, fn)
            if fn.endswith((".md", ".template")):
                with open(sp, encoding="utf-8") as f:
                    content = adapt_text(f.read())
                with open(dp, "w", encoding="utf-8") as f:
                    f.write(content)
            else:
                shutil.copy2(sp, dp)
                if fn.endswith(".py"):
                    os.chmod(dp, 0o755)


def main() -> None:
    old_ver = "(chưa cài)"
    pj_path = os.path.join(DST, "plugin.json")
    if os.path.exists(pj_path):
        with open(pj_path, encoding="utf-8") as f:
            old_ver = json.load(f).get("version", old_ver)

    version, commit = fetch_upstream()
    if os.path.exists(DST):
        shutil.rmtree(DST)
    os.makedirs(DST, exist_ok=True)

    for fn in ("plugin.json", "README.md", "CHANGELOG.md", "LICENSE"):
        sp = os.path.join(CACHE_DIR, fn)
        if os.path.exists(sp):
            shutil.copy2(sp, os.path.join(DST, fn))

    for sub in ("rulebook", "scripts", "templates", "skills"):
        sp = os.path.join(CACHE_DIR, sub)
        if os.path.isdir(sp):
            copy_tree_adapted(sp, os.path.join(DST, sub))

    bad = []
    for root, _, files in os.walk(DST):
        for fn in files:
            if fn.endswith((".md", ".json", ".template")):
                p = os.path.join(root, fn)
                with open(p, encoding="utf-8", errors="ignore") as f:
                    txt = f.read()
                if "\u2014" in txt or "\u26d4" in txt:
                    bad.append(p)

    print(f"SYNC_OK {old_ver} -> {version} (commit {commit})")
    print(f"Skills: {len(os.listdir(os.path.join(DST, 'skills')))}")
    print(f"Forbidden char violations: {bad}")


if __name__ == "__main__":
    main()
