#!/usr/bin/env python3
"""Convert2md 步驟 4：品質檢查 + 刪檔 + 寫 <REPO>/Log/conversion_summary.md。

用法：python verify_and_report.py <SCRATCH>/convert_tasks.json
  成功（非空、CID 未超標）→ 移除指向 pdf_images/ 的死圖連結、刪來源 PDF／HTML
  CID 亂碼（佔比 ≥ 5% 或 ≥ 50 次）或 0 KB → 刪 .md、保留來源檔
  最後刪 <SCRATCH>/pdf_images/。只用標準函式庫。
"""
import json, os, re, shutil, sys
from datetime import datetime

if len(sys.argv) != 2 or sys.argv[1] in ("-h", "--help"):
    print(__doc__)
    sys.exit(0 if sys.argv[1:] in (["-h"], ["--help"]) else 2)

CID_RE = re.compile(r'\(cid:\d+\)')
# 指向暫存 pdf_images/ 的圖片連結：轉檔後圖片會被刪，連結變死鏈 → 成功的 .md 一律移除
IMG_RE = re.compile(r'^[ \t]*!\[[^\]]*\]\([^)]*pdf_images[^)]*\)[ \t]*\n?', re.M)

def strip_images(path):
    with open(path, encoding="utf-8", errors="replace") as f:
        text = f.read()
    new, n = IMG_RE.subn('', text)
    if n:
        with open(path, "w", encoding="utf-8") as f:
            f.write(new)
    return n

def cid_check(path):
    with open(path, encoding="utf-8", errors="replace") as f:
        text = f.read()
    hits = CID_RE.findall(text)
    count, total = len(hits), len(text)
    if total == 0:
        return True, 1.0, 0
    ratio = sum(len(h) for h in hits) / total
    return (ratio >= 0.05 or count >= 50), ratio, count

with open(sys.argv[1], encoding="utf-8") as f:
    data = json.load(f)

REPO, SCRATCH = data["repo"], data["scratch"]
ok, empty, cid_fail = [], [], []

for t in data["pending"]:
    md = t["md"]
    if not os.path.exists(md) or os.path.getsize(md) == 0:
        if os.path.exists(md):
            os.remove(md)
        empty.append(t)
        continue
    failed, ratio, count = cid_check(md)
    if failed:
        os.remove(md)
        t.update(cid_ratio=round(ratio * 100, 2), cid_count=count)
        cid_fail.append(t)
        continue
    t["img_links_removed"] = strip_images(md)
    if os.path.exists(t["src"]):
        os.remove(t["src"])
    ok.append(t)

img_dir = os.path.join(SCRATCH, "pdf_images")
if os.path.isdir(img_dir):
    shutil.rmtree(img_dir, ignore_errors=True)

log_dir = os.path.join(REPO, "Log")
os.makedirs(log_dir, exist_ok=True)
report = os.path.join(log_dir, "conversion_summary.md")

L = []
L.append("# PDF 轉換總結報告\n")
L.append(f"產生時間：{datetime.now():%Y-%m-%d %H:%M:%S}\n")
L.append("轉換工具：PDF `pymupdf4llm-mcp` / `convert_pdf_to_markdown`；HTML `Convert2md/scripts/html2md.py`\n")
L.append(f"掃描範圍：`{data.get('scope', REPO)}`\n")
L.append("\n## 統計\n")
L.append("| 指標 | 數量 |")
L.append("|------|------|")
L.append(f"| 總掃描檔（PDF{'+HTML' if data.get('html') else ''}） | {data['total_pdf']} |")
L.append(f"| 跳過（已轉換） | {data['skipped']} |")
L.append(f"| 本次嘗試轉換 | {len(data['pending'])} |")
L.append(f"| 成功 | {len(ok)} |")
L.append(f"| 失敗：0 KB 或未產生 | {len(empty)} |")
L.append(f"| 失敗：CID 亂碼（已刪除） | {len(cid_fail)} |")
L.append("\n## 異常清單\n")
L.append("\n### 未產生或 0 KB\n")
L.append("| 公司 | 來源檔 | 預期 .md | 原因 |")
L.append("|------|-----|---------|------|")
for t in empty:
    why = "PDF 可能加密、損毀或純掃描" if t["type"] == "pdf" else "html2md 失敗（看步驟 3a 的 FAIL 訊息）"
    L.append(f"| {t['company']} | {os.path.basename(t['src'])} | "
             f"{os.path.basename(t['md'])} | {why} |")
if not empty:
    L.append("| — | — | — | 無 |")
L.append("\n### CID 亂碼過多（.md 已刪除）\n")
L.append("| 公司 | 來源檔 | 被刪的 .md | CID 次數 | CID 佔比% |")
L.append("|------|-----|-----------|---------|----------|")
for t in cid_fail:
    L.append(f"| {t['company']} | {os.path.basename(t['src'])} | "
             f"{os.path.basename(t['md'])} | {t['cid_count']} | {t['cid_ratio']} |")
if not cid_fail:
    L.append("| — | — | — | — | 無 |")
L.append("\n### 成功轉換\n")
L.append("| 公司 | .md |")
L.append("|------|-----|")
for t in ok:
    L.append(f"| {t['company']} | {os.path.basename(t['md'])} |")
if not ok:
    L.append("| — | 無 |")

text = "\n".join(L) + "\n"
with open(report, "w", encoding="utf-8") as f:
    f.write(text)
print(text)
print(f"\n報告已寫入：{report}")
