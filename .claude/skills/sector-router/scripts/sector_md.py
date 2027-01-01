#!/usr/bin/env python3
"""sector.md 驗證與查詢工具（sector-router §3.4）。

用法（在 repo 根目錄或任何位置執行皆可）：
  python3 .claude/skills/sector-router/scripts/sector_md.py check [資料夾 ...]
  python3 .claude/skills/sector-router/scripts/sector_md.py list [--skill sector-reits]
  python3 .claude/skills/sector-router/scripts/sector_md.py missing
  python3 .claude/skills/sector-router/scripts/sector_md.py selftest

資料夾可寫 `UHS`、`History/1878大東建托` 或絕對路徑；check 不帶參數＝掃全部。
只用標準函式庫（不需 PyYAML），front matter 依 sector-router §3.2 的固定格式解析；全檔只有 front matter、≤ 20 行。
結束碼：全部通過 0；有錯誤 1；參數錯誤 2。
"""
from __future__ import annotations

import argparse
import re
import sys
import tempfile
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]          # <repo>/.claude/skills/sector-router/scripts/
SKILLS_DIR = Path(__file__).resolve().parents[2]    # <repo>/.claude/skills（或 .agents/skills）
FILENAME = "sector.md"

# 與 ArrangePublicOpinionMd、Routines_Move2History 的排除清單一致
EXCLUDE_DIRS = {".git", ".github", ".claude", ".agents", "Log", "Prompt", "StkScreenerResult",
                "HkReitScreenerResult", "JpReitScreenerResult", "discard", "History", "Analysis", "Invest", "IndexChart"}
SPECIAL_CODES = {"financial-holding", "reit", "property-developer", "holding-company",
                 "captive-finance", "conglomerate", "no-exact-fit"}
MAX_LINES = 20        # 全檔行數上限（只給 AI 辨識公司與產業，不寫正文）
MAX_LINE_CHARS = 120  # 單行字數上限，避免把長段落擠進一行來躲行數限制
META_KEYS = {"company_folder", "business", "updated", "basis_period", "special"}
SECTOR_KEYS = {"skill", "role", "share", "scope"}
DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")


def valid_date(s: str) -> bool:
    """格式為 yyyy-MM-dd 且真的有這一天（擋 2026-13-45）。"""
    if not DATE_RE.match(s):
        return False
    try:
        date.fromisoformat(s)
    except ValueError:
        return False
    return True


def taipei_today() -> date:
    return datetime.now(timezone(timedelta(hours=8))).date()


def is_company_dir(p: Path) -> bool:
    n = p.name
    return (p.is_dir() and n not in EXCLUDE_DIRS and not n.startswith(".")
            and not n.endswith("ScreenerResult") and not n.endswith("_state"))


def all_company_dirs() -> list[Path]:
    dirs = [p for p in sorted(ROOT.iterdir()) if is_company_dir(p)]
    hist = ROOT / "History"
    if hist.is_dir():
        dirs += [p for p in sorted(hist.iterdir()) if is_company_dir(p)]
    return dirs


def resolve(arg: str) -> Path:
    p = Path(arg)
    if not p.is_absolute():
        p = ROOT / p
    return p.parent if p.name == FILENAME else p


def valid_skills() -> set[str]:
    return {p.name for p in SKILLS_DIR.iterdir()
            if p.is_dir() and p.name.startswith("sector-") and p.name != "sector-router"}


def put(d: dict, key: str, val: str) -> None:
    """同一欄位出現兩次就擋下：*.md 用 merge=union，合併後會留下兩個 updated，讀檔時只剩後面那個。"""
    if key in d:
        raise ValueError(f"欄位重複：{key}（多半是 merge 留下兩個版本，只留較新的）")
    d[key] = val


def parse(text: str) -> tuple[dict, list[dict], str]:
    """回傳 (純量欄位, sectors 清單, 正文)。格式錯誤時拋 ValueError。"""
    m = re.match(r"^---\n(.*?)\n---[ \t]*(?:\n(.*))?$", text.replace("\r\n", "\n"), re.S)
    if not m:
        raise ValueError("缺少 front matter（檔案開頭要是 --- … ---）")
    head, body = m.group(1), m.group(2) or ""      # 檔尾沒有換行也接受
    meta: dict = {}
    sectors: list[dict] = []
    in_sectors = False
    for raw in head.split("\n"):
        if not raw.strip():
            continue
        if re.match(r"^\S", raw):                       # 頂層 key
            key, _, val = raw.partition(":")
            key, val = key.strip(), val.strip()
            in_sectors = key == "sectors"
            put(meta, key, val)
            continue
        if not in_sectors:
            raise ValueError(f"無法解析的縮排行：{raw!r}")
        item = re.match(r"^\s*-\s+(\w+):\s*(.*)$", raw)
        if item:
            sectors.append({item.group(1): item.group(2).strip()})
            continue
        kv = re.match(r"^\s+(\w+):\s*(.*)$", raw)
        if kv and sectors:
            put(sectors[-1], kv.group(1), kv.group(2).strip())
        else:
            raise ValueError(f"sectors 內無法解析的行：{raw!r}")
    meta.pop("sectors", None)
    return meta, sectors, body


def check_one(folder: Path, skills: set[str]) -> list[str]:
    f = folder / FILENAME
    if not folder.is_dir():
        return [f"資料夾不存在：{folder}（名稱照 index.md §4.1；封存公司寫 History/<資料夾>）"]
    if not f.is_file():
        return [f"找不到 {FILENAME}（依 sector-router §3.2 建立）"]
    errs: list[str] = []
    try:
        text = f.read_text(encoding="utf-8")
        meta, sectors, body = parse(text)
    except (ValueError, UnicodeDecodeError) as e:
        return [str(e)]
    lines = text.splitlines()
    if len(lines) > MAX_LINES:
        errs.append(f"全檔 {len(lines)} 行，超過上限 {MAX_LINES} 行")
    for i, line in enumerate(lines, 1):
        if len(line) > MAX_LINE_CHARS:
            errs.append(f"第 {i} 行 {len(line)} 字，超過單行上限 {MAX_LINE_CHARS} 字")
    unknown = sorted((set(meta) - META_KEYS) | {k for s in sectors for k in s if k not in SECTOR_KEYS})
    if unknown:
        errs.append(f"不可有其他欄位：{unknown}（可用欄位見 sector-router §3.3）")
    if any(not line.strip() for line in text.rstrip().splitlines()):
        errs.append("不可有空行")
    if body.strip():
        errs.append("front matter 之後不可有正文（sector.md 只給 AI 讀，說明寫進 AnalysisResult.md）")
    if meta.get("company_folder") != folder.name:
        errs.append(f"company_folder={meta.get('company_folder')!r} 與資料夾名 {folder.name!r} 不一致")
    if not valid_date(meta.get("updated", "")):
        errs.append("updated 必須是存在的日期，格式 yyyy-MM-dd")
    elif date.fromisoformat(meta["updated"]) > taipei_today():
        errs.append(f"updated={meta['updated']} 晚於台北今天 {taipei_today()}（判定當日日期，不可填未來）")
    for key in ("business", "basis_period"):
        if not meta.get(key):
            errs.append(f"{key} 不可空白")
    special = meta.get("special", "")
    if not re.match(r"^\[.*\]$", special):
        errs.append("special 必須是清單格式，例如 [] 或 [reit]")
    else:
        codes = [c.strip() for c in special[1:-1].split(",") if c.strip()]
        bad = [c for c in codes if c not in SPECIAL_CODES]
        if bad:
            errs.append(f"special 未知代碼：{bad}（可用：{sorted(SPECIAL_CODES)}）")
    if not 1 <= len(sectors) <= 3:
        errs.append(f"sectors 必須 1–3 筆，目前 {len(sectors)} 筆")
    names = [s.get("skill", "") for s in sectors]
    if len(set(names)) != len(names):
        errs.append("sectors 內同一 skill 重複")
    for i, s in enumerate(sectors, 1):
        for k in ("skill", "role", "share", "scope"):
            if not s.get(k):
                errs.append(f"sectors 第 {i} 筆缺 {k}")
        if s.get("skill") and s["skill"] not in skills:
            errs.append(f"sectors 第 {i} 筆 skill={s['skill']!r} 不存在於 {SKILLS_DIR}")
        if s.get("role") and s["role"] not in ("primary", "secondary"):
            errs.append(f"sectors 第 {i} 筆 role 必須是 primary 或 secondary")
    n_primary = sum(1 for s in sectors if s.get("role") == "primary")
    if not 1 <= n_primary <= 2:
        errs.append(f"primary 必須 1–2 筆，目前 {n_primary} 筆")
    return errs


def cmd_check(args) -> int:
    skills = valid_skills()
    targets = [resolve(a) for a in args.folders] if args.folders else \
        [d for d in all_company_dirs() if (d / FILENAME).is_file()]
    if not targets:
        print("沒有任何 sector.md 可檢查。")
        return 0
    failed = 0
    for d in targets:
        rel = d.relative_to(ROOT) if d.is_relative_to(ROOT) else d
        errs = check_one(d, skills)
        if errs:
            failed += 1
            print(f"❌ {rel}")
            for e in errs:
                print(f"   - {e}")
        else:
            print(f"✅ {rel}")
    print(f"\n檢查 {len(targets)} 個，失敗 {failed} 個。")
    return 1 if failed else 0


def cmd_list(args) -> int:
    if args.skill and args.skill not in valid_skills():
        print(f"沒有 {args.skill!r} 這個 Skill。可用：{'、'.join(sorted(valid_skills()))}", file=sys.stderr)
        return 2
    rows = 0
    for d in all_company_dirs():
        f = d / FILENAME
        if not f.is_file():
            continue
        try:
            meta, sectors, _ = parse(f.read_text(encoding="utf-8"))
        except (ValueError, UnicodeDecodeError) as e:
            print(f"{d.relative_to(ROOT)}：解析失敗（{e}）")
            continue
        if args.skill and args.skill not in [s.get("skill") for s in sectors]:
            continue
        desc = "、".join(f"{s.get('skill')}({s.get('role')})" for s in sectors)
        print(f"{d.relative_to(ROOT)}：{desc}｜updated {meta.get('updated', '?')}")
        rows += 1
    print(f"\n共 {rows} 筆。")
    return 0


def cmd_missing(_args) -> int:
    miss = [d for d in all_company_dirs() if not (d / FILENAME).is_file()]
    for d in miss:
        print(d.relative_to(ROOT))
    print(f"\n缺 sector.md：{len(miss)} 個資料夾。")
    return 0


def cmd_selftest(_args) -> int:
    good = """---
company_folder: 9999範例
business: 範例公司（台股 9999）：汽車零組件
updated: 2026-01-01
basis_period: FY2025 年報
special: []
sectors:
  - skill: sector-autos
    role: primary
    share: 營業利益 82.0%
    scope: 全部
---
"""
    sector = good[good.index("  - skill"):good.rindex("---")]
    three = good.replace(sector, sector + sector.replace("autos", "banks").replace("primary", "secondary")
                         + sector.replace("autos", "software").replace("primary", "secondary"))
    cases = [  # (名稱, 內容, 預期錯誤含的字；None＝應通過)
        ("正確格式", good, None),
        ("不存在的日期", good.replace("2026-01-01", "2026-13-45"), "updated"),
        ("日期格式錯", good.replace("2026-01-01", "2026/12/01"), "updated"),
        ("未來日期", good.replace("2026-01-01", "9999-01-01"), "晚於台北今天"),
        ("Skill 不存在", good.replace("sector-autos", "sector-nope"), "不存在於"),
        ("未知 special", good.replace("special: []", "special: [foo]"), "special 未知代碼"),
        ("沒有 primary", good.replace("role: primary", "role: secondary"), "primary 必須 1–2 筆"),
        ("3 個產業剛好 20 行", three, None),
        ("超過 20 行", three.replace("special: []", "special: []\nnote: x"), "超過上限 20 行"),
        ("單行過長", good.replace("全部", "全" * 121), "超過單行上限"),
        ("有正文", good + "\n- **主產業**：`sector-autos`\n", "不可有正文"),
        ("缺 business", good.replace("business: ", "note: "), "business 不可空白"),
        ("缺 front matter", "# 標題\n", "front matter"),
        ("檔尾沒有換行", good.rstrip("\n"), None),
        ("多餘欄位", good.replace("special: []", "special: []\nnote: x"), "不可有其他欄位"),
        ("sectors 內多餘欄位", good.replace("    scope: 全部", "    scope: 全部\n    note: x"), "不可有其他欄位"),
        ("merge 留下兩個 updated", good.replace("special: []", "updated: 2025-12-01\nspecial: []"), "欄位重複：updated"),
        ("sectors 內欄位重複", good.replace("    scope: 全部", "    scope: 全部\n    role: secondary"), "欄位重複：role"),
        ("有空行", good.replace("special: []", "special: []\n"), "不可有空行"),
    ]
    failed = 0
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp) / "9999範例"
        folder.mkdir()
        for name, text, want in cases:
            (folder / FILENAME).write_text(text, encoding="utf-8")
            errs = check_one(folder, valid_skills())
            ok = not errs if want is None else any(want in e for e in errs)
            failed += not ok
            print(f"{'PASS' if ok else 'FAIL'} {name}" + ("" if ok else f"：{errs}"))
    print(f"\nselftest {len(cases) - failed}/{len(cases)}")
    return 1 if failed else 0


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("check", help="驗證 sector.md")
    c.add_argument("folders", nargs="*")
    c.set_defaults(func=cmd_check)
    l = sub.add_parser("list", help="列出已判定的公司")
    l.add_argument("--skill")
    l.set_defaults(func=cmd_list)
    m = sub.add_parser("missing", help="列出缺 sector.md 的資料夾")
    m.set_defaults(func=cmd_missing)
    t = sub.add_parser("selftest", help="用內建案例測試 check 的規則（不讀寫 repo）")
    t.set_defaults(func=cmd_selftest)
    for stream in (sys.stdout, sys.stderr):        # 要在 parse_args 之前，--help 與錯誤訊息也是中文
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8")
    args = ap.parse_args()
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
