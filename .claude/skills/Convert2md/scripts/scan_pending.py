#!/usr/bin/env python3
"""Convert2md 步驟 1：列出待轉換檔，寫 <SCRATCH>/convert_tasks.json。

用法：python scan_pending.py <REPO> <SCRATCH> [<SCOPE>] [--html]
  <SCOPE>  只掃這個資料夾（須在 REPO 內）；不填 = 整個 REPO（會連 History/、Prompt/ 一起轉，通常要填）
  --html   一併列出 .htm/.html（SEC EDGAR；edgar 印 CONVERT2MD_HTML=1 時加）
待轉換 = 同目錄下沒有同名非空 .md 的 PDF（加 --html 時含 HTML）。只用標準函式庫。
"""
import json, os, sys

if hasattr(sys.stdout, "reconfigure"):      # Windows 輸出被導向時預設 cp950，印日文檔名會中斷
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

ARGS = [a for a in sys.argv[1:] if a != "--html"]
if len(ARGS) < 2 or any(a in ("-h", "--help") for a in sys.argv[1:]):
    print(__doc__)
    sys.exit(0 if any(a in ("-h", "--help") for a in sys.argv[1:]) else 2)
HTML = "--html" in sys.argv[1:]           # 一併轉 SEC EDGAR 的 .htm/.html
REPO = os.path.abspath(ARGS[0])
SCRATCH = os.path.abspath(ARGS[1])
# 選填第 3 個參數：只掃描這個資料夾（須在 REPO 內），不填 = 整個 REPO
SCOPE = os.path.abspath(ARGS[2]) if len(ARGS) > 2 else REPO
try:
    inside = os.path.commonpath([REPO, SCOPE]) == REPO
except ValueError:  # Windows 不同磁碟
    inside = False
if not inside or not os.path.isdir(SCOPE):
    sys.exit(f"[錯誤] 掃描範圍必須是 REPO 內既有的資料夾：{SCOPE}")
SKIP_DIRS = {".git", ".github", ".claude", ".agents", "Log",
             "node_modules", "__pycache__", ".venv"}
EXTS = {".pdf": "pdf"} | ({".htm": "html", ".html": "html"} if HTML else {})

pending, skipped, total = [], 0, 0
claimed, clash = {}, []  # .md → 來源：同名的 X.htm 與 X.pdf 只能轉一個，否則互相覆寫後兩個來源都被刪
for dirpath, dirnames, filenames in os.walk(SCOPE):
    dirnames[:] = sorted(d for d in dirnames if d not in SKIP_DIRS)  # 排序，讓每次清單順序相同
    for fn in sorted(filenames):
        kind = EXTS.get(os.path.splitext(fn)[1].lower())
        if not kind:
            continue
        total += 1
        src = os.path.abspath(os.path.join(dirpath, fn))
        md = os.path.splitext(src)[0] + ".md"
        if os.path.exists(md) and os.path.getsize(md) > 0:
            skipped += 1
            continue
        if md in claimed:
            clash.append((src, claimed[md]))
            skipped += 1
            continue
        claimed[md] = src
        pending.append({
            "company": os.path.basename(dirpath),
            "type": kind,
            "src": src,
            "md": md,
            "save_path": os.path.abspath(dirpath),
        })

os.makedirs(SCRATCH, exist_ok=True)
out = os.path.join(SCRATCH, "convert_tasks.json")
with open(out, "w", encoding="utf-8") as f:
    json.dump({"repo": REPO, "scratch": SCRATCH, "scope": SCOPE, "html": HTML, "total_pdf": total,
               "skipped": skipped, "pending": pending},
              f, ensure_ascii=False, indent=2)

print(f"掃描範圍: {SCOPE}")
print(f"總檔數（PDF{'+HTML' if HTML else ''}）: {total} / 已轉換跳過: {skipped} / 待轉換: {len(pending)}")
print(f"清單檔: {out}")
for i, t in enumerate(pending, 1):
    print(f"{i}. [{t['type']}] {t['src']}")
for src, other in clash:
    print(f"[同名略過] {src}：和 {other} 會轉成同一個 .md，這次不轉、來源保留（要轉就先改名）")
