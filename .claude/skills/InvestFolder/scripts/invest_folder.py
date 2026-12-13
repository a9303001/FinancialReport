#!/usr/bin/env python3
"""InvestFolder：讀 Invest/ 持股活頁簿的結構，並驗證 SKILL.md 的描述是否仍與活頁簿一致。

子指令
  selftest            離線單元測試（不開活頁簿），預期最後一行「selftest：OK」
  check               用 SKILL.md 的規則逐項比對活頁簿；有 DRIFT 表示文件／腳本描述與實際不符，必須依 §11 修正
  summary             輸出目前持股、已賣出（長／短）、貸款表的整理（Markdown；加 --json 輸出 JSON）

共用參數
  --repo PATH         repo 根目錄（預設：本腳本往上 4 層）
  --file PATH         直接指定活頁簿（預設：自動找 Invest/ 下的持股活頁簿，見 find_workbook）
  --year YYYY         「e 後綴＝當年股利已領完」的判定年度（預設：今年）

結束碼
  0  沒有 DRIFT（可能有 WARN／INFO）
  1  有 DRIFT：SKILL.md 或本腳本的描述與活頁簿不符，依 SKILL.md §11 自我修正
  2  找不到活頁簿或缺 openpyxl
  3  腳本本身出錯（附 traceback），依 SKILL.md §11 修腳本

本腳本只讀不寫：絕不修改 .xlsx／.xlsb。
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
DOC_WORKBOOK_NAME = "check sheet.xlsx"          # 使用者口語稱 CheckSheet.xlsx
WORKBOOK_GLOBS = ["check sheet.xlsx", "CheckSheet.xlsx", "check_sheet.xlsx", "checksheet.xlsx"]

ARR_HEADERS = ["加權日期", "No.", "name", "股數", "買進價", "買進市值", "匯率", "NTD市值", "買進%", "Price", "漲跌(%)", "Note"]
HOLDING_HEADERS_PREFIX = ["日期", "代號", "名稱", "股數", "買價"]           # A~E 固定
HOLDING_HEADERS_TAIL = ["配息", "配權", "賣股", "賣價", "日期加權"]          # 標準版 G~K
HOLDING_HEADERS_LEGACY_TAIL = ["配息", "賣價", "日期加權"]                    # 舊版 G~I（例：詠勝昌）
HOLDING_F_ALIASES = {"成本/獲利", "成交金額"}                                # F 欄兩種寫法
LONG_HEADERS = ["買日", "賣日", "代號", "名稱", "總買價", "獲利", "年獲利(%)", "加權年獲利", "Note"]
SHORT_HEADERS = ["買日", "賣日", "持有月", "加權持有月", "代號", "名稱", "總買價", "獲利", "月報酬(%)"]
LOAN_HEADERS = ["日期", "代號", "名稱", "股數", "買賣價", "進帳", "獲利", "年報酬率", "Note"]
SUMMARY_LABEL = "加權日期"        # 個股表：A 欄這格的下一列是彙總列（Arr 參照它）
LONG_TOTAL_LABEL = "年均報酬"
SHORT_TOTAL_LABEL = "月均報酬"
KNOWN_K_CODES = {"m", "s", "sell", "減資", "認股", "借券收入", "面額變更"}   # K 欄文字代碼（數字＝日期加權）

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
    return n[:-1] if dividend_done(n, company_name) else n


def parse_sheet_ref(formula) -> tuple[str, str] | None:
    """'=台產e!A39' 或 "='hk.平安'!B14" → ('台產e', 'A39')。"""
    if not isinstance(formula, str):
        return None
    m = re.match(r"^=\s*'?([^'!]+)'?!\$?([A-Z]+)\$?(\d+)", formula.strip())
    return (m.group(1), f"{m.group(2)}{m.group(3)}") if m else None


def currency_of(sheet_name: str, fx) -> str:
    n = norm(sheet_name).lower()
    if n.startswith("hk."):
        return "HKD"
    if n.startswith("jp."):
        return "JPY"
    try:
        if float(fx) == 1:
            return "TWD"
    except (TypeError, ValueError):
        pass
    return "USD"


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


def num(v):
    if isinstance(v, bool):
        return None
    if isinstance(v, (int, float)):
        return float(v)
    return None


def months_between(a: dt.date, b: dt.date) -> float:
    return (b - a).days / 30.4375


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
    """標準 11 欄（A~K）或舊版 9 欄（A~I，無配權／賣股欄）；都不是回傳 None。"""
    if hdr[:5] != HOLDING_HEADERS_PREFIX or hdr[5] not in HOLDING_F_ALIASES:
        return None
    if hdr[6:11] == HOLDING_HEADERS_TAIL:
        return "standard"
    if hdr[6:9] == HOLDING_HEADERS_LEGACY_TAIL:
        return "legacy"
    return None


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
        kind = []
        if d and d > 0 and f and f < 0:
            kind.append("buy")
        if cash:
            kind.append("cash_div")
        if sdiv or (d and d > 0 and not f and str(k).strip() == "s"):
            kind.append("stock_div")
        if (sold and sold < 0) or (d and d < 0 and f and f > 0):
            kind.append("sell")
        if d and d < 0 and not (f and f > 0):
            kind.append("share_reduction")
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
                     "cost": num(g(6)), "fx": num(g(7)), "twd_cost": num(g(8)), "weight": num(g(9)),
                     "price": num(g(10)), "change": num(g(11)), "note": g(12),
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
def analyse(path: Path, year: int, repo: Path):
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
            "year": year, "sheet_types": sheets}

    # Arr
    arr = []
    if TYPE_ARR in types:
        an = types[TYPE_ARR][0]
        hdr_check(an, ARR_HEADERS)
        arr = read_arr(wb_v[an], wb_f[an])
    data["arr"] = arr

    # 個股表
    holdings = {}
    for n in types.get(TYPE_HOLDING, []):
        ws_v, ws_f = wb_v[n], wb_f[n]
        h = read_holding(ws_v, ws_f)
        if not h["layout"]:
            rep.add("DRIFT", f"個股表「{n}」表頭 {headers(ws_v, 11)} 不是 SKILL.md §4.1 的標準版或舊版")
        comp = ws_v.cell(2, 3).value
        h["dividend_done"] = dividend_done(n, comp)
        h["base_name"] = base_name(n, comp)
        h["company"] = norm(comp)
        h["div_this_year"] = sum(x["cash_div"] or 0 for x in h["rows"]
                                 if x["cash_div"] and str(x["date"]).startswith(str(year)))
        holdings[n] = h
        if not h["summary_row"]:
            rep.add("DRIFT", f"個股表「{n}」A 欄找不到「{SUMMARY_LABEL}」彙總標籤（SKILL.md §4.2）")
        wd = h.get("summary", {}).get("weighted_date")
        if h["missing_k"]:
            rep.add("WARN", f"「{n}」第 {[r for r, _ in h['missing_k']]} 列是買進，但「日期加權」欄沒有 日期×金額 公式"
                            f"（值：{[k for _, k in h['missing_k']]}）→ 彙總列加權日期不可信（目前 {wd}）")
        elif wd and h["first_buy"] and wd < h["first_buy"]:
            rep.add("WARN", f"「{n}」彙總列加權日期 {wd} 早於第一筆買進 {h['first_buy']} → 不可信"
                            f"（成本欄可能被股票股利調整過，見 SKILL.md §9）")
        for r, k in h["unknown_k"]:
            rep.add("INFO", f"「{n}」第 {r} 列 K 欄代碼「{k}」不在 SKILL.md §4.3 清單")
        if h["dividend_done"] and not h["div_this_year"]:
            rep.add("INFO", f"「{n}」有 e 後綴但 {year} 年沒有配息列（可能是不配息標的，如可轉債）")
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

    # MyBuy.md 對照
    mb = repo / "Analysis" / "MyBuy.md"
    if mb.is_file() and arr:
        mine = {}
        for line in mb.read_text(encoding="utf-8").splitlines()[1:]:
            parts = [p.strip() for p in line.split("\t")]
            if len(parts) >= 3 and parts[0]:
                try:
                    mine[parts[0]] = float(parts[2].replace(",", ""))
                except ValueError:
                    mine[parts[0]] = None
        for a in arr:
            if a["no"] not in mine:
                rep.add("WARN", f"Analysis/MyBuy.md 缺 Arr 持股 {a['no']} {a['name']}")
            elif mine[a["no"]] != a["shares"]:
                rep.add("WARN", f"Analysis/MyBuy.md {a['no']} 股數 {mine[a['no']]} ≠ Arr {a['shares']}")
        for k in mine:
            if k not in {a["no"] for a in arr}:
                rep.add("WARN", f"Analysis/MyBuy.md 有 {k}，但 Arr 沒有（已賣出？）")

    # 對應 repo 公司資料夾
    folders = [p.name for p in repo.iterdir() if p.is_dir() and not p.name.startswith(".")]
    for a in arr:
        a["currency"] = currency_of(a["sheet"] or "", a["fx"])
        a["dividend_done"] = holdings.get(a["sheet"] or "", {}).get("dividend_done", False)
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
    tot = sum(a["twd_cost"] or 0 for a in data["arr"])
    for a in data["arr"]:
        flag = "｜當年股利已領完（e）" if a["dividend_done"] else ""
        print(f"- {a['no']} {a['name']}（{a['currency']}）：{fmt(a['shares'])} 股，均價 {fmt(abs(a['avg_cost'] or 0), 2)}，"
              f"成本 {fmt(abs(a['cost'] or 0))}，台幣成本 {fmt(a['twd_cost'])}（{fmt((a['weight'] or 0) * 100, 1)}%），"
              f"現價 {fmt(a['price'], 2)}，報酬 {fmt((a['change'] or 0) * 100, 1)}%；工作表「{a['sheet']}」；"
              f"資料夾 {a['folder'] or '無'}{flag}")
    print(f"- 台幣成本合計：{fmt(tot)}")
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
        (parse_sheet_ref("=台產e!A39"), ("台產e", "A39")), (parse_sheet_ref("='hk.平安'!$B$14"), ("hk.平安", "B14")),
        (parse_sheet_ref("=-G2*F2"), None), (parse_sheet_ref(12), None),
        (currency_of("hk.中移", 4.2), "HKD"), (currency_of("jp.RS", 0.2), "JPY"), (currency_of("台產e", 1), "TWD"),
        (currency_of("UHS", 33.0), "USD"),
        (to_date("2025/10/28\t"), dt.date(2025, 10, 28)), (to_date("2012/03/05"), dt.date(2012, 3, 5)),
        (to_date("abc"), None), (num(True), None), (num(3), 3.0),
    ]
    fails = [(i, got, exp) for i, (got, exp) in enumerate(cases) if got != exp]
    for i, got, exp in fails:
        print(f"FAIL #{i}: got {got!r}, expected {exp!r}")
    print(f"selftest：{'OK' if not fails else 'FAIL'}（{len(cases) - len(fails)}/{len(cases)}）")
    return 0 if not fails else 3


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=["selftest", "check", "summary"])
    ap.add_argument("--repo", type=Path, default=None)
    ap.add_argument("--file", type=Path, default=None)
    ap.add_argument("--year", type=int, default=dt.date.today().year)
    ap.add_argument("--json", action="store_true")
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
    rep, data = analyse(Path(path).resolve(), a.year, repo)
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
