#!/usr/bin/env python3
"""collectStk Phase 1 盤點：列出公司資料夾裡已有哪些財報期別、輿情涵蓋到哪一天。

用法：
  python .claude/skills/collectStk/scripts/inventory.py <公司資料夾> [--ticker 3445] [--json]
  python .claude/skills/collectStk/scripts/inventory.py selftest   # 檔名與內容判斷的離線自檢

只讀不寫。認得統一命名與 §7.1 列出的舊命名；日股另用檔頭內容判斷實際文件種類
（有価証券報告書／半期報告書／決算短信／資産運用報告），因為舊檔常把決算短信存成 _Quarter_。
只用 Python 標準函式庫。
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

# 檔頭最早出現的關鍵字決定種類（與 edinet.py 同一套規則；決算短信封面有「半期報告書提出予定日」，不可只搜有無）
KIND_PATTERNS = [
    ("有価証券報告書", re.compile(r"有価証券報告書|Annual Securities Report")),
    ("四半期報告書", re.compile(r"四半期報告書")),
    ("半期報告書", re.compile(r"(?<!四)半期報告書(?!提出)")),
    ("決算短信", re.compile(r"決算短信|Summary of (?:Consolidated )?Financial Results"
                           r"|(?:FY\d{4}|Quarter|Semi-Annual)\s+Consolidated Financial Results", re.I)),
    ("資産運用報告", re.compile(r"資産運用報告|Asset Management Report|Semi-Annual Report", re.I)),  # J-REIT 英文版資産運用報告封面是「Semi-Annual Report」，不可被下面的 Annual Report 當成年報（2971 2026-11）
    ("10-K", re.compile(r"FORM\s+10-K\b|Form 10-K\b")),
    ("10-Q", re.compile(r"FORM\s+10-Q\b|Form 10-Q\b")),
    ("20-F", re.compile(r"FORM\s+20-F\b")),
    ("40-F", re.compile(r"FORM\s+40-F\b")),
    ("6-K", re.compile(r"FORM\s+6-K\b", re.I)),
    ("港股業績公告", re.compile(r"contents of this announcement|本公告(?:的|之)?內容", re.I)),
    ("中期報告", re.compile(r"interim report|中期報告|半年度报告", re.I)),
    ("季度報告", re.compile(r"季度报告")),  # A 股（688432）
    ("合併財務報告", re.compile(r"合併財務報告|Consolidated Financial Statements", re.I)),
    ("年報", re.compile(r"(?<!半)(?:年報|年度报告)|(?<!Semi-)Annual Report", re.I)),  # 「半年報」不是年報（00941 2026-12）
]

RULES = [  # (regex on file stem, category, period-group builder)
    (r"^(?P<t>[\w-]+?)_AnnualReport_(?P<p>\d{4})_Results(?:_EN|_HKEX)?$", "年報(業績公告)"),
    (r"^(?P<t>[\w-]+?)_Quarter_(?P<p>\d{4}(?:H1|Q[1-4]))_Results(?:_EN|_HKEX)?$", "季報(業績公告)"),
    (r"^(?P<t>[\w-]+?)_AnnualReport_(?P<p>\d{4}(?:[A-Z][a-z]{2})?)(?P<x>_EDINET|_EN|_HKEX|_EDGAR|_EX13|_EDGAR_EX13|_MOPS)?$", "年報"),
    (r"^(?P<t>[\w-]+?)_Quarter_(?P<p>\d{4}(?:Q[1-4]|H1|[A-Z][a-z]{2}))(?P<x>_EDINET|_EN|_HKEX|_EDGAR|_MOPS)?$", "季報"),
    (r"^(?P<t>[\w-]+?)_Presentation_(?P<p>.+)$", "簡報"),
    (r"^(?P<t>[\w-]+?)_annual_(?P<p>\d{4})$", "年報(舊名)"),
    (r"^(?P<t>[\w-]+?)_(?:quarter|QuarterlyReport)_(?P<p>\d{4}Q[1-4])$", "季報(舊名)"),
    (r"^(?P<t>[\w-]+?)_(?:interim|InterimReport)_(?P<p>\d{4})$", "半年報(舊名)"),
    (r"^(?P<t>[\w-]+?)_InterimResults_(?P<p>\d{4})$", "半年報(舊名業績公告)"),
    (r"^(?P<p>20\d{11})$", "港股(HKEX 編號原名)"),
    # 港股中文原檔名「{刊發日}_{FY}年年報」「{刊發日}_{FY}年中期業績公告／中期報告」（87001 2026-12：舊版沒認出，年報被列在「其他」）
    (r"^\d{8}_(?P<p>\d{4})年(?:度)?(?<!半)年報$", "年報(中文原名)"),
    (r"^\d{8}_(?P<p>\d{4})年中期(?:報告|業績公告)$", "半年報(中文原名)"),
    # TWSE 原檔名（可帶下載時間戳 _yyyyMMdd_HHmmss 與「2022年報」之類前綴；規則與 mops.py alias_patterns 一致）
    (r"^(?:.*?\D)?(?P<p>\d{4})_(?P<t>[0-9A-Za-z]+?)_\d{8}F(?:04|E4|E6)(?:_\d{8}_\d{6})?$", "年報(TWSE原名)"),
    (r"^(?P<p>\d{6})_(?P<t>[0-9A-Za-z]+?)_AI[1-3A-C](?:_\d{8}_\d{6})?$", "季報(TWSE原名)"),
    (r"^(?P<t>[\w-]+?)_(?P<p>\d{4})_annual_report$", "年報(舊名)"),
    (r"^(?P<t>[\w-]+?)_(?P<p>\d{4}Q[1-4])_quarterly_report$", "季報(舊名)"),
    (r"^(?P<t>[\w-]+?)_FY(?P<p>\d{4})_annual_results$", "決算短信(舊名)"),
    (r"^(?P<t>[\w-]+?)_FY(?P<p>\d{4}_Q[1-4])_results$", "決算短信(舊名)"),
    (r"^(?P<t>[\w-]+?)_10K_(?P<p>[\d-]+)$", "年報(10-K)"),
    (r"^(?P<t>[\w-]+?)_10Q_(?P<p>[\d-]+)$", "季報(10-Q)"),
    (r"^(?P<t>[a-z][a-z0-9.]*)-(?P<p>20\d{6})$", "SEC原檔名(看檔頭)"),
    (r"^(?P<p>\d{6}).*有価証券報告書.*$", "年報(日文原名)"),
    (r"^(?P<p>\d{4}).*有価証券報告書.*$", "年報(日文原名)"),
    (r"^(?P<p>\d{8})?_?.*決算短信.*$", "決算短信(日文原名)"),
    (r"^(?P<p>\d{4})_PublicOpinion$", "輿情(年度合併)"),
    (r"^(?P<p>\d{6})_輿情新聞$", "輿情(當月)"),
    (r"^(?P<p>20\d{2}(?:0[1-9]|1[0-2])[0-3]\d(?:[01]\d|2[0-3])(?:\d{2})?)(?:_\d+)?$", "輿情(手機存檔)"),  # yyyyMMddHH[mm][_n]，同 ArrangePublicOpinionMd §3.2
    (r"^AnalysisResult$", "分析結果"),
]
DATE_RE = re.compile(r"(20\d{2})[-/](\d{1,2})[-/](\d{1,2})")
COLLECT_MARK_RE = re.compile(r"抓取時間|最後更新|資料範圍|整理日期|查詢時間")


def content_kind(p: Path) -> str:
    if p.suffix.lower() != ".md":
        return "(未轉檔)"
    try:
        with p.open(encoding="utf-8", errors="replace") as f:
            head = f.read(12000)
    except OSError:
        return "?"
    # MdClean 的 <!-- AI-META ... --> 檔頭是工具寫的猜測（如「interim_report (半年報)」），不是文件內容，判讀前先去掉（00941 2026-12）
    head = re.sub(r"<!--\s*AI-META.*?\n-->", " ", head, flags=re.S)  # 區塊內含 "<!-- p.N -->" 範例，要比對到獨立一行的 -->
    head = re.sub(r"<!--.*?-->", " ", head, flags=re.S)[:6000]
    best = None
    for kind, pat in KIND_PATTERNS:
        m = pat.search(head)
        if m and (best is None or m.start() < best[1]):
            best = (kind, m.start())
    return best[0] if best else "?"


def latest_date(p: Path) -> str | None:
    """輿情檔內出現過、且不晚於今天的最新日期（判斷上次收集到哪一天，§8.1）。
    內文常提到未來日期（貸款到期、交割日），所以超過今天的一律排除。"""
    today = datetime.now(timezone(timedelta(hours=8))).date().isoformat()  # 台北日期；雲端容器 UTC 會差一天
    try:
        text = p.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return None
    def dates(s: str) -> list[str]:
        out = []
        for y, m, d in DATE_RE.findall(s):
            if 1 <= int(m) <= 12 and 1 <= int(d) <= 31:
                out.append(f"{y}-{int(m):02d}-{int(d):02d}")
        return [x for x in out if x <= today]

    # 先看收集標記行（§8.4 範本的抓取時間／最後更新／資料範圍、彙整檔的整理日期）：
    # 內文提到的已過期限日（如「重整方案期延到 2026-12-11」）會被誤當成收集日（1521 2026-12）。
    marked = [d for line in text.splitlines() if COLLECT_MARK_RE.search(line) for d in dates(line)]
    ds = marked or dates(text)
    return max(ds) if ds else None


def classify(p: Path) -> dict:
    stem = p.stem
    for rx, cat in RULES:
        m = re.match(rx, stem, re.I if "舊名" in cat else 0)
        if m:
            g = m.groupdict()
            return {"file": p.name, "category": cat, "period": g.get("p") or "",
                    "ticker": g.get("t") or "", "edinet_suffix": bool(g.get("x"))}
    return {"file": p.name, "category": "其他", "period": "", "ticker": "", "edinet_suffix": False}


def selftest() -> int:
    """改 RULES／KIND_PATTERNS 後必跑：每種命名各一例，加上曾經判錯的例子。"""
    import tempfile
    names = {
        "UHS_AnnualReport_2025": ("年報", "2025"), "3445_AnnualReport_2025_EDINET": ("年報", "2025"),
        "2971_AnnualReport_2026Jul": ("年報", "2026Jul"), "UHS_Quarter_2026Q3": ("季報", "2026Q3"),
        "02318_Quarter_2026H1_HKEX": ("季報", "2026H1"), "02318_AnnualReport_2025_Results": ("年報(業績公告)", "2025"),
        "00941_AnnualReport_2025_EN": ("年報", "2025"), "00941_Quarter_2026Q3_Results_EN": ("季報(業績公告)", "2026Q3"),
        "2026042200516": ("港股(HKEX 編號原名)", "2026042200516"),
        "20260428_2025年年報": ("年報(中文原名)", "2025"), "20250828_2025年中期報告": ("半年報(中文原名)", "2025"),
        "2022年報2022_2245_20230601F04": ("年報(TWSE原名)", "2022"), "202603_2881_AI1": ("季報(TWSE原名)", "202603"),
        "evtc-20260630": ("SEC原檔名(看檔頭)", "20260630"), "UHS_10Q_2026-03-31": ("季報(10-Q)", "2026-03-31"),
        "7203_FY2026_annual_results": ("決算短信(舊名)", "2026"), "7203_FY2026_Q3_results": ("決算短信(舊名)", "2026_Q3"),
        "202612_輿情新聞": ("輿情(當月)", "202612"), "2025_PublicOpinion": ("輿情(年度合併)", "2025"),
        "2026122617": ("輿情(手機存檔)", "2026122617"), "202610231417_1": ("輿情(手機存檔)", "202610231417"), "20260627": ("其他", ""),
        "sector": ("其他", ""),
    }
    heads = {
        "決算短信\n半期報告書提出予定日 2026年11月14日": "決算短信", "半期報告書\n第38期": "半期報告書",
        "Semi-Annual Report\nAnnual Report": "資産運用報告", "2026 年半年報": "?", "2025 年報": "年報",
        "FINANCIAL SUMMARY\nFY2025 Consolidated Financial Results": "決算短信",
        "2025 年年度报告": "年報", "2026 年半年度报告": "中期報告", "2026 年第三季度报告": "季度報告",
        "<!-- AI-META\nkind: interim_report 中期報告\n-->\n2025 Annual Report": "年報",
    }
    bad = [f"{n}：{got}，應為 {want}" for n, want in names.items()
           if (got := (classify(Path(n + ".md"))["category"], classify(Path(n + ".md"))["period"])) != want]
    with tempfile.TemporaryDirectory() as tmp:
        f = Path(tmp) / "x.md"
        for text, want in heads.items():
            f.write_text(text, encoding="utf-8")
            if (got := content_kind(f)) != want:
                bad.append(f"內容「{text[:20]!r}」：{got}，應為 {want}")
        f.write_text("重整延到 2026-11-30\n> 抓取時間：2026-10-05\n到期 2099-01-01\n", encoding="utf-8")
        if latest_date(f) != "2026-10-05":
            bad.append(f"latest_date：{latest_date(f)}，應為 2026-10-05")
    for b in bad:
        print("FAIL", b)
    print(f"selftest：{'FAIL' if bad else 'OK'}（{len(names) + len(heads) + 1} 個案例）")
    return 1 if bad else 0


def main() -> None:
    if hasattr(sys.stdout, "reconfigure"):  # Windows 輸出被導向時預設 cp950，印「⚠」或日文檔名會中斷
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    if sys.argv[1:] == ["selftest"]:
        sys.exit(selftest())
    ap = argparse.ArgumentParser(description="collectStk 公司資料夾盤點")
    ap.add_argument("folder")
    ap.add_argument("--ticker", help="把代碼不同的檔標成「另一市場代碼」（雙重上市資料夾會混有另一市場代碼，如 3445 / 688432）")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    folder = Path(a.folder)
    if not folder.is_dir():
        sys.exit(f"[inventory] 資料夾不存在：{folder}（新公司 → 依 §6 建立）")

    rows = []
    for p in sorted(folder.iterdir()):
        if not p.is_file() or p.suffix.lower() not in (".md", ".pdf", ".html", ".htm"):
            continue
        r = classify(p)
        if r["category"].startswith("SEC原檔名"):  # evtc-20260630.md：檔名看不出年報或季報 → 看檔頭
            k = content_kind(p)
            r["category"] = ("年報(SEC原檔名)" if k in ("10-K", "20-F", "40-F") else
                             "季報(SEC原檔名)" if k in ("10-Q", "6-K") else "其他")
        if r["category"].startswith(("年報", "季報", "半年報", "決算短信", "港股")):
            r["content"] = content_kind(p)
        if r["category"].startswith("輿情"):
            r["latest_date"] = latest_date(p)
        r["size_kb"] = round(p.stat().st_size / 1024)
        if a.ticker and r["ticker"] and r["ticker"].upper() != a.ticker.upper():
            r["other_ticker"] = True
        rows.append(r)

    pdf_pending = [r["file"] for r in rows if r["file"].lower().endswith(".pdf")
                   and not (folder / (Path(r["file"]).stem + ".md")).exists()]
    tiny = [r["file"] for r in rows if r["size_kb"] < 10 and r["category"].startswith(("年報", "季報"))]
    empty = [p.name for p in folder.iterdir() if p.is_file() and p.stat().st_size == 0]
    summary = {"folder": str(folder.resolve()), "files": rows, "pdf_not_converted": pdf_pending,
               "suspicious_small_reports": tiny, "empty_files": empty}
    if a.json:
        print(json.dumps(summary, ensure_ascii=False, indent=2))
        return

    print(f"# 盤點：{folder.resolve()}")
    for cat_prefix in ("年報", "季報", "半年報", "港股", "決算短信", "簡報", "輿情", "分析結果", "其他"):
        sel = [r for r in rows if r["category"].startswith(cat_prefix)]
        if not sel:
            continue
        print(f"\n## {cat_prefix}")
        for r in sorted(sel, key=lambda r: r["period"], reverse=True):
            extra = []
            if r.get("content"):
                extra.append(f"內容={r['content']}")
            if r.get("latest_date"):
                extra.append(f"最新日期={r['latest_date']}")
            if r.get("other_ticker"):
                extra.append("另一市場代碼")
            print(f"- {r['period'] or '-':<10} {r['file']}  ({r['size_kb']} KB{'; ' + '; '.join(extra) if extra else ''})")
    if pdf_pending:
        print("\n⚠ 尚未轉 Markdown 的 PDF：" + "、".join(pdf_pending) + " → Phase 4 Convert2md")
    if empty:
        print("\n⚠ 0 byte 空檔：" + "、".join(empty) + " → 報告 §4 註明，確認無用後刪除")
    if tiny:
        print("\n⚠ 小於 10KB 的財報檔（可能是封鎖頁或殘檔，§7.2）：" + "、".join(tiny))


if __name__ == "__main__":
    main()
