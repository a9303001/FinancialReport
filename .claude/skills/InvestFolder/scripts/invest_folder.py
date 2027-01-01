#!/usr/bin/env python3
"""InvestFolder：讀 Invest/ 持股活頁簿的結構，並驗證 SKILL.md 的描述是否仍與活頁簿一致。

子指令
  selftest            離線單元測試（不開活頁簿），預期最後一行「selftest：OK」
  check               用 SKILL.md 的規則逐項比對活頁簿；有 DRIFT 表示文件／腳本描述與實際不符，必須依 §11 修正
  summary             輸出目前持股（含每檔交易紀錄摘要）、已賣出（長／短）、貸款表的整理（Markdown；加 --json 輸出 JSON）

共用參數
  --repo PATH         repo 根目錄（預設：本腳本往上 4 層）
  --file PATH         直接指定活頁簿（預設：自動找 Invest/ 下的持股活頁簿，見 find_workbook）
  --year YYYY         「e 後綴＝當年股利已領完」的判定年度（預設：活頁簿最後更新的年度，
                      見 book_year；新年度還沒更新活頁簿時，e 指的仍是去年）
  --asof YYYY-MM-DD   計算「近 12 個月實收股利」的基準日（預設：今天，台北時間）
  --since YYYY-MM-DD  另列出這天（含）之後的個股表交易（加碼、賣出、配息、配股、減資），供持股追蹤偵測異動

結束碼
  0  沒有 DRIFT（可能有 WARN／INFO）
  1  有 DRIFT：SKILL.md 或本腳本的描述與活頁簿不符，依 SKILL.md §11 自我修正
  2  找不到活頁簿或缺 openpyxl
  3  腳本本身出錯（附 traceback），依 SKILL.md §11 修腳本

本腳本只讀不寫：絕不修改 .xlsx。
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import re
import sys
import traceback
import unicodedata
from pathlib import Path

# ---------------------------------------------------------------------------
# SKILL.md 描述的結構（單一事實來源：改 SKILL.md 就要同步改這裡）
# ---------------------------------------------------------------------------
DOC_WORKBOOK_NAME = "checkSheet.xlsx"
WORKBOOK_GLOBS = ["checkSheet.xlsx", "CheckSheet.xlsx", "check sheet.xlsx", "check_sheet.xlsx", "checksheet.xlsx"]

ARR_HEADERS = ["加權日期", "No.", "name", "股數", "買進價", "買進市值", "匯率", "買進市值(ntd)", "Note"]
HOLDING_HEADERS = ["日期", "代號", "名稱", "股數", "買價", "成本/獲利",
                   "配息", "配權", "賣股", "賣價", "日期加權"]                # 個股表 A~K
LONG_HEADERS = ["買日", "賣日", "代號", "名稱", "總買價", "獲利", "年獲利(%)", "加權年獲利", "Note"]
SHORT_HEADERS = ["買日", "賣日", "持有月", "加權持有月", "代號", "名稱", "總買價", "獲利", "月報酬(%)"]
LOAN_HEADERS = ["日期", "代號", "名稱", "股數", "買賣價", "進帳", "獲利", "年報酬率", "Note"]
SUMMARY_LABEL = "加權日期"        # 個股表：A 欄這格的下一列是彙總列（Arr 參照它）
LONG_TOTAL_LABEL = "年均報酬"
SHORT_TOTAL_LABEL = "月均報酬"
KNOWN_K_CODES = {"m", "s", "sell", "減資", "認股", "借券收入", "面額變更"}   # K 欄文字代碼（數字＝日期加權）

CURRENCY_UNKNOWN = "幣別不明"

TYPE_ARR, TYPE_LONG, TYPE_SHORT, TYPE_LOAN, TYPE_HOLDING, TYPE_HIDDEN, TYPE_OTHER = (
    "arr", "long", "short", "loan", "holding", "hidden", "other")


# ---------------------------------------------------------------------------
# 純函式（selftest 會測）
# ---------------------------------------------------------------------------
def norm(s) -> str:
    return unicodedata.normalize("NFKC", str(s or "")).strip()


def classify_sheet(name: str, hidden: bool = False, header_a1=None, header_d1=None) -> str:
    """依 SKILL.md §2 的順序分類工作表。"""
    n = norm(name)
    if n.lower() == "arr":
        return TYPE_ARR
    if n == "長":
        return TYPE_LONG
    if n == "短":
        return TYPE_SHORT
    if "貸" in n:
        return TYPE_LOAN
    if hidden:
        return TYPE_HIDDEN
    if norm(header_a1) == "日期" and norm(header_d1) == "股數":
        return TYPE_HOLDING
    return TYPE_OTHER


def _strip_market_prefix(s: str) -> str:
    return re.sub(r"^(hk|jp|us)\.", "", norm(s), flags=re.I).lower()


def dividend_done(sheet_name: str, company_name=None) -> bool:
    """e 後綴：工作表名稱結尾多一個 e（不是公司名本身的字母）＝當年股利已領完。"""
    n = norm(sheet_name)
    if len(n) < 2 or not n.endswith("e"):
        return False
    base = _strip_market_prefix(n)
    comp = _strip_market_prefix(company_name) if company_name else ""
    if comp:
        # 公司名本身就以這串結尾（例：工作表 jp.Sone、名稱 JP.Sone）→ 不是標記
        return not comp.endswith(base)
    prev = n[-2]
    return not prev.isascii()           # 沒有公司名可比對時：e 前面是中文才算


def base_name(sheet_name: str, company_name=None) -> str:
    n = norm(sheet_name)
    return n[:-1].rstrip(".") if dividend_done(n, company_name) else n


def parse_sheet_ref(formula) -> tuple[str, str] | None:
    """'=台產e!A39' 或 "='hk.平安'!B14" → ('台產e', 'A39')。"""
    if not isinstance(formula, str):
        return None
    m = re.match(r"^=\s*'?([^'!]+)'?!\$?([A-Z]+)\$?(\d+)", formula.strip())
    return (m.group(1), f"{m.group(2)}{m.group(3)}") if m else None


def currency_of(sheet_name: str, code) -> str:
    """幣別（SKILL.md §3.1）：先看表名前綴；沒有前綴時，代號數字開頭是台股、英文字母開頭是美股。"""
    n = norm(sheet_name).lower()
    if n.startswith("hk."):
        return "HKD"
    if n.startswith("jp."):
        return "JPY"
    c = norm(code)
    if c[:1].isdigit():
        return "TWD"
    if c[:1].isascii() and c[:1].isalpha():
        return "USD"
    return CURRENCY_UNKNOWN


def to_date(v):
    if isinstance(v, dt.datetime):
        return v.date()
    if isinstance(v, dt.date):
        return v
    if isinstance(v, str):
        m = re.match(r"\s*(\d{4})[/-](\d{1,2})[/-](\d{1,2})", v)
        if m:
            try:
                return dt.date(int(m.group(1)), int(m.group(2)), int(m.group(3)))
            except ValueError:
                return None
    return None


def today_taipei() -> dt.date:
    """台北日期：雲端容器是 UTC，台北 0～8 點會差一天，元旦早上連年度都錯。"""
    return dt.datetime.now(dt.timezone(dt.timedelta(hours=8))).date()


def book_year(modified: dt.datetime | None, dates, today: dt.date) -> int:
    """活頁簿最後更新的年度（SKILL.md §2）＝存檔時間（UTC）與不晚於今天的最新交易日，取較晚者的年度。"""
    seen = [d for d in dates if d and d <= today]
    if modified:
        seen.append(min((modified + dt.timedelta(hours=8)).date(), today))
    return max(seen).year if seen else today.year


def num(v):
    if isinstance(v, bool):
        return None
    if isinstance(v, (int, float)):
        return float(v)
    return None


def months_between(a: dt.date, b: dt.date) -> float:
    return (b - a).days / 30.4375


def classify_row(d, f, cash, sdiv, sold, k) -> list[str]:
    """個股表一列的事件類型（SKILL.md §4.2）；一列可同時有多種（例：減資＝股數減少＋退回現金）。
    buy 買進｜cash_div 現金股利｜other_income 借券收入｜capital_return 減資退款｜stock_div 配股｜
    share_adjust 面額變更等股數調整｜sell 賣出｜share_reduction 股數減少（減資）。"""
    ks = str(k or "").strip()
    kind = []
    if d and d > 0 and f and f < 0:
        kind.append("buy")
    if cash:
        kind.append("capital_return" if "減資" in ks else "other_income" if "借券" in ks else "cash_div")
    if sdiv or (d and d > 0 and not f and ks == "s"):
        kind.append("stock_div")
    elif d and d > 0 and not f:
        kind.append("share_adjust")
    if (sold and sold < 0) or (d and d < 0 and f and f > 0):
        kind.append("sell")
    if d and d < 0 and not (f and f > 0):
        kind.append("share_reduction")
    return kind


def trade_stats(rows, asof: dt.date, since: dt.date | None = None) -> dict:
    """個股表交易列 → 交易摘要（SKILL.md §4.4）。rows 為 read_holding()["rows"]。"""
    dated = [(to_date(r["date"]), r) for r in rows]
    dated = [(d, r) for d, r in dated if d]
    has = lambda r, k: k in r["kind"]
    buys = [(d, r) for d, r in dated if has(r, "buy")]
    sells = [(d, r) for d, r in dated if has(r, "sell")]
    events = [(d, r) for d, r in dated if r["kind"]]
    ttm_from = asof - dt.timedelta(days=365)
    cash = lambda pred: sum(r["cash_div"] or 0 for d, r in dated if has(r, "cash_div") and pred(d))
    detail = sum((r["shares"] or 0) + (r["stock_div"] or 0) + (r["sold_shares"] or 0) for r in rows)
    last = max(events, key=lambda x: x[0]) if events else None
    return {
        "first_buy": str(min(buys, key=lambda x: x[0])[0]) if buys else None,
        "last_buy": str(max(buys, key=lambda x: x[0])[0]) if buys else None,
        "last_event": {"date": str(last[0]), "kind": last[1]["kind"]} if last else None,
        "buy_count": len(buys), "buy_shares": sum(r["shares"] or 0 for _, r in buys),
        "sell_count": len(sells),
        "sell_shares": -sum((r["sold_shares"] or 0) if r["sold_shares"] else (r["shares"] or 0) for _, r in sells),
        "stock_div_shares": sum((r["stock_div"] or 0) or (r["shares"] or 0) for _, r in dated if has(r, "stock_div")),
        "share_adjust": [(str(d), r["shares"], r["k"]) for d, r in dated if has(r, "share_adjust")],
        "capital_return": [(str(d), r["shares"], r["cash_div"]) for d, r in dated if has(r, "capital_return")],
        "cash_div_total": cash(lambda d: True),
        "cash_div_ttm": cash(lambda d: ttm_from < d <= asof),
        "cash_div_count": sum(1 for _, r in dated if has(r, "cash_div")),
        "other_income_total": sum(r["cash_div"] or 0 for _, r in dated if has(r, "other_income")),
        "detail_shares": detail,
        "since": [{"date": str(d), "row": r["row"], "kind": r["kind"], "shares": r["shares"], "amount": r["amount"],
                   "cash": r["cash_div"], "stock_div": r["stock_div"], "sold_shares": r["sold_shares"], "k": r["k"]}
                  for d, r in sorted(dated, key=lambda x: x[0]) if since and d >= since and r["kind"]],
    }


# ---------------------------------------------------------------------------
# 活頁簿讀取
# ---------------------------------------------------------------------------
def default_repo() -> Path:
    return Path(__file__).resolve().parents[4]


def find_workbook(repo: Path) -> Path | None:
    inv = repo / "Invest"
    if not inv.is_dir():
        return None
    for g in WORKBOOK_GLOBS:
        p = inv / g
        if p.is_file():
            return p
    key = lambda s: re.sub(r"[\s_\-]", "", s.lower())
    for p in sorted(inv.glob("*.xlsx")):
        if key(p.name) == "checksheet.xlsx":
            return p
    return None


def headers(ws, n):
    return [norm(ws.cell(1, c).value) for c in range(1, n + 1)]


def find_label_row(ws, label, col=1):
    for r in range(1, ws.max_row + 1):
        if norm(ws.cell(r, col).value) == label:
            return r
    return None


class Report:
    def __init__(self):
        self.items = []

    def add(self, level, msg):
        self.items.append((level, msg))

    def count(self, level):
        return sum(1 for lv, _ in self.items if lv == level)


def load(path: Path):
    import openpyxl  # noqa: F401  (ImportError 交給呼叫端)
    wb_v = openpyxl.load_workbook(path, data_only=True)
    wb_f = openpyxl.load_workbook(path, data_only=False)
    return wb_v, wb_f


def holding_layout(hdr: list[str]) -> str | None:
    """表頭符合 SKILL.md §4.1 的 11 欄（A~K）回傳 "standard"，否則 None。"""
    return "standard" if hdr[:11] == HOLDING_HEADERS else None


def read_holding(ws_v, ws_f):
    """回傳 dict：版型、summary_row、交易列、彙總值、資料瑕疵。欄位一律依第 1 列表頭對應。"""
    hdr = headers(ws_v, 11)
    col = {h: i + 1 for i, h in enumerate(hdr) if h}
    col["F"] = 6
    lab = find_label_row(ws_v, SUMMARY_LABEL)
    out = {"layout": holding_layout(hdr), "summary_row": lab + 1 if lab else None,
           "rows": [], "missing_k": [], "unknown_k": []}
    last = (lab - 1) if lab else ws_v.max_row
    kc = col.get("日期加權")
    g = lambda r, name: ws_v.cell(r, col[name]).value if name in col else None
    for r in range(2, last + 1):
        a, d, f = ws_v.cell(r, 1).value, num(g(r, "股數")), num(ws_v.cell(r, 6).value)
        cash, sdiv, sold, proceeds = num(g(r, "配息")), num(g(r, "配權")), num(g(r, "賣股")), num(g(r, "賣價"))
        k = g(r, "日期加權")
        if a is None and all(v is None for v in (d, f, cash, sdiv, sold, proceeds)):
            continue
        kind = classify_row(d, f, cash, sdiv, sold, k)
        out["rows"].append({"row": r, "date": str(to_date(a) or a), "shares": d, "amount": f,
                            "cash_div": cash, "stock_div": sdiv, "sold_shares": sold,
                            "sell_proceeds": proceeds, "k": k, "kind": kind})
        kf = ws_f.cell(r, kc).value if kc else None
        if "buy" in kind and not (isinstance(kf, str) and kf.startswith("=")) and num(k) is None:
            out["missing_k"].append((r, k))
        if isinstance(k, str) and k.strip():
            codes = {x.strip() for x in re.split(r"[,，]", k) if x.strip()}
            if not codes & KNOWN_K_CODES:
                out["unknown_k"].append((r, k))
    if out["summary_row"]:
        s = out["summary_row"]
        out["summary"] = {"weighted_date": str(to_date(ws_v.cell(s, 1).value)),
                          "code": ws_v.cell(s, 2).value, "name": ws_v.cell(s, 3).value,
                          "shares": num(g(s, "股數")), "avg_cost": num(ws_v.cell(s, 5).value),
                          "total_cost": num(ws_v.cell(s, 6).value)}
    dates = [to_date(x["date"]) for x in out["rows"] if "buy" in x["kind"] and to_date(x["date"])]
    out["first_buy"] = str(min(dates)) if dates else None
    return out


def is_ref_error(v):
    """Arr 參照的個股表被刪掉時，整列快取值會變成 #REF!。"""
    return norm(v).startswith("#REF!")


def cost_by_currency(arr) -> dict:
    """各幣別的總成本（正數、原幣）；不同幣別不可相加（台幣合計看 Arr 的 twd_cost）。"""
    out = {}
    for a in arr:
        out[a["currency"]] = out.get(a["currency"], 0) + abs(a["cost"] or 0)
    return out


def read_arr(ws_v, ws_f):
    rows = []
    for r in range(2, ws_v.max_row + 1):
        name = ws_v.cell(r, 3).value
        if name is None or norm(name) == "":
            continue
        ref = None
        for c in (3, 2, 4, 1):
            ref = parse_sheet_ref(ws_f.cell(r, c).value)
            if ref:
                break
        g = lambda c: ws_v.cell(r, c).value
        rows.append({"row": r, "weighted_date": str(to_date(g(1))) if to_date(g(1)) else None,
                     "no": norm(g(2)), "name": norm(g(3)), "shares": num(g(4)), "avg_cost": num(g(5)),
                     "cost": num(g(6)), "fx": num(g(7)), "twd_cost": num(g(8)), "note": g(9),
                     "sheet": ref[0] if ref else None, "ref_cell": ref[1] if ref else None})
    return rows


def read_sold(ws_v, kind):
    hdr_total = LONG_TOTAL_LABEL if kind == TYPE_LONG else SHORT_TOTAL_LABEL
    rows, total_row = [], None
    for r in range(2, ws_v.max_row + 1):
        a = ws_v.cell(r, 1).value
        if norm(a) == hdr_total:
            total_row = r
            continue
        buy, sell = to_date(a), to_date(ws_v.cell(r, 2).value)
        if not buy or not sell:
            continue
        if kind == TYPE_LONG:
            code, name, cost, profit = (ws_v.cell(r, c).value for c in (3, 4, 5, 6))
            note = ws_v.cell(r, 9).value
        else:
            code, name, cost, profit = (ws_v.cell(r, c).value for c in (5, 6, 7, 8))
            note = None
        rows.append({"row": r, "buy": str(buy), "sell": str(sell), "code": norm(code), "name": norm(name),
                     "cost": num(cost), "profit": num(profit), "note": note,
                     "months": round(months_between(buy, sell), 1)})
    return rows, total_row


def read_loan(ws_v):
    rows = []
    for r in range(2, ws_v.max_row + 1):
        a, b, c, d, e, f, g, h, i = (ws_v.cell(r, x).value for x in range(1, 10))
        if c is None and f is None:
            continue
        cn = norm(c)
        if "貸" in cn and not norm(b):
            bank = re.sub(r"^(貸款|還貸)-*", "", cn)
            bank = re.split(r"[-\s]", bank)[0] or cn
            kind = "loan_in" if (num(f) or 0) > 0 else "loan_repay"
        else:
            bank = None
            if norm(i).startswith("配息"):
                kind = "dividend"
            elif (num(f) or 0) < 0:
                kind = "buy"
            else:
                kind = "sell"
        rows.append({"row": r, "date": str(to_date(a) or a), "code": norm(b), "name": cn, "shares": num(d),
                     "cash": num(f), "profit": num(g), "note": i, "kind": kind, "bank": bank})
    return rows


# ---------------------------------------------------------------------------
# check / summary
# ---------------------------------------------------------------------------
def analyse(path: Path, year: int | None, repo: Path, asof: dt.date | None = None, since: dt.date | None = None):
    asof = asof or today_taipei()
    wb_v, wb_f = load(path)
    rep = Report()
    if path.name != DOC_WORKBOOK_NAME:
        rep.add("DRIFT", f"活頁簿檔名是「{path.name}」，SKILL.md 記載「{DOC_WORKBOOK_NAME}」")
    sheets = {}
    for ws in wb_v.worksheets:
        t = classify_sheet(ws.title, ws.sheet_state != "visible", ws.cell(1, 1).value, ws.cell(1, 4).value)
        sheets[ws.title] = t
    types = {}
    for n, t in sheets.items():
        types.setdefault(t, []).append(n)
    for need in (TYPE_ARR, TYPE_LONG, TYPE_SHORT):
        if need not in types:
            rep.add("DRIFT", f"找不到 {need} 工作表（SKILL.md §2 必有 Arr、長、短）")
    if TYPE_LOAN not in types:
        rep.add("DRIFT", "找不到名稱含「貸」的貸款工作表（SKILL.md §6）")
    for n in types.get(TYPE_OTHER, []):
        rep.add("DRIFT", f"工作表「{n}」不符合任何已知類型（SKILL.md §2 沒描述）")

    def hdr_check(name, expected):
        got = headers(wb_v[name], len(expected))
        if got != expected:
            rep.add("DRIFT", f"「{name}」第 1 列表頭 {got} ≠ SKILL.md 記載 {expected}")

    data = {"workbook": str(path.relative_to(repo)) if path.is_relative_to(repo) else str(path),
            "year": year, "asof": str(asof), "since": str(since) if since else None, "sheet_types": sheets}

    # Arr
    arr = []
    if TYPE_ARR in types:
        an = types[TYPE_ARR][0]
        hdr_check(an, ARR_HEADERS)
        arr = read_arr(wb_v[an], wb_f[an])
        broken = [a["row"] for a in arr if is_ref_error(a["name"])]
        if broken:
            rep.add("WARN", f"Arr 第 {broken} 列整列是 #REF!（個股表已刪除，多半是已出清），不計入目前持股；"
                            f"請使用者刪掉該列（SKILL.md §9）")
        arr = [a for a in arr if a["row"] not in broken]
    data["arr"] = arr

    # 個股表
    holdings = {}
    read = {n: read_holding(wb_v[n], wb_f[n]) for n in types.get(TYPE_HOLDING, [])}
    if year is None:
        year = data["year"] = book_year(wb_v.properties.modified, [to_date(x["date"]) for h in read.values() for x in h["rows"]],
                                        today_taipei())
    for n, h in read.items():
        ws_v = wb_v[n]
        if not h["layout"]:
            rep.add("DRIFT", f"個股表「{n}」表頭 {headers(ws_v, 11)} 不是 SKILL.md §4.1 的版型")
        comp = ws_v.cell(2, 3).value
        h["dividend_done"] = dividend_done(n, comp)
        h["base_name"] = base_name(n, comp)
        h["company"] = norm(comp)
        h["div_this_year"] = sum(x["cash_div"] or 0 for x in h["rows"]
                                 if "cash_div" in x["kind"] and str(x["date"]).startswith(str(year)))
        h["stats"] = trade_stats(h["rows"], asof, since)
        holdings[n] = h
        if not h["summary_row"]:
            rep.add("DRIFT", f"個股表「{n}」A 欄找不到「{SUMMARY_LABEL}」彙總標籤（SKILL.md §4.2）")
        wd = h.get("summary", {}).get("weighted_date")
        if h["missing_k"]:
            rep.add("WARN", f"「{n}」第 {[r for r, _ in h['missing_k']]} 列是買進，但「日期加權」欄沒有 日期×金額 公式"
                            f"（值：{[k for _, k in h['missing_k']]}）→ 彙總列加權日期不可信（目前 {wd}）")
        elif wd and h["first_buy"] and wd < h["first_buy"]:
            rep.add("WARN", f"「{n}」彙總列加權日期 {wd} 早於第一筆買進 {h['first_buy']} → 不可信"
                            f"（彙總列 A＝K÷F，檢查兩者範圍與扣除比例，SKILL.md §4.2）")
        sm = h.get("summary", {}).get("shares")
        if sm is not None and abs(h["stats"]["detail_shares"] - sm) >= 0.5:
            rep.add("WARN", f"「{n}」交易列股數加總（股數＋配權＋賣股）{h['stats']['detail_shares']:g} ≠ 彙總列 {sm:g}"
                            f" → 交易紀錄可能漏記或彙總公式範圍沒涵蓋新列")
        for r, k in h["unknown_k"]:
            rep.add("INFO", f"「{n}」第 {r} 列 K 欄代碼「{k}」不在 SKILL.md §4.3 清單")
        st = h["stats"]
        if not h["dividend_done"] and st["cash_div_count"] and not st["cash_div_ttm"]:
            last_div = max(x["date"] for x in h["rows"] if "cash_div" in x["kind"] and to_date(x["date"]))
            rep.add("INFO", f"「{n}」過去有配息，但近 12 個月（至 {asof}）沒有配息列，最後一次 {str(last_div)[:10]}"
                            f" → 今年未配息、尚未入帳或漏記，需對照公司公告")
        if h["dividend_done"] and not h["div_this_year"]:
            rep.add("INFO", f"「{n}」有 e 後綴但 {year} 年沒有配息列（不配息標的如可轉債，或跨年後表名還沒拿掉 e）")
    data["holdings"] = holdings

    # Arr ↔ 個股表
    linked = set()
    for a in arr:
        s = a["sheet"]
        if not s:
            rep.add("DRIFT", f"Arr 第 {a['row']} 列「{a['name']}」沒有參照個股表的公式（SKILL.md §3）")
            continue
        linked.add(s)
        if s not in holdings:
            rep.add("DRIFT", f"Arr 第 {a['row']} 列參照「{s}」，但它不是個股表")
            continue
        h = holdings[s]
        ref_row = int(re.sub(r"\D", "", a["ref_cell"]))
        if h["summary_row"] and ref_row != h["summary_row"]:
            rep.add("WARN", f"Arr 第 {a['row']} 列參照「{s}」第 {ref_row} 列，但彙總列是第 {h['summary_row']} 列")
        if not a["weighted_date"] and h.get("summary", {}).get("weighted_date") not in (None, "None"):
            rep.add("WARN", f"Arr 第 {a['row']} 列「{a['name']}」A 欄（加權日期）空白，"
                            f"但「{s}」彙總列有 {h['summary']['weighted_date']}（A 欄沒參照公式）")
        if h.get("summary") and a["shares"] is not None and h["summary"]["shares"] != a["shares"]:
            rep.add("WARN", f"Arr「{a['name']}」股數 {a['shares']} ≠ 「{s}」彙總 {h['summary']['shares']}")
    for n in holdings:
        if n not in linked:
            rep.add("WARN", f"個股表「{n}」沒被 Arr 參照（已出清但表未刪？）")

    # 長／短
    sold = {}
    for kind, hdr in ((TYPE_LONG, LONG_HEADERS), (TYPE_SHORT, SHORT_HEADERS)):
        if kind not in types:
            continue
        n = types[kind][0]
        hdr_check(n, hdr)
        rows, total = read_sold(wb_v[n], kind)
        sold[kind] = {"sheet": n, "rows": rows, "total_row": total}
        if not total:
            rep.add("DRIFT", f"「{n}」找不到總計列標籤（SKILL.md §5）")
        bad = [r for r in rows if (r["months"] < 12 if kind == TYPE_LONG else r["months"] >= 12)]
        if bad:
            rep.add("INFO", f"「{n}」有 {len(bad)} 筆持有期與定義不符（{'未滿' if kind == TYPE_LONG else '超過'} 1 年），"
                            f"例：第 {[r['row'] for r in bad[:5]]} 列；SKILL.md §5.3 已列為舊資料例外")
    data["sold"] = sold

    # 貸
    loans = {}
    for n in types.get(TYPE_LOAN, []):
        hdr_check(n, LOAN_HEADERS)
        loans[n] = read_loan(wb_v[n])
    data["loans"] = loans

    # 對應 repo 公司資料夾
    folders = [p.name for p in repo.iterdir() if p.is_dir() and not p.name.startswith(".")]
    for a in arr:
        a["currency"] = currency_of(a["sheet"] or "", a["no"])
        if a["currency"] == CURRENCY_UNKNOWN:
            rep.add("WARN", f"Arr 第 {a['row']} 列「{a['name']}」代號「{a['no']}」無法判斷幣別（SKILL.md §3.1）")
        a["dividend_done"] = holdings.get(a["sheet"] or "", {}).get("dividend_done", False)
        st = holdings.get(a["sheet"] or "", {}).get("stats")
        a["trades"] = st
        a["yield_on_cost_ttm"] = (st["cash_div_ttm"] / abs(a["cost"])) if st and a["cost"] else None
        a["folder"] = next((f for f in folders if a["no"] and f.startswith(a["no"]) and
                            (len(f) == len(a["no"]) or not f[len(a["no"])].isdigit())), None)
    return rep, data


def fmt(v, d=0):
    return "—" if v is None else f"{v:,.{d}f}"


def print_summary(data):
    print(f"# Invest 持股活頁簿整理（{data['workbook']}，判定年度 {data['year']}）\n")
    print("## 工作表分類")
    for n, t in data["sheet_types"].items():
        print(f"- {n}：{t}")
    print("\n## 目前持股（Arr）")
    for a in data["arr"]:
        flag = "｜當年股利已領完（e）" if a["dividend_done"] else ""
        print(f"- {a['no']} {a['name']}（{a['currency']}）：{fmt(a['shares'])} 股，均價 {fmt(abs(a['avg_cost'] or 0), 2)}，"
              f"成本 {fmt(abs(a['cost'] or 0))}；工作表「{a['sheet']}」；"
              f"資料夾 {a['folder'] or '無'}{flag}")
        st = a.get("trades")
        if not st:
            print("  - 交易紀錄：找不到對應個股表")
            continue
        cur = a["currency"]
        extra = "".join([f"｜配股 {fmt(st['stock_div_shares'])} 股" if st["stock_div_shares"] else "",
                         f"｜賣出 {st['sell_count']} 筆共 {fmt(st['sell_shares'])} 股" if st["sell_count"] else "",
                         "".join(f"｜{d} {k} {fmt(s)} 股" for d, s, k in st["share_adjust"]),
                         "".join(f"｜{d} 減資 {fmt(s)} 股退 {fmt(c)} {cur}" for d, s, c in st["capital_return"])])
        last = st["last_event"]
        print(f"  - 交易紀錄：首次買進 {st['first_buy'] or '—'}｜最近加碼 {st['last_buy'] or '—'}｜買進 {st['buy_count']} 筆"
              f"{extra}｜最近一筆 {last['date'] + ' ' + '/'.join(last['kind']) if last else '—'}")
        yoc = a.get("yield_on_cost_ttm")
        print(f"  - 實收股利（原幣 {cur}）：累積 {fmt(st['cash_div_total'], 2)}（{st['cash_div_count']} 次）｜"
              f"近 12 個月 {fmt(st['cash_div_ttm'], 2)}（成本殖利率 {fmt(yoc * 100 if yoc is not None else None, 2)}%）"
              f"{'｜借券收入 ' + fmt(st['other_income_total'], 2) if st['other_income_total'] else ''}")
        ok = a["shares"] is not None and abs(st["detail_shares"] - a["shares"]) < 0.5
        print(f"  - 對帳：交易列股數加總 {fmt(st['detail_shares'])} {'＝' if ok else '≠'} Arr {fmt(a['shares'])} {'✅' if ok else '❌'}")
    print("- 總成本（原幣，各幣別分開）：" + "｜".join(f"{c} {fmt(v)}" for c, v in cost_by_currency(data["arr"]).items()))
    if data.get("since"):
        print(f"\n## {data['since']} 之後的個股表交易")
        hits = [(e, a) for a in data["arr"] if a.get("trades") for e in a["trades"]["since"]]
        for e, a in sorted(hits, key=lambda x: x[0]["date"]):
            amt = e["amount"] or e["cash"]
            print(f"- {e['date']} {a['no']} {a['name']}：{'/'.join(e['kind'])}"
                  f"{'，股數 ' + fmt(e['shares'] or e['stock_div'] or e['sold_shares']) if (e['shares'] or e['stock_div'] or e['sold_shares']) else ''}"
                  f"{'，金額 ' + fmt(abs(amt), 2) + ' ' + a['currency'] if amt else ''}（工作表「{a['sheet']}」第 {e['row']} 列）")
        if not hits:
            print("- 無")
    for kind, label in (("long", "長（持有 ≥ 1 年才賣）"), ("short", "短（未滿 1 年賣）")):
        s = data["sold"].get(kind)
        if not s:
            continue
        rows = s["rows"]
        print(f"\n## 已賣出：{label}，共 {len(rows)} 筆")
        print(f"- 總買價合計 {fmt(sum(r['cost'] or 0 for r in rows))}，獲利合計 {fmt(sum(r['profit'] or 0 for r in rows))}")
        for r in rows[-5:]:
            print(f"- 最近：{r['buy']} → {r['sell']} {r['code']} {r['name']}，買 {fmt(r['cost'])}，獲利 {fmt(r['profit'])}"
                  f"{'，' + str(r['note']) if r['note'] else ''}")
    for n, rows in data["loans"].items():
        print(f"\n## 貸款表「{n}」，共 {len(rows)} 筆")
        banks = {}
        for r in rows:
            if r["bank"]:
                b = banks.setdefault(r["bank"], {"in": 0, "out": 0, "last": r["date"]})
                b["in" if r["kind"] == "loan_in" else "out"] += r["cash"] or 0
                b["last"] = r["date"]
        for b, v in banks.items():
            print(f"- {b}：撥款 {fmt(v['in'])}，還款 {fmt(-v['out'])}，最後一筆 {v['last']}")
        trades = [r for r in rows if r["kind"] in ("buy", "sell", "dividend")]
        for r in trades[-5:]:
            print(f"- 最近交易：{r['date']} {r['code']} {r['name']} {r['kind']} {fmt(r['cash'])}")


# ---------------------------------------------------------------------------
# selftest
# ---------------------------------------------------------------------------
def selftest() -> int:
    cases = [
        (classify_sheet("Arr"), TYPE_ARR), (classify_sheet("長"), TYPE_LONG), (classify_sheet("短"), TYPE_SHORT),
        (classify_sheet("安泰貸"), TYPE_LOAN), (classify_sheet("國泰貸2"), TYPE_LOAN),
        (classify_sheet("GVI", True, "日期", "股數"), TYPE_HIDDEN),
        (classify_sheet("台產e", False, "日期", "股數"), TYPE_HOLDING),
        (classify_sheet("雜項", False, "x", "y"), TYPE_OTHER),
        (dividend_done("台產e", "台產"), True), (dividend_done("台產e"), True), (dividend_done("富邦金e", "富邦金"), True),
        (dividend_done("jp.Hikari", "JP.Hikari"), False), (dividend_done("TM", "Toyota"), False),
        (dividend_done("jp.Sone", "JP.Sone"), False), (dividend_done("jp.Sonee", "JP.Sone"), True),
        (dividend_done("Mae"), False), (dividend_done("e"), False), (dividend_done("湧盛", "湧盛"), False),
        (base_name("弘帆e", "弘帆"), "弘帆"),
        (dividend_done("hk.春泉Reits.e", "hk.春泉Reits"), True), (base_name("hk.春泉Reits.e", "hk.春泉Reits"), "hk.春泉Reits"),
        (parse_sheet_ref("=台產e!A39"), ("台產e", "A39")), (parse_sheet_ref("='hk.平安'!$B$14"), ("hk.平安", "B14")),
        (parse_sheet_ref("=-G2*F2"), None), (parse_sheet_ref(12), None),
        (currency_of("hk.中移", "00941"), "HKD"), (currency_of("jp.RS", 3445), "JPY"), (currency_of("台產e", 2832), "TWD"),
        (currency_of("台新庚特二e", "2887H"), "TWD"), (currency_of("宣德三e", 54573), "TWD"),
        (currency_of("UHS", "UHS"), "USD"), (currency_of("TM", "TM"), "USD"), (currency_of("某股", None), CURRENCY_UNKNOWN),
        (to_date("2025/10/28\t"), dt.date(2025, 10, 28)), (to_date("2012/03/05"), dt.date(2012, 3, 5)),
        (to_date("abc"), None), (num(True), None), (num(3), 3.0),
        (classify_row(1000, -5000, None, None, None, 1.0), ["buy"]),
        (classify_row(None, None, 1200, None, None, "m"), ["cash_div"]),
        (classify_row(None, None, 34, None, None, "借券收入"), ["other_income"]),
        (classify_row(-9000, None, 89990, None, None, "減資"), ["capital_return", "share_reduction"]),
        (classify_row(None, None, None, 900, None, "s"), ["stock_div"]),
        (classify_row(700, None, None, None, None, "s"), ["stock_div"]),
        (classify_row(9100, None, None, None, None, "面額變更"), ["share_adjust"]),
        (classify_row(None, None, None, None, -9000, "sell"), ["sell"]),
        (classify_row(-1000, 30880, None, None, None, 1.0), ["sell"]),
        (classify_row(None, None, None, None, None, None), []),
        (holding_layout(list(HOLDING_HEADERS)), "standard"), (holding_layout(HOLDING_HEADERS[:7] + ["賣價", "日期加權", "", ""]), None),
        (is_ref_error("#REF!"), True), (is_ref_error("台產"), False), (is_ref_error(None), False),
        (cost_by_currency([{"currency": "TWD", "cost": -30.0}, {"currency": "USD", "cost": -5.0},
                           {"currency": "TWD", "cost": -10.0}, {"currency": "USD", "cost": None}]),
         {"TWD": 40.0, "USD": 5.0}),
        # 元旦時活頁簿停在去年：年度要用去年；今年有新交易或新存檔才換年；未來日期（試算）不算
        (book_year(dt.datetime(2026, 12, 28, 4), [dt.date(2026, 11, 30), dt.date(2028, 4, 14)], dt.date(2027, 1, 1)), 2026),
        (book_year(dt.datetime(2026, 12, 28, 4), [dt.date(2027, 1, 5)], dt.date(2027, 1, 6)), 2027),
        (book_year(dt.datetime(2026, 12, 31, 20), [], dt.date(2027, 1, 1)), 2027), (book_year(None, [None], dt.date(2027, 1, 1)), 2027),
    ]
    rows = [{"row": 2, "date": "2024-01-10", "shares": 1000, "amount": -10000, "cash_div": None, "stock_div": None,
             "sold_shares": None, "k": 1, "kind": ["buy"]},
            {"row": 3, "date": "2025-07-01", "shares": None, "amount": None, "cash_div": 500, "stock_div": None,
             "sold_shares": None, "k": "m", "kind": ["cash_div"]},
            {"row": 4, "date": "2026-07-01", "shares": None, "amount": None, "cash_div": 600, "stock_div": 50,
             "sold_shares": None, "k": "m", "kind": ["cash_div", "stock_div"]}]
    st = trade_stats(rows, dt.date(2026, 12, 13), dt.date(2026, 1, 1))
    cases += [(st["first_buy"], "2024-01-10"), (st["cash_div_total"], 1100), (st["cash_div_ttm"], 600),
              (st["detail_shares"], 1050), (st["stock_div_shares"], 50), (len(st["since"]), 1)]
    fails = [(i, got, exp) for i, (got, exp) in enumerate(cases) if got != exp]
    for i, got, exp in fails:
        print(f"FAIL #{i}: got {got!r}, expected {exp!r}")
    print(f"selftest：{'OK' if not fails else 'FAIL'}（{len(cases) - len(fails)}/{len(cases)}）")
    return 0 if not fails else 3


def main(argv=None) -> int:
    if hasattr(sys.stdout, "reconfigure"):          # Windows 輸出被導向時預設 cp950，印「✅」會中斷
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=["selftest", "check", "summary"])
    ap.add_argument("--repo", type=Path, default=None)
    ap.add_argument("--file", type=Path, default=None)
    ap.add_argument("--year", type=int, default=None)
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--asof", type=dt.date.fromisoformat, default=None)
    ap.add_argument("--since", type=dt.date.fromisoformat, default=None)
    a = ap.parse_args(argv)
    if a.cmd == "selftest":
        return selftest()
    repo = (a.repo or default_repo()).resolve()
    path = a.file or find_workbook(repo)
    if not path or not Path(path).is_file():
        print(f"NOT_FOUND：{repo / 'Invest'} 下找不到持股活頁簿（找過 {WORKBOOK_GLOBS}）")
        return 2
    try:
        import openpyxl  # noqa: F401
    except ImportError:
        print("缺 openpyxl：pip install openpyxl")
        return 2
    rep, data = analyse(Path(path).resolve(), a.year, repo, a.asof, a.since)
    if a.cmd == "summary":
        if a.json:
            print(json.dumps(data, ensure_ascii=False, indent=1, default=str))
        else:
            print_summary(data)
        return 0
    for lv, msg in rep.items:
        print(f"[{lv}] {msg}")
    print(f"check：DRIFT {rep.count('DRIFT')}、WARN {rep.count('WARN')}、INFO {rep.count('INFO')}"
          f"（{'需依 SKILL.md §11 修正文件或腳本' if rep.count('DRIFT') else '文件描述與活頁簿一致'}）")
    return 1 if rep.count("DRIFT") else 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except SystemExit:
        raise
    except BrokenPipeError:          # 例：輸出接 head 被提早關閉
        sys.exit(0)
    except Exception:  # noqa: BLE001
        print("SCRIPT_BUG")
        traceback.print_exc()
        sys.exit(3)
