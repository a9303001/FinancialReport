#!/usr/bin/env python3
"""github Skill 輔助工具：selftest（含行數上限與鏡像檢查）、preflight、lesson、sync。

只用 Python 標準函式庫，Windows／macOS／Linux／雲端皆可執行。
"""
from __future__ import annotations

import argparse
import filecmp
import re
import shutil
import subprocess
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

HERE = Path(__file__).resolve()
SKILL_DIR = HERE.parent.parent                 # .../.claude/skills/github
REPO_ROOT = SKILL_DIR.parent.parent.parent     # repo root
MASTER_DIR = REPO_ROOT / ".claude" / "skills" / "github"
MIRROR_DIR = REPO_ROOT / ".agents" / "skills" / "github"
IGNORE_NAMES = {".env", "__pycache__", ".DS_Store"}  # 與 docs_check.py 的 SKIP 一致

MAX_TOTAL_LINES = 1000
MAX_FILE_LINES = 800  # 單檔上限，與 docs_check.py 一致（Gemini 單次讀檔只回 800 行）
SECTIONS = {
    "push": "## A. Push 與網路／代理失敗",
    "pull": "## B. Pull／Merge 與檔案保護",
    "auth": "## C. 認證與權限",
    "branch": "## D. 分支與 PR 合併",
    "workflow": "## E. GitHub Actions 自動化",
}
# .env 與 .env.local 這類變體；.env.example 是範本，可以進 git
ENV_PATHSPEC = [":(glob)**/.env", ":(glob)**/.env.*", ":(exclude,glob)**/.env.example"]
PROTECTED_FILES = ("Invest/checkSheet.xlsx",)


def taipei_ym() -> str:
    tz = timezone(timedelta(hours=8))
    return datetime.now(tz).strftime("%Y-%m")


def line_count(path: Path) -> int:
    if not path.exists():
        return 0
    return len(path.read_text(encoding="utf-8").splitlines())


def sync_mirror() -> list[str]:
    actions: list[str] = []
    if not MASTER_DIR.exists():
        raise FileNotFoundError(f"找不到主目錄：{MASTER_DIR}")
    MIRROR_DIR.mkdir(parents=True, exist_ok=True)
    # 複製所有檔案（排除 IGNORE_NAMES）
    src_files: set[Path] = set()
    for p in MASTER_DIR.rglob("*"):
        if any(part in IGNORE_NAMES for part in p.parts):
            continue
        rel = p.relative_to(MASTER_DIR)
        dst = MIRROR_DIR / rel
        if p.is_dir():
            dst.mkdir(parents=True, exist_ok=True)
        else:
            src_files.add(rel)
            dst.parent.mkdir(parents=True, exist_ok=True)
            if not dst.exists() or not filecmp.cmp(p, dst, shallow=False):
                shutil.copy2(p, dst)
                actions.append(f"sync -> .agents/skills/github/{rel.as_posix()}")
    # 刪除鏡像多餘檔
    for p in sorted(MIRROR_DIR.rglob("*"), reverse=True):
        if any(part in IGNORE_NAMES for part in p.parts):
            continue
        rel = p.relative_to(MIRROR_DIR)
        if p.is_file() and rel not in src_files:
            p.unlink()
            actions.append(f"remove extra -> .agents/skills/github/{rel.as_posix()}")
        elif p.is_dir() and not any(p.iterdir()):
            p.rmdir()
    return actions


def check_mirror_equal() -> list[str]:
    errs: list[str] = []
    if not MIRROR_DIR.exists():
        return [f"鏡像目錄不存在：{MIRROR_DIR}"]

    def collect(root: Path) -> dict[str, Path]:
        out: dict[str, Path] = {}
        for p in root.rglob("*"):
            if any(part in IGNORE_NAMES for part in p.parts) or p.is_dir():
                continue
            out[p.relative_to(root).as_posix()] = p
        return out

    m_map = collect(MASTER_DIR)
    a_map = collect(MIRROR_DIR)
    for k in sorted(set(m_map) | set(a_map)):
        if k not in a_map:
            errs.append(f"鏡像缺少：{k}")
        elif k not in m_map:
            errs.append(f"鏡像多出：{k}")
        elif not filecmp.cmp(m_map[k], a_map[k], shallow=False):
            errs.append(f"內容不一致：{k}")
    return errs


def upsert_lesson(lines: list[str], hdr: str, key: str, entry: str) -> tuple[list[str], bool]:
    """在 hdr 區塊新增一條經驗；同 key 就整條換掉（含縮排的子條列與續行）。回傳 (新內容, 是否覆寫)。"""
    lines = list(lines)
    start = lines.index(hdr)
    end = next((i for i in range(start + 1, len(lines)) if lines[i].startswith("## ")), len(lines))
    key_pat = re.compile(rf"^- \[\d{{4}}-\d{{2}}\] \*\*{re.escape(key)}\*\*：")
    for i in range(start + 1, end):
        if key_pat.match(lines[i]):
            j = i + 1
            while j < end and lines[j].startswith((" ", "\t")):
                j += 1
            lines[i:j] = [entry]
            return lines, True
    while end > start + 1 and not lines[end - 1].strip():
        end -= 1
    lines.insert(end, entry)
    return lines, False


def check_upsert() -> list[str]:
    old = ["## A", "", "- [2026-01] **k**：舊", "  - 舊子條列", "- [2026-01] **z**：留", "", "## B", "- x"]
    new, hit = upsert_lesson(old, "## A", "k", "- [2026-02] **k**：新")
    bad = []
    if not hit or new != ["## A", "", "- [2026-02] **k**：新", "- [2026-01] **z**：留", "", "## B", "- x"]:
        bad.append(f"lesson 覆寫多行條目沒有整條換掉：{new}")
    new, hit = upsert_lesson(old, "## A", "n", "- n")
    if hit or new[5] != "- n" or new[6] != "":
        bad.append(f"lesson 新增條目位置不對：{new}")
    new, hit = upsert_lesson(["## A", "", "## B"], "## A", "n", "- n")
    if hit or new.index("- n") > new.index("## B"):
        bad.append(f"lesson 寫進空的節時位置不對：{new}")
    return bad


def cmd_selftest(_: argparse.Namespace) -> int:
    fails: list[str] = check_upsert()
    skill_md = MASTER_DIR / "SKILL.md"
    lessons_md = MASTER_DIR / "references" / "lessons.md"

    if not skill_md.exists():
        fails.append("缺少 SKILL.md")
    if not lessons_md.exists():
        fails.append("缺少 references/lessons.md")

    s_lines = line_count(skill_md)
    l_lines = line_count(lessons_md)
    total_lines = s_lines + l_lines

    for name, n in (("SKILL.md", s_lines), ("lessons.md", l_lines)):
        if n > MAX_FILE_LINES:
            fails.append(f"{name} 超過單檔上限：{n} > {MAX_FILE_LINES} 行")
    if total_lines > MAX_TOTAL_LINES:
        fails.append(
            f"Skill 總行數（SKILL.md + lessons.md）超過上限：{total_lines} > {MAX_TOTAL_LINES} 行；請先合併／精簡舊條目"
        )

    if skill_md.exists():
        txt = skill_md.read_text(encoding="utf-8")
        if not re.match(r"^---\nname:\s*github\ndescription:\s*.+\n---", txt):
            fails.append("SKILL.md YAML frontmatter 缺少 name: github 或 description")

    if lessons_md.exists():
        ltxt = lessons_md.read_text(encoding="utf-8")
        for sec, hdr in SECTIONS.items():
            if hdr not in ltxt:
                fails.append(f"lessons.md 缺少區塊標題：{hdr}（section={sec}）")

    mirror_errs = check_mirror_equal()
    fails.extend(mirror_errs)

    if fails:
        for i, msg in enumerate(fails, 1):
            print(f"FAIL #{i}: {msg}")
        return 1

    print(
        f"selftest: OK (SKILL.md={s_lines} 行, lessons.md={l_lines} 行, "
        f"合計={total_lines}/{MAX_TOTAL_LINES} 行, 鏡像一致)"
    )
    return 0


def cmd_sync(_: argparse.Namespace) -> int:
    actions = sync_mirror()
    if actions:
        for a in actions:
            print(a)
    else:
        print("sync: 鏡像已完全一致，無須更新。")
    return 0


def cmd_lesson(args: argparse.Namespace) -> int:
    lessons_md = MASTER_DIR / "references" / "lessons.md"
    skill_md = MASTER_DIR / "SKILL.md"
    hdr = SECTIONS[args.section]
    key = args.key.strip()
    text = " ".join(args.text.strip().splitlines())
    if not key or not text:
        print("ERROR: --key 與 --text 不可為空", file=sys.stderr)
        return 1

    entry = f"- [{taipei_ym()}] **{key}**：{text}"
    lines = lessons_md.read_text(encoding="utf-8").splitlines()
    if hdr not in lines:
        print(f"ERROR: lessons.md 找不到標題 {hdr}", file=sys.stderr)
        return 1
    lines, replaced = upsert_lesson(lines, hdr, key, entry)

    new_total = line_count(skill_md) + len(lines)
    if new_total > MAX_TOTAL_LINES or len(lines) > MAX_FILE_LINES:
        print(
            f"ERROR: 寫入後 lessons.md 將有 {len(lines)} 行（上限 {MAX_FILE_LINES}）、合計 {new_total} 行"
            f"（上限 {MAX_TOTAL_LINES}），已中止；請先精簡或合併舊條目。",
            file=sys.stderr,
        )
        return 1

    with lessons_md.open("w", encoding="utf-8", newline="\n") as f:  # Windows 預設會寫成 CRLF，整份檔都變成差異
        f.write("\n".join(lines) + "\n")
    sync_mirror()
    action = "更新既有條目" if replaced else "新增條目"
    print(f"lesson: {action} [{args.section}] **{key}**（總行數 {new_total}/{MAX_TOTAL_LINES}，已同步 .agents）")
    return 0


def run_git(cmd: list[str]) -> tuple[int, str]:
    p = subprocess.run(
        ["git", "-c", "core.quotepath=off", *cmd], cwd=REPO_ROOT, text=True, capture_output=True, encoding="utf-8", errors="replace"
    )
    return p.returncode, (p.stdout + p.stderr).strip()


def cmd_preflight(_: argparse.Namespace) -> int:
    rc, branch = run_git(["rev-parse", "--abbrev-ref", "HEAD"])
    _, status = run_git(["status", "--short"])
    _, fetch_spec = run_git(["config", "--get-all", "remote.origin.fetch"])
    _, tracked_env = run_git(["ls-files", *ENV_PATHSPEC])

    warns: list[str] = []
    if rc != 0:
        print(f"ERROR: 非 git 儲存庫（{branch}）")
        return 1

    print(f"branch: {branch}")
    if branch != "master":
        print("（工作分支：雲端的正常狀態，推送後開 PR；要直推請先切回 master）")

    if fetch_spec and "+refs/heads/*:" not in fetch_spec:
        print(f"refspec: {fetch_spec} (單分支追蹤：盤點遠端分支請改用 gh api 或 git ls-remote)")

    if tracked_env:
        warns.append(f"發現被 git 追蹤的 .env：{tracked_env}")

    for line in status.splitlines():
        for prot in PROTECTED_FILES:
            if prot in line:
                warns.append(f"警戒：唯讀檔案出現在 git status：{line}")

    if status:
        print("status:\n" + status)
    else:
        print("status: clean")

    if warns:
        for w in warns:
            print(f"[WARN] {w}")
        return 1
    print("preflight: OK")
    return 0


def main() -> int:
    for s in (sys.stdout, sys.stderr):  # Windows 輸出導到檔案時預設不是 UTF-8，中文會中斷
        if hasattr(s, "reconfigure"):
            s.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description="github Skill 輔助工具")
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("selftest", help="檢查行數上限（單檔 ≤800、合計 ≤1000）、frontmatter、區塊與 .agents 鏡像")
    sub.add_parser("sync", help="將 .claude/skills/github 鏡像同步到 .agents/skills/github")
    sub.add_parser("preflight", help="只讀檢查分支、status、refspec 與受保護檔案狀態")

    p_les = sub.add_parser("lesson", help="新增或覆寫一條經驗並同步 .agents 鏡像")
    p_les.add_argument("--section", required=True, choices=list(SECTIONS))
    p_les.add_argument("--key", required=True)
    p_les.add_argument("--text", required=True)

    args = ap.parse_args()
    handlers = {
        "selftest": cmd_selftest,
        "sync": cmd_sync,
        "preflight": cmd_preflight,
        "lesson": cmd_lesson,
    }
    return handlers[args.cmd](args)


if __name__ == "__main__":
    raise SystemExit(main())
