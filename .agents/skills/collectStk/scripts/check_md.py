#!/usr/bin/env python3
"""collectStk §7.2 財報 Markdown 驗證（Convert2md 之後、或 Apify/手動轉檔之後跑）。

用法：
  python .claude/skills/collectStk/scripts/check_md.py --names "ＯＡＴアグリオ,OAT Agrio,4979" \
      [--source "https://..."] <file.md> [<file.md> ...]
  python .claude/skills/collectStk/scripts/check_md.py selftest

每個檔：
  1. 大小 < 10KB → FAIL（多半是封鎖頁或殘檔）
  2. `(cid:` 次數 ≥ 50 或佔比 ≥ 5% → FAIL（字型缺字，無法修復，改抓英文版或換來源）
  3. 前 15,000 字（約前 4 頁）找不到任何一個 --names → FAIL（抓錯公司）
     英數名稱要整個字相符（CF 不會誤中 CFO、2881 不會誤中 12881）；Inc.、Ltd. 這類法人字尾不算公司名
  4. 刪除指向暫存 pdf_images/ 的圖片連結行（就地修改）
  5. 有 --source 且檔頭沒有來源註記 → 在第一行插入 `<!-- Source: ... -->`
只回報、不刪檔：FAIL 的檔由 AI 依 §7.2 處置並寫進報告 §4。結束碼：全部 PASS = 0，否則 1。
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

CID_RE = re.compile(r"\(cid:\d+\)")
IMG_RE = re.compile(r"^\s*!\[[^\]]*\]\([^)]*pdf_images[^)]*\)\s*$")


def _norm(s: str) -> str:
    import unicodedata
    return unicodedata.normalize("NFKC", s).lower()


# 「CF Industries Holdings, Inc.」以逗號切開會多出「Inc.」，任何美股財報都有，不可當成公司名
GENERIC = {"inc", "ltd", "limited", "llc", "plc", "corp", "corporation", "co", "co.,ltd", "s.a", "n.v", "lp", "l.p"}


def _has_name(name: str, head: str) -> bool:
    """name 是否出現在 head（已 _norm）。頭尾是英文字母或數字時，同類字元不可相連。"""
    n = _norm(name).strip()
    if not n or n.rstrip(".") in GENERIC:
        return False
    edge = lambda c: "[a-z]" if c.isascii() and c.isalpha() else r"\d" if c.isdigit() else "(?!)"
    return re.search(f"(?<!{edge(n[0])}){re.escape(n)}(?!{edge(n[-1])})".replace("(?<!(?!))", ""), head) is not None


def check(p: Path, names: list[str], source: str | None) -> tuple[bool, list[str]]:
    notes: list[str] = []
    if not p.is_file():
        return False, ["檔案不存在"]
    text = p.read_text(encoding="utf-8", errors="replace")
    ok = True

    lines = text.split("\n")
    kept = [l for l in lines if not IMG_RE.match(l)]
    removed = len(lines) - len(kept)
    if removed:
        notes.append(f"已移除 {removed} 行 pdf_images 圖片連結")
    if source and "Source:" not in "\n".join(kept[:5]) and "來源：" not in "\n".join(kept[:5]):
        kept.insert(0, f"<!-- Source: {source} -->")
        notes.append("已補來源標頭")
    if removed or len(kept) != len(lines):
        text = "\n".join(kept)
        p.write_text(text, encoding="utf-8")

    size = p.stat().st_size
    if size < 10 * 1024:
        ok = False
        notes.append(f"FAIL 檔案只有 {size} bytes（< 10KB）")
    hits = CID_RE.findall(text)
    ratio = sum(map(len, hits)) / max(len(text), 1)
    if len(hits) >= 50 or ratio >= 0.05:
        ok = False
        notes.append(f"FAIL CID 亂碼 {len(hits)} 次（{ratio:.1%}）")
    elif hits:
        notes.append(f"CID {len(hits)} 次（未達門檻）")
    if names:
        head = _norm(text[:15000])
        if not any(_has_name(n, head) for n in names):
            ok = False
            notes.append("FAIL 前 15,000 字找不到公司名稱／代碼：" + "、".join(names) + "（刪檔前先確認 --names 含檔內語言的公司全名）")
    else:
        notes.append("注意：沒給 --names，沒檢查是不是抓錯公司")
    return ok, notes


def selftest() -> int:
    import tempfile
    body = "ＯＡＴアグリオ 2026年 決算\n" + "本文" * 4000 + "\n"
    bad = []
    with tempfile.TemporaryDirectory() as tmp:
        d = Path(tmp)
        cases = [("good", body, ["OATアグリオ"], True), ("wrong_company", body, ["Toyota"], False),
                 ("too_small", "短", [], False), ("cid", body + "(cid:12)" * 60, ["OAT"], False),
                 ("short_ticker", "Our CFO, 12881 units, Widget, Inc.\n" + body, ["CF Industries", "Inc.", "CF", "2881"], False),
                 ("ticker_ok", "(NYSE: CF) HK2881\n" + body, ["CF"], True), ("code_ok", "HK2881\n" + body, ["2881"], True)]
        for name, text, names, want in cases:
            f = d / f"{name}.md"
            f.write_text(text, encoding="utf-8")
            ok, notes = check(f, names, None)
            if ok != want:
                bad.append(f"{name}：得到 {ok}，應為 {want}（{notes}）")
        f = d / "src.md"
        f.write_text("![x](/tmp/pdf_images/a.png)\n" + body, encoding="utf-8")
        check(f, ["OAT"], "https://e.com/a")
        check(f, ["OAT"], "https://e.com/a")          # 跑兩次也只能有一個來源標頭
        text = f.read_text(encoding="utf-8")
        if text.count("<!-- Source: https://e.com/a -->") != 1 or "pdf_images" in text:
            bad.append("來源標頭或圖片連結處理不對")
    for b in bad:
        print(f"FAIL {b}")
    print(f"selftest：{'FAIL' if bad else 'OK（8 個案例）'}")
    return 1 if bad else 0


def main() -> None:
    if hasattr(sys.stdout, "reconfigure"):  # Windows 輸出被導向時預設 cp950，印「⚠」或日文檔名會中斷
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    if sys.argv[1:] == ["selftest"]:
        sys.exit(selftest())
    ap = argparse.ArgumentParser(description="collectStk 財報 Markdown 驗證")
    ap.add_argument("files", nargs="+")
    ap.add_argument("--names", default="", help="公司名稱／英文名／代碼，逗號分隔，任一出現即通過")
    ap.add_argument("--source", help="原始來源網址（檔頭沒有來源註記時補上）")
    a = ap.parse_args()
    names = [n.strip() for n in a.names.split(",") if n.strip()]
    all_ok = True
    for f in a.files:
        ok, notes = check(Path(f), names, a.source)
        all_ok &= ok
        print(f"{'PASS' if ok else 'FAIL'}  {f}" + (f"  — {'；'.join(notes)}" if notes else ""))
    sys.exit(0 if all_ok else 1)


if __name__ == "__main__":
    main()
