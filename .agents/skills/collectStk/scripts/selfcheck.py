#!/usr/bin/env python3
"""collectStk §10 自我檢查：每次執行完（push 前）必跑；改過 skill 後再跑一次直到 0 個 ERROR。

用法：
  python .claude/skills/collectStk/scripts/selfcheck.py          # 只檢查
  python .claude/skills/collectStk/scripts/selfcheck.py --fix    # 檢查 + 自動修可機械修正的項目
  python .claude/skills/collectStk/scripts/selfcheck.py selftest  # 用暫存資料夾測鏡像同步與章節引用檢查

檢查項目（ERROR 會讓結束碼 = 1）：
  E1 SKILL.md / references 提到的 references/*.md、scripts/*.py、其他 skill 腳本路徑都存在
  E2 collectStk 內文的 §編號引用都對得到章節；其他 skill（SKILL.md 與 references/）引用「collectStk §X」也對得到
  E3 .claude/skills/*/scripts/*.py 全部能編譯（所有 skill）
  E4 .claude/skills 與 .agents/skills 每個 skill 資料夾內容相同、鏡像沒有多出的 skill（--fix：以 .claude 為準複製過去、刪多出的）
  E5 git 追蹤了 .env（API key 外洩風險）
  E6 edinet.py selftest --offline 失敗（edinet 自己的命名／去重／參數／鏡像檢查）
  E7 hkexnews.py selftest --offline 失敗（hkexnews 的標題解析／FY／去重／參數／鏡像檢查）
  E8 edgar.py selftest --offline 失敗（edgar 的命名／6-K 判斷／去重／html2md／參數／鏡像檢查）
  E9 mops.py selftest --offline 失敗（mops 的清單解析／命名／既有檔判定／learned.json／參數／鏡像檢查）
  W1 `[yyyy-mm]` 驗證標記超過 6 個月 → 下次用到該站要重新驗證
  W2 SKILL.md 超過 450 行、references 單檔超過 150 行 → 依 §10 刪減過時內容
  W3 repo 根目錄留有 .playwright-mcp/（--fix：刪除）
只用 Python 標準函式庫。
"""
from __future__ import annotations

import argparse
import filecmp
import re
import shutil
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from datetime import date
from pathlib import Path

HERE = Path(__file__).resolve()
SKILL = HERE.parent.parent                 # .../skills/collectStk
SKILLS = SKILL.parent                      # .../skills
REPO = SKILLS.parent.parent                # repo root
MASTER = REPO / ".claude" / "skills"       # 唯一編輯來源
MIRROR = REPO / ".agents" / "skills"       # Gemini 用的鏡像
IGNORE = {".env", "__pycache__"}

errors: list[str] = []
warns: list[str] = []
fixed: list[str] = []


def md_files() -> list[Path]:
    return [SKILL / "SKILL.md"] + sorted((SKILL / "references").glob("*.md"))


# ---------------------------------------------------------------- E1 paths
def check_paths() -> None:
    pat = re.compile(r"`((?:\.claude/skills/[\w-]+/)?(?:references|scripts)/[\w.-]+\.(?:md|py))`")
    for f in md_files():
        for m in pat.finditer(f.read_text(encoding="utf-8")):
            rel = m.group(1)
            target = REPO / rel if rel.startswith(".claude/") else SKILL / rel
            if not target.exists():
                errors.append(f"E1 {f.relative_to(REPO)} 提到 `{rel}`，但檔案不存在")


# ---------------------------------------------------------------- E2 § refs
HEAD_SKILL = re.compile(r"^#{2,4}\s+(\d+(?:\.\d+)*)[.\s]", re.M)
HEAD_REF = re.compile(r"^#{2,4}\s+§(\d+(?:\.\d+)*)", re.M)
REF = re.compile(r"§(\d+(?:\.\d+)*)")
FOREIGN = re.compile(r"(AGENTS\.md|edinet|hkexnews|edgar|mops|Convert2md|collectState|stateAnalysis|StockAnalysis)[^§\n]{0,12}$")


def _unfenced(text: str) -> str:
    """去掉 ``` / ```` 圍起來的範本區塊（報告範本裡的「## 1.」不是本 Skill 的章節）。"""
    return re.sub(r"^(`{3,})[^\n]*\n.*?^\1\s*$", "", text, flags=re.M | re.S)


def defined_sections() -> set[str]:
    ids = set(HEAD_SKILL.findall(_unfenced((SKILL / "SKILL.md").read_text(encoding="utf-8"))))
    for f in md_files()[1:]:
        ids |= set(HEAD_REF.findall(_unfenced(f.read_text(encoding="utf-8"))))
    return ids


def _ok(ref: str, ids: set[str]) -> bool:
    # 已定義的節，或「章」本身（如 §4 對到 4.1~4.5）
    return ref in ids or any(i.startswith(ref + ".") for i in ids)


def check_refs() -> None:
    ids = defined_sections()
    for f in md_files():
        for ln, line in enumerate(f.read_text(encoding="utf-8").split("\n"), 1):
            for m in REF.finditer(line):
                if FOREIGN.search(line[:m.start()]):
                    continue  # 引用的是別的檔案／skill 的章節
                if not _ok(m.group(1), ids):
                    errors.append(f"E2 {f.relative_to(REPO)}:{ln} 引用 §{m.group(1)}，但沒有這個章節")
    check_refs_other(ids)


def check_refs_other(ids: set[str]) -> None:
    # 其他 skill 對 collectStk 的引用（只檢查「collectStk」之後同一句內的 §）
    for f in sorted([*MASTER.glob("*/SKILL.md"), *MASTER.glob("*/references/*.md")]):
        if f.relative_to(MASTER).parts[0] == SKILL.name:
            continue
        for ln, line in enumerate(f.read_text(encoding="utf-8").split("\n"), 1):
            for m in re.finditer(r"collectStk`?[（(]?([^。；\n]{0,80})", line):
                seg = m.group(1)
                cut = re.search(r"collectState|stateAnalysis|本檔|本 Skill", seg)
                seg = seg[:cut.start()] if cut else seg
                for r in REF.findall(seg):
                    if not _ok(r, ids):
                        errors.append(f"E2 {f.relative_to(REPO)}:{ln} 引用 collectStk §{r}，但 collectStk 沒有這個章節")


# ---------------------------------------------------------------- E3 compile
def check_compile() -> None:
    for py in sorted(MASTER.glob("*/scripts/*.py")):  # 所有 skill 的腳本
        try:  # 只編譯不寫 .pyc
            compile(py.read_text(encoding="utf-8"), str(py), "exec")
        except SyntaxError as e:
            errors.append(f"E3 {py.relative_to(REPO)}:{e.lineno} 語法錯誤：{e.msg}")


# ---------------------------------------------------------------- E4 mirror sync
def _diff(a: Path, b: Path) -> list[str]:
    out = []
    names = {p.name for p in a.iterdir() if p.name not in IGNORE} if a.is_dir() else set()
    names |= {p.name for p in b.iterdir() if p.name not in IGNORE} if b.is_dir() else set()
    for n in sorted(names):
        pa, pb = a / n, b / n
        if pa.is_dir() or pb.is_dir():
            out += _diff(pa, pb)
        elif not pa.exists() or not pb.exists() or not filecmp.cmp(pa, pb, shallow=False):
            out.append(str(pa.relative_to(MASTER)))
    return out


def _mirror(src: Path, dst: Path) -> None:
    """讓 dst 和 src 相同；dst 裡的 .env（鏡像端自己的 API key，git 沒有備份）保留。"""
    if dst.is_dir():
        for p in dst.iterdir():
            if p.name in IGNORE or (p.is_dir() and (src / p.name).is_dir()):
                continue
            shutil.rmtree(p) if p.is_dir() else p.unlink()
    dst.mkdir(parents=True, exist_ok=True)
    for p in src.iterdir():
        if p.name in IGNORE or p.suffix == ".pyc":
            continue
        _mirror(p, dst / p.name) if p.is_dir() else shutil.copy2(p, dst / p.name)


def check_mirror(fix: bool) -> None:
    if not MIRROR.is_dir():
        return
    for d in sorted(p for p in MASTER.iterdir() if p.is_dir()):
        diff = _diff(d, MIRROR / d.name)
        if not diff:
            continue
        if fix:
            _mirror(d, MIRROR / d.name)
            fixed.append(f"E4 已把 .claude/skills/{d.name} 同步到 .agents/skills/{d.name}（{len(diff)} 個檔不同）")
        else:
            errors.append(f"E4 .agents/skills/{d.name} 與 .claude 不同：{', '.join(diff[:5])}（用 --fix 同步）")
    # 鏡像多出來的資料夾（.claude/skills 已刪除的 skill）也算不同，--fix 一併刪除
    for d in sorted(p for p in MIRROR.iterdir() if p.is_dir() and p.name not in IGNORE):
        if (MASTER / d.name).is_dir():
            continue
        if fix:
            shutil.rmtree(d)
            fixed.append(f"E4 已刪除 .agents/skills/{d.name}（.claude/skills 已無此 skill）")
        else:
            errors.append(f"E4 .agents/skills/{d.name} 在 .claude/skills 已不存在（用 --fix 刪除）")


# ---------------------------------------------------------------- E5 secrets
def check_secrets() -> None:
    try:
        out = subprocess.run(["git", "-C", str(REPO), "ls-files"], capture_output=True, text=True, timeout=30).stdout
    except (OSError, subprocess.TimeoutExpired):
        return
    leaked = [l for l in out.splitlines() if Path(l).name == ".env"]  # .env.example 不算
    if leaked:
        errors.append("E5 git 追蹤了 .env：" + ", ".join(leaked) + "（立即 git rm --cached 並換 key）")


# ---------------------------------------------------------------- E6~E9 edinet、hkexnews、edgar、mops selftest
def check_downloaders() -> None:
    """四個下載 skill 的離線 selftest 平行跑；錯誤仍依 E6→E9 順序列出。"""
    with ThreadPoolExecutor(4) as ex:
        for err in ex.map(_run_selftest, ("edinet", "hkexnews", "edgar", "mops"), ("E6", "E7", "E8", "E9")):
            if err:
                errors.append(err)


def _run_selftest(name: str, code: str) -> str | None:
    py = SKILLS / name / "scripts" / f"{name}.py"
    if not py.is_file():
        return f"{code} 找不到 {py.relative_to(REPO)}，{name} 的下載與自檢都不能用"
    try:
        r = subprocess.run([sys.executable, str(py), "selftest", "--offline"], capture_output=True,
                           text=True, encoding="utf-8", errors="replace", timeout=120)
    except (OSError, subprocess.TimeoutExpired) as e:
        return f"{code} {name} selftest 無法執行：{e}"
    if r.returncode != 0:
        fails = [l.strip() for l in r.stdout.splitlines() if l.strip().startswith("FAIL")]
        return (f"{code} {name} selftest 失敗：" + ("；".join(fails[:5]) or r.stderr.strip()[-300:])
                + f"（照 {name} SKILL.md §9 修；鏡像不一致可先 --fix）")
    return None


# ---------------------------------------------------------------- W1-W3
def check_warnings(fix: bool) -> None:
    today = date.today()
    limit = today.year * 12 + today.month - 6
    stale = []
    for f in md_files():
        for ln, line in enumerate(f.read_text(encoding="utf-8").split("\n"), 1):
            tags = re.findall(r"\[(20\d\d)-(\d\d)\]", line)
            if tags and max(int(y) * 12 + int(m) for y, m in tags) < limit:
                stale.append(f"{f.name}:{ln}")
    if stale:
        warns.append(f"W1 {len(stale)} 列驗證標記超過 6 個月：{', '.join(stale[:10])}")
    n = len((SKILL / "SKILL.md").read_text(encoding="utf-8").split("\n"))
    if n > 450:
        warns.append(f"W2 SKILL.md 有 {n} 行（> 450），依 §10 刪減過時或重複內容")
    for f in md_files()[1:]:
        k = len(f.read_text(encoding="utf-8").split("\n"))
        if k > 150:
            warns.append(f"W2 {f.name} 有 {k} 行（> 150），依 §10 合併／刪減")
    pw = REPO / ".playwright-mcp"
    if pw.exists():
        if fix:
            shutil.rmtree(pw, ignore_errors=True)
            fixed.append("W3 已刪除 .playwright-mcp/")
        else:
            warns.append("W3 repo 根目錄有 .playwright-mcp/，push 前要刪（--fix 會刪）")


def selftest() -> int:
    """在暫存資料夾測 E4 的偵測與 --fix（內容同步、多出的檔刪除、鏡像自己的 .env 保留）與 E2 的跨 skill 引用。"""
    global MASTER, MIRROR, REPO
    old, bad = (MASTER, MIRROR, REPO), []
    with tempfile.TemporaryDirectory() as tmp:
        MASTER, MIRROR = Path(tmp) / "a", Path(tmp) / "b"
        for p, text in ((MASTER / "x/SKILL.md", "new"), (MASTER / "x/scripts/s.py", "1"), (MIRROR / "x/SKILL.md", "old"),
                        (MIRROR / "x/old/gone.md", "x"), (MIRROR / "x/.env", "KEY=1"), (MIRROR / "y/SKILL.md", "x")):
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text(text, encoding="utf-8")
        check_mirror(False)
        if len(errors) != 2:
            bad.append(f"應偵測到 2 個不同的 skill：{errors}")
        errors.clear()
        check_mirror(True)
        check_mirror(False)
        left = sorted(str(p.relative_to(MIRROR).as_posix()) for p in MIRROR.rglob("*") if p.is_file())
        if errors or left != ["x/.env", "x/SKILL.md", "x/scripts/s.py"]:
            bad.append(f"--fix 後鏡像內容不對：{left}（{errors}）")
        errors.clear()
        MASTER, REPO = Path(tmp) / "c", Path(tmp)      # 別的 skill 的 references 引用不存在的章節也要抓到
        ref = MASTER / "x/references/r.md"
        ref.parent.mkdir(parents=True)
        ref.write_text("見 collectStk §3.1\n見 collectStk §99.9\n", encoding="utf-8")
        check_refs_other(defined_sections())
        if len(errors) != 1 or "§99.9" not in errors[0]:
            bad.append(f"references 的章節引用檢查不對：{errors}")
        errors.clear()
    MASTER, MIRROR, REPO = old
    for b in bad:
        print("FAIL", b)
    print(f"selftest：{'FAIL' if bad else 'OK（3 個案例）'}")
    return 1 if bad else 0


def main() -> None:
    if hasattr(sys.stdout, "reconfigure"):  # Windows 輸出被導向時預設 cp950，印「⚠」或日文檔名會中斷
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    if sys.argv[1:] == ["selftest"]:
        sys.exit(selftest())
    ap = argparse.ArgumentParser(description="collectStk skill 自我檢查")
    ap.add_argument("--fix", action="store_true", help="自動修正可機械修正的項目（鏡像同步、刪 .playwright-mcp）")
    a = ap.parse_args()
    check_paths()
    check_refs()
    check_compile()
    check_mirror(a.fix)
    check_secrets()
    check_downloaders()  # 放在鏡像同步之後：selftest 也會檢查 .agents 鏡像
    check_warnings(a.fix)
    for x in fixed:
        print("FIXED ", x)
    for x in errors:
        print("ERROR ", x)
    for x in warns:
        print("WARN  ", x)
    print(f"[selfcheck] {len(errors)} error, {len(warns)} warning, {len(fixed)} fixed")
    sys.exit(1 if errors else 0)


if __name__ == "__main__":
    main()
