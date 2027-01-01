#!/usr/bin/env python3
"""Convert2md 步驟 4：品質檢查 + 刪檔 + 寫 <REPO>/Log/conversion_summary.md。

用法：python verify_and_report.py <SCRATCH>/convert_tasks.json
      python verify_and_report.py selftest        # 離線自檢（含 scan_pending.py、html2md.py）
  成功（文字 ≥ 200 字、CID 未超標）→ 移除指向 pdf_images/ 的死圖連結、刪來源 PDF／HTML
  CID 亂碼（佔比 ≥ 5% 或 ≥ 50 次）、0 KB 或文字過少 → 刪 .md、保留來源檔
  最後刪 <SCRATCH>/pdf_images/。只用標準函式庫。
"""
import json, os, re, shutil, subprocess, sys, tempfile
from datetime import datetime, timedelta, timezone

MIN_CHARS = 200  # 不含空白與圖片連結；掃描檔沒有文字層時只會轉出零星字，此時刪來源會遺失內容
CID_RE = re.compile(r'\(cid:\d+\)')
# 指向暫存 pdf_images/ 的圖片連結：轉檔後圖片會被刪，連結變死鏈 → 成功的 .md 一律移除
IMG_RE = re.compile(r'^[ \t]*!\[[^\]]*\]\([^)]*pdf_images[^)]*\)[ \t]*\n?', re.M)


def read(path):
    with open(path, encoding="utf-8", errors="replace") as f:
        return f.read()


def cid_check(text):
    hits = CID_RE.findall(text)
    ratio = sum(map(len, hits)) / max(len(text), 1)
    return ratio >= 0.05 or len(hits) >= 50, ratio, len(hits)


def process(data):
    """逐檔檢查並刪檔；回傳 (ok, empty, cid_fail)。"""
    ok, empty, cid_fail = [], [], []
    for t in data["pending"]:
        md = t["md"]
        raw = read(md) if os.path.exists(md) else None
        if not raw:
            if raw is not None:
                os.remove(md)
            t["why"] = ("PDF 可能加密、損毀或純掃描" if t["type"] == "pdf"
                        else "html2md 失敗（看步驟 3a 的 FAIL 訊息）")
            empty.append(t)
            continue
        failed, ratio, count = cid_check(raw)
        if failed:
            os.remove(md)
            t.update(cid_ratio=round(ratio * 100, 2), cid_count=count)
            cid_fail.append(t)
            continue
        text, t["img_links_removed"] = IMG_RE.subn('', raw)
        chars = len(re.sub(r"\s+", "", text))
        if chars < MIN_CHARS:
            os.remove(md)
            t["why"] = f"只轉出 {chars} 字（< {MIN_CHARS}），多半是純掃描檔或封鎖頁；來源檔已保留"
            empty.append(t)
            continue
        if t["img_links_removed"]:
            with open(md, "w", encoding="utf-8") as f:
                f.write(text)
        if os.path.exists(t["src"]):
            os.remove(t["src"])
        ok.append(t)
    shutil.rmtree(os.path.join(data["scratch"], "pdf_images"), ignore_errors=True)
    return ok, empty, cid_fail


def table(header, rows):
    cells = [[str(c).replace("|", "／") for c in r] for r in rows] or [["—"] * (len(header) - 1) + ["無"]]
    return ["| " + " | ".join(r) + " |" for r in [header, ["---"] * len(header), *cells]]


def report_text(data, ok, empty, cid_fail):
    name = os.path.basename
    L = ["# PDF 轉換總結報告", "",
         f"產生時間：{datetime.now(timezone(timedelta(hours=8))):%Y-%m-%d %H:%M:%S}（台北時間）", "",
         "轉換工具：PDF `pymupdf4llm-mcp` / `convert_pdf_to_markdown`；HTML `Convert2md/scripts/html2md.py`", "",
         f"掃描範圍：`{data.get('scope', data['repo'])}`", "", "## 統計", ""]
    L += table(["指標", "數量"], [
        (f"總掃描檔（PDF{'+HTML' if data.get('html') else ''}）", data["total_pdf"]),
        ("跳過（已轉換）", data["skipped"]), ("本次嘗試轉換", len(data["pending"])), ("成功", len(ok)),
        ("失敗：未產生、0 KB 或文字過少", len(empty)), ("失敗：CID 亂碼（已刪除）", len(cid_fail))])
    L += ["", "## 異常清單", "", "### 未產生、0 KB 或文字過少", ""]
    L += table(["公司", "來源檔", "預期 .md", "原因"],
               [(t["company"], name(t["src"]), name(t["md"]), t["why"]) for t in empty])
    L += ["", "### CID 亂碼過多（.md 已刪除）", ""]
    L += table(["公司", "來源檔", "被刪的 .md", "CID 次數", "CID 佔比%"],
               [(t["company"], name(t["src"]), name(t["md"]), t["cid_count"], t["cid_ratio"]) for t in cid_fail])
    L += ["", "### 成功轉換", ""]
    L += table(["公司", ".md"], [(t["company"], name(t["md"])) for t in ok])
    return "\n".join(L) + "\n"


def run(tasks):
    data = json.loads(read(tasks))
    result = process(data)
    text = report_text(data, *result)
    os.makedirs(os.path.join(data["repo"], "Log"), exist_ok=True)
    report = os.path.join(data["repo"], "Log", "conversion_summary.md")
    with open(report, "w", encoding="utf-8") as f:
        f.write(text)
    print(text)
    print(f"\n報告已寫入：{report}")
    return result


def selftest():
    """暫存資料夾裡放假 PDF，跑 scan_pending → 本檔，確認誰被刪、誰被留；另測同名來源與 html2md。"""
    here = os.path.dirname(os.path.abspath(__file__))
    scan = os.path.join(here, "scan_pending.py")
    body = "營業收入 1,234 " * 40
    cases = {  # 檔名: (轉出的 .md 內容, 來源 PDF 要留嗎, .md 要留嗎)
        "good": (body, False, True), "image": ("![](/s/pdf_images/a.png)\n" + body, False, True),
        "scan": ("- 1 -\n![](/s/pdf_images/b.png)\n", True, False), "cid": (body + "(cid:1)" * 60, True, False),
        "none": (None, True, False)}
    bad = []
    with tempfile.TemporaryDirectory() as tmp:
        co, scratch = os.path.join(tmp, "repo", "UHS"), os.path.join(tmp, "s")
        os.makedirs(co)
        for n in [*cases, "done"]:
            open(os.path.join(co, n + ".pdf"), "wb").write(b"%PDF")
        open(os.path.join(co, "done.md"), "w").write("x")  # 已轉換：不可列入
        r = subprocess.run([sys.executable, scan, os.path.join(tmp, "repo"), scratch, co],
                           capture_output=True, text=True, encoding="utf-8",
                           env=dict(os.environ, PYTHONIOENCODING="utf-8"))
        data = json.loads(read(os.path.join(scratch, "convert_tasks.json"))) if r.returncode == 0 else {"pending": []}
        if sorted(os.path.basename(t["src"])[:-4] for t in data["pending"]) != sorted(cases):
            bad.append("scan_pending 清單不對")
        else:
            for n, (md, *_) in cases.items():
                if md is not None:
                    open(os.path.join(co, n + ".md"), "w", encoding="utf-8").write(md)
            text = report_text(data, *process(data))
            for n, (_, src, md) in cases.items():
                got = tuple(os.path.exists(os.path.join(co, n + e)) for e in (".pdf", ".md"))
                if got != (src, md):
                    bad.append(f"{n}：(PDF, md) 保留狀態 {got}，應為 {(src, md)}")
            if "pdf_images" in read(os.path.join(co, "image.md")):
                bad.append("image：死圖連結沒移除")
            if "只轉出 3 字" not in text or not os.path.exists(os.path.join(co, "done.pdf")):
                bad.append("報告原因或已轉換檔處理不對")
        # 同名的 X.htm 與 X.pdf 只能列一個（列兩個會互相覆寫 .md，然後兩個來源都被刪）；檔名含日文時 cp950 不可中斷
        dup, name = os.path.join(tmp, "repo", "CF"), "説明資料"
        os.makedirs(dup)
        for ext, text in ((".htm", "<table><tr><td>A</td><td/><td>7</td></tr><tr><td>B</td><td>5</td><td>8</td></tr>"),
                          (".pdf", "%PDF")):
            open(os.path.join(dup, name + ext), "w", encoding="utf-8").write(text)
        r = subprocess.run([sys.executable, scan, os.path.join(tmp, "repo"), scratch, dup, "--html"],
                           capture_output=True, env=dict(os.environ, PYTHONIOENCODING="cp950"))
        pend = json.loads(read(os.path.join(scratch, "convert_tasks.json")))["pending"]
        if r.returncode or [os.path.splitext(t["src"])[1] for t in pend] != [".htm"]:
            bad.append(f"同名 .htm／.pdf：應只列 .htm，得到 {[t['src'] for t in pend]}（結束碼 {r.returncode}）")
        # html2md：沒有 </table> 的檔仍要輸出表格，<td/> 要占一欄
        md = os.path.join(dup, name + ".md")
        subprocess.run([sys.executable, os.path.join(here, "html2md.py"), md[:-3] + ".htm", md], capture_output=True)
        if not os.path.exists(md) or "| A |  | 7 |" not in read(md):
            bad.append("html2md：未關閉的表格或 <td/> 處理不對")
        # html2md：rowspan 要在下一列占欄；宣告 iso-8859-1 的檔其實是 cp1252
        with open(md[:-3] + ".htm", "wb") as f:
            f.write(b'<meta charset="iso-8859-1"><p>Company\x92s</p><table><tr><td rowspan="2">Item</td><td>2026</td></tr>'
                    b'<tr><td>USD</td></tr><tr><td>Debt</td><td>7</td></tr></table>')
        subprocess.run([sys.executable, os.path.join(here, "html2md.py"), md[:-3] + ".htm", md], capture_output=True)
        if "|  | USD |" not in read(md) or "Company’s" not in read(md):
            bad.append("html2md：rowspan 沒占欄，或 iso-8859-1 沒當成 cp1252")
    for b in bad:
        print("FAIL", b)
    print(f"selftest：{'FAIL' if bad else 'OK'}（{len(cases) + 3} 個案例）")
    return 1 if bad else 0


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    args = sys.argv[1:]
    if len(args) != 1 or args[0] in ("-h", "--help"):
        print(__doc__)
        sys.exit(0 if args in (["-h"], ["--help"]) else 2)
    sys.exit(selftest() if args[0] == "selftest" else (run(args[0]), 0)[1])
