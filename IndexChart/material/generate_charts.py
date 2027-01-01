#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""產生 IndexChart/IndexChartResult.md 所需之 13 張總經與估值長期走勢圖（上限 30 年，支援排程自動執行）。

目錄配置：
  - IndexChart/：只放 IndexChart.md、IndexChartResult.md 與 13 張 PNG 圖表。
  - IndexChart/material/：放本腳本、tw_house_price_sinyi.csv 與 summary_stats.json。

輸出於 IndexChart/：
  1. 五大股市席勒本益比（CAPE）PNG（5 張）：
     - cape_tw.png（台股 TAIEX：TWSE C02001 ＋ 主計總處 CPI 自算，19 年月資料）
     - cape_hk.png（港股恒生指數：Siblis Research，10 年）
     - cape_cn.png（陸股：Siblis Research，20 年）
     - cape_jp.png（日股：Siblis Research，20 年）
     - cape_us.png（美股 S&P 500：Robert Shiller 官方 ie_data.xls，30 年月資料）
  2. 三地 REIT 估值與利率比值 PNG（3 張三合一縱向對齊：P/B 或 P/NAV、殖利率、殖利率÷10年公債利率）：
     - reit_hk.png（香港前五大 REIT 市值加權籃子 ＋ HKMA 10 年公債利率）
     - reit_us.png（Nareit All Equity REITs ＋ FRED GS10）
     - reit_jp.png（ARES J-REIT Databook ＋ 日本財務省 10 年 JGB，負／近零利率期間遮罩）
  3. 五地實質房價指數（已扣通膨，2010 年平均＝100）PNG（5 張）：
     - real_house_price_hk.png（BIS / FRED QHKR628BIS，30 年）
     - real_house_price_tw.png（信義房價指數全台季指數 ÷ 主計總處 CPI，25.5 年）
     - real_house_price_jp.png（BIS / FRED QJPR628BIS，30 年）
     - real_house_price_us.png（BIS / FRED QUSR628BIS，30 年）
     - real_house_price_cn.png（BIS / FRED QCNR628BIS，21.25 年）

用法：
  python3 IndexChart/material/generate_charts.py                  # 全自動排程模式（單源失敗保留舊圖並記錯）
  python3 IndexChart/material/generate_charts.py --strict         # 任一來源失敗即回傳非零碼
  python3 IndexChart/material/generate_charts.py --only reit      # 僅重跑指定大類（cape|reit|house）
  python3 IndexChart/material/generate_charts.py --selftest       # 離線邏輯自測
  python3 IndexChart/material/generate_charts.py --verify-result  # 驗收 IndexChart/ 版面、圖檔與目錄結構
"""
from __future__ import annotations

import argparse
import concurrent.futures
import csv
import datetime as dt
import io
import json
import math
import re
import ssl
import statistics
import sys
import time
import urllib.error
import urllib.request
import zipfile
from html.parser import HTMLParser
from pathlib import Path

# 繪圖與 Excel 套件採延遲載入，讓 --selftest 與 --verify-result 僅靠標準函式庫即可執行
matplotlib = plt = fm = withStroke = openpyxl = xlrd = None

MATERIAL_DIR = Path(__file__).resolve().parent
CHART_DIR = MATERIAL_DIR.parent
RESULT_MD = CHART_DIR / "IndexChartResult.md"
STATS_JSON = MATERIAL_DIR / "summary_stats.json"
SINYI_CSV = MATERIAL_DIR / "tw_house_price_sinyi.csv"
EXPECTED_PNGS = frozenset({
    "cape_tw.png", "cape_hk.png", "cape_cn.png", "cape_jp.png", "cape_us.png",
    "reit_hk.png", "reit_us.png", "reit_jp.png",
    "real_house_price_hk.png", "real_house_price_tw.png",
    "real_house_price_jp.png", "real_house_price_us.png", "real_house_price_cn.png",
})
ALLOWED_ROOT_FILES = frozenset({"IndexChart.md", "IndexChartResult.md"}) | EXPECTED_PNGS
MAX_RESULT_LINES = 800
MAX_RESULT_BYTES = 46_080

TZ8 = dt.timezone(dt.timedelta(hours=8))
MAX_YEARS = 30

# 視覺配色（承襲 stateAnalysis/scripts/real_house_price_chart.py 風格）
BLUE = "#257de0"
TEAL = "#0f8b8d"
AMBER = "#d97706"
RED = "#c0392b"
INK = "#191919"
INK2 = "#666666"
GRID = "#e6e6e6"
BASE = "#9c9c9c"
SHADE = "#f1f3f5"

FONTS = [
    "Noto Sans CJK TC", "Noto Sans TC", "Microsoft JhengHei",
    "PingFang TC", "Heiti TC", "Noto Sans CJK JP", "Noto Sans CJK SC",
]

UA_BROWSER = {
    "User-Agent": (
        "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 "
        "(KHTML, like Gecko) Chrome/125.0.0.0 Safari/537.36"
    )
}
SSL_CTX = ssl.create_default_context()


def log(msg: str) -> None:
    sys.stdout.buffer.write((msg + "\n").encode("utf-8", "replace"))
    sys.stdout.flush()


def fetch(url: str, *, browser_ua: bool = True, timeout: int = 30) -> bytes:
    err: Exception | None = None
    for wait in (0, 2, 4):
        if wait:
            time.sleep(wait)
        try:
            headers = UA_BROWSER if browser_ua else {}
            req = urllib.request.Request(url, headers=headers)
            with urllib.request.urlopen(req, timeout=timeout, context=SSL_CTX) as r:
                return r.read()
        except urllib.error.HTTPError as e:
            if e.code == 404:
                raise
            err = e
        except OSError as e:
            err = e
    assert err is not None
    raise err


def _ensure_chart_deps() -> None:
    global matplotlib, plt, fm, withStroke, openpyxl, xlrd
    if plt is not None:
        return
    try:
        import matplotlib as _mpl
        _mpl.use("Agg")
        import matplotlib.pyplot as _plt
        from matplotlib import font_manager as _fm
        from matplotlib.patheffects import withStroke as _withStroke
        import openpyxl as _openpyxl
        import xlrd as _xlrd
    except ModuleNotFoundError as e:
        sys.exit(f"[錯誤] 缺少套件 {e.name}，請先安裝：pip install matplotlib xlrd openpyxl")
    matplotlib, plt, fm, withStroke, openpyxl, xlrd = _mpl, _plt, _fm, _withStroke, _openpyxl, _xlrd


def pick_font() -> str:
    have = {f.name for f in fm.fontManager.ttflist}
    for name in FONTS:
        if name in have:
            return name
    sys.exit("[錯誤] 找不到中文字型（需 Noto Sans CJK TC 或微軟正黑體）")


def init_mpl() -> None:
    _ensure_chart_deps()
    plt.rcParams.update({
        "font.family": pick_font(),
        "axes.unicode_minus": False,
    })


def ym_to_x(y: int, m: int) -> float:
    return y + (m - 0.5) / 12.0


def q_to_x(y: int, q: int) -> float:
    return y + (q - 0.5) / 4.0


def fmt_ym(y: int, m: int) -> str:
    return f"{y}-{m:02d}"


def fmt_q(y: int, q: int) -> str:
    return f"{y} Q{q}"


def clip_years(series: list[tuple[float, float, str]], years: int = MAX_YEARS) -> list[tuple[float, float, str]]:
    if not series:
        return series
    end_x = series[-1][0]
    cutoff = end_x - years - 0.01
    return [pt for pt in series if pt[0] >= cutoff]


def percentile_rank(values: list[float], target: float) -> float:
    if not values:
        return 0.0
    below_or_eq = sum(1 for v in values if v <= target)
    return below_or_eq / len(values) * 100.0


def calc_series_stats(series: list[tuple[float, float, str]]) -> dict:
    xs = [p[0] for p in series]
    ys = [p[1] for p in series]
    labels = [p[2] for p in series]
    med = statistics.median(ys)
    hi_i = max(range(len(ys)), key=lambda i: ys[i])
    lo_i = min(range(len(ys)), key=lambda i: ys[i])
    last_v = ys[-1]
    pct = percentile_rank(ys, last_v)
    return {
        "count": len(series),
        "start": labels[0],
        "end": labels[-1],
        "span_years": round(xs[-1] - xs[0], 2),
        "latest": round(last_v, 3),
        "median": round(med, 3),
        "mean": round(statistics.mean(ys), 3),
        "high": round(ys[hi_i], 3),
        "high_date": labels[hi_i],
        "low": round(ys[lo_i], 3),
        "low_date": labels[lo_i],
        "percentile": round(pct, 1),
    }


# ───────────────────────── 共用工具：HTML 表格解析 ─────────────────────────
class TableParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.tables: list[list[list[str]]] = []
        self._t: list[list[str]] | None = None
        self._r: list[str] | None = None
        self._c: list[str] | None = None

    def handle_starttag(self, tag: str, attrs) -> None:
        if tag == "table":
            self._t = []
        elif tag == "tr" and self._t is not None:
            self._r = []
        elif tag in ("td", "th") and self._r is not None:
            self._c = []

    def handle_endtag(self, tag: str) -> None:
        if tag in ("td", "th") and self._c is not None and self._r is not None:
            self._r.append("".join(self._c).strip())
            self._c = None
        elif tag == "tr" and self._r is not None and self._t is not None:
            if self._r:
                self._t.append(self._r)
            self._r = None
        elif tag == "table" and self._t is not None:
            self.tables.append(self._t)
            self._t = None

    def handle_data(self, data: str) -> None:
        if self._c is not None:
            self._c.append(data)


# ───────────────────────── 1. 資料抓取：CAPE（5 國） ─────────────────────────
def load_dgbas_cpi() -> dict[tuple[int, int], float]:
    raw = fetch("https://ws.dgbas.gov.tw/001/Upload/464/relfile/10320/2740/cpiidx.xls")
    wb = xlrd.open_workbook(file_contents=raw)
    sh = wb.sheet_by_index(0)
    cpi: dict[tuple[int, int], float] = {}
    for r in range(4, sh.nrows):
        yv = sh.cell_value(r, 0)
        if isinstance(yv, (int, float)) and 1980 <= yv <= 2035:
            yr = int(yv)
            for m in range(1, 13):
                v = sh.cell_value(r, m)
                if isinstance(v, (int, float)) and v > 0:
                    cpi[(yr, m)] = float(v)
    return cpi


def load_cape_us() -> tuple[list[tuple[float, float, str]], str]:
    page = fetch("https://shillerdata.com/").decode("utf-8", "ignore").replace("\\/", "/")
    m = re.search(r"(?:https?:)?//[^\s\"'<>\\]+ie_data\.xls", page)
    if m:
        xls_url = m.group(0)
        if xls_url.startswith("//"):
            xls_url = "https:" + xls_url
    else:
        xls_url = (
            "https://img1.wsimg.com/blobby/go/e5e77e0b-59d1-44d9-ab25-4763ac982e53/"
            "downloads/0d0587e6-7cac-4f90-aca1-314aab25f4ae/ie_data.xls"
        )
    wb = xlrd.open_workbook(file_contents=fetch(xls_url))
    sh = wb.sheet_by_name("Data")
    pts: list[tuple[float, float, str]] = []
    for r in range(8, sh.nrows):
        dv = sh.cell_value(r, 0)
        cv = sh.cell_value(r, 12)
        if not isinstance(dv, (int, float)) or not isinstance(cv, (int, float)) or cv <= 0:
            continue
        yr = int(dv)
        mon = int(round((dv - yr) * 100))
        if 1 <= mon <= 12:
            pts.append((ym_to_x(yr, mon), float(cv), fmt_ym(yr, mon)))
    pts = clip_years(pts, MAX_YEARS)
    return pts, "Robert Shiller（Yale / shillerdata.com ie_data.xls）"


def load_cape_tw(cpi: dict[tuple[int, int], float]) -> tuple[list[tuple[float, float, str]], str]:
    monthly: dict[tuple[int, int], tuple[float, float]] = {}
    annual: dict[int, tuple[float, float]] = {}

    def parse_c02001(raw: bytes, file_yr: int) -> None:
        if raw[:2] != b"PK":
            return
        zf = zipfile.ZipFile(io.BytesIO(raw))
        xls_names = [n for n in zf.namelist() if n.lower().endswith(".xls")]
        if not xls_names:
            return
        wb = xlrd.open_workbook(file_contents=zf.read(xls_names[0]))
        sh = wb.sheet_by_index(0)
        pe_col = taiex_col = None
        for r in range(min(15, sh.nrows)):
            for c in range(sh.ncols):
                s = str(sh.cell_value(r, c))
                if "本益比" in s or "P/E" in s:
                    pe_col = c
                if "發行量加權" in s or "TAIEX" in s or "股價指數" in s:
                    taiex_col = c
        if pe_col is None or taiex_col is None:
            return
        cur_roc_yr: int | None = None
        for r in range(10, sh.nrows):
            v0 = str(sh.cell_value(r, 0)).strip()
            if not v0 or v0.startswith(("註", "Note", "The ")):
                continue
            t_val = sh.cell_value(r, taiex_col)
            p_val = sh.cell_value(r, pe_col)
            if not isinstance(t_val, (int, float)) or not isinstance(p_val, (int, float)) or p_val <= 0:
                continue
            m_ann = re.search(r"\((\d{4})\)", v0)
            if m_ann:
                annual[int(m_ann.group(1))] = (float(t_val), float(p_val))
                continue
            if "(" in v0 or "-" in v0 or "至" in v0:
                continue
            m_ym = re.search(r"(\d{2,3})\s*年\s*(\d{1,2})\s*月", v0)
            if m_ym:
                cur_roc_yr = int(m_ym.group(1))
                mon = int(m_ym.group(2))
                monthly[(cur_roc_yr + 1911, mon)] = (float(t_val), float(p_val))
                continue
            m_m = re.search(r"^(\d{1,2})\s*月$", v0)
            if m_m and cur_roc_yr is not None:
                mon = int(m_m.group(1))
                yr_ad = cur_roc_yr + 1911
                if mon == 1 and (yr_ad, 12) in monthly and yr_ad < file_yr:
                    cur_roc_yr += 1
                    yr_ad = cur_roc_yr + 1911
                monthly[(yr_ad, mon)] = (float(t_val), float(p_val))

    now_yr = dt.datetime.now(TZ8).year

    def _fetch_yr(yr: int) -> tuple[int, bytes | None]:
        try:
            return yr, fetch(f"https://www.twse.com.tw/staticFiles/inspection/inspection/02/001/{yr}12_C02001.zip", timeout=12)
        except Exception:
            return yr, None

    with concurrent.futures.ThreadPoolExecutor(max_workers=6) as ex:
        for yr, raw in ex.map(_fetch_yr, range(2003, now_yr)):
            if raw:
                parse_c02001(raw, yr)

    for check_yr in (now_yr, now_yr - 1):
        try:
            meta = json.loads(
                fetch(f"https://www.twse.com.tw/rwd/zh/statistics/download?type=02&date={check_yr}0101&response=json").decode()
            )
            for row in meta.get("data", []):
                if "本益比" in str(row[0]):
                    urls = [x for x in row[1:-2] if x and "C02001" in str(x)]
                    if urls:
                        m_u = re.search(r"(/staticFiles/[^\s&]+C02001\.zip)", str(urls[-1]))
                        if m_u:
                            parse_c02001(fetch("https://www.twse.com.tw" + m_u.group(1), timeout=15), check_yr)
                    break
        except Exception:
            pass

    for yr in sorted(annual):
        if (yr, 12) not in monthly:
            for m in range(1, 13):
                monthly.setdefault((yr, m), annual[yr])

    keys = sorted(k for k in monthly if k in cpi)
    latest_cpi = cpi[keys[-1]]
    real_p = {k: monthly[k][0] * (latest_cpi / cpi[k]) for k in keys}
    real_e = {k: (monthly[k][0] / monthly[k][1]) * (latest_cpi / cpi[k]) for k in keys}

    pts: list[tuple[float, float, str]] = []
    for i in range(119, len(keys)):
        k = keys[i]
        avg_e10 = sum(real_e[keys[j]] for j in range(i - 119, i + 1)) / 120.0
        pts.append((ym_to_x(k[0], k[1]), real_p[k] / avg_e10, fmt_ym(k[0], k[1])))
    pts = clip_years(pts, MAX_YEARS)
    return pts, "TWSE C02001 ＋ 主計總處 CPI（席勒公式計算）"


def _parse_siblis_period(s: str) -> tuple[int, int] | None:
    months = {
        "Jan": 1, "Feb": 2, "Mar": 3, "Apr": 4, "May": 5, "Jun": 6,
        "Jul": 7, "Aug": 8, "Sep": 9, "Oct": 10, "Nov": 11, "Dec": 12,
    }
    s = s.strip()
    m1 = re.fullmatch(r"(\d{4})\s+([A-Za-z]{3})", s)
    if m1 and m1.group(2) in months:
        return int(m1.group(1)), months[m1.group(2)]
    m2 = re.fullmatch(r"([A-Za-z]{3})\s+(\d{4})", s)
    if m2 and m2.group(1) in months:
        return int(m2.group(2)), months[m2.group(1)]
    return None


def load_cape_siblis_countries() -> dict[str, list[tuple[float, float, str]]]:
    html = fetch("https://siblisresearch.com/data/cape-ratios-by-country/").decode("utf-8", "ignore")
    p = TableParser()
    p.feed(html)
    tbl = p.tables[1]
    headers = tbl[0]
    out: dict[str, list[tuple[float, float, str]]] = {}
    for col_name, key in (("Japan", "jp"), ("China", "cn")):
        ci = headers.index(col_name)
        pts: list[tuple[float, float, str]] = []
        for row in tbl[1:]:
            if len(row) <= ci:
                continue
            ym = _parse_siblis_period(row[0])
            try:
                val = float(row[ci].replace(",", ""))
            except ValueError:
                continue
            if ym and val > 0:
                pts.append((ym_to_x(ym[0], ym[1]), val, fmt_ym(ym[0], ym[1])))
        pts.sort(key=lambda x: x[0])
        out[key] = clip_years(pts, MAX_YEARS)
    return out


def load_cape_hk() -> tuple[list[tuple[float, float, str]], str]:
    html = fetch("https://siblisresearch.com/data/hang-seng-cape/").decode("utf-8", "ignore")
    p = TableParser()
    p.feed(html)
    tbl = p.tables[1]
    headers = tbl[0]
    ci = headers.index("CAPE")
    pts: list[tuple[float, float, str]] = []
    for row in tbl[1:]:
        if len(row) <= ci:
            continue
        ym = _parse_siblis_period(row[0])
        try:
            val = float(row[ci].replace(",", ""))
        except ValueError:
            continue
        if ym and val > 0:
            pts.append((ym_to_x(ym[0], ym[1]), val, fmt_ym(ym[0], ym[1])))
    pts.sort(key=lambda x: x[0])
    return clip_years(pts, MAX_YEARS), "Siblis Research（Hang Seng Index CAPE）"


# ───────────────────────── 2. 資料抓取：REIT（美、日、港） ─────────────────────────
def load_fred_monthly(series_id: str) -> dict[tuple[int, int], float]:
    txt = fetch(f"https://fred.stlouisfed.org/graph/fredgraph.csv?id={series_id}", browser_ua=False).decode("utf-8", "replace")
    out: dict[tuple[int, int], float] = {}
    for row in csv.reader(io.StringIO(txt)):
        if len(row) < 2:
            continue
        m = re.fullmatch(r"(\d{4})-(\d{2})-\d{2}", row[0].strip())
        if not m:
            continue
        try:
            v = float(row[1])
        except ValueError:
            continue
        out[(int(m.group(1)), int(m.group(2)))] = v
    return out


def load_reit_us() -> dict:
    wb_dy = xlrd.open_workbook(
        file_contents=fetch("https://www.reit.com/sites/default/files/returns/MonthlyHistoricalReturns.xls")
    )
    sh_dy = wb_dy.sheet_by_name("Index Data")
    dy_map: dict[tuple[int, int], float] = {}
    for r in range(8, sh_dy.nrows):
        dv = sh_dy.cell_value(r, 0)
        yv = sh_dy.cell_value(r, 27)
        if not isinstance(dv, (int, float)) or not isinstance(yv, (int, float)) or yv <= 0:
            continue
        y, m, _, _, _, _ = xlrd.xldate_as_tuple(dv, wb_dy.datemode)
        dy_map[(y, m)] = float(yv)

    gs10 = load_fred_monthly("GS10")

    dy_pts = clip_years(
        [(ym_to_x(y, m), v, fmt_ym(y, m)) for (y, m), v in sorted(dy_map.items())],
        MAX_YEARS,
    )
    ratio_pts = clip_years(
        [
            (ym_to_x(y, m), dy_map[(y, m)] / gs10[(y, m)], fmt_ym(y, m))
            for (y, m) in sorted(dy_map)
            if (y, m) in gs10 and gs10[(y, m)] > 0.1
        ],
        MAX_YEARS,
    )

    t_url = "https://www.reit.com/sites/default/files/2026-11/REIT_Industry_Tracker_2026Q3.xlsx"
    try:
        t_html = fetch("https://www.reit.com/data-research/reit-market-data/nareit-t-tracker-quarterly-operating-performance-series").decode("utf-8", "ignore")
        m_u = re.search(r'href="([^"]*REIT_Industry_Tracker_[^"]+\.xlsx)"', t_html)
        if m_u:
            u = m_u.group(1)
            t_url = u if u.startswith("http") else "https://www.reit.com" + u
    except Exception:
        pass
    wb_pb = openpyxl.load_workbook(io.BytesIO(fetch(t_url)), data_only=True)
    sh_name = next((s for s in wb_pb.sheetnames if s.lower().startswith("data")), wb_pb.sheetnames[0])
    sh_pb = wb_pb[sh_name]

    q_cols: list[tuple[int, int, int]] = []
    for r in range(1, 12):
        row_vals = [sh_pb.cell(r, c).value for c in range(1, sh_pb.max_column + 1)]
        hits = []
        for idx, val in enumerate(row_vals, start=1):
            if isinstance(val, (int, float)) and 1995 <= val <= 2035:
                yr = int(val)
                qtr = int(round((val - yr) * 10))
                if 1 <= qtr <= 4:
                    hits.append((idx, yr, qtr))
            elif isinstance(val, str) and re.fullmatch(r"\d{4}\.[1-4]", val.strip()):
                yr_s, q_s = val.strip().split(".")
                hits.append((idx, int(yr_s), int(q_s)))
        if len(hits) >= 20:
            q_cols = hits
            break

    db_row = dm_row = eb_row = None
    in_section = ""
    for r in range(1, sh_pb.max_row + 1):
        c1 = str(sh_pb.cell(r, 1).value or "").strip()
        c2 = str(sh_pb.cell(r, 2).value or "").strip()
        if "Debt/Book Assets" in c1 or "Debt/Book Assets" in c2:
            in_section = "db"
        elif "Debt/Market Assets" in c1 or "Debt/Market Assets" in c2:
            in_section = "dm"
        elif "Shareholders Equity" in c1 or "Shareholders Equity" in c2:
            in_section = "eb"
        if "All Equity REITs" in c1 or "All Equity REITs" in c2:
            if in_section == "db" and db_row is None:
                db_row = r
            elif in_section == "dm" and dm_row is None:
                dm_row = r
            elif in_section == "eb" and eb_row is None:
                eb_row = r

    pb_pts: list[tuple[float, float, str]] = []
    if db_row and dm_row and eb_row:
        for col_idx, yr, qtr in q_cols:
            db = sh_pb.cell(db_row, col_idx).value
            dm = sh_pb.cell(dm_row, col_idx).value
            eb = sh_pb.cell(eb_row, col_idx).value
            if all(isinstance(v, (int, float)) and v > 0 for v in (db, dm, eb)):
                db_f = float(db) / 100.0 if db > 1.0 else float(db)
                dm_f = float(dm) / 100.0 if dm > 1.0 else float(dm)
                eb_f = float(eb) / 100.0 if eb > 1.0 else float(eb)
                if 0 < dm_f < 1.0 and eb_f > 0:
                    pb = ((1.0 - dm_f) / dm_f) * (db_f / eb_f)
                    pb_pts.append((q_to_x(yr, qtr), pb, fmt_q(yr, qtr)))
    pb_pts = clip_years(pb_pts, MAX_YEARS)

    return {
        "pb": pb_pts,
        "dy": dy_pts,
        "ratio": ratio_pts,
        "rate_short": "美 10Y 公債",
        "pb_short": "股價淨值比（P/B，GAAP 帳面）",
        "source": "Nareit（MonthlyHistoricalReturns / T-Tracker All Equity REITs）、FRED GS10",
    }


def load_jgb_10y_monthly() -> dict[tuple[int, int], float]:
    raw = fetch("https://www.mof.go.jp/english/policy/jgbs/reference/interest_rate/historical/jgbcme_all.csv").decode("utf-8", "replace")
    by_month: dict[tuple[int, int], float] = {}
    lines = raw.splitlines()
    hdr_idx = next(i for i, ln in enumerate(lines) if ln.startswith("Date,"))
    rd = csv.DictReader(lines[hdr_idx:])
    for row in rd:
        ds = (row.get("Date") or "").strip()
        v10 = (row.get("10Y") or "").strip()
        m = re.fullmatch(r"(\d{4})/(\d{1,2})/(\d{1,2})", ds)
        if not m:
            continue
        try:
            val = float(v10)
        except ValueError:
            continue
        by_month[(int(m.group(1)), int(m.group(2)))] = val
    return by_month


def load_reit_jp() -> dict:
    ares_html = fetch("https://www.ares.or.jp/action/jreit/").decode("utf-8", "ignore")
    m_x = re.search(r'href="([^"]*ares_jreit_databook_\d+\.xlsx)"', ares_html)
    if m_x:
        u = m_x.group(1)
        if u.startswith("http"):
            ares_url = u
        elif u.startswith("/"):
            ares_url = "https://www.ares.or.jp" + u
        else:
            ares_url = "https://www.ares.or.jp/action/jreit/" + u.lstrip("./")
    else:
        ares_url = "https://www.ares.or.jp/action/jreit/xls/ares_jreit_databook_20261130.xlsx"

    wb = openpyxl.load_workbook(io.BytesIO(fetch(ares_url)), data_only=True)
    sh = wb["マーケット指標"]

    dy_map: dict[tuple[int, int], float] = {}
    nav_map: dict[tuple[int, int], float] = {}
    for r in range(1, sh.max_row + 1):
        d = sh.cell(r, 1).value
        if not isinstance(d, (dt.datetime, dt.date)):
            continue
        ym = (d.year, d.month)
        dy_v = sh.cell(r, 12).value
        nav_v = sh.cell(r, 13).value
        if isinstance(dy_v, (int, float)) and dy_v > 0:
            dy_map[ym] = float(dy_v) * 100.0 if dy_v < 1.0 else float(dy_v)
        if isinstance(nav_v, (int, float)) and nav_v > 0:
            nav_map[ym] = float(nav_v)

    jgb = load_jgb_10y_monthly()
    pb_pts = clip_years([(ym_to_x(y, m), v, fmt_ym(y, m)) for (y, m), v in sorted(nav_map.items())], MAX_YEARS)
    dy_pts = clip_years([(ym_to_x(y, m), v, fmt_ym(y, m)) for (y, m), v in sorted(dy_map.items())], MAX_YEARS)

    ratio_pts: list[tuple[float, float, str]] = []
    masked_spans: list[tuple[float, float]] = []
    cur_start: float | None = None
    for (y, m) in sorted(dy_map):
        if (y, m) not in jgb:
            continue
        x = ym_to_x(y, m)
        rate = jgb[(y, m)]
        if rate <= 0.25:
            ratio_pts.append((x, float("nan"), fmt_ym(y, m)))
            if cur_start is None:
                cur_start = x
        else:
            if cur_start is not None:
                masked_spans.append((cur_start, x))
                cur_start = None
            ratio_pts.append((x, dy_map[(y, m)] / rate, fmt_ym(y, m)))
    if cur_start is not None:
        masked_spans.append((cur_start, ratio_pts[-1][0]))

    ratio_pts = clip_years(ratio_pts, MAX_YEARS)
    return {
        "pb": pb_pts,
        "dy": dy_pts,
        "ratio": ratio_pts,
        "masked_spans": masked_spans,
        "rate_short": "日 10Y 公債",
        "pb_short": "股價淨資產比（P/NAV）",
        "source": "ARES J-REIT Databook、日本財務省（MOF 10Y JGB）",
    }


def _extract_10y_val(rec: dict) -> float | None:
    for prefix in ("ind_pricing_10y", "closing_ref_rate_10y"):
        for k, v in rec.items():
            if k.startswith(prefix) and isinstance(v, (int, float)) and v > 0:
                return float(v)
    return None


def load_hkma_10y_monthly() -> dict[tuple[int, int], float]:
    rates: dict[tuple[int, int], float] = {}

    for off in (0, 100, 200, 300):
        u1 = f"https://api.hkma.gov.hk/public/market-data-and-statistics/monthly-statistical-bulletin/efbn/efbn-yield-endperiod?pagesize=100&offset={off}"
        recs = json.loads(fetch(u1).decode()).get("result", {}).get("records", [])
        if not recs:
            break
        for r in recs:
            ym_s = str(r.get("end_of_month", ""))
            v = r.get("efn_10y")
            m = re.fullmatch(r"(\d{4})-(\d{2})", ym_s)
            if m and isinstance(v, (int, float)) and v > 0:
                rates[(int(m.group(1)), int(m.group(2)))] = float(v)

    def _fetch_gov_page(off: int) -> list[dict]:
        u = f"https://api.hkma.gov.hk/public/market-data-and-statistics/monthly-statistical-bulletin/gov-bond/instit-bond-price-yield-daily?segment=Benchmark&pagesize=100&offset={off}"
        try:
            return json.loads(fetch(u, timeout=15).decode()).get("result", {}).get("records", [])
        except Exception:
            return []

    gov_daily: dict[tuple[int, int], tuple[str, float]] = {}
    with concurrent.futures.ThreadPoolExecutor(max_workers=6) as ex:
        for recs in ex.map(_fetch_gov_page, range(300, 3400, 100)):
            for r in recs:
                ds = str(r.get("end_of_day", ""))
                v = _extract_10y_val(r)
                m = re.fullmatch(r"(\d{4})-(\d{2})-\d{2}", ds)
                if m and v is not None:
                    ym = (int(m.group(1)), int(m.group(2)))
                    if ym not in gov_daily or ds > gov_daily[ym][0]:
                        gov_daily[ym] = (ds, v)
    for ym, (_, v) in gov_daily.items():
        rates[ym] = v

    u3 = "https://api.hkma.gov.hk/public/market-data-and-statistics/monthly-statistical-bulletin/ibpgsbp/instit-bond-price-yield-endperiod-ibpgsbp-hkd?segment=Benchmark&pagesize=100"
    for r in json.loads(fetch(u3).decode()).get("result", {}).get("records", []):
        ym_s = str(r.get("end_of_month", ""))
        v = _extract_10y_val(r)
        m = re.fullmatch(r"(\d{4})-(\d{2})", ym_s)
        if m and v is not None:
            rates[(int(m.group(1)), int(m.group(2)))] = v

    u4 = "https://api.hkma.gov.hk/public/market-data-and-statistics/monthly-statistical-bulletin/financial/monetary-statistics?pagesize=100"
    for r in json.loads(fetch(u4).decode()).get("result", {}).get("records", []):
        ym_s = str(r.get("end_of_month", ""))
        v = r.get("yield_govbond_10y")
        m = re.fullmatch(r"(\d{4})-(\d{2})", ym_s)
        if m and m.group(2) != "00" and isinstance(v, (int, float)) and v > 0:
            rates[(int(m.group(1)), int(m.group(2)))] = float(v)

    u5 = "https://api.hkma.gov.hk/public/market-data-and-statistics/monthly-statistical-bulletin/ibpgsbp/instit-bond-price-yield-daily-ibpgsbp-hkd?segment=Benchmark&pagesize=60"
    latest_d: dict[tuple[int, int], tuple[str, float]] = {}
    for r in json.loads(fetch(u5).decode()).get("result", {}).get("records", []):
        ds = str(r.get("end_of_day", ""))
        v = _extract_10y_val(r)
        m = re.fullmatch(r"(\d{4})-(\d{2})-\d{2}", ds)
        if m and v is not None:
            ym = (int(m.group(1)), int(m.group(2)))
            if ym not in latest_d or ds > latest_d[ym][0]:
                latest_d[ym] = (ds, v)
    for ym, (_, v) in latest_d.items():
        rates.setdefault(ym, v)

    return rates


def load_reit_hk() -> dict:
    slugs = [
        "link-reit",
        "fortune-reit",
        "champion-reit",
        "sunlight-reit",
        "prosperity-real-estate-investment-trust",
    ]
    raw_data: dict[str, dict[str, dict[tuple[int, int], float]]] = {}
    for slug in slugs:
        raw_data[slug] = {}
        for metric in ("pb-ratio", "dividend-yield", "marketcap"):
            html = fetch(f"https://companiesmarketcap.com/{slug}/{metric}/").decode("utf-8", "ignore")
            m = re.search(r"data\s*=\s*(\[\{.*?\}\])", html)
            pts: dict[tuple[int, int], float] = {}
            if m:
                for item in json.loads(m.group(1)):
                    d = dt.datetime.fromtimestamp(item["d"], dt.timezone.utc)
                    val = item.get("m") if metric == "marketcap" else item.get("v")
                    if isinstance(val, (int, float)) and val > 0:
                        pts[(d.year, d.month)] = val / 100.0 if metric == "dividend-yield" else float(val)
            raw_data[slug][metric] = pts

    all_dy_yms = sorted({ym for s in slugs for ym in raw_data[s]["dividend-yield"]})
    dy_map: dict[tuple[int, int], float] = {}
    for ym in all_dy_yms:
        w_sum = 0.0
        v_sum = 0.0
        for s in slugs:
            dy = raw_data[s]["dividend-yield"].get(ym)
            mc = raw_data[s]["marketcap"].get(ym)
            if dy is not None and mc is not None and mc > 0:
                w_sum += mc
                v_sum += mc * dy
        if w_sum > 0:
            dy_map[ym] = v_sum / w_sum

    last_dy_ym = max(dy_map)
    pb_dates = sorted({
        ym for s in slugs for ym in raw_data[s]["pb-ratio"]
        if ym >= (2009, 6) and ym <= last_dy_ym
    })
    if last_dy_ym not in pb_dates:
        pb_dates.append(last_dy_ym)
    pb_pts: list[tuple[float, float, str]] = []
    for ym in pb_dates:
        w_sum = 0.0
        v_sum = 0.0
        used = 0
        for s in slugs:
            pb_cands = [k for k in raw_data[s]["pb-ratio"] if k <= ym and (ym[0] - k[0]) * 12 + (ym[1] - k[1]) <= 12]
            mc_cands = [k for k in raw_data[s]["marketcap"] if k <= ym and (ym[0] - k[0]) * 12 + (ym[1] - k[1]) <= 3]
            if pb_cands and mc_cands:
                pb_v = raw_data[s]["pb-ratio"][max(pb_cands)]
                mc_v = raw_data[s]["marketcap"][max(mc_cands)]
                w_sum += mc_v
                v_sum += mc_v * pb_v
                used += 1
        if w_sum > 0 and (used >= 3 or ym < (2010, 6)):
            pb_pts.append((ym_to_x(ym[0], ym[1]), v_sum / w_sum, fmt_ym(ym[0], ym[1])))

    hk10y = load_hkma_10y_monthly()
    dy_pts = clip_years([(ym_to_x(y, m), v, fmt_ym(y, m)) for (y, m), v in sorted(dy_map.items())], MAX_YEARS)
    ratio_pts = clip_years(
        [
            (ym_to_x(y, m), dy_map[(y, m)] / hk10y[(y, m)], fmt_ym(y, m))
            for (y, m) in sorted(dy_map)
            if (y, m) in hk10y and hk10y[(y, m)] > 0.15
        ],
        MAX_YEARS,
    )
    return {
        "pb": clip_years(pb_pts, MAX_YEARS),
        "dy": dy_pts,
        "ratio": ratio_pts,
        "rate_short": "港 10Y 公債",
        "pb_short": "股價淨值比（P/B，前五大市值加權）",
        "source": "CompaniesMarketCap（領展/置富/冠君/陽光/泓富市值加權）、香港金管局（HKMA 10Y）",
    }


# ───────────────────────── 3. 資料抓取：實質房價指數（5 地） ─────────────────────────
def load_bis_real_house(area: str) -> tuple[list[tuple[float, float, str]], str]:
    txt = fetch(f"https://fred.stlouisfed.org/graph/fredgraph.csv?id=Q{area}R628BIS", browser_ua=False).decode("utf-8", "replace")
    pts: list[tuple[float, float, str]] = []
    for row in csv.reader(io.StringIO(txt)):
        if len(row) < 2:
            continue
        m = re.fullmatch(r"(\d{4})-(\d{2})-\d{2}", row[0].strip())
        if not m:
            continue
        try:
            v = float(row[1])
        except ValueError:
            continue
        yr, mon = int(m.group(1)), int(m.group(2))
        qtr = (mon + 2) // 3
        pts.append((q_to_x(yr, qtr), v, fmt_q(yr, qtr)))
    return clip_years(pts, MAX_YEARS), f"國際清算銀行（BIS），取自 FRED：Q{area}R628BIS"


def load_tw_real_house(cpi: dict[tuple[int, int], float]) -> tuple[list[tuple[float, float, str]], str]:
    q_cpi_acc: dict[tuple[int, int], list[float]] = {}
    for (yr, mon), val in cpi.items():
        qtr = (mon + 2) // 3
        q_cpi_acc.setdefault((yr, qtr), []).append(val)
    q_cpi = {k: sum(vs) / len(vs) for k, vs in q_cpi_acc.items() if len(vs) >= 2}

    nom: dict[tuple[int, int], float] = {}
    with SINYI_CSV.open("r", encoding="utf-8-sig") as f:
        for row in csv.DictReader(f):
            m = re.fullmatch(r"(\d{4})-Q([1-4])", row["quarter"].strip())
            if m:
                nom[(int(m.group(1)), int(m.group(2)))] = float(row["sinyi_taiwan"])

    raw_real = {q: nom[q] / q_cpi[q] for q in sorted(nom) if q in q_cpi}
    base_2010 = sum(raw_real[(2010, k)] for k in range(1, 5)) / 4.0
    pts = [(q_to_x(q[0], q[1]), raw_real[q] / base_2010 * 100.0, fmt_q(q[0], q[1])) for q in sorted(raw_real)]
    return clip_years(pts, MAX_YEARS), "信義房價指數全台季指數 ÷ 主計總處 CPI"


# ───────────────────────── 4. 畫圖函式（高可讀性、白底 300 dpi） ─────────────────────────
def _nice_xticks(x0: float, x1: float) -> list[int]:
    span = x1 - x0
    step = 5 if span >= 16 else (2 if span >= 8 else 1)
    start_y = int(math.ceil(x0))
    end_y = int(math.floor(x1))
    ticks = [y for y in range(start_y, end_y + 1) if y % step == 0]
    if not ticks or ticks[-1] < end_y - step * 0.7:
        if end_y not in ticks:
            ticks.append(end_y)
    return ticks


def _annotate_point(ax, x: float, y: float, text: str, color: str, *, ha: str = "center", va: str = "bottom", dx: int = 0, dy: int = 8) -> None:
    ax.plot([x], [y], "o", ms=6.0, color=color, mec="white", mew=1.5, zorder=6, clip_on=False)
    ax.annotate(
        text, (x, y), xytext=(dx, dy), textcoords="offset points",
        ha=ha, va=va, fontsize=9.3, fontweight="bold", color=INK, zorder=7,
        path_effects=[withStroke(linewidth=3, foreground="white")],
    )


def draw_cape_chart(
    pts: list[tuple[float, float, str]],
    title: str,
    subtitle: str,
    source: str,
    out_path: Path,
    *,
    is_annual: bool = False,
) -> dict:
    st = calc_series_stats(pts)
    xs = [p[0] for p in pts]
    ys = [p[1] for p in pts]

    fig = plt.figure(figsize=(6.0, 4.4), dpi=300, facecolor="white")
    ax = fig.add_axes([0.11, 0.16, 0.83, 0.62])

    lo, hi = min(ys), max(ys)
    pad = max((hi - lo) * 0.20, 2.2)
    y_bot = max(0, lo - pad)
    ax.set_ylim(y_bot, hi + pad)
    ax.set_xlim(xs[0] - 0.35, xs[-1] + 0.55)
    ax.grid(axis="y", color=GRID, lw=0.7)
    ax.set_axisbelow(True)
    for side in ("top", "right", "left"):
        ax.spines[side].set_visible(False)
    ax.spines["bottom"].set_color(BASE)
    ax.tick_params(length=0, labelsize=9.5, colors=INK2, pad=5)
    ax.locator_params(axis="y", nbins=6)
    ax.set_xticks(_nice_xticks(xs[0], xs[-1]))
    ax.xaxis.set_major_formatter(lambda v, _p: f"{v:.0f}")

    med = st["median"]
    ax.axhline(med, color=AMBER, lw=1.2, ls=(0, (4, 3)), zorder=2)
    ax.text(
        xs[0] + 0.08, med + (hi - lo) * 0.028, f"歷史中位數 {med:.1f} 倍",
        fontsize=8.6, fontweight="bold", color=AMBER, va="bottom", ha="left", zorder=6,
        path_effects=[withStroke(linewidth=3, foreground="white")],
    )

    marker = "o" if is_annual else None
    ms = 4.2 if is_annual else 0
    ax.plot(xs, ys, color=BLUE, lw=2.0, marker=marker, ms=ms, mfc=BLUE, mec="white", mew=0.8,
            solid_capstyle="round", solid_joinstyle="round", zorder=4)
    ax.fill_between(xs, y_bot, ys, color=BLUE, alpha=0.06, zorder=1)

    last_x, last_y, last_d = pts[-1]
    hi_pt = max(pts, key=lambda p: p[1])
    lo_pt = min(pts, key=lambda p: p[1])

    last_below = len(ys) >= 2 and last_y < ys[-2]
    _annotate_point(
        ax, last_x, last_y, f"最新 {last_y:.1f}x（{last_d}）", BLUE,
        ha="right", va="top" if last_below else "bottom", dx=4, dy=-10 if last_below else 9,
    )
    if abs(hi_pt[0] - last_x) > (xs[-1] - xs[0]) * 0.08 or abs(hi_pt[1] - last_y) > (hi - lo) * 0.12:
        hi_ha = "left" if hi_pt[0] < xs[0] + (xs[-1] - xs[0]) * 0.2 else ("right" if hi_pt[0] > xs[-1] - (xs[-1] - xs[0]) * 0.2 else "center")
        _annotate_point(ax, hi_pt[0], hi_pt[1], f"高點 {hi_pt[1]:.1f}x（{hi_pt[2][:4]}）", RED, ha=hi_ha, va="bottom", dy=8)
    if abs(lo_pt[0] - last_x) > (xs[-1] - xs[0]) * 0.08 or abs(lo_pt[1] - last_y) > (hi - lo) * 0.12:
        lo_ha = "left" if lo_pt[0] < xs[0] + (xs[-1] - xs[0]) * 0.2 else ("right" if lo_pt[0] > xs[-1] - (xs[-1] - xs[0]) * 0.2 else "center")
        _annotate_point(ax, lo_pt[0], lo_pt[1], f"低點 {lo_pt[1]:.1f}x（{lo_pt[2][:4]}）", TEAL, ha=lo_ha, va="top", dy=-10)

    fig.text(0.035, 0.955, title, fontsize=14, fontweight="bold", color=INK, va="top")
    fig.text(0.035, 0.885, subtitle, fontsize=9.8, color=INK, va="top")
    fig.text(0.035, 0.828, "縱軸：席勒本益比（CAPE，倍）", fontsize=8.8, color=INK2, va="top")
    fig.text(0.035, 0.03, f"資料來源：{source}｜區間：{st['start']} ～ {st['end']}（約 {st['span_years']:.1f} 年）",
             fontsize=7.8, color=INK2, va="bottom")

    tmp = out_path.with_suffix(".tmp.png")
    fig.savefig(tmp, facecolor="white")
    plt.close(fig)
    tmp.replace(out_path)
    return st


def draw_reit_3panel(
    data: dict,
    market_title: str,
    out_path: Path,
) -> dict:
    pb_pts = data["pb"]
    dy_pts = data["dy"]
    ratio_pts = data["ratio"]
    ratio_valid = [p for p in ratio_pts if not math.isnan(p[1])]

    st_pb = calc_series_stats(pb_pts)
    st_dy = calc_series_stats(dy_pts)
    st_ratio = calc_series_stats(ratio_valid)

    all_xs = [p[0] for p in pb_pts] + [p[0] for p in dy_pts] + [p[0] for p in ratio_valid]
    x_min, x_max = min(all_xs), max(all_xs)
    xticks = _nice_xticks(x_min, x_max)

    fig = plt.figure(figsize=(6.6, 8.9), dpi=300, facecolor="white")
    panels = [
        (pb_pts, st_pb, data["pb_short"], "x", BLUE, 0.655),
        (dy_pts, st_dy, "股利／分配殖利率（%）", "%", TEAL, 0.375),
        (ratio_pts, st_ratio, f"殖利率 ÷ {data['rate_short']}（倍）", "x", AMBER, 0.095),
    ]

    for idx, (pts, st, ylabel, unit, color, bottom) in enumerate(panels):
        ax = fig.add_axes([0.10, bottom, 0.86, 0.212])
        valid = [p for p in pts if not math.isnan(p[1])]
        xs = [p[0] for p in pts]
        ys = [p[1] for p in pts]
        v_ys = [p[1] for p in valid]
        lo, hi = min(v_ys), max(v_ys)
        span_y = max(hi - lo, hi * 0.25 if hi > 0 else 1.0)
        y_bot = max(0.0, lo - span_y * 0.30) if lo > span_y * 0.35 else (lo - span_y * 0.28)
        y_top = hi + span_y * 0.28
        ax.set_ylim(y_bot, y_top)
        ax.set_xlim(x_min - 0.35, x_max + 0.55)
        ax.grid(axis="y", color=GRID, lw=0.7)
        ax.set_axisbelow(True)
        for side in ("top", "right", "left"):
            ax.spines[side].set_visible(False)
        ax.spines["bottom"].set_color(BASE)
        ax.tick_params(length=0, labelsize=9.0, colors=INK2, pad=4)
        ax.locator_params(axis="y", nbins=5)
        ax.set_xticks(xticks)
        ax.xaxis.set_major_formatter(lambda v, _p: f"{v:.0f}")

        if idx == 0 and y_bot < 1.0 < y_top:
            ax.axhline(1.0, color=BASE, lw=0.9, ls=":", zorder=1)
        med = st["median"]
        ax.axhline(med, color=INK2, lw=1.0, ls=(0, (4, 3)), alpha=0.8, zorder=2)

        if idx == 2 and data.get("masked_spans"):
            for s0, s1 in data["masked_spans"]:
                ax.axvspan(s0, s1, color=SHADE, zorder=0)
                if s1 - s0 >= 1.5:
                    ax.text(
                        (s0 + s1) / 2, (y_bot + y_top) * 0.52,
                        "負／近零利率\n(≤0.25%) 略過",
                        fontsize=7.8, color=INK2, ha="center", va="center",
                        bbox=dict(boxstyle="round,pad=0.25", fc="white", ec=BASE, lw=0.6, alpha=0.92),
                    )

        ax.plot(xs, ys, color=color, lw=1.9, solid_capstyle="round", solid_joinstyle="round", zorder=4)
        ax.fill_between(
            xs, y_bot, [y if not math.isnan(y) else y_bot for y in ys],
            where=[not math.isnan(y) for y in ys], color=color, alpha=0.06, zorder=1,
        )

        fmt_u = (lambda v: f"{v:.2f}%") if unit == "%" else (lambda v: f"{v:.2f}x")
        ax.set_title(
            f"{ylabel}｜最新 {fmt_u(st['latest'])}（{st['end']}）｜中位 {fmt_u(med)}",
            loc="left", fontsize=9.1, fontweight="bold", color=INK, pad=6,
        )

        last_pt = valid[-1]
        hi_pt = max(valid, key=lambda p: p[1])
        lo_pt = min(valid, key=lambda p: p[1])
        _annotate_point(ax, last_pt[0], last_pt[1], f"{fmt_u(last_pt[1])}", color, ha="right", va="bottom", dx=4, dy=7)
        if abs(hi_pt[0] - last_pt[0]) > (x_max - x_min) * 0.08:
            hi_ha = "left" if hi_pt[0] < x_min + (x_max - x_min) * 0.16 else ("right" if hi_pt[0] > x_max - (x_max - x_min) * 0.16 else "center")
            _annotate_point(ax, hi_pt[0], hi_pt[1], f"高 {fmt_u(hi_pt[1])}({hi_pt[2][:4]})", RED, ha=hi_ha, va="bottom", dy=6)
        if abs(lo_pt[0] - last_pt[0]) > (x_max - x_min) * 0.08:
            lo_ha = "left" if lo_pt[0] < x_min + (x_max - x_min) * 0.16 else ("right" if lo_pt[0] > x_max - (x_max - x_min) * 0.16 else "center")
            near_bottom = (lo_pt[1] - y_bot) < (y_top - y_bot) * 0.18
            _annotate_point(
                ax, lo_pt[0], lo_pt[1], f"低 {fmt_u(lo_pt[1])}({lo_pt[2][:4]})", INK2,
                ha=lo_ha, va="bottom" if near_bottom else "top", dy=7 if near_bottom else -8,
            )

    fig.text(0.035, 0.975, market_title, fontsize=14.2, fontweight="bold", color=INK, va="top")
    pb_tag = "P/NAV" if "P/NAV" in data["pb_short"] else "P/B"
    fig.text(
        0.035, 0.935,
        f"最新 {pb_tag} {st_pb['latest']:.2f}x（中位 {st_pb['median']:.2f}x）｜殖利率 {st_dy['latest']:.2f}%（中位 {st_dy['median']:.2f}%）｜殖利率÷公債 {st_ratio['latest']:.2f}x（中位 {st_ratio['median']:.2f}x）",
        fontsize=9.1, color=INK, va="top",
    )
    fig.text(
        0.035, 0.016,
        f"資料來源：{data['source']}\n涵蓋區間：{pb_tag} {st_pb['start']}～{st_pb['end']}｜殖利率與利率比值 {st_dy['start']}～{st_dy['end']}",
        fontsize=7.6, color=INK2, va="bottom", linespacing=1.45,
    )

    tmp = out_path.with_suffix(".tmp.png")
    fig.savefig(tmp, facecolor="white")
    plt.close(fig)
    tmp.replace(out_path)
    return {"pb": st_pb, "dy": st_dy, "ratio": st_ratio}


def draw_real_house_chart(
    pts: list[tuple[float, float, str]],
    country_zh: str,
    source: str,
    out_path: Path,
    *,
    break_info: tuple[float, str] | None = None,
) -> dict:
    st = calc_series_stats(pts)
    xs = [p[0] for p in pts]
    ys = [p[1] for p in pts]
    first_v, last_v = ys[0], ys[-1]
    hi_pt = max(pts, key=lambda p: p[1])
    total_chg = (last_v / first_v - 1.0) * 100.0
    from_hi = (last_v / hi_pt[1] - 1.0) * 100.0
    yoy = (ys[-1] / ys[-5] - 1.0) * 100.0 if len(ys) >= 5 else None

    def sgn(x: float) -> str:
        r = round(x)
        return "持平" if r == 0 else (f"漲 {r}%" if r > 0 else f"跌 {-r}%")

    span_txt = f"{st['span_years']:.0f} 年"
    hi_txt = (
        f"位於近 {span_txt}高點" if hi_pt[2] == pts[-1][2]
        else (f"接近近 {span_txt}高點（{hi_pt[2][:4]}）" if round(from_hi) == 0
              else f"比近 {span_txt}高點（{hi_pt[2][:4]}）低 {-from_hi:.0f}%")
    )
    sub_parts = [f"比 {span_txt}前{sgn(total_chg)}", hi_txt]
    if yoy is not None:
        sub_parts.append(f"比一年前{sgn(yoy)}")

    fig = plt.figure(figsize=(6.0, 4.4), dpi=300, facecolor="white")
    ax = fig.add_axes([0.11, 0.16, 0.83, 0.61])

    lo, hi = min(ys + [100.0]), max(ys + [100.0])
    pad = max((hi - lo) * 0.18, 8.0)
    y_bot = max(0, lo - pad)
    ax.set_ylim(y_bot, hi + pad)
    ax.set_xlim(xs[0] - 0.3, xs[-1] + 0.45)
    ax.grid(axis="y", color=GRID, lw=0.7)
    ax.set_axisbelow(True)
    ax.axhline(100.0, color=BASE, lw=1.0, zorder=2)
    for side in ("top", "right", "left"):
        ax.spines[side].set_visible(False)
    ax.spines["bottom"].set_color(BASE)
    ax.tick_params(length=0, labelsize=9.5, colors=INK2, pad=5)
    ax.locator_params(axis="y", nbins=6)
    ax.set_xticks(_nice_xticks(xs[0], xs[-1]))
    ax.xaxis.set_major_formatter(lambda v, _p: f"{v:.0f}")

    ax.plot(xs, ys, color=BLUE, lw=2.1, solid_capstyle="round", solid_joinstyle="round", zorder=4)
    ax.fill_between(xs, y_bot, ys, color=BLUE, alpha=0.06, zorder=1)

    if break_info and xs[0] < break_info[0] < xs[-1]:
        bx, btxt = break_info
        ax.axvline(bx, color=BASE, lw=0.9, ls=(0, (3, 3)), zorder=2)
        ax.annotate(
            btxt, (bx, 0.025), xycoords=("data", "axes fraction"),
            xytext=(4, 0), textcoords="offset points",
            ha="left", va="bottom", fontsize=8.5, color=INK2,
            path_effects=[withStroke(linewidth=2.5, foreground="white")],
        )

    near_hi_x = abs(hi_pt[0] - xs[-1]) < (xs[-1] - xs[0]) * 0.18
    last_below = (len(ys) >= 4 and ys[-1] <= ys[-4]) or (near_hi_x and ys[-1] < hi_pt[1])
    _annotate_point(
        ax, xs[-1], ys[-1], f"最新 {ys[-1]:.1f}（{pts[-1][2]}）", BLUE,
        ha="right", va="top" if last_below else "bottom", dx=4, dy=-12 if last_below else 9,
    )
    if abs(from_hi) >= 1.5:
        hi_ha = "left" if hi_pt[0] < xs[0] + (xs[-1] - xs[0]) * 0.2 else ("right" if hi_pt[0] > xs[-1] - (xs[-1] - xs[0]) * 0.2 else "center")
        _annotate_point(ax, hi_pt[0], hi_pt[1], f"最高 {hi_pt[1]:.1f}（{hi_pt[2][:4]}）", RED, ha=hi_ha, va="bottom", dy=8)

    fig.text(0.035, 0.955, f"{country_zh}實質房價指數走勢（已扣通膨）", fontsize=14, fontweight="bold", color=INK, va="top")
    fig.text(0.035, 0.885, "｜".join(sub_parts), fontsize=9.8, color=INK, va="top")
    fig.text(0.035, 0.828, "縱軸：實質房價指數（2010 年平均＝100，已排除物價上漲）", fontsize=8.8, color=INK2, va="top")
    fig.text(0.035, 0.03, f"資料來源：{source}｜區間：{st['start']} ～ {st['end']}（約 {st['span_years']:.1f} 年）",
             fontsize=7.7, color=INK2, va="bottom")

    tmp = out_path.with_suffix(".tmp.png")
    fig.savefig(tmp, facecolor="white")
    plt.close(fig)
    tmp.replace(out_path)
    st["total_chg_pct"] = round(total_chg, 1)
    st["from_hi_pct"] = round(from_hi, 1)
    st["yoy_pct"] = round(yoy, 1) if yoy is not None else None
    return st


# ───────────────────────── 5. 自測與結果檔驗收 ─────────────────────────
def _cape_subtitle(st: dict) -> str:
    rel = "高於" if st["latest"] >= st["median"] else "低於"
    span = round(st["span_years"])
    return f"最新 {st['latest']:.1f} 倍｜{rel}近 {span} 年中位數 {st['median']:.1f} 倍（第 {st['percentile']:.0f} 百分位）"


def selftest() -> int:
    s = [(2000.5, 10.0, "2000-06"), (2010.5, 20.0, "2010-06"), (2020.5, 30.0, "2020-06")]
    st = calc_series_stats(s)
    assert st["median"] == 20.0 and st["high"] == 30.0 and st["low"] == 10.0
    assert "高於" in _cape_subtitle(st)
    assert "低於" in _cape_subtitle({**st, "latest": 15.0})
    assert _parse_siblis_period("Nov 2026") == (2026, 11)
    assert _parse_siblis_period("2006 Dec") == (2006, 12)
    assert len(clip_years([(1990.5, 1.0, "1990"), (2000.5, 2.0, "2000"), (2025.5, 3.0, "2025")], 30)) == 2
    assert _extract_10y_val({"ind_pricing_10y**": 3.39}) == 3.39
    assert MATERIAL_DIR.name == "material" and CHART_DIR.name == "IndexChart"
    assert SINYI_CSV.parent == MATERIAL_DIR and STATS_JSON.parent == MATERIAL_DIR and RESULT_MD.parent == CHART_DIR
    assert SINYI_CSV.exists(), f"缺少 {SINYI_CSV}"
    pb_check = ((1.0 - 0.3475) / 0.3475) * (0.4848 / 0.4486)
    assert 2.0 < pb_check < 2.1
    log("selftest: OK (10/10)")
    return 0


def verify_result() -> int:
    if not RESULT_MD.exists():
        log(f"FAIL: 找不到 {RESULT_MD}")
        return 1
    md = RESULT_MD.read_text(encoding="utf-8")
    lines = md.splitlines()
    size_bytes = len(md.encode("utf-8"))
    fails: list[str] = []

    if len(lines) > MAX_RESULT_LINES:
        fails.append(f"IndexChartResult.md {len(lines)} 行超過上限 {MAX_RESULT_LINES}")
    if size_bytes > MAX_RESULT_BYTES:
        fails.append(f"IndexChartResult.md {size_bytes} bytes 超過上限 {MAX_RESULT_BYTES}")

    # 驗證目錄精簡規則：IndexChart/ 只保留 IndexChart.md、IndexChartResult.md、13 張 PNG 與 material/
    for entry in sorted(CHART_DIR.iterdir()):
        if entry.name.startswith("."):
            continue
        if entry.is_dir():
            if entry.name != "material":
                fails.append(f"IndexChart/ 不應有額外子資料夾：{entry.name}/（請移至 IndexChart/material/）")
        elif entry.name not in ALLOWED_ROOT_FILES:
            fails.append(f"IndexChart/ 不應放非圖表／非報告檔案：{entry.name}（請移至 IndexChart/material/）")

    table_lines = [i + 1 for i, l in enumerate(lines) if l.lstrip().startswith("|") or "<table" in l.lower()]
    if table_lines:
        fails.append(f"含禁用表格列：{table_lines[:5]}")

    imgs = re.findall(r"!\[[^\]]*\]\(([^)]+)\)", md)
    if len(imgs) != 13 or set(imgs) != EXPECTED_PNGS:
        missing = sorted(EXPECTED_PNGS - set(imgs))
        extra = sorted(set(imgs) - EXPECTED_PNGS)
        fails.append(f"應嵌入指定 13 張 PNG（實得 {len(imgs)} 張，缺 {missing}，多 {extra}）")
    for img in imgs:
        p = RESULT_MD.parent / img
        if not p.exists() or p.stat().st_size < 20_000:
            fails.append(f"圖檔不存在或過小：{p}")

    # 驗證「全部圖片放最上面、人看判讀居中、AI 資料全收最底」
    sec2 = re.search(r"^##\s+二、", md, re.M)
    ai_sec = re.search(r"^##\s+.*🤖\s*給\s*AI\s*看", md, re.M)
    if not sec2:
        fails.append("缺少「## 二、」人看文字判讀章節")
    if not ai_sec:
        fails.append("缺少底部「🤖 給 AI 看」章節")
    if sec2:
        imgs_before_sec2 = re.findall(r"!\[[^\]]*\]\(([^)]+)\)", md[:sec2.start()])
        if len(imgs_before_sec2) != 13:
            fails.append(f"全部 13 張 PNG 必須放在最上方第一章（目前在「## 二、」之前僅有 {len(imgs_before_sec2)} 張）")
    if ai_sec and re.search(r"!\[[^\]]*\]\(", md[ai_sec.start():]):
        fails.append("AI 區不應放圖表（圖表必須全數置頂）")

    links = re.findall(r"\[[^\]]+\]\(#(ai-\d+)\)", md)
    anchors = re.findall(r'<a id="(ai-\d+)"></a>', md)
    if sorted(links) != sorted(anchors) or len(links) != len(set(links)) or not anchors:
        fails.append(f"AI 連結與錨點不符：links={links}, anchors={anchors}")

    stale_paths = [
        p for p in ("IndexChart/generate_charts.py", "IndexChart/summary_stats.json", "IndexChart/tw_house_price_sinyi.csv")
        if p in md
    ]
    if stale_paths:
        fails.append(f"含舊路徑（應改為 IndexChart/material/...）：{stale_paths}")

    ta_terms = ["均線", "RSI", "KD", "MACD", "布林", "支撐位", "壓力位", "K 線", "K線", "頭肩", "W 底", "爆量", "量縮", "52 週", "52週"]
    hits = [t for t in ta_terms if t in md]
    if hits:
        fails.append(f"含禁用技術分析詞彙：{hits}")

    if "30 秒跨市場總覽" in md:
        fails.append("不應包含重複摘要區塊「30 秒跨市場總覽」")

    if fails:
        for f in fails:
            log(f"FAIL: {f}")
        return 1
    log(f"verify-result: OK ({len(lines)} 行, {size_bytes} bytes, {len(imgs)} 張 PNG 皆在第一章置頂, 目錄精簡通過, {len(anchors)} 個 AI 錨點, 0 表格, 0 技術分析)")
    return 0


def _run_step(name: str, fn, errors: list[str], strict: bool):
    try:
        return fn()
    except Exception as e:
        msg = f"{name}: {type(e).__name__}: {e}"
        log(f"⚠️ {msg}（保留舊圖繼續）")
        errors.append(msg)
        if strict:
            raise
        return None


def main() -> int:
    ap = argparse.ArgumentParser(description="產生 IndexChart/IndexChartResult.md 的 13 張總經與估值走勢圖")
    ap.add_argument("--only", choices=["all", "cape", "reit", "house"], default="all")
    ap.add_argument("--strict", action="store_true", help="任一來源失敗即中止並回傳錯誤碼")
    ap.add_argument("--selftest", action="store_true")
    ap.add_argument("--verify-result", action="store_true")
    args = ap.parse_args()
    if args.selftest:
        return selftest()
    if args.verify_result:
        return verify_result()

    init_mpl()
    summary: dict = {}
    if STATS_JSON.exists():
        try:
            summary = json.loads(STATS_JSON.read_text(encoding="utf-8"))
        except Exception:
            summary = {}
    summary["generated_at_utc8"] = dt.datetime.now(TZ8).strftime("%Y/%m/%d %H:%M:%S (UTC+8)")
    errors: list[str] = []

    cpi_tw = None
    if args.only in ("all", "cape", "house"):
        log("抓取台灣主計總處 CPI（cpiidx.xls）...")
        cpi_tw = _run_step("dgbas_cpi", load_dgbas_cpi, errors, args.strict)

    if args.only in ("all", "cape"):
        summary.setdefault("cape", {})

        def _cape_us():
            pts, src = load_cape_us()
            st = calc_series_stats(pts)
            return draw_cape_chart(
                pts, "美國標普 500 席勒本益比（US CAPE）",
                _cape_subtitle(st), src, CHART_DIR / "cape_us.png",
            )

        log("1/5 產製美股 CAPE（cape_us.png）...")
        res = _run_step("cape_us", _cape_us, errors, args.strict)
        if res:
            summary["cape"]["us"] = res

        if cpi_tw is not None:
            def _cape_tw():
                pts, src = load_cape_tw(cpi_tw)
                st = calc_series_stats(pts)
                return draw_cape_chart(
                    pts, "台灣加權指數席勒本益比（Taiwan CAPE）",
                    _cape_subtitle(st), src, CHART_DIR / "cape_tw.png",
                )

            log("2/5 產製台股 CAPE（cape_tw.png）...")
            res = _run_step("cape_tw", _cape_tw, errors, args.strict)
            if res:
                summary["cape"]["tw"] = res

        log("3/5 & 4/5 產製日股、陸股 CAPE（cape_jp.png、cape_cn.png）...")
        sib = _run_step("cape_siblis_jp_cn", load_cape_siblis_countries, errors, args.strict)
        if sib:
            for code, title_zh in (("jp", "日本股市席勒本益比（Japan CAPE）"), ("cn", "中國大陸股市席勒本益比（China CAPE）")):
                pts = sib[code]
                st = calc_series_stats(pts)
                summary["cape"][code] = draw_cape_chart(
                    pts, title_zh, _cape_subtitle(st),
                    "Siblis Research（cape-ratios-by-country）", CHART_DIR / f"cape_{code}.png", is_annual=True,
                )

        def _cape_hk():
            pts, src = load_cape_hk()
            st = calc_series_stats(pts)
            return draw_cape_chart(
                pts, "香港恒生指數席勒本益比（Hong Kong CAPE）",
                _cape_subtitle(st), src, CHART_DIR / "cape_hk.png", is_annual=True,
            )

        log("5/5 產製港股 CAPE（cape_hk.png）...")
        res = _run_step("cape_hk", _cape_hk, errors, args.strict)
        if res:
            summary["cape"]["hk"] = res

    if args.only in ("all", "reit"):
        summary.setdefault("reit", {})
        for code, loader, title in (
            ("us", load_reit_us, "美國權益型 REIT：P/B、殖利率與公債利率比值"),
            ("jp", load_reit_jp, "日本 J-REIT：P/NAV、殖利率與公債利率比值"),
            ("hk", load_reit_hk, "香港 REIT 籃子：P/B、殖利率與公債利率比值"),
        ):
            log(f"產製 REIT 三合一圖（reit_{code}.png）...")
            res = _run_step(
                f"reit_{code}",
                lambda l=loader, t=title, c=code: draw_reit_3panel(l(), t, CHART_DIR / f"reit_{c}.png"),
                errors, args.strict,
            )
            if res:
                summary["reit"][code] = res

    if args.only in ("all", "house"):
        summary.setdefault("house", {})
        bis_specs = [
            ("hk", "HK", "香港", None),
            ("jp", "JP", "日本", (2008.25, "← 2008 Q2 前為住宅地價")),
            ("us", "US", "美國", None),
            ("cn", "CN", "中國", (2016.0, "2016 Q1 後改看二手房 →")),
        ]

        def _run_bis_house(bis_cc: str, zh: str, code: str, brk):
            pts, src = load_bis_real_house(bis_cc)
            return draw_real_house_chart(pts, zh, src, CHART_DIR / f"real_house_price_{code}.png", break_info=brk)

        for code, bis_cc, zh, brk in bis_specs:
            log(f"產製{zh}實質房價指數（real_house_price_{code}.png）...")
            res = _run_step(
                f"house_{code}",
                lambda cc=bis_cc, z=zh, c=code, b=brk: _run_bis_house(cc, z, c, b),
                errors, args.strict,
            )
            if res:
                summary["house"][code] = res

        if cpi_tw is not None:
            def _run_tw_house():
                pts, src = load_tw_real_house(cpi_tw)
                return draw_real_house_chart(pts, "台灣", src, CHART_DIR / "real_house_price_tw.png")

            log("產製台灣實質房價指數（real_house_price_tw.png）...")
            res = _run_step("house_tw", _run_tw_house, errors, args.strict)
            if res:
                summary["house"]["tw"] = res

    summary["errors"] = errors
    STATS_JSON.write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    log(f"完成！統計摘要已寫入 {STATS_JSON}（錯誤數：{len(errors)}）")
    return 0


if __name__ == "__main__":
    sys.exit(main())
