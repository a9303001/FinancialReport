#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""collectState 輔助腳本（Windows / Linux / macOS 皆可，Python 3.9+）

「只抓最近一個月」：收集窗口與保留期是同一個日期 —— 原文發布日 ≥ TODAY − 1 個月 才收、才留。

子命令：
  window    印出本次窗口（起迄日、月檔檔名），並把 0.Index.md／既有 .md 標頭裡已收過的原文 URL
            寫到 <SCRATCH>/state_known_urls.txt，收集時用來去重（不重複下載）
  purge     刪除 {cc}_state/ 內發布日早於窗口起日（TODAY − 1 個月）的資料（預設只列出，加 --apply 才真的刪；
            0.Index.md、AnalysisResult.md、RealHousePrice.png 受保護）
  convert   把 PDF 以外的檔案（HTML / Word / Excel / PowerPoint / RTF / TXT / CSV / JSON …）轉成 .md，
            成功才刪原檔；PDF 交給 Convert2md Skill；下載殘留暫存檔（.tmp / .part / .crdownload）直接刪
  finalize  依 manifest（可多份、可用萬用字元）幫每份 .md 補上來源標頭、移除失效圖片連結，並重建 0.Index.md；
            發布日落在窗口外、或與檔名日期前綴不一致的紀錄會列出警告
  selftest  離線自檢（暫存資料夾裡跑一次 window → purge → finalize → check，不碰 repo）
  check     自檢：殘留非 .md 檔、檔名缺日期、日期在窗口外（太舊或在未來）、缺來源標頭、空檔、CID 亂碼、
            當月輿情新聞檔是否存在

所有子命令都只動 --folder 指定的 {cc}_state 資料夾，不碰其他目錄。「今天」預設以 UTC+8 計。

用法（路徑一律絕對路徑）：
  python state_tools.py window   --folder <REPO>/jp_state [--scratch <SCRATCH>] [--today YYYY-MM-DD]
  python state_tools.py purge    --folder <REPO>/jp_state [--today YYYY-MM-DD] [--apply]
  python state_tools.py convert  --folder <REPO>/jp_state --scratch <SCRATCH>
  python state_tools.py finalize --folder <REPO>/jp_state [--manifest "<SCRATCH>/state_manifest*.json" ...]
  python state_tools.py check    --folder <REPO>/jp_state [--today YYYY-MM-DD]
（--months 預設 1，一般不要改；只有補跑歷史或測試才用）
"""
from __future__ import annotations

import argparse
import calendar
import datetime as dt
import glob
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

TZ8 = dt.timezone(dt.timedelta(hours=8))
# 收集窗口＝保留期（月）。改這裡要同步改 SKILL.md §1
WINDOW_MONTHS = 1
# collectState 每次都要產生的檔（check 會確認存在）
REQUIRED = {"0.Index.md"}
# 不受保留期限制、不需日期前綴、不補來源標頭、不列入 0.Index.md 的檔：
# 0.Index.md ＋ stateAnalysis Skill 產出的報告與房價走勢圖（collectState 只讀不寫；還沒產生也不算錯）
PROTECTED = REQUIRED | {"AnalysisResult.md", "RealHousePrice.png"}
FOLDER_RE = re.compile(r"^[a-z]{2,3}_state$")
# yyyyMMdd_ 或 yyyyMM_ 開頭
DATE_PREFIX_RE = re.compile(r"^(\d{4})(\d{2})(\d{2})?_")
META_MARK = "<!-- collectState:meta -->"
DIGEST_MARK = "輿情新聞"
CID_RE = re.compile(r"\(cid:\d+\)")
CHARSET_RE = re.compile(rb"""(?:charset|encoding)\s*=\s*["']?\s*([A-Za-z0-9_\-]+)""", re.I)
CHARSET_ALIAS = {"gb2312": "gb18030", "gbk": "gb18030", "big5": "big5hkscs", "shift_jis": "cp932", "x-sjis": "cp932"}
IMG_LINE_RE = re.compile(r"^\s*!\[[^\]]*\]\((?:[^)]*pdf_images[^)]*|data:[^)]*)\)\s*$")
INLINE_DATA_IMG_RE = re.compile(r"!\[[^\]]*\]\(data:[^)]*\)")
SHELL_HINTS = ("Just a moment", "Enable JavaScript", "enable JavaScript", "Access Denied",
               "請啟用 JavaScript", "JavaScriptを有効", "Attention Required")

LEGACY_OFFICE = {".doc": "docx", ".rtf": "docx", ".odt": "docx", ".wps": "docx",
                 ".xls": "xlsx", ".ods": "xlsx", ".et": "xlsx",
                 ".ppt": "pptx", ".odp": "pptx", ".dps": "pptx"}
HTML_EXT = {".html", ".htm", ".xhtml", ".shtml"}
CONVERTIBLE = HTML_EXT | {".docx", ".xlsx", ".xlsm", ".pptx", ".csv", ".tsv", ".txt", ".json",
                          ".xml", ".epub"} | set(LEGACY_OFFICE)
IMAGE_EXT = {".png", ".jpg", ".jpeg", ".gif", ".webp", ".bmp", ".svg", ".tif", ".tiff"}
JUNK_EXT = {".tmp", ".part", ".partial", ".crdownload", ".download"}
# 同名撞檔時 convert 會產生 {stem}_{ext}.md；finalize 依此回推 manifest 的原檔名
ALT_SPLIT_RE = re.compile(r"^(.*)_(%s)(?:_\d+)?$" % "|".join(sorted(e.lstrip(".") for e in CONVERTIBLE)))


# ───────────────────────── 共用 ─────────────────────────
def out(msg: str = "") -> None:
    try:
        sys.stdout.buffer.write((msg + "\n").encode("utf-8", "replace"))
        sys.stdout.flush()
    except (BrokenPipeError, ValueError):  # 輸出被 | head 之類截斷時，工作照做完
        pass


def safe_folder(p: str) -> Path:
    folder = Path(p).resolve()
    if not FOLDER_RE.match(folder.name):
        sys.exit(f"[拒絕] {folder} 不是 <cc>_state 資料夾（例：jp_state、hk_state）")
    if not folder.is_dir():
        sys.exit(f"[錯誤] 資料夾不存在：{folder}")
    return folder


def months_ago(d: dt.date, n: int) -> dt.date:
    y, m = d.year, d.month - n
    while m <= 0:
        m += 12
        y -= 1
    return dt.date(y, m, min(d.day, calendar.monthrange(y, m)[1]))


def parse_today(s: str | None) -> dt.date:
    try:
        return dt.date.fromisoformat(s) if s else dt.datetime.now(TZ8).date()
    except ValueError:
        sys.exit(f"[錯誤] --today 要寫成 YYYY-MM-DD：{s}")


def parse_published(s) -> dt.date | None:
    """manifest／標頭的發布日：YYYY-MM-DD、YYYY/MM/DD、YYYYMMDD 或 YYYY-MM（以該月最後一天計）。"""
    if not s:
        return None
    m = re.match(r"^\s*(\d{4})[-/.]?(\d{1,2})(?:[-/.]?(\d{1,2}))?", str(s))
    if not m:
        return None
    y, mo = int(m.group(1)), int(m.group(2))
    try:
        if m.group(3):
            return dt.date(y, mo, int(m.group(3)))
        return dt.date(y, mo, calendar.monthrange(y, mo)[1])
    except ValueError:
        return None


def prefix_date(name: str):
    """回傳 (date, kind)。kind = 'day' | 'month' | None。月檔以該月最後一天計。"""
    m = DATE_PREFIX_RE.match(name)
    if not m:
        return None, None
    y, mo, d = int(m.group(1)), int(m.group(2)), m.group(3)
    try:
        if d:
            return dt.date(y, mo, int(d)), "day"
        return dt.date(y, mo, calendar.monthrange(y, mo)[1]), "month"
    except ValueError:
        return None, None


def git_added_date(path: Path):
    """檔案第一次被 commit 的日期（git clone 會重設 mtime，所以不能只看 mtime）。"""
    try:
        r = subprocess.run(["git", "log", "--diff-filter=A", "--follow", "--format=%cs", "--", path.name],
                           cwd=path.parent, capture_output=True, text=True, timeout=30)
        lines = [l for l in r.stdout.splitlines() if l.strip()]
        if r.returncode == 0 and lines:
            return dt.date.fromisoformat(lines[-1].strip())
    except Exception:
        pass
    return None


def file_date(path: Path):
    d, kind = prefix_date(path.name)
    if d:
        return d, f"檔名前綴({kind})"
    g = git_added_date(path)
    if g:
        return g, "git 首次加入日"
    return dt.date.fromtimestamp(path.stat().st_mtime), "檔案 mtime"


def iter_files(folder: Path):
    """回傳清單（不是產生器），呼叫端邊走邊刪檔也安全。"""
    return [p for p in sorted(folder.rglob("*"))
            if p.is_file() and not any(part.startswith(".") for part in p.relative_to(folder).parts)]


def remove_empty_dirs(folder: Path) -> None:
    for d in sorted((p for p in folder.rglob("*") if p.is_dir()), key=lambda x: len(x.parts), reverse=True):
        try:
            d.rmdir()
        except OSError:
            pass


# ───────────────────────── window ─────────────────────────


def known_urls(folder: Path) -> list[str]:
    """已收過的原文 URL：0.Index.md 的「原文」欄 ＋ 各 .md 來源標頭的 [原文](...)。"""
    urls: set[str] = set()
    idx = folder / "0.Index.md"
    if idx.exists():
        for line in idx.read_text(encoding="utf-8", errors="replace").splitlines():
            if line.startswith("|"):
                urls.update(re.findall(r"\[link\]\((https?://.+?)\) \|", line))
    for md in iter_files(folder):
        if md.suffix.lower() == ".md" and md.name not in PROTECTED:
            u = read_meta(md).get("url")
            if u and u.startswith("http"):
                urls.add(u)
    return sorted(urls)


def cmd_window(a) -> int:
    folder = safe_folder(a.folder)
    today = parse_today(a.today)
    start = months_ago(today, a.months)
    cc = folder.name.split("_")[0]
    out("# window")
    out(f"- TODAY：{today}（UTC+8）")
    out(f"- WINDOW：{start} ～ {today}（只收、只留原文發布日落在此區間的內容；{start} 之前的一律不抓）")
    out(f"- 當月彙整檔：{today:%Y%m}_{cc.upper()}_{DIGEST_MARK}.md")
    olds = [p.name for p in iter_files(folder)
            if not (p.name in PROTECTED and p.parent == folder)
            and file_date(p)[0] < start]  # 與 purge 同一個判斷
    out(f"- 窗口外待 purge：{len(olds)} 個" + ("（先跑 purge --apply）" if olds else ""))
    urls = known_urls(folder)
    if a.scratch:
        scratch = Path(a.scratch).resolve()
        if scratch == folder or folder in scratch.parents:
            sys.exit("[拒絕] --scratch 不可放在 {cc}_state 資料夾裡")
        scratch.mkdir(parents=True, exist_ok=True)
        dst = scratch / "state_known_urls.txt"
        dst.write_text("\n".join(urls) + ("\n" if urls else ""), encoding="utf-8")
        out(f"- 已收過的原文 URL：{len(urls)} 筆 → {dst}（收集前比對，已收過的不重複下載）")
    else:
        out(f"- 已收過的原文 URL：{len(urls)} 筆（加 --scratch 可輸出清單）")
    return 0


# ───────────────────────── purge ─────────────────────────
def cmd_purge(a) -> int:
    folder = safe_folder(a.folder)
    today = parse_today(a.today)
    cutoff = months_ago(today, a.months)
    keep, drop = [], []
    for p in iter_files(folder):
        rel = p.relative_to(folder).as_posix()
        if p.name in PROTECTED and p.parent == folder:
            keep.append((rel, "受保護檔", "-"))
            continue
        d, how = file_date(p)
        (keep if d >= cutoff else drop).append((rel, how, d.isoformat()))
    out(f"# purge {'(APPLY)' if a.apply else '(dry-run，未刪除)'}")
    out(f"- 今天：{today}｜窗口／保留期：{a.months} 個月｜窗口起日：{cutoff}（發布日早於此日的資料刪除）")
    out(f"- 保留 {len(keep)} 個｜刪除 {len(drop)} 個")
    for rel, how, d in drop:
        if a.apply:
            (folder / rel).unlink()
        out(f"  - 刪除：{rel}（{d}，依{how}）")
    if a.apply:
        remove_empty_dirs(folder)
    nodate = [k for k in keep if k[1] != "受保護檔" and not k[1].startswith("檔名前綴")]
    for rel, how, d in nodate:
        out(f"  - ⚠️ 無日期前綴（保留，依{how}={d}）：{rel} → 請改成 yyyyMMdd_ 開頭")
    return 0


# ───────────────────────── convert ─────────────────────────
def tidy_md(text: str) -> str:
    lines = [l.rstrip() for l in text.replace("\r\n", "\n").split("\n") if not IMG_LINE_RE.match(l)]
    text = INLINE_DATA_IMG_RE.sub("", "\n".join(lines))
    text = re.sub(r"\n{3,}", "\n\n", text).strip() + "\n"
    return text


def via_markitdown(src: Path) -> str:
    from markitdown import MarkItDown  # pip install "markitdown[all]"
    return MarkItDown().convert(str(src)).text_content


def via_pandoc(src: Path) -> str:
    fmt = {".html": "html", ".htm": "html", ".xhtml": "html", ".shtml": "html",
           ".docx": "docx", ".epub": "epub", ".odt": "odt", ".rtf": "rtf"}.get(src.suffix.lower())
    if not fmt or not shutil.which("pandoc"):
        raise RuntimeError("pandoc 不適用")
    r = subprocess.run(["pandoc", "-f", fmt, "-t", "gfm", "--wrap=none", str(src)],
                       capture_output=True, timeout=180)
    if r.returncode != 0:
        raise RuntimeError(r.stderr.decode("utf-8", "replace")[:300])
    return r.stdout.decode("utf-8", "replace")


def read_text_any(src: Path) -> str:
    raw = src.read_bytes()
    # 先信檔頭宣告的編碼：Big5 網頁用 gb18030 也解得開，但全是錯字
    m = CHARSET_RE.search(raw[:4096])
    named = [CHARSET_ALIAS.get(c, c) for c in ([m.group(1).decode("ascii").lower()] if m else [])]
    named = [c for c in named if not c.startswith(("iso-8859", "latin", "windows-125"))]  # 這幾種什麼都解得開，不可信
    for enc in ["utf-8-sig", *named, "cp932", "gb18030", "big5", "latin-1"]:
        try:
            return raw.decode(enc)
        except (UnicodeDecodeError, LookupError):
            continue
    return raw.decode("utf-8", "replace")


def via_builtin(src: Path) -> str:
    ext = src.suffix.lower()
    if ext in HTML_EXT:
        from bs4 import BeautifulSoup
        from markdownify import markdownify
        soup = BeautifulSoup(read_text_any(src), "html.parser")
        for t in soup(["script", "style", "noscript", "nav", "footer", "header", "aside", "form", "iframe"]):
            t.decompose()
        body = soup.find("article") or soup.find("main") or soup.body or soup
        return markdownify(str(body), heading_style="ATX")
    if ext in (".txt", ".csv", ".tsv", ".xml"):
        lang = {".csv": "csv", ".tsv": "tsv", ".xml": "xml"}.get(ext, "")
        t = read_text_any(src)
        return t if ext == ".txt" else f"```{lang}\n{t}\n```"
    if ext == ".json":
        t = json.dumps(json.loads(read_text_any(src)), ensure_ascii=False, indent=2)
        return f"```json\n{t}\n```"
    raise RuntimeError("無內建轉換器")


def legacy_to_ooxml(src: Path, scratch: Path) -> Path:
    exe = shutil.which("soffice") or shutil.which("libreoffice")
    if not exe:
        raise RuntimeError("找不到 LibreOffice（soffice），無法轉換舊版 Office 檔")
    outdir = scratch / "state_lo"
    outdir.mkdir(parents=True, exist_ok=True)
    target = LEGACY_OFFICE[src.suffix.lower()]
    r = subprocess.run([exe, "--headless", "--convert-to", target, "--outdir", str(outdir), str(src)],
                       capture_output=True, timeout=300)
    conv = outdir / (src.stem + "." + target)
    if r.returncode != 0 or not conv.exists():
        raise RuntimeError("LibreOffice 轉換失敗：" + r.stderr.decode("utf-8", "replace")[:300])
    return conv


def quality(text: str, ext: str):
    """ext = 原始副檔名。網頁類（HTML／已存的 .md）才套用 200 字下限與封鎖頁判斷；
    Excel／CSV 等資料檔本來就可能很短，只擋空檔。"""
    body = re.sub(r"\s+", "", text)
    web = ext in HTML_EXT or ext == ".md"
    min_len = 200 if web else 20
    if len(body) < min_len:
        return False, f"內容過短（{len(body)} 字）"
    if web and len(body) < 3000 and any(h in text for h in SHELL_HINTS):
        return False, "疑似 JS 外殼／封鎖頁"
    cids = CID_RE.findall(text)
    if len(cids) >= 50 or (text and sum(map(len, cids)) / len(text) >= 0.05):
        return False, f"CID 亂碼 {len(cids)} 次"
    return True, "OK"


def preclean_html(src: Path, scratch: Path) -> Path:
    """先拿掉選單、頁尾、側欄、腳本等雜訊，只留正文（article > main > body）。"""
    try:
        from bs4 import BeautifulSoup
    except ImportError:
        return src
    soup = BeautifulSoup(read_text_any(src), "html.parser")
    for t in soup(["script", "style", "noscript", "nav", "footer", "header", "aside", "form", "iframe", "svg"]):
        t.decompose()
    body = soup.find("article") or soup.find("main") or soup.body or soup
    title = soup.title.get_text(strip=True) if soup.title else ""
    outdir = scratch / "state_lo"
    outdir.mkdir(parents=True, exist_ok=True)
    dst = outdir / (src.stem + ".clean.html")
    dst.write_text(f"<html><head><meta charset='utf-8'><title>{title}</title></head><body>{body}</body></html>",
                   encoding="utf-8")
    return dst


def convert_one(src: Path, scratch: Path):
    ext = src.suffix.lower()
    work = src
    if ext in LEGACY_OFFICE:
        work = legacy_to_ooxml(src, scratch)
    elif ext in HTML_EXT:
        work = preclean_html(src, scratch)
    errors = []
    for name, fn in (("markitdown", via_markitdown), ("pandoc", via_pandoc), ("builtin", via_builtin)):
        try:
            # builtin 的 HTML 路徑自己會清理，直接吃原檔即可
            text = tidy_md(fn(src if (name == "builtin" and work.name.endswith(".clean.html")) else work))
        except Exception as e:  # noqa: BLE001
            errors.append(f"{name}: {str(e)[:160]}")
            continue
        ok, why = quality(text, ext)
        if ok:
            return text, name
        errors.append(f"{name}: {why}")
    raise RuntimeError("；".join(errors))


def free_md_name(p: Path) -> Path:
    """同名 .md 已存在時改用 {stem}_{ext}.md（再撞就加 _2、_3 …），絕不覆蓋或丟棄內容。"""
    base = f"{p.stem}_{p.suffix.lower().lstrip('.')}"
    cand, n = p.with_name(base + ".md"), 2
    while cand.exists():
        cand, n = p.with_name(f"{base}_{n}.md"), n + 1
    return cand


def has_module(name: str) -> bool:
    try:
        __import__(name)
        return True
    except Exception:  # noqa: BLE001
        return False


def converter_status() -> str:
    """列出可用轉換器；markitdown 的 Office 支援要另裝 extras，缺哪個就標出來。"""
    if not has_module("markitdown"):
        mk = "❌（Office 檔轉不了）"
    else:
        lack = [f"{fmt} 缺 {mod}" for fmt, mods in (("docx", ("mammoth",)), ("xlsx", ("pandas", "openpyxl")),
                                                   ("pptx", ("pptx",)))
                for mod in mods if not has_module(mod)]
        mk = "✅" if not lack else "⚠️（" + "、".join(lack) + "）"
    hint = '｜補裝：pip install "markitdown[all]"' if mk != "✅" else ""
    pd = "✅" if shutil.which("pandoc") else "—（選配，可接手 docx）"
    lo = "✅" if (shutil.which("soffice") or shutil.which("libreoffice")) else "—（選配，舊版 .doc/.xls/.ppt 需要）"
    return f"- 轉換器：markitdown {mk}｜pandoc {pd}｜LibreOffice {lo}{hint}"


def cmd_convert(a) -> int:
    folder = safe_folder(a.folder)
    scratch = Path(a.scratch).resolve()
    if scratch == folder or folder in scratch.parents:
        sys.exit("[拒絕] --scratch 不可放在 {cc}_state 資料夾裡")
    scratch.mkdir(parents=True, exist_ok=True)
    ok, fail, redundant, pdfs, images, unknown, junk = [], [], [], [], [], [], []
    created: set[Path] = set()
    for p in iter_files(folder):
        ext = p.suffix.lower()
        if ext == ".md" or (p.name in PROTECTED and p.parent == folder):
            continue
        if ext in JUNK_EXT:  # 下載中斷的殘檔，不是內容
            p.unlink()
            junk.append(p)
            continue
        if ext == ".pdf":
            pdfs.append(p)
            continue
        if ext in IMAGE_EXT:
            images.append(p)
            continue
        if ext not in CONVERTIBLE:
            unknown.append(p)
            continue
        md = p.with_suffix(".md")
        if md.exists() and md.stat().st_size > 0 and md not in created:
            # 同名 .md 早已存在（例：PDF 已由 Convert2md 轉好、或 MCP 正文已直接存成 .md）：
            # 既有 .md 品質合格才把這份原檔視為重複而刪除；不合格就照常轉成另一個檔名
            good, _ = quality(md.read_text(encoding="utf-8", errors="replace"), ".md")
            if good:
                p.unlink()
                redundant.append(p)
                continue
        if md.exists():
            md = free_md_name(p)
        try:
            text, how = convert_one(p, scratch)
        except Exception as e:  # noqa: BLE001
            fail.append((p, str(e)))
            continue
        md.write_text(text, encoding="utf-8")
        created.add(md)
        p.unlink()
        ok.append((p, md, how))
    shutil.rmtree(scratch / "state_lo", ignore_errors=True)
    rel = lambda x: x.relative_to(folder).as_posix()  # noqa: E731
    out("# convert（PDF 以外 → .md）")
    out(converter_status())
    out(f"- 成功 {len(ok)}｜失敗 {len(fail)}｜已有 .md 而刪重複原檔 {len(redundant)}｜刪下載殘檔 {len(junk)}"
        f"｜PDF 待 Convert2md {len(pdfs)}｜圖片 {len(images)}｜不支援 {len(unknown)}")
    for p, md, how in ok:
        out(f"  - ✅ {rel(p)} → {md.name}（{how}）")
    for p in redundant:
        out(f"  - ♻️ {rel(p)}：已有同名 .md，刪除重複原檔")
    for p in junk:
        out(f"  - 🗑️ 下載殘檔已刪：{rel(p)}")
    for p, why in fail:
        out(f"  - ❌ {rel(p)}：{why}（原檔保留）")
    for p in pdfs:
        if p.with_suffix(".md").exists():
            out(f"  - 📄 {rel(p)}：已有同名 .md（內容已由其他格式取代？）→ 確認後手動刪 PDF")
        else:
            out(f"  - 📄 PDF 尚未轉換（請跑 Convert2md，<SCOPE> 填本資料夾）：{rel(p)}")
    for p in images:
        out(f"  - 🖼️ 圖片無法轉文字：{rel(p)} → 把圖表數字改寫進 .md 後手動刪除")
    for p in unknown:
        out(f"  - ❓ 不支援的格式：{rel(p)}")
    return 1 if fail else 0


# ───────────────────────── finalize ─────────────────────────
def load_manifests(patterns):
    """--manifest 可給多個路徑或萬用字元；.json = 陣列（或單筆物件），.jsonl = 一行一筆。"""
    files: list[Path] = []
    for pat in patterns or []:
        hits = sorted(glob.glob(pat)) if any(c in pat for c in "*?[") else [pat]
        for h in hits:
            hp = Path(h).resolve()
            if hp.is_file() and hp not in files:
                files.append(hp)
    entries, bad = [], []
    for f in files:
        try:
            text = f.read_text(encoding="utf-8-sig").strip()
            if not text:
                continue
            if f.suffix.lower() == ".jsonl":  # 一行壞掉（例：寫到一半斷線）不可連累其他行
                for no, l in enumerate(text.splitlines(), 1):
                    try:
                        entries += [json.loads(l)] if l.strip() else []
                    except ValueError as e:
                        bad.append(f"{f} 第 {no} 行：{e}")
            else:
                data = json.loads(text)
                entries += data if isinstance(data, list) else [data]
        except (OSError, ValueError) as e:
            bad.append(f"{f}：{e}")
    return files, [e for e in entries if isinstance(e, dict) and e.get("file")], bad


def meta_block(m: dict, today: dt.date) -> str:
    title = m.get("title") or "N/A"
    url = m.get("url") or ""
    src = m.get("publisher") or "N/A"
    link = f"[原文]({url})" if url else "原文網址：N/A"
    lines = [META_MARK,
             f"- **標題**：{title}",
             f"- **來源**：{src}｜{link}",
             f"- **發布日**：{m.get('published') or 'N/A'}",
             f"- **收集日**：{m.get('collected') or today.isoformat()}",
             f"- **類型**：{m.get('type') or 'N/A'}"]
    if m.get("note"):
        lines.append(f"- **備註**：{m['note']}")
    return "\n".join(lines) + "\n\n---\n\n"


def read_meta(md: Path) -> dict:
    head = md.read_text(encoding="utf-8", errors="replace")[:3000]
    meta = {}
    if META_MARK not in head:
        return meta
    for key, pat in (("title", r"\*\*標題\*\*：(.*)"), ("publisher", r"\*\*來源\*\*：([^｜\n]*)"),
                     ("url", r"\[原文\]\((.*)\)[ \t]*$"), ("published", r"\*\*發布日\*\*：(.*)"),
                     ("type", r"\*\*類型\*\*：(.*)")):
        mm = re.search(pat, head, re.M)
        if mm:
            meta[key] = mm.group(1).strip()
    return meta


def entry_ext(m: dict) -> str:
    return Path(m["file"]).suffix.lower().lstrip(".")


def pick_entry(stem: str, by_stem: dict, alt_taken: set):
    """幫一份 .md 找 manifest 紀錄。X.md 優先用主檔名完全相同的紀錄；同主檔名有多筆（X.docx＋X.xlsx 撞名）時，
    排除已被 X_xlsx.md 這類改名檔認領的副檔名。X_xlsx.md 則回推成 X.xlsx 那一筆。同一筆重複記錄時取最後一筆。"""
    cands = by_stem.get(stem)
    if cands:
        free = [m for m in cands if (stem, entry_ext(m)) not in alt_taken]
        return (free or cands)[-1]
    mm = ALT_SPLIT_RE.match(stem)
    if mm:
        cands = by_stem.get(mm.group(1), [])
        same = [m for m in cands if entry_ext(m) == mm.group(2)]
        return (same or cands or [None])[-1]
    return None


def cmd_finalize(a) -> int:
    folder = safe_folder(a.folder)
    today = parse_today(a.today)
    start = months_ago(today, a.months)
    files, manifest, bad = load_manifests(a.manifest)
    date_warn = []
    for m in manifest:
        pub = parse_published(m.get("published"))
        pre, kind = prefix_date(Path(m["file"]).name)
        if not pub:
            date_warn.append(f"{m['file']}：manifest 缺 published 或格式不對（{m.get('published')!r}）")
            continue
        if pub < start or pub > today:
            date_warn.append(f"{m['file']}：發布日 {pub} 不在窗口 {start}～{today} → 不該收，刪檔並移出 manifest")
        if pre and kind == "day" and pre != pub:
            date_warn.append(f"{m['file']}：檔名前綴 {pre} ≠ 發布日 {pub} → 檔名改成原文發布日")
    by_stem: dict[str, list] = {}
    for m in manifest:
        by_stem.setdefault(Path(m["file"]).stem, []).append(m)
    mds = [p for p in iter_files(folder)
           if p.suffix.lower() == ".md" and not (p.name in PROTECTED and p.parent == folder)]
    alt_taken = set()
    for p in mds:
        mm = ALT_SPLIT_RE.match(p.stem)
        if mm and p.stem not in by_stem and mm.group(1) in by_stem:
            alt_taken.add((mm.group(1), mm.group(2)))
    tagged, cleaned, untagged = 0, 0, []
    for md in mds:
        text = md.read_text(encoding="utf-8", errors="replace")
        new = tidy_md(text)
        m = pick_entry(md.stem, by_stem, alt_taken)
        if META_MARK not in new:
            if m:
                new = meta_block(m, today) + new
                tagged += 1
            elif DIGEST_MARK not in md.name:
                untagged.append(md.relative_to(folder).as_posix())
        if new != text:
            md.write_text(new, encoding="utf-8")
            cleaned += 1
    # 不用 rglob 比對（檔名含 [ ] 會被當成萬用字元）
    present = {p.stem for p in mds} | {(mm.group(1), mm.group(2)) for p in mds if (mm := ALT_SPLIT_RE.match(p.stem))}
    missing = sorted({m["file"] for stem, ms in by_stem.items() for m in ms
                      if stem not in present and (stem, entry_ext(m)) not in present})
    # 重建 0.Index.md
    rows = []
    for md in iter_files(folder):
        if md.suffix.lower() != ".md" or (md.name in PROTECTED and md.parent == folder):
            continue
        meta = read_meta(md)
        d, kind = prefix_date(md.name)
        shown = meta.get("published") or ((f"{d:%Y-%m}" if kind == "month" else d.isoformat()) if d else "N/A")
        sort_key = d.isoformat() if d else (shown if shown != "N/A" else "")
        rows.append((shown,
                     meta.get("type") or ("Digest" if DIGEST_MARK in md.name else "N/A"),
                     (meta.get("publisher") or "N/A").replace("|", "／"),
                     (meta.get("title") or md.stem).replace("|", "／"),
                     md.relative_to(folder).as_posix(),
                     meta.get("url") or "",
                     sort_key))
    rows.sort(key=lambda r: r[6], reverse=True)  # 新 → 舊；無日期的排最後
    idx = [f"# {folder.name} 資料索引", "",
           f"- 產生時間：{dt.datetime.now(TZ8):%Y-%m-%d %H:%M} (UTC+8)（由 collectState `state_tools.py finalize` 自動產生，勿手改）",
           f"- 檔案數：{len(rows)}｜收集窗口／保留期：最近 {a.months} 個月（{start} ～ {today}）", "",
           "| 發布日 | 類型 | 來源 | 標題 | 檔案 | 原文 |", "| :--- | :--- | :--- | :--- | :--- | :--- |"]
    for r in rows:
        link = f"[link]({r[5]})" if r[5] else "—"
        idx.append(f"| {r[0]} | {r[1]} | {r[2]} | {r[3]} | [{Path(r[4]).name}]({r[4].replace(' ', '%20')}) | {link} |")
    (folder / "0.Index.md").write_text("\n".join(idx) + "\n", encoding="utf-8")
    out("# finalize")
    out(f"- manifest：讀入 {len(files)} 份、{len(manifest)} 筆" + (f"｜⚠️ 讀取失敗 {len(bad)} 處" if bad else ""))
    out(f"- 補來源標頭 {tagged} 份｜整理（移除失效圖片／多餘空行）{cleaned} 份｜索引 {len(rows)} 筆 → 0.Index.md")
    for b in bad:
        out(f"  - ⚠️ manifest 讀取失敗：{b}")
    for f in missing:
        out(f"  - ⚠️ manifest 有、資料夾找不到對應 .md：{f}（下載或轉檔失敗？）")
    for f in untagged:
        out(f"  - ⚠️ 沒有 manifest 紀錄、無法補來源標頭：{f} → 補記 manifest 後重跑 finalize")
    for w in date_warn:
        out(f"  - ⚠️ 日期：{w}")
    return 0


# ───────────────────────── check ─────────────────────────
def cmd_check(a) -> int:
    folder = safe_folder(a.folder)
    today = parse_today(a.today)
    cutoff = months_ago(today, a.months)
    cc = folder.name.split("_")[0]
    issues = []
    for p in iter_files(folder):
        rel = p.relative_to(folder).as_posix()
        if p.name in PROTECTED and p.parent == folder:
            continue
        if p.suffix.lower() != ".md":
            hint = "（已有同名 .md，確認內容後可刪）" if p.with_suffix(".md").exists() else ""
            issues.append(f"非 .md 殘留：{rel}{hint}")
            continue
        if p.stat().st_size == 0:
            issues.append(f"空檔：{rel}")
            continue
        d, kind = prefix_date(p.name)
        if not d:
            issues.append(f"檔名缺 yyyyMMdd_／yyyyMM_ 前綴：{rel}")
        elif d < cutoff:
            issues.append(f"在窗口外、太舊（{d} < {cutoff}）：{rel} → purge --apply")
        elif d > today and kind == "day":
            issues.append(f"日期在未來（{d} > {today}）：{rel} → 檔名要用原文發布日")
        text = p.read_text(encoding="utf-8", errors="replace")
        pub = parse_published(read_meta(p).get("published"))
        if kind == "day" and META_MARK in text[:3000] and not pub:
            issues.append(f"標頭的發布日是空的或格式不對（要 YYYY-MM-DD）：{rel}")
        if pub and kind == "day" and (pub < cutoff or pub > today):
            issues.append(f"標頭發布日 {pub} 不在窗口 {cutoff}～{today}：{rel}")
        if DIGEST_MARK not in p.name and META_MARK not in text[:3000]:
            issues.append(f"缺來源標頭（finalize 未補）：{rel}")
        body = text.split("\n---\n", 1)[1] if META_MARK in text[:3000] and "\n---\n" in text else text
        flat = re.sub(r"\s+", "", body)
        if len(flat) < 20:
            issues.append(f"正文幾乎是空的（{len(flat)} 字）：{rel}")
        elif len(flat) < 3000 and any(h in body for h in SHELL_HINTS):
            issues.append(f"正文疑似封鎖頁／JS 外殼（請重抓或刪除）：{rel}")
        c = len(CID_RE.findall(text))
        if c >= 50:
            issues.append(f"CID 亂碼 {c} 次：{rel}")
    for must in sorted(REQUIRED):
        if not (folder / must).exists():
            issues.append(f"缺必要檔：{must}")
    digest = f"{today:%Y%m}_{cc.upper()}_{DIGEST_MARK}.md"
    if not (folder / digest).exists():
        issues.append(f"缺當月輿情新聞彙整檔：{digest}")
    out(f"# check（今天 {today}｜窗口 {cutoff} ～ {today}）")
    out("- ✅ 全部通過" if not issues else f"- ❌ {len(issues)} 項問題")
    for i in issues:
        out(f"  - {i}")
    return 1 if issues else 0


# ───────────────────────── selftest ─────────────────────────
def cmd_selftest(_) -> int:
    import contextlib
    import io
    import tempfile
    D = dt.date
    bad = [f"{name}：{got!r}，應為 {want!r}" for name, got, want in (
        ("月底回推", months_ago(D(2026, 3, 31), 1), D(2026, 2, 28)), ("跨年回推", months_ago(D(2026, 1, 15), 1), D(2025, 12, 15)),
        ("日檔前綴", prefix_date("20261115_News_X.md"), (D(2026, 11, 15), "day")),
        ("月檔前綴", prefix_date("202611_JP_輿情新聞.md"), (D(2026, 11, 30), "month")),
        ("壞日期", prefix_date("20261345_X.md"), (None, None)), ("只有年月", parse_published("2026-11"), D(2026, 11, 30)),
        ("過短網頁", quality("短", ".html")[0], False), ("短 CSV 可收", quality("a,b\n" * 10, ".csv")[0], True),
        ("封鎖頁", quality("Just a moment " * 30, ".html")[0], False),
        ("CID 亂碼", quality("(cid:12)" * 60, ".pdf")[0], False)) if got != want]
    body = "正文內容" * 60
    with tempfile.TemporaryDirectory() as tmp, contextlib.redirect_stdout(io.TextIOWrapper(io.BytesIO(), "utf-8")) as cap:
        f, s = Path(tmp) / "jp_state", Path(tmp) / "s"
        f.mkdir()
        for n in ("20261215_News_A_x.md", "20261101_News_B_old.md", "AnalysisResult.md",
                  "202612_JP_輿情新聞.md", "202611_JP_輿情新聞.md"):
            (f / n).write_text(body, encoding="utf-8")
        (f / "RealHousePrice.png").write_bytes(b"\x89PNG")
        os.utime(f / "RealHousePrice.png", (0, 0))  # 很舊也不可被 purge 刪掉
        ns = argparse.Namespace(folder=str(f), today="2026-12-24", months=1, scratch=str(s), apply=False,
                                manifest=[str(s / "m*.jsonl")])
        cmd_purge(ns)
        if len(list(f.iterdir())) != 6:
            bad.append("purge dry-run 不可刪檔")
        ns.apply = True
        cmd_purge(ns)
        left = {p.name for p in f.iterdir()}
        if left != {"202611_JP_輿情新聞.md", "202612_JP_輿情新聞.md", "20261215_News_A_x.md", "AnalysisResult.md",
                    "RealHousePrice.png"}:
            bad.append(f"purge --apply 後剩 {left}")
        s.mkdir()
        (s / "m1.jsonl").write_text(json.dumps({"file": "20261215_News_A_x.html", "url": "https://e.com/a_(b)",
                                                "publisher": "A|B", "published": "2026-12-15", "type": "News"})
                                    + '\n{"file": "壞掉的一行', encoding="utf-8")
        if len(load_manifests(ns.manifest)[1]) != 1:
            bad.append("manifest 有一行壞掉時，其他行要照讀")
        cmd_finalize(ns)
        if "| A／B |" not in (f / "0.Index.md").read_text(encoding="utf-8"):
            bad.append("索引的來源欄含 | 會撐破表格")
        cmd_window(ns)
        if (s / "state_known_urls.txt").read_text(encoding="utf-8").strip() != "https://e.com/a_(b)":
            bad.append("finalize → window 的已收 URL 清單不對（含括號的網址不可截斷）")
        if cmd_check(ns) != 0:
            bad.append("check 應全部通過")
        try:
            parse_today("2026-13-01")
            bad.append("--today 日期錯誤要報錯")
        except SystemExit:
            pass
        (f / "無日期.md").write_text(body, encoding="utf-8")
        os.utime(f / "無日期.md", (0, 0))
        cmd_window(ns)
        if "窗口外待 purge：1 個" not in cap.buffer.getvalue().decode("utf-8"):
            bad.append("window 的待 purge 數要和 purge 一致（無日期前綴的檔也算）")
        (f / "無日期.md").unlink()
        nd = f / "20261216_News_A_nodate.md"
        nd.write_text(META_MARK + "\n- **發布日**：N/A\n\n---\n\n" + body, encoding="utf-8")
        if cmd_check(ns) != 1:
            bad.append("標頭沒有發布日時 check 應失敗")
        nd.unlink()
        (f / "x.pdf").write_bytes(b"%PDF")
        for enc in ("big5", "gb2312", "shift_jis", "utf-8"):
            t = f'<meta charset="{enc}">' + "房地市民中心"
            (s / "e.html").write_bytes(t.encode(enc))
            if read_text_any(s / "e.html") != t:
                bad.append(f"宣告 {enc} 的網頁要照宣告解碼")
        (s / "e.html").write_bytes('<meta charset="iso-8859-1">不動産'.encode("cp932"))
        if "不動産" not in read_text_any(s / "e.html"):
            bad.append("誤標 iso-8859-1 的日文網頁仍要解得出來")
        if cmd_check(ns) != 1:
            bad.append("殘留 PDF 時 check 應失敗")
        try:
            safe_folder(tmp)
            bad.append("safe_folder 沒擋下非 _state 資料夾")
        except SystemExit:
            pass
    for b in bad:
        out(f"FAIL {b}")
    out(f"selftest：{'FAIL' if bad else 'OK'}")
    return 1 if bad else 0


def main() -> int:
    ap = argparse.ArgumentParser(description="collectState helper")
    sub = ap.add_subparsers(dest="cmd", required=True)
    for name in ("window", "purge", "convert", "finalize", "check"):
        s = sub.add_parser(name)
        s.add_argument("--folder", required=True)
        s.add_argument("--today", help="YYYY-MM-DD，預設今天（UTC+8）")
        if name != "convert":
            s.add_argument("--months", type=int, default=WINDOW_MONTHS,
                           help=f"窗口＝保留期（月），預設 {WINDOW_MONTHS}；一般不要改")
        if name == "purge":
            s.add_argument("--apply", action="store_true")
        if name == "convert":
            s.add_argument("--scratch", required=True)
        if name == "window":
            s.add_argument("--scratch", help="輸出 state_known_urls.txt 的暫存目錄（不可在 repo 的 _state 內）")
        if name == "finalize":
            s.add_argument("--manifest", nargs="*", default=[],
                           help="一或多個 manifest 路徑，可用萬用字元（.json 陣列或 .jsonl）")
    sub.add_parser("selftest")
    a = ap.parse_args()
    return {"selftest": cmd_selftest, "window": cmd_window, "purge": cmd_purge, "convert": cmd_convert,
            "finalize": cmd_finalize, "check": cmd_check}[a.cmd](a)


if __name__ == "__main__":
    sys.exit(main())
