#!/usr/bin/env python3
"""LatestNewsResult.md 機械驗收（規則見 Analysis/LatestNews.md Step 7）。

檢查範圍：全檔行數（≤ 800）、表頭（時間戳／覆蓋期間／匯率）、八大區結構、零表格、1.1 短句、排行榜
（編號、日期、分級、分數、欄位、排序、降溫、篇幅）、⑤ 每股化、港股每股港幣化、
傳聞日期、下一輪項目、第四區持股完整。

用法（在 REPO_ROOT 執行）：
    python Analysis/LatestNews_check.py --today 2026-09-30 --prev "2026/09/30 23:41:07"
    --today 省略 = 取台北今天；--prev 省略 = 不檢查「晚於上一版」；--file 可指定其他檔；
    --days 窗口天數（預設 30，CUTOFF = TODAY − days）。
輸出最後一行「問題 0 個」才算通過；有問題時 exit code = 1。

列出本輪持股（Step 1，每輪開頭跑一次）：
    python Analysis/LatestNews_check.py --list
    每行：資料夾｜代號｜市場（HK/JP/TW/US/?）｜本地分析檔有無｜本地輿情檔

"""
import argparse
import datetime as dt
import os
import re
import sys

NON_COMPANY = {"History", "Log", "Prompt", "Analysis", "Invest", "StkScreenerResult",
               "HkReitScreenerResult", "JpReitScreenerResult"}
ZONES = "一二三四五六七八"
MAX_LINES = 800                                             # 全檔行數上限
NEED = {"HIGH": "①②③④⑤⑥⑦⑧⑨⑩", "MEDIUM": "①②④⑤⑧⑩", "LOW": "①⑤⑩"}
RANK = {"HIGH": 0, "MEDIUM": 1, "LOW": 2}
MAX_ITEMS = 60                                              # 第二區上限（HIGH 不計）
COOL_DAYS = 14                                              # 超過幾天且「急」= 0 → 降溫
ITEM = re.compile(r"^- (?:🔴|🟢|⚪)")                     # 排行榜條目的標題行
FIELD = re.compile(r"^\s+- \*\*([①-⑩])")                  # W3 欄位行
P_ITEM = re.compile(r"^- \*\*(P[012])｜")                  # 下一輪項目
HK_CODE = re.compile(r"(?<![\d.,])(?:0\d{4}|87001)(?![\d])")   # 港股代號（5 位數）
HOLD = re.compile(r"^\s+- (?:\*\*)?([0-9A-Z][0-9A-Z\-]*)")     # ⑤ 子條目開頭的持股代號
# 每股／每單位／每口 後面接的金額與幣別（只抓「每X 數字 幣別」這種寫法）
PS_CCY = re.compile(r"每(?:股|單位|口)[^0-9＋+−\-\n]{0,6}[＋+−\-]?\s*\d[\d.,]*"
                    r"(?:\s*[~～]\s*[＋+−\-]?\d[\d.,]*)?\s*(HKD|港元|港幣|RMB|CNY|人民幣|元)")
PS_OK = re.compile(r"每(?:股|單位|口)|無法量化|未每股化|影響可忽略")
HKD = re.compile(r"HKD|港元|港幣")


def holdings(root):
    """REPO_ROOT 根目錄的股票資料夾（排除 NON_COMPANY 與 . 開頭），回傳 (資料夾, 代號)。"""
    out = []
    for name in sorted(os.listdir(root)):
        if name.startswith(".") or name in NON_COMPANY or name.endswith("_state") or not os.path.isdir(os.path.join(root, name)):
            continue
        code = re.match(r"^\d+", name)
        out.append((name, code.group(0) if code else re.match(r"^[A-Za-z\-]+", name).group(0)))
    return out


def market(root, name, code):
    """5 位數 = HK；英文代碼 = US（-KY 結尾 = TW）；4 位數看本地檔內容判斷 JP/TW。"""
    if re.fullmatch(r"\d{5}", code):
        return "HK"
    if code.upper().endswith("-KY"):
        return "TW"
    if not code.isdigit():
        return "US"
    text = ""
    for f in sorted(os.listdir(os.path.join(root, name))):
        if f.endswith(".md"):
            with open(os.path.join(root, name, f), encoding="utf-8", errors="ignore") as fh:
                text += fh.read(20000)
    jp = len(re.findall(r"東證|東京證券|TSE|円|JPY", text))
    tw = len(re.findall(r"證交所|TWSE|TPEx|櫃|新台幣|TWD", text))
    return "JP" if jp > tw else "TW" if tw > jp else "?"


def list_holdings(root):
    rows = holdings(root)
    for name, code in rows:
        d = os.path.join(root, name)
        files = os.listdir(d)
        po = sorted(f for f in files if f.endswith("PublicOpinion.md") or "輿情" in f)
        has = "有" if "AnalysisResult.md" in files else "無"
        print(f"{name}｜{code}｜{market(root, name, code)}｜本地分析：{has}｜輿情：{'、'.join(po) or '無'}")
    print(f"共 {len(rows)} 檔")


def main():
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass
    here = os.path.dirname(os.path.abspath(__file__))
    ap = argparse.ArgumentParser()
    ap.add_argument("--file", default=os.path.join(here, "LatestNewsResult.md"))
    ap.add_argument("--root", default=os.path.dirname(here))
    ap.add_argument("--today")
    ap.add_argument("--prev")
    ap.add_argument("--days", type=int, default=30)
    ap.add_argument("--list", action="store_true", help="只列出根目錄股票資料夾後結束")
    a = ap.parse_args()
    if a.list:
        list_holdings(a.root)
        return

    taipei = dt.timezone(dt.timedelta(hours=8))
    today = dt.date.fromisoformat(a.today) if a.today else dt.datetime.now(taipei).date()
    cutoff = today - dt.timedelta(days=a.days)
    lines = open(a.file, encoding="utf-8").read().splitlines()
    err = []

    def news_date(mmdd):
        """[MM-DD] 補年份：晚於 TODAY 就視為去年（處理跨年）。"""
        m, d = map(int, mmdd.split("-"))
        x = dt.date(today.year, m, d)
        return x if x <= today else dt.date(today.year - 1, m, d)

    # 0. 行數
    if len(lines) > MAX_LINES:
        err.append(f"全檔 {len(lines)} 行，超過上限 {MAX_LINES}（依 LatestNews.md Step 4「篇幅」的順序精簡）")

    # 1. 時間戳與表頭
    ts = re.fullmatch(r"(\d{4}/\d{2}/\d{2} \d{2}:\d{2}:\d{2}) \(UTC\+8\)", lines[0].strip()) if lines else None
    if not ts:
        err.append("第一行不是 `YYYY/MM/DD HH:MM:SS (UTC+8)`")
    elif a.prev and ts.group(1) <= a.prev.strip():
        err.append(f"時間戳 {ts.group(1)} 沒有晚於上一版 {a.prev}")
    if not any("上一版：" in l and "整份重寫" in l for l in lines[:15]):
        err.append("表頭缺「上一版：PREV_TS｜本版：整份重寫」")
    if not any("匯率：" in l and HKD.search(l) for l in lines[:15]):
        err.append("表頭缺「匯率：1 USD = X HKD｜1 RMB = X HKD…（日期、來源）」")
    if not any(f"覆蓋期間：{cutoff}" in l for l in lines[:15]):
        err.append(f"表頭「覆蓋期間」起日應為 CUTOFF {cutoff}（窗口 {a.days} 天）")

    # 2. 八大區各 1 次、順序固定
    heads = "".join(l[3] for l in lines if re.match(r"^## [一二三四五六七八]、", l))
    if heads != ZONES:
        err.append(f"大區應為「{ZONES}」各 1 次且依序，實際為「{heads}」")

    # 3. 逐行掃描
    zone, sub, cur, items, top5, fresh, rumors, plans = None, None, None, [], [], [], [], []
    zone_text = {z: [] for z in ZONES}
    for i, line in enumerate(lines, 1):
        if re.match(r"^\s*\|.*\|\s*$", line) or re.search(r"\|\s*:?-{3,}", line):
            err.append(f"第 {i} 行疑似 Markdown 表格")
        if line.startswith("## "):
            zone = line[3] if line[3] in ZONES else None
            sub, cur = None, None
            continue
        if line.startswith("### "):
            sub = line[4:7]
        if zone:
            zone_text[zone].append(line)
        if zone == "一" and sub == "1.1" and line.startswith("- ") and len(line) > 90:
            err.append(f"第 {i} 行 1.1 句子太長（{len(line)} 字，上限 90）：三句話要白話、短句、最多 1–2 個數字")
        if zone == "一" and sub == "1.2" and ITEM.match(line):
            n = re.search(r"\*\*N(\d+)｜", line)
            top5.append(f"N{n.group(1)}" if n else "?")
        elif zone == "一" and sub == "1.3" and line.startswith("- 🆕"):
            n = re.search(r"\*\*N(\d+)｜", line)
            fresh.append((i, int(n.group(1)) if n else None))
        elif zone == "二":
            if line.startswith("#"):
                cur = None
            elif ITEM.match(line):
                n = re.search(r"\*\*N(\d+)｜\[(\d{2}-\d{2})\]", line)
                lv = re.search(r"重要性：(HIGH|MEDIUM|LOW)", line)
                sc = re.search(r"分數：(\d+)（幅(\d)\s*廣(\d)\s*急(\d)\s*險(\d)\s*注(\d)）", line)
                cur = {"t": line.strip()[:50], "i": i, "n": n, "lv": lv, "sc": sc, "has": set(), "src": "",
                       "new": "🆕" in line, "cool": "（降溫）" in line, "lines": [(i, line)], "f5": [], "fld": None}
                items.append(cur)
            elif cur and (m := FIELD.match(line)):
                cur["has"].add(m.group(1))
                cur["fld"] = m.group(1)
                cur["lines"].append((i, line))
                if m.group(1) == "⑩":
                    cur["src"] = line
                if m.group(1) == "⑤" and line.split("：", 1)[-1].strip():
                    cur["f5"].append((i, line))           # ⑤ 寫在同一行（LOW 常見）
            elif cur and line.strip():
                cur["lines"].append((i, line))
                if cur["fld"] == "⑤" and line.startswith("    "):
                    cur["f5"].append((i, line))           # ⑤ 的逐檔子條目
        elif zone == "五" and (m := P_ITEM.match(line)):
            cur = {"t": line.strip()[:50], "has": set()}
            plans.append(cur)
        elif zone == "五" and cur and (m := re.match(r"^\s+- \*\*(觸發|交給|要回答|建立日)\*\*：(.*)", line)):
            cur["has"].add(m.group(1))
            if m.group(1) == "建立日":
                cur["built"] = m.group(2).strip()
        elif zone == "六" and line.startswith("- ⚠️"):
            rumors.append((i, line))

    # 4. 排行榜：編號、日期、分級、分數、欄位、來源、排序
    if not items:
        err.append("第二區排行榜 0 則：可能沒用新骨架（標題行要以 🔴/🟢/⚪ 開頭），或真的沒新聞（要在第八區寫明原因）")
    for k, it in enumerate(items, 1):
        t = it["t"]
        if not it["n"]:
            err.append(f"第 {it['i']} 行標題缺「N#｜[MM-DD]」（單一日期）：{t}")
        else:
            if int(it["n"].group(1)) != k:
                err.append(f"編號應為 N{k}：{t}")
            if news_date(it["n"].group(2)) < cutoff:
                err.append(f"日期 {it['n'].group(2)} 早於 CUTOFF {cutoff}：{t}")
        if not it["lv"] or not it["sc"]:
            err.append(f"缺「重要性」或「分數（幅廣急險注）」：{t}")
            continue
        total, parts = int(it["sc"].group(1)), [int(x) for x in it["sc"].groups()[1:]]
        if total != sum(parts):
            err.append(f"分數 {total} ≠ 分項加總 {sum(parts)}：{t}")
        lv = it["lv"].group(1)
        if not it["cool"] and ((lv == "HIGH" and total <= 3) or (lv == "LOW" and total >= 7)):
            err.append(f"{lv} 卻 {total} 分，分級或分數有一個錯：{t}")
        fu, urg = parts[0], parts[2]
        if it["n"] and urg == 0 and (today - news_date(it["n"].group(2))).days > COOL_DAYS:
            if lv == "HIGH" and fu <= 3:
                err.append(f"已落幕超過 {COOL_DAYS} 天且幅 ≤ 3，HIGH 應降溫為 MEDIUM：{t}")
            elif lv == "LOW" and not it["cool"]:
                err.append(f"已落幕超過 {COOL_DAYS} 天的原始 LOW 應刪除（已落幕）：{t}")
        if it["cool"] and lv == "HIGH":
            err.append(f"標了降溫卻仍是 HIGH：{t}")
        it["key"] = (RANK[lv], -total)
        miss = "".join(c for c in NEED[lv] if c not in it["has"])
        if miss:
            err.append(f"缺欄位 {miss}：{t}")
        if "⑩" in it["has"] and "http" not in it["src"] and "`" not in it["src"]:
            err.append(f"⑩ 來源沒有 URL 或本地路徑：{t}")
    ranked = [it for it in items if "key" in it]
    for x, y in zip(ranked, ranked[1:]):
        if x["key"] > y["key"]:
            err.append(f"排序錯：{y['t']} 應排在 {x['t']} 之前")
    over = sum(1 for it in ranked if it["key"][0] > 0)
    if over > MAX_ITEMS:
        err.append(f"第二區 MEDIUM＋LOW 共 {over} 則，超過上限 {MAX_ITEMS}（先合併同事件，再刪最低分 LOW）")
    new_ids = {k for k, it in enumerate(items, 1) if it["new"]}
    for i, k in fresh:
        if k is None:
            err.append(f"第 {i} 行 1.3 條目缺「N#｜」")
        elif k not in new_ids:
            err.append(f"1.3 列了 N{k}，但第二區該條沒有標 🆕")
    for k in sorted(new_ids - {k for _, k in fresh}):
        err.append(f"N{k} 標了 🆕，但沒有列在 1.3")
    want = [f"N{k}" for k in range(1, min(5, len(items)) + 1)]
    if top5 != want:
        err.append(f"1.2 應依序為 {want}，實際為 {top5}")

    # 4b. 每股化與港股港幣化（W5）
    for it in items:
        t = it["t"]
        for i, line in it["f5"]:
            if not PS_OK.search(line):
                err.append(f"第 {i} 行 ⑤ 沒有每股影響（要寫「每股／每單位／每口 ±X 幣別」，"
                           f"或「無法量化：原因」「影響可忽略：原因」）：{line.strip()[:40]}")
        codes = [m.group(1) for _, l in it["f5"] if (m := HOLD.match(l))]
        it["hk_only"] = bool(codes) and all(HK_CODE.fullmatch(c) for c in codes)
    hk_lines = [(i, l, it["hk_only"]) for it in items for i, l in it["lines"]]
    seen = {i for i, _, _ in hk_lines}
    hk_lines += [(i, l, False) for i, l in enumerate(lines, 1) if i not in seen]
    for i, line, hk_only in hk_lines:
        if not (hk_only or HK_CODE.search(line)):
            continue
        for m in PS_CCY.finditer(line):
            ccy = m.group(1)
            if ccy in ("RMB", "CNY", "人民幣") and not HKD.search(line[:m.start()]):
                err.append(f"第 {i} 行港股每股金額以人民幣為主，應改成「每股 X HKD（原始 Y RMB，匯率）」：{m.group(0)}")
            elif ccy == "元" and not HKD.search(line[:m.start()]):
                err.append(f"第 {i} 行港股每股金額幣別不明（只寫「元」），應寫 HKD：{m.group(0)}")

    # 5. 傳聞區日期
    for i, line in rumors:
        d = re.search(r"\[(\d{2}-\d{2})\]", line)
        if not d:
            err.append(f"第 {i} 行傳聞缺 [MM-DD]")
        elif news_date(d.group(1)) < cutoff:
            err.append(f"第 {i} 行傳聞日期 {d.group(1)} 早於 CUTOFF {cutoff}")

    # 6. 下一輪項目
    if len(plans) < 5:
        err.append(f"下一輪待分析項目只有 {len(plans)} 條（至少 5 條）")
    for p in plans:
        miss = {"觸發", "交給", "要回答", "建立日"} - p["has"]
        if miss:
            err.append(f"下一輪項目缺 {'／'.join(sorted(miss))}：{p['t']}")
        elif p["built"][:10] < cutoff.isoformat():
            err.append(f"建立日 {p['built']} 早於 CUTOFF（無新證據應刪除，有新證據應更新建立日）：{p['t']}")

    # 7. 每間公司都要出現在第四區
    idx = "\n".join(zone_text["四"])
    for name, code in holdings(a.root):
        if not re.search(rf"(?<![A-Za-z0-9]){re.escape(code)}(?![A-Za-z0-9])", idx):
            err.append(f"第四區沒有列出持股 {name}")

    lv_count = {k: sum(1 for it in ranked if RANK[k] == it["key"][0]) for k in RANK}
    print(f"TODAY {today}｜CUTOFF {cutoff}（{a.days} 天）｜行數 {len(lines)}／{MAX_LINES}")
    print(f"二區 {len(items)} 則（HIGH {lv_count['HIGH']}／MEDIUM {lv_count['MEDIUM']}／LOW {lv_count['LOW']}）"
          f"｜🆕 {len(new_ids)} 則｜降溫 {sum(1 for it in items if it['cool'])} 則｜六區傳聞 {len(rumors)} 則｜五區項目 {len(plans)} 條")
    for e in err:
        print(" -", e)
    print(f"問題 {len(err)} 個")
    sys.exit(1 if err else 0)


if __name__ == "__main__":
    main()
