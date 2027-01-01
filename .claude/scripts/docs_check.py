#!/usr/bin/env python3
"""docs_check.py — 文件與 Skill 重寫的檢查工具（Routines_RewriteDocs.md 使用；只用標準函式庫）。

  python3 .claude/scripts/docs_check.py check               # 平行跑全部自我檢查＋文件規則，約 10 秒
  python3 .claude/scripts/docs_check.py sync [--prune]      # .claude/ → .agents/ 全樹鏡像
  python3 .claude/scripts/docs_check.py lost --base <ref>   # 和改前版本比對，列出不見的章節、指令、網址、數字
  python3 .claude/scripts/docs_check.py long [--max 200]    # 列出過長的行（一行塞多件事）
  python3 .claude/scripts/docs_check.py unused              # 列出 references／經驗庫裡疑似沒在用的公司與網站
  python3 .claude/scripts/docs_check.py selftest

結束碼：0 通過；1 有 FAIL；2 參數或環境錯誤。lost、long、unused 只列清單供人判斷，一律結束碼 0。
"""
from __future__ import annotations

import argparse
import filecmp
import importlib.util
import json
import os
import posixpath
import re
import shutil
import subprocess
import sys
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from datetime import date
from pathlib import Path
from urllib.parse import unquote

REPO = Path(__file__).resolve().parents[2]
SRC, DST = REPO / ".claude", REPO / ".agents"
# settings.local.json 是每台電腦自己的授權紀錄，不進 git，也不鏡像
SKIP = {"__pycache__", ".env", ".DS_Store", "worktrees", "settings.local.json"}
MAX_LINES, MAX_DESC = 800, 1024
# Antigravity 單次讀檔最多 800 行或 46,080 bytes；規則檔與預載的 SKILL.md 本文超過 24,000 bytes 會從尾端截掉
MAX_BYTES, MAX_RULE_BYTES = 46_080, 24_000
FRONT = re.compile(r"\A---\n.*?\n---\n", re.S)

K = ".claude/skills"
SELF_CHECKS = [  # (名稱, 指令)
    ("docs_check selftest", [".claude/scripts/docs_check.py", "selftest"]),
    ("collectStk selfcheck", [f"{K}/collectStk/scripts/selfcheck.py"]),
    ("collectStk selfcheck selftest", [f"{K}/collectStk/scripts/selfcheck.py", "selftest"]),
    ("stateAnalysis selftest", [f"{K}/stateAnalysis/scripts/state_analysis_tools.py", "selftest"]),
    ("stateAnalysis chart selftest", [f"{K}/stateAnalysis/scripts/real_house_price_chart.py", "--selftest"]),
    ("sector_md check", [f"{K}/sector-router/scripts/sector_md.py", "check"]),
    ("sector_md selftest", [f"{K}/sector-router/scripts/sector_md.py", "selftest"]),
    ("ArrangePublicOpinionMd selftest",
     [f"{K}/ArrangePublicOpinionMd/scripts/arrange_public_opinion.py", "--selftest"]),
    ("InvestFolder selftest", [f"{K}/InvestFolder/scripts/invest_folder.py", "selftest"]),
    ("InvestFolder check", [f"{K}/InvestFolder/scripts/invest_folder.py", "check"]),
    ("github selftest", [f"{K}/github/scripts/github_ops.py", "selftest"]),
    ("StockAnalysis check_result selftest", [f"{K}/StockAnalysis/scripts/check_result.py", "selftest"]),
    ("collectState selftest", [f"{K}/collectState/scripts/state_tools.py", "selftest"]),
    ("collectStk inventory selftest", [f"{K}/collectStk/scripts/inventory.py", "selftest"]),
    ("collectStk check_md selftest", [f"{K}/collectStk/scripts/check_md.py", "selftest"]),
    ("Convert2md selftest", [f"{K}/Convert2md/scripts/verify_and_report.py", "selftest"]),
]


# ------------------------------------------------------------------ 共用
def read(p: Path) -> str:
    return p.read_text(encoding="utf-8")


def docs() -> list[Path]:
    """範圍內的文件：根目錄 .md、llms.txt、.claude/skills 的 .md。"""
    return sorted(REPO.glob("*.md")) + [REPO / "llms.txt"] + sorted((SRC / "skills").rglob("*.md"))


def unfenced(text: str) -> str:
    return re.sub(r"^(`{3,})[^\n]*\n.*?^\1\s*$", "", text, flags=re.M | re.S)


def tree(root: Path) -> dict[str, Path]:
    return {p.relative_to(root).as_posix(): p for p in root.rglob("*")
            if p.is_file() and not SKIP & set(p.relative_to(root).parts) and p.suffix != ".pyc"}


def mirror_diff() -> tuple[list[str], list[str]]:
    """回傳（.claude 有、.agents 缺或不同；.agents 多出來）。"""
    a, b = tree(SRC), tree(DST)
    return (sorted(n for n in a if n not in b or not filecmp.cmp(a[n], b[n], shallow=False)),
            sorted(set(b) - set(a)))


# ------------------------------------------------------------------ check
def frontmatter_errors(name: str, text: str) -> list[str]:
    m = re.match(r"---\n(.*?)\n---\n", text, re.S)
    if not m:
        return ["沒有 frontmatter"]
    out = []
    n = re.search(r"^name:\s*(.+)$", m.group(1), re.M)
    d = re.search(r"^description:\s*(.+)$", m.group(1), re.M)
    if not n or n.group(1).strip() != name:
        out.append("name 與資料夾名稱不同")
    if not d:
        out.append("缺 description")
    elif len(d.group(1)) > MAX_DESC:
        out.append(f"description {len(d.group(1))} 字元 > {MAX_DESC}")
    return out


def size_errors(rel: str, text: str) -> list[str]:
    n, size = text.count("\n") + (not text.endswith("\n")), len(text.encode("utf-8"))
    limit = MAX_RULE_BYTES if rel == "AGENTS.md" else MAX_BYTES
    out = [f"{rel}：{n} 行 > {MAX_LINES}"] if n > MAX_LINES else []
    out += [f"{rel}：{size} bytes > {limit}"] if size > limit else []
    if rel.endswith("/SKILL.md") and (body := len(FRONT.sub("", text).encode("utf-8"))) > MAX_RULE_BYTES:
        out.append(f"{rel}：本文 {body} bytes > {MAX_RULE_BYTES}（把少用的細節搬到 references/）")
    return out


def section_ids(text: str) -> set[str]:
    """標題的編號，加上 `- **§6.2 …` 這種「細節搬到 references/」的指引條列。

    有「## 二、…」這種中文章的檔（AGENTS.md），另外收「二4.3」，因為不同章的小節會重號。
    """
    out, chapter = set(), ""
    for line in unfenced(text).split("\n"):
        if m := re.match(r"## ([一二三四五六七八九十]+)、", line):
            chapter = m.group(1)
            out.add(chapter)
        elif m := re.match(r"(?:#{1,6}\s+§?|\s*- \*\*§)([A-Z]?\d+(?:\.\d+)*)", line):
            out |= {m.group(1), chapter + m.group(1)}
    return out


# `檔名` §N、`檔名` §N、§M（連續列出的每一個都查）、`AGENTS.md` 二 §N、`AGENTS.md`「二、個股分析規則」§N
REF = re.compile(r"`([\w./-]+)`(?: Skill)?\s*(?:「?([一二三四五六七八九十]+)(?:、[^」§`]*」)?[、\s]*)?"
                 r"(§\s?[A-Z]?\d+(?:\.\d+)*(?:[、～~]\s?§\s?[A-Z]?\d+(?:\.\d+)*)*)")


def ref_errors(rel: str, text: str, sections: dict[str, set[str]]) -> list[str]:
    """「`檔名` §N」指到的章節要存在；拆檔或改號後最容易失效。檔名可寫 Skill 名、相對路徑或根目錄 .md。"""
    out, folder = [], rel.rpartition("/")[0]
    skill = "/".join(rel.split("/")[:3]) if rel.startswith(K + "/") else ""
    for i, line in enumerate(text.split("\n"), 1):
        for name, chapter, secs in REF.findall(line):
            tries = [name, f"{K}/{name}", f"{K}/{name}/SKILL.md", f"{skill}/{name}", posixpath.normpath(f"{folder}/{name}")]
            target = next((t for t in tries if t in sections), None)
            for sec in re.findall(r"[A-Z]?\d+(?:\.\d+)*", secs) if target else []:
                if chapter + sec not in sections[target]:
                    out.append(f"{rel}:{i}：{target} 沒有 {chapter}§{sec}")
    return out


def duplicate_headings(text: str) -> list[str]:
    """同一檔出現兩個相同的「有編號標題」：多半是 *.md merge=union 把兩個版本都留下。"""
    heads = re.findall(r"^(#{1,4}\s+§?(?:\d+[.\s]|\d+(?:\.\d+)+\s|[〇一二三四五六七八九十]+、).*)$", unfenced(text), re.M)
    return [h for h, n in Counter(heads).items() if n > 1]


def duplicate_bullets(text: str) -> list[str]:
    """緊鄰兩條同一個粗體標籤的條列：兩邊改了同一條的數字時，merge=union 會兩條都留下，重複標題抓不到。"""
    labels = [m.group(1) if (m := re.match(r"(\s*- \*\*[^*]+\*\*)", x)) else "" for x in unfenced(text).split("\n")]
    return [a.strip() for a, b in zip(labels, labels[1:]) if a and a == b]


def rotation(name: str, text: str) -> list[tuple[int, str]]:
    if name == "Routines_collectStk.md":
        return [(int(d), f) for d, f in re.findall(r"^\| (\d+) \|[^|]*\|[^|]*\| `([^`]+)` \|", text, re.M)]
    if name == "index.md":
        part = text.split("### 4.1", 1)[-1].split("\n### ", 1)[0]
        return [(int(d), f) for d, f in re.findall(r"^\| (\d+) \| `([^`]+)` \|", part, re.M)]
    day, out = 0, []
    for line in text.split("\n"):  # Routines_StockAnalysis.md
        if m := re.match(r"### 執行日期 (\d+)", line):
            day = int(m.group(1))
        elif day and (m := re.match(r"- `COMPANY_FOLDER`：`?([^`\s（(]+)", line)):
            out.append((day, m.group(1)))
    return out


COUNTS = [  # (檔, 樣式, 各組數字代表什麼)；公司搬到 History/ 後這些數字最容易忘記改
    ("index.md", r"active_companies: (\d+)\narchived_companies: (\d+)", "AH"),
    ("index.md", r"(\d+) active and (\d+) archived", "AH"),
    ("index.md", r"active_folders:\s+(\d+).*\narchived_folders:\s*(\d+)", "AH"),
    ("index.md", r"現役公司資料夾 \| (\d+) 個.*\n\| 封存公司資料夾 \| (\d+) 個", "AH"),
    ("index.md", r"(\d+) 間現役公司（另 (\d+) 間封存）", "AH"),
    ("README.md", r"(\d+) 間公司（(\d+) 現役＋(\d+) 封存）", "TAH"),
    ("README.md", r"現役追蹤\*\*：(\d+) 間公司（根目錄），其中 (\d+) 間在輪替表上", "AR"),
    ("README.md", r"封存資料\*\*：(\d+) 間", "H"),
    ("llms.txt", r"(\d+) active and (\d+) archived", "AH"),
    ("llms.txt", r"all (\d+) companies", "T"),
]


def company_dirs() -> tuple[set[str], set[str]]:
    """（根目錄, History/）的公司資料夾；哪些不算公司沿用 sector_md.py 的規則，避免再多一份清單。"""
    spec = importlib.util.spec_from_file_location("sector_md", SRC / "skills/sector-router/scripts/sector_md.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return ({p.name for p in REPO.iterdir() if mod.is_company_dir(p)},
            {p.name for p in (REPO / "History").iterdir() if p.is_dir()})


def index_errors(text: dict[str, str], active: set[str], archived: set[str], rotated: int,
                 exists=lambda f: (REPO / f).exists()) -> list[str]:
    """公司數、index.md §9 的清單與網址，都要和實際資料夾相同。"""
    want = {"A": len(active), "H": len(archived), "T": len(active) + len(archived), "R": rotated}
    out = []
    for name, pat, keys in COUNTS:
        m = re.search(pat, text[name])
        if not m:
            out.append(f"{name}：找不到公司數「{pat}」（改了寫法就同步改 docs_check.py 的 COUNTS）")
        elif [int(x) for x in m.groups()] != [want[k] for k in keys]:
            out.append(f"{name}：「{m.group(0).splitlines()[0]}」應為 {[want[k] for k in keys]}")
    rows = re.findall(r"^- `([^`]+)` → .*?(https://\S+)$", text["index.md"], re.M)
    real = active | {f"History/{n}" for n in archived}
    out += [f"index.md §9 與實際資料夾不同：{n}" for n in sorted({f for f, _ in rows} ^ real)]
    for folder, url in rows:
        path = re.sub(r"^.*?FinancialReport/(?:master|contents)/|\?ref=master$", "", unquote(url))
        if path.removesuffix("/AnalysisResult.md") != folder or (folder in real and not exists(path)):
            out.append(f"index.md §9：{folder} 的網址指到 {path}")
    return out


def folder_errors(text: dict[str, str], folders: set[str]) -> list[str]:
    """根目錄的非公司資料夾都要寫進 README 與 index；新增資料夾時最容易漏，AI 就不知道它存在。"""
    return [f"{name}：沒有說明資料夾 {f}/" for name, t in text.items() for f in sorted(folders)
            if f"{f}/" not in t and not (f.endswith("_state") and "<cc>_state/" in t)]


def rule_file_errors(tracked: list[str]) -> list[str]:
    """有 CLAUDE.md 時 Claude Code 就不讀 AGENTS.md；有 GEMINI.md 時 Gemini 會把規則載入兩次。"""
    return [f"{f}：不可建立，共通規則只放 AGENTS.md" for f in tracked
            if f.rpartition("/")[2] in ("CLAUDE.md", "CLAUDE.local.md", "GEMINI.md")]


def config_errors(text: dict[str, str], tracked: list[str], exists=lambda f: (REPO / f).exists()) -> list[str]:
    """設定檔：JSON 合法、MCP 兩份相同且引用的檔存在、權限規則有效不重複、個人設定沒進 git。"""
    out, data = [], {}
    for name, raw in text.items():
        try:
            data[name] = json.loads(raw)
        except ValueError as e:
            out.append(f"{name}：JSON 錯誤 {e}")
    mcp = data.get(".mcp.json", {})
    if len({json.dumps(data[n], sort_keys=True) for n in (".mcp.json", ".claude/mcp_config.json") if n in data}) > 1:
        out.append(".claude/mcp_config.json 與 .mcp.json 不同（以 .mcp.json 為準）")
    for server, conf in mcp.get("mcpServers", {}).items():
        for v in [*conf.get("args", []), *conf.get("env", {}).values()]:
            if v.startswith(".claude/") and not exists(v):
                out.append(f".mcp.json：{server} 引用的 {v} 不存在")
    rules = data.get(".claude/settings.json", {}).get("permissions", {}).get("allow", [])
    for r in rules:  # Claude Code 會略過這種規則：allow 的 * 只能放在 mcp__<server>__ 之後
        if "*" in r.split("(")[0] and not re.match(r"mcp__[^*]+__", r):
            out.append(f".claude/settings.json：allow 規則 {r} 無效")
    same = Counter(re.sub(r"\(\*\)$|__\*$", "", r) for r in rules)
    out += [f".claude/settings.json：allow 規則 {r} 重複" for r, n in same.items() if n > 1]
    return out + [f"{f}：個人設定不可進 git" for f in tracked if f.endswith("settings.local.json")]


def run_check(item: tuple[str, list[str]]) -> tuple[str, int, str]:
    name, args = item
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1", PYTHONIOENCODING="utf-8")
    try:
        r = subprocess.run([sys.executable, *args], cwd=REPO, env=env, capture_output=True,
                           text=True, encoding="utf-8", errors="replace", timeout=180)
    except subprocess.TimeoutExpired:
        return name, 1, "逾時 180 秒"
    lines = [x for x in (r.stdout + r.stderr).splitlines() if x.strip()]
    bad = [x.strip() for x in lines if re.match(r"\s*(FAIL|ERROR|WARN\s+W\d|❌)", x)]
    return name, r.returncode, "；".join(bad[:6]) if r.returncode or bad else (lines[-1].strip()[:120] if lines else "")


def cmd_check(_: argparse.Namespace) -> int:
    diff, extra = mirror_diff()  # .agents/ 整個不見時，每個檔都會列為不同
    fails = [f"鏡像不同：{n}" for n in diff] + [f".agents 多出：{n}" for n in extra]
    texts = {p.relative_to(REPO).as_posix(): read(p) for p in docs()}
    sections = {rel: section_ids(text) for rel, text in texts.items() if rel.endswith(".md")}
    for rel, text in texts.items():
        p = REPO / rel
        fails += size_errors(rel, text) + ref_errors(rel, text, sections)
        fails += [f"{rel}：重複標題「{h}」" for h in duplicate_headings(text)]
        fails += [f"{rel}：緊鄰兩條相同標籤「{b}」" for b in duplicate_bullets(text)]
        if re.search(r"^(<{7} |>{7} |={7}$)", text, re.M):
            fails.append(f"{rel}：殘留 merge 衝突標記")
        if p.name == "SKILL.md":
            fails += [f"{rel}：{e}" for e in frontmatter_errors(p.parent.name, text)]
    conf = {n: read(REPO / n) for n in (".mcp.json", ".claude/mcp_config.json", ".claude/settings.json")}
    ls = subprocess.run(["git", "-C", str(REPO), "-c", "core.quotepath=off", "ls-files"],
                        capture_output=True, text=True, encoding="utf-8")
    tracked = ls.stdout.split("\n")
    fails += config_errors(conf, tracked) + rule_file_errors(tracked)
    tables = {n: rotation(n, read(REPO / n))
              for n in ("Routines_collectStk.md", "Routines_StockAnalysis.md", "index.md")}
    base = tables["Routines_collectStk.md"]
    if not base:
        fails.append("Routines_collectStk.md 解析不到輪替表")
    fails += [f"{n} 輪替表與 Routines_collectStk.md 不同：{sorted(set(t) ^ set(base))[:6] or '順序不同'}"
              for n, t in tables.items() if t != base]
    active, archived = company_dirs()
    fails += index_errors({n: texts[n] for n in ("index.md", "README.md", "llms.txt")},
                          active, archived, len({f for _, f in base}))
    top = {t.split("/")[0] for t in tracked if "/" in t and not t.startswith(".")}
    fails += folder_errors({n: texts[n] for n in ("index.md", "README.md")}, top - active)
    with ThreadPoolExecutor(len(SELF_CHECKS)) as ex:
        for name, rc, msg in ex.map(run_check, SELF_CHECKS):
            print(f"{'PASS' if rc == 0 else 'FAIL'}  {name}（rc={rc}）{msg}")
            if rc:
                fails.append(f"{name} 失敗")
    for x in fails:
        print("FAIL ", x)
    print(f"[docs_check] {len(docs())} 份文件、輪替表 {len(base)} 間；{len(fails)} 個 FAIL")
    return 1 if fails else 0


# ------------------------------------------------------------------ sync
def cmd_sync(a: argparse.Namespace) -> int:
    diff, extra = mirror_diff()
    src = tree(SRC)
    for n in diff:
        (DST / n).parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src[n], DST / n)
        print("COPIED", n)
    for n in extra:
        if a.prune:
            (DST / n).unlink()
            print("PRUNED", n)
        else:
            print("EXTRA ", n, "（.claude 沒有；確認內容後加 --prune 刪除）")
    left = mirror_diff()
    print(f"[sync] 複製 {len(diff)}、剩餘差異 {len(left[0]) + len(left[1])}")
    return 1 if left[0] or left[1] else 0


# ------------------------------------------------------------------ lost
def facts(text: str) -> dict[str, Counter]:
    """文件裡「不能默默消失」的東西。"""
    plain = re.sub(r"https?://\S+", " ", text)
    return {
        "章節": Counter(re.findall(r"^#{1,6}\s+(§?[A-Z]?\d*(?:\.\d+)*[A-Z]?)[.、\s]", unfenced(text), re.M)),
        "程式碼": Counter(c.strip() for c in re.findall(r"`([^`\n]+)`", text)),
        "網址": Counter(re.findall(r"https?://[^\s`）)」|]+", text)),
        "數字": Counter(re.findall(r"(?<![\w.])\d[\d,]*(?:\.\d+)?%?(?![\w])", plain)),
        "驗證標記": Counter(re.findall(r"\[(?:20\d\d-\d\d|未驗證)[^\]]*\]", text)),
        "引用": Counter(re.findall(r"§\s?[A-Z]?\d+(?:\.\d+)*", text)),
    }


def lost(old: str, new: str) -> dict[str, list[str]]:
    a, b = facts(old), facts(new)
    out = {}
    for kind in a:
        if kind in ("驗證標記", "章節"):  # 次數變少也算
            gone = [f"{k or '（無編號）'}×{n - b[kind][k]}" for k, n in a[kind].items() if b[kind][k] < n and k]
        else:  # 換個位置或格式仍在文中就不算遺失
            gone = [k for k in a[kind] if k not in b[kind] and k not in new]
        if gone:
            out[kind] = gone
    return out


def cmd_lost(a: argparse.Namespace) -> int:
    files = [Path(f).resolve() for f in a.files]
    if not files:  # 整份刪掉的文件也要列出來
        r = subprocess.run(["git", "-C", str(REPO), "-c", "core.quotepath=off", "ls-tree", "-r", "--name-only", a.base,
                            "--", ".claude/skills"], capture_output=True, text=True, encoding="utf-8")
        files = sorted({*docs(), *(REPO / n for n in r.stdout.splitlines() if n.endswith(".md"))})
    total = 0
    for p in files:
        rel = p.relative_to(REPO).as_posix()
        r = subprocess.run(["git", "-C", str(REPO), "show", f"{a.base}:{rel}"], capture_output=True)
        if r.returncode:
            print(f"== {rel}：{a.base} 沒有這個檔（新檔）")
            continue
        old, new = r.stdout.decode("utf-8"), read(p) if p.exists() else ""
        if old == new:
            continue
        gone = lost(old, new)
        total += sum(map(len, gone.values()))
        o, n = old.count("\n"), new.count("\n")
        print(f"== {rel}：{o} → {n} 行" + ("" if gone else "，沒有遺失"))
        for kind, items in gone.items():
            print(f"   {kind}（{len(items)}）：" + "｜".join(items[:a.limit]))
    print(f"[lost] 共 {total} 項；逐項確認是「合併／刪過時」還是「漏掉」，漏掉就補回")
    return 0


# ------------------------------------------------------------------ long
def cmd_long(a: argparse.Namespace) -> int:
    n = 0
    for p in docs():
        in_front = False
        for i, line in enumerate(read(p).split("\n"), 1):
            if line == "---" and i < 12:
                in_front = not in_front
            size = len(re.sub(r"https?://[^\s)）]+", "", line))  # 網址拆不短，不算長度
            if size > a.max and not in_front:
                n += 1
                print(f"{p.relative_to(REPO).as_posix()}:{i}  {size} 字元  {line[:50]}")
    print(f"[long] {n} 行 > {a.max} 字元（frontmatter 與網址不算）")
    return 0


# ------------------------------------------------------------------ unused
DOMAIN = re.compile(r"(?<![\w@.-])((?:[a-z0-9-]+\.)+(?:com|net|org|jp|tw|hk|cn|co|id|io|me|tv|de))(?![\w-])", re.I)


def domains(text: str) -> set[str]:
    return {d.lower().removeprefix("www.") for d in DOMAIN.findall(text)}


def company_keys(folder: str) -> list[str]:
    """`7276小糸製作所` → 代號與名稱兩個比對字串。"""
    m = re.match(r"(\d+|[A-Z]+(?![a-z]))?(.*)", folder)
    return [k for k in (m.group(1), m.group(2)) if k and len(k) >= 2 and k != "PBR"]  # PBR 在日股站點是股價淨值比


def unused(text: str, archived: list[str], used: set[str], today: date) -> list[tuple[int, str]]:
    """逐行找：①已封存公司的代號或名稱 ②沒有任何現役檔案出現過的網站 ③[yyyy-mm] 或 JSON 的 last_ok 超過 12 個月。"""
    out = []
    for i, line in enumerate(text.split("\n"), 1):
        for folder in archived:
            if any(re.search(rf"(?<![0-9A-Za-z]){re.escape(k)}(?![0-9A-Za-z])", line) for k in company_keys(folder)):
                out.append((i, f"已封存公司 {folder}"))
        for d in sorted(domains(line)):
            if not d.startswith(("xxx.", "example.")) and not any(u == d or u.endswith("." + d) for u in used):
                out.append((i, f"沒人用過的網站 {d}"))
        tags = [int(y) * 12 + int(m) for y, m in
                re.findall(r'(?:\[|"last_ok": ")(20\d\d)-(\d\d)(?:-\d\d)?[\]"]', line)]
        if tags and today.year * 12 + today.month - max(tags) > 12:
            out.append((i, "超過 12 個月沒有用到或驗證"))
    return out


def cmd_unused(_: argparse.Namespace) -> int:
    active = {f for _, f in rotation("Routines_collectStk.md", read(REPO / "Routines_collectStk.md"))}
    dirs = [REPO / f for f in active] + sorted(REPO.glob("*_state")) + [REPO / "Analysis", REPO / "IndexChart"]
    used: set[str] = set()
    for d in dirs:
        for p in d.rglob("*.md"):
            used |= domains(p.read_text(encoding="utf-8", errors="replace"))
    for p in (SRC / "skills").rglob("*.py"):  # 腳本會連的網站算有在用
        used |= domains(read(p))
    archived = sorted(p.name for p in (REPO / "History").iterdir() if p.is_dir())
    files = sorted((SRC / "skills").glob("*/references/*")) + sorted((SRC / "skills").glob("*/*.json"))
    n = 0
    for p in files:
        for i, why in unused(read(p), archived, used, date.today()):
            n += 1
            print(f"{p.relative_to(REPO).as_posix()}:{i}  {why}")
    print(f"[unused] {n} 個候選（現役 {len(active)} 間、封存 {len(archived)} 間）；逐條確認沒在用就刪")
    return 0


# ------------------------------------------------------------------ selftest
def cmd_selftest(_: argparse.Namespace) -> int:
    old = "## 1. 甲\n跑 `a.py --x`，門檻 5%（[2026-11]）見 https://e.com/a\n### 1.1 乙\n"
    cases = [
        (lost(old, old), {}),
        (set(lost(old, "## 1. 甲\n")), {"章節", "程式碼", "網址", "數字", "驗證標記"}),
        (lost("`a b`", "指令：a b"), {}),
        (duplicate_headings("## 1. 甲\n## 1. 甲\n"), ["## 1. 甲"]),
        (duplicate_headings("## 1. 甲\n```\n## 1. 甲\n```\n"), []),
        (frontmatter_errors("x", "---\nname: x\ndescription: d\n---\n"), []),
        (frontmatter_errors("x", "---\nname: y\n---\n"), ["name 與資料夾名稱不同", "缺 description"]),
        (rotation("Routines_StockAnalysis.md", "### 執行日期 7\n- `COMPANY_FOLDER`：UHS\n"), [(7, "UHS")]),
        (rotation("Routines_collectStk.md", "| 7 | `UHS` | `U` | `UHS` | 美股 |\n"), [(7, "UHS")]),
        (rotation("index.md", "### 4.1 現役\n| 7 | `UHS` | UHS | 美股 |\n### 4.2\n| 8 | `X` | X |\n"), [(7, "UHS")]),
    ]
    cases += [
        (size_errors("a.md", "x\n" * 800), []),
        (size_errors("a.md", "x\n" * 801), ["a.md：801 行 > 800"]),
        (size_errors("a.md", "中" * 15361), ["a.md：46083 bytes > 46080"]),
        (size_errors("AGENTS.md", "中" * 8001), ["AGENTS.md：24003 bytes > 24000"]),
        (size_errors("k/SKILL.md", "---\nname: k\n---\n" + "中" * 8000), []),
        (size_errors("k/SKILL.md", "---\nname: k\n---\n" + "中" * 8001),
         ["k/SKILL.md：本文 24003 bytes > 24000（把少用的細節搬到 references/）"]),
        (section_ids("## 1. 甲\n### §2.1 乙\n- **§4.2** 丁\n```\n## 3. 丙\n```\n"), {"1", "2.1", "4.2"}),
        (ref_errors(f"{K}/a/references/x.md", "見 `b` §1、`b` §2\n`../SKILL.md` §3、`y.md` §4、`沒這檔.md` §9\n",
                    {f"{K}/b/SKILL.md": {"1"}, f"{K}/a/SKILL.md": set(), f"{K}/a/references/y.md": {"4"}}),
         [f"{K}/a/references/x.md:1：{K}/b/SKILL.md 沒有 §2", f"{K}/a/references/x.md:2：{K}/a/SKILL.md 沒有 §3"]),
        (section_ids("## 二、甲\n#### 4.3 乙\n## 三、丙\n### 1 丁\n"), {"二", "4.3", "二4.3", "三", "1", "三1"}),
        (ref_errors("x.md", "`b.md` §1、§2～§3\n`AGENTS.md` 二 §4.3、`AGENTS.md`「三、丙」§4.3、`AGENTS.md` 二、§1\n",
                    {"b.md": {"1", "3"}, "AGENTS.md": {"1", "4.3", "二1", "二4.3", "三1"}}),
         ["x.md:1：b.md 沒有 §2", "x.md:2：AGENTS.md 沒有 三§4.3"]),
        (unused("- a@example.com", [], set(), date(2026, 12, 24)), []),
        (company_keys("7276小糸製作所"), ["7276", "小糸製作所"]),
        (company_keys("TLK印尼電信"), ["TLK", "印尼電信"]),
        (unused("- TLK 走 a.com\n- 72761 走 www.b.com\n- PBR [2025-11]\n- PER [2025-12]",
                ["TLK印尼電信", "7276小糸製作所", "PBR巴西石油"], {"x.a.com"}, date(2026, 12, 24)),
         [(1, "已封存公司 TLK印尼電信"), (2, "沒人用過的網站 b.com"), (3, "超過 12 個月沒有用到或驗證")]),
    ]
    idx = ("active_companies: 1\narchived_companies: 1\n1 active and 1 archived\nactive_folders: 1\narchived_folders: 1\n"
           "| 現役公司資料夾 | 1 個 |\n| 封存公司資料夾 | 1 個 |\n1 間現役公司（另 1 間封存）\n"
           "- `1大` → https://x/FinancialReport/master/1%E5%A4%A7/AnalysisResult.md\n"
           "- `History/B` → *(無分析檔)* https://x/FinancialReport/contents/History/B?ref=master\n")
    site = {"index.md": idx, "llms.txt": "1 active and 1 archived, all 2 companies",
            "README.md": "2 間公司（1 現役＋1 封存）現役追蹤**：1 間公司（根目錄），其中 1 間在輪替表上 封存資料**：1 間"}
    cases += [
        (index_errors(site, {"1大"}, {"B"}, 1, lambda f: True), []),
        (len(index_errors(site, {"1大"}, {"B"}, 1, lambda f: False)), 2),
        (len(index_errors(site, {"1大"}, {"B", "C"}, 1, lambda f: True)), 10),  # 9 處公司數＋§9 少列 C
        (len(index_errors({**site, "index.md": idx.replace("%A7", "%A8")}, {"1大"}, {"B"}, 1, lambda f: True)), 1),
        (unused('"last_ok": "2025-11-30"\n"last_ok": "2025-12-01"', [], set(), date(2026, 12, 24)),
         [(1, "超過 12 個月沒有用到或驗證")]),
    ]
    mcp = '{"mcpServers": {"a": {"args": [".claude/x.py"]}}}'
    good = {".mcp.json": mcp, ".claude/mcp_config.json": mcp,
            ".claude/settings.json": '{"permissions": {"allow": ["Bash", "PowerShell(*)", "mcp__a__*", "mcp__b__get_*"]}}'}
    broken = {".mcp.json": mcp, ".claude/mcp_config.json": "{}",
              ".claude/settings.json": '{"permissions": {"allow": ["mcp__*", "Bash", "Bash(*)", "mcp__a", "mcp__a__*"]}}'}
    cases += [
        (config_errors(good, [".claude/settings.json"], lambda f: True), []),
        (len(config_errors(broken, [".agents/settings.local.json"], lambda f: False)), 6),
        (len(config_errors({".mcp.json": "{"}, [])), 1),
    ]
    cases += [
        (folder_errors({"a.md": "`Log/`、`<cc>_state/`"}, {"Log", "jp_state", "New"}), ["a.md：沒有說明資料夾 New/"]),
        (duplicate_bullets("- **甲**：32 家\n- **甲**：31 家\n- **乙**：1\n"), ["- **甲**"]),
        (rule_file_errors(["AGENTS.md", ".claude/CLAUDE.md", "x/GEMINI.md"]),
         [f"{f}：不可建立，共通規則只放 AGENTS.md" for f in (".claude/CLAUDE.md", "x/GEMINI.md")]),
    ]
    bad = [i for i, (got, want) in enumerate(cases, 1) if got != want]
    for i in bad:
        print(f"FAIL #{i}：{cases[i - 1][0]!r} ≠ {cases[i - 1][1]!r}")
    print(f"selftest：{'FAIL' if bad else 'OK'}（{len(cases) - len(bad)}/{len(cases)}）")
    return 1 if bad else 0


def main() -> int:
    for s in (sys.stdout, sys.stderr):
        if hasattr(s, "reconfigure"):
            s.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description="文件與 Skill 重寫的檢查工具")
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("check").set_defaults(fn=cmd_check)
    sub.add_parser("selftest").set_defaults(fn=cmd_selftest)
    p = sub.add_parser("sync")
    p.add_argument("--prune", action="store_true", help="刪除 .agents 多出來的檔")
    p.set_defaults(fn=cmd_sync)
    p = sub.add_parser("lost")
    p.add_argument("--base", required=True, help="改前的 git ref，例 origin/master")
    p.add_argument("--limit", type=int, default=60, help="每類最多列幾項")
    p.add_argument("files", nargs="*")
    p.set_defaults(fn=cmd_lost)
    p = sub.add_parser("long")
    p.add_argument("--max", type=int, default=200)
    p.set_defaults(fn=cmd_long)
    sub.add_parser("unused").set_defaults(fn=cmd_unused)
    a = ap.parse_args()
    if not (REPO / "AGENTS.md").is_file():
        print(f"[中止] 找不到 {REPO}/AGENTS.md", file=sys.stderr)
        return 2
    try:
        return a.fn(a)
    except BrokenPipeError:  # 輸出接 | head 時提早結束
        sys.stdout = open(os.devnull, "w")
        return 0


if __name__ == "__main__":
    sys.exit(main())
