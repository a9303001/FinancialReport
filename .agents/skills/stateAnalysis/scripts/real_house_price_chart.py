#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""畫「扣掉物價上漲後」的房價指數長期走勢圖，輸出 {cc}_state/RealHousePrice.png（給人看的）。

縱軸是指數水準（不是年增率），橫軸是時間（預設近 20 年）；一國一格，hk 分香港、中國兩格。

資料來源依序嘗試，成功就停：
  1. FRED 現成的實質住宅價格指數 Q{國碼}R628BIS（免金鑰）
  2. FRED 的資料來源 BIS 整包檔 WS_SPP（同一序列 Q.{國碼}.R.628）
  3. 自己算：名目房價指數 ÷ 消費者物價指數（CPI），兩個 CSV 由呼叫者準備（台灣不在 BIS 名單，只能走這條）
三層都失敗就結束碼 1，不動舊圖。

用法：
  python3 real_house_price_chart.py --cc jp
  python3 real_house_price_chart.py --cc tw --nominal-csv <SCRATCH>/hpi.csv --cpi-csv <SCRATCH>/cpi.csv \\
      --source-name "內政部住宅價格指數 ÷ 主計總處 CPI"
  python3 real_house_price_chart.py --selftest
CSV 兩欄：日期（西元 YYYY-MM-DD、YYYY-MM 或 YYYY-Q1）,數值；可有標題列；月資料會先平均成季，
最後一季不滿 3 個月就不算，因為房價與 CPI 的月數不同會算錯；算完至少要 8 季。
hk 有兩格，用 CSV 時加 --area HK 或 --area CN 指定補哪一格，另一格照常抓。
需要 matplotlib（pip install matplotlib）與中文字型（Linux：apt-get install -y fonts-noto-cjk）。
"""
from __future__ import annotations

import argparse
import csv
import datetime as dt
import io
import re
import sys
import tempfile
import time
import urllib.error
import urllib.request
import zipfile
from pathlib import Path

TZ8 = dt.timezone(dt.timedelta(hours=8))
REPO = Path(__file__).resolve().parents[4]
OUT_NAME = "RealHousePrice.png"  # 改名要同步 state_analysis_tools.py 的 CHART_FILE 與 collectState 的 PROTECTED
FRED_URL = "https://fred.stlouisfed.org/graph/fredgraph.csv?id={sid}"
BIS_URL = "https://data.bis.org/static/bulk/WS_SPP_csv_flat.zip"
MIN_QUARTERS = 8  # 少於這個季數就不畫，不然會用殘缺資料蓋掉舊圖
STALE_MONTHS = 10  # BIS 約落後 2 季；超過這個月數就警告

PANELS = {"hk": ["HK", "CN"], "uk": ["GB"]}  # 其他國家＝cc 大寫一格
NAMES = {"JP": "日本", "HK": "香港", "CN": "中國", "TW": "台灣", "US": "美國", "SG": "新加坡",
         "KR": "韓國", "GB": "英國", "AU": "澳洲", "DE": "德國"}
# 官方換口徑的時間點（BIS《Selected residential property prices – data documentation》）：(新口徑第一季, 圖上文字)
BREAKS = {"JP": ((2008, 2), "這之前是住宅地價"), "CN": ((2016, 1), "這之後改看二手房")}

# dataviz 預設配色（白底）
BLUE, INK, INK2, GRID, BASE = "#257de0", "#191919", "#666666", "#e6e6e6", "#9c9c9c"
FONTS = ["Noto Sans CJK TC", "Noto Sans TC", "Microsoft JhengHei", "PingFang TC", "Heiti TC",
         "Noto Sans CJK JP", "Noto Sans CJK SC", "Microsoft YaHei", "WenQuanYi Zen Hei"]


def out(msg: str = "") -> None:
    sys.stdout.buffer.write((msg + "\n").encode("utf-8", "replace"))
    sys.stdout.flush()


# ───────────────────────── 季度與解析 ─────────────────────────
def parse_quarter(s: str):
    """'2026-04-01'、'2026-04'、'2026-Q2' → (2026, 2)；不是日期回 None。"""
    s = s.strip()
    m = re.fullmatch(r"(\d{4})[-/ ]?Q([1-4])", s, re.I)
    if m:
        return int(m.group(1)), int(m.group(2))
    m = re.match(r"^(\d{4})[-/.](\d{1,2})(?:\D|$)", s)
    if m and 1 <= int(m.group(2)) <= 12:
        return int(m.group(1)), (int(m.group(2)) + 2) // 3
    return None


def to_num(s: str):
    try:
        v = float(s.replace(",", ""))
    except ValueError:
        return None
    return v if v > 0 else None  # FRED 缺值是 "." 或空白；指數不會 ≤ 0


def quarterly(text: str) -> dict:
    """兩欄 CSV → {(年, 季): 平均值}；標題列與缺值略過；月資料的最後一季不滿 3 個月就拿掉。"""
    acc: dict = {}
    for row in csv.reader(io.StringIO(text.lstrip("\ufeff"))):
        if len(row) < 2:
            continue
        q, v = parse_quarter(row[0]), to_num(row[1])
        if q and v is not None:
            acc.setdefault(q, []).append(v)
    if acc and max(map(len, acc.values())) >= 3 and len(acc[max(acc)]) < 3:
        del acc[max(acc)]
    return {q: sum(v) / len(v) for q, v in sorted(acc.items())}


def pos(q) -> float:
    """季度 → 橫軸位置（季中）。"""
    return q[0] + (q[1] - 0.5) / 4


def q_text(q) -> str:
    return f"{q[0]} 年第 {q[1]} 季"


def real_index(nominal: dict, cpi: dict):
    """名目 ÷ CPI；2010 年四季都有就設 2010 年平均＝100，否則第一季＝100。回傳 (序列, 基期文字)。"""
    raw = {q: nominal[q] / cpi[q] for q in sorted(nominal) if q in cpi}
    if not raw:
        raise ValueError("名目房價與 CPI 沒有重疊的季度")
    y2010 = [raw[(2010, k)] for k in range(1, 5) if (2010, k) in raw]
    first = next(iter(raw))
    base, label = (sum(y2010) / 4, "2010 年平均＝100") if len(y2010) == 4 else (raw[first], f"{q_text(first)}＝100")
    return {q: v / base * 100 for q, v in raw.items()}, label


def read_csv(path: str) -> dict:
    """讀呼叫者準備的 CSV；讀不到、編碼或日期格式不對時丟 ValueError，訊息直接給人看。"""
    try:
        text = Path(path).read_text(encoding="utf-8-sig")
    except OSError as e:
        raise ValueError(f"讀不到 CSV：{path}（{e.strerror}）") from e
    except UnicodeDecodeError as e:
        raise ValueError(f"CSV 不是 UTF-8，請先轉存：{path}") from e
    data = quarterly(text)
    if not data:
        raise ValueError(f"CSV 沒有可用資料：{path}（第 1 欄要西元日期，例：2026-04、2026-Q2；民國年要先加 1911）")
    return data


# ───────────────────────── 抓資料 ─────────────────────────
def fetch(url: str) -> bytes:
    err = None
    for wait in (0, 2, 4):
        time.sleep(wait)
        try:
            # 不要改 User-Agent：FRED 會卡住假的瀏覽器字串，Python 預設值才正常
            with urllib.request.urlopen(url, timeout=30) as r:
                return r.read()
        except urllib.error.HTTPError as e:
            if e.code == 404:  # 沒有這個序列，重試也沒用
                raise
            err = e
        except OSError as e:
            err = e
    raise err


def from_fred(area: str) -> dict:
    return quarterly(fetch(FRED_URL.format(sid=f"Q{area}R628BIS")).decode("utf-8", "replace"))


def from_bis(area: str) -> dict:
    with zipfile.ZipFile(io.BytesIO(fetch(BIS_URL))) as z, z.open(z.namelist()[0]) as f:
        rd = csv.DictReader(io.TextIOWrapper(f, "utf-8-sig"))
        col = {c.split(":")[0]: c for c in rd.fieldnames or []}
        got = {}
        for r in rd:
            code = [r[col[k]].split(":")[0] for k in ("FREQ", "REF_AREA", "VALUE", "UNIT_MEASURE")]
            if code == ["Q", area, "R", "628"]:
                q, v = parse_quarter(r[col["TIME_PERIOD"]]), to_num(r[col["OBS_VALUE"]])
                if q and v is not None:
                    got[q] = v
    return dict(sorted(got.items()))


def load(area: str, a) -> dict:
    """回傳 {area, data, base, source}；三層都失敗就結束。"""
    if a.nominal_csv and (a.area or a.areas[0]) == area:
        try:
            data, base = real_index(read_csv(a.nominal_csv), read_csv(a.cpi_csv))
            if len(data) < MIN_QUARTERS:
                raise ValueError(f"名目房價與 CPI 重疊只有 {len(data)} 季，至少要 {MIN_QUARTERS} 季")
        except ValueError as e:
            sys.exit(f"[錯誤] {area}：{e}（舊圖沒有動）")
        return {"area": area, "data": data, "base": base, "source": f"{a.source_name}（自行計算）"}
    for name, fn, src in (("FRED", from_fred, f"國際清算銀行（BIS），取自 FRED：Q{area}R628BIS"),
                          ("BIS", from_bis, f"國際清算銀行（BIS）：Q.{area}.R.628")):
        try:
            data = fn(area)
            if len(data) >= MIN_QUARTERS:
                return {"area": area, "data": data, "base": "2010 年平均＝100", "source": src}
            out(f"- ⚠️ {area}：{name} 沒有可用資料，改試下一層")
        except Exception as e:  # noqa: BLE001 — 任何一層失敗都要往下一層走
            out(f"- ⚠️ {area}：{name} 失敗（{type(e).__name__}: {e}），改試下一層")
    sys.exit(f"[錯誤] {area}：FRED 與 BIS 都拿不到。請自己抓名目房價指數與 CPI 存成 CSV，"
             f"再加 --area {area} --nominal-csv … --cpi-csv … --source-name … 重跑（舊圖沒有動）")


# ───────────────────────── 摘要 ─────────────────────────
def window(data: dict, years: int) -> dict:
    last = max(data)
    return {q: v for q, v in data.items() if q >= (last[0] - years, last[1])}


def signed(x: float) -> str:
    r = round(x)
    return "差不多" if r == 0 else f"漲 {r}%" if r > 0 else f"跌 {-r}%"


def stats(data: dict) -> dict:
    qs = list(data)
    first, last, hi = qs[0], qs[-1], max(qs, key=lambda q: data[q])
    ago = (last[0] - 1, last[1])
    chg = lambda q: (data[last] / data[q] - 1) * 100  # noqa: E731
    return {"first": first, "last": last, "hi": hi, "span": last[0] - first[0] + (last[1] - first[1]) / 4,
            "total": chg(first), "from_hi": chg(hi), "yoy": chg(ago) if ago in data else None}


def sentence(s: dict) -> list[str]:
    """圖上與報告共用的白話摘要。"""
    span = f"{s['span']:.0f} 年"
    # 寫「近 X 年高點」不寫「最高點」：更早以前可能更高（例：日本 1990 年代初）
    hi = f"正在近 {span}高點" if s["hi"] == s["last"] else (
        f"和近 {span}高點（{s['hi'][0]} 年）差不多" if round(s["from_hi"]) == 0
        else f"比近 {span}高點（{s['hi'][0]} 年）低 {-s['from_hi']:.0f}%")
    parts = [f"比 {span}前{signed(s['total'])}", hi]
    if s["yoy"] is not None:
        parts.append(f"比一年前{signed(s['yoy'])}")
    return parts


# ───────────────────────── 畫圖 ─────────────────────────
def pick_font(path):
    from matplotlib import font_manager as fm
    if path:
        if not Path(path).is_file():
            sys.exit(f"[錯誤] 找不到字型檔：{path}（舊圖沒有動）")
        fm.fontManager.addfont(path)
        return fm.FontProperties(fname=path).get_name()
    have = {f.name for f in fm.fontManager.ttflist}
    name = next((f for f in FONTS if f in have), None)
    if not name:
        sys.exit("[錯誤] 找不到中文字型，圖上的字會變方框。Linux 跑 `apt-get install -y fonts-noto-cjk` 後"
                 "刪掉 ~/.cache/matplotlib 再重跑，或用 --font <字型檔>（舊圖沒有動）")
    return name


def draw(panels: list[dict], path: Path, font) -> None:
    try:
        import matplotlib
    except ImportError:
        sys.exit("[錯誤] 缺 matplotlib：pip install matplotlib（雲端加 --break-system-packages）")
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patheffects import withStroke
    plt.rcParams.update({"font.family": pick_font(font), "axes.unicode_minus": False})
    n = len(panels)
    # 寬 5.4 吋 × 300 dpi＝1620 px；字級以手機直式（寬約 390 pt）看得清楚為準。高度用吋配置，一格或兩格版面才一致
    ph, foot, top = 4.3, 0.05 + 0.2 * n, 0.15
    h = ph * n + foot + top
    fig = plt.figure(figsize=(5.4, h), dpi=300, facecolor="white")
    for i, p in enumerate(panels):
        d, s = p["data"], p["stats"]
        y0 = h - top - ph * (i + 1)
        ax = fig.add_axes([0.115, (y0 + 0.45) / h, 0.79, 2.75 / h])
        xs, ys = [pos(q) for q in d], list(d.values())
        lo, hi = min(ys + [100]), max(ys + [100])
        pad = (hi - lo) * 0.16
        ax.set_ylim(lo - pad, hi + pad)
        ax.set_xlim(xs[0] - 0.2, xs[-1] + 0.2)
        ax.grid(axis="y", color=GRID, lw=0.7)
        ax.set_axisbelow(True)
        ax.axhline(100, color=BASE, lw=0.9)
        for side in ("top", "right", "left"):
            ax.spines[side].set_visible(False)
        ax.spines["bottom"].set_color(BASE)
        ax.tick_params(length=0, labelsize=10.5, colors=INK2, pad=5)
        ax.locator_params(axis="y", nbins=6)
        step = 5 if s["span"] > 12 else 2
        ax.set_xticks([y for y in range(s["first"][0], s["last"][0] + 1) if y % step == 0 and y >= xs[0]])
        ax.xaxis.set_major_formatter(lambda v, _p: f"{v:.0f}")
        ax.plot(xs, ys, color=BLUE, lw=2, solid_capstyle="round", solid_joinstyle="round")
        brk = BREAKS.get(p["area"]) if "自行計算" not in p["source"] else None
        if brk and pos(s["first"]) < brk[0][0] + (brk[0][1] - 1) / 4 < pos(s["last"]):
            bx = brk[0][0] + (brk[0][1] - 1) / 4
            ax.axvline(bx, color=BASE, lw=0.9, ls=(0, (3, 3)), zorder=1)
            before = "之前" in brk[1]
            ax.annotate(("← " + brk[1]) if before else (brk[1] + " →"), (bx, 0.015), xycoords=("data", "axes fraction"),
                        xytext=(4, 0), textcoords="offset points", ha="left", va="bottom", fontsize=9, color=INK2)
        marks = [(s["last"], f"最新 {d[s['last']]:.0f}")]
        if abs(s["from_hi"]) >= 1:  # 高點和最新值幾乎一樣時只標最新
            marks.append((s["hi"], f"最高 {d[s['hi']]:.0f}（{s['hi'][0]} 年）"))
        for q, text in marks:
            ax.plot([pos(q)], [d[q]], "o", ms=7, color=BLUE, mec="white", mew=1.6, zorder=5, clip_on=False)
            is_last = q == s["last"]
            below = is_last and len(d) > 3 and d[q] <= list(d.values())[-4]  # 正在跌時標在下面，不壓到線
            ax.annotate(text, (pos(q), d[q]), xytext=(6 if is_last else 0, -9 if below else 9), textcoords="offset points",
                        ha="right" if is_last else "center", va="top" if below else "bottom",
                        fontsize=11, fontweight="bold", color=INK, zorder=6,
                        path_effects=[withStroke(linewidth=3, foreground="white")])
        left = 0.035
        name = NAMES.get(p["area"], p["area"])
        fig.text(left, (y0 + ph - 0.05) / h, f"{name}房價走勢（已扣掉物價上漲）", fontsize=15, fontweight="bold", color=INK, va="top")
        fig.text(left, (y0 + ph - 0.42) / h, "｜".join(sentence(s)), fontsize=10.5, color=INK, va="top")
        fig.text(left, (y0 + ph - 0.70) / h, f"縱軸：房價指數（{p['base']}）", fontsize=9.5, color=INK2, va="top")
    notes = [f"{NAMES.get(p['area'], p['area'])}資料：{p['source']}，到 {q_text(p['stats']['last'])}" for p in panels]
    fig.text(0.035, 0.1 / h, "\n".join(notes), fontsize=8, color=INK2, va="bottom", linespacing=1.5)
    tmp = path.with_suffix(".tmp.png")  # 畫完才取代，失敗時舊圖還在
    try:
        fig.savefig(tmp, facecolor="white", metadata={"Title": "RealHousePrice", "Source": "；".join(p["source"] for p in panels)})
        tmp.replace(path)
    finally:
        plt.close(fig)
        tmp.unlink(missing_ok=True)  # 存到一半失敗時不留殘檔，不然 collectState 的 check 會擋


# ───────────────────────── selftest（不連網、不需 matplotlib） ─────────────────────────
def csv_error(content) -> str:
    """把內容當 CSV 走一次 load()，回傳錯誤訊息；沒有報錯回空字串。content＝None 代表檔案不存在。"""
    with tempfile.TemporaryDirectory() as tmp:
        good, test = Path(tmp) / "good.csv", Path(tmp) / "test.csv"
        good.write_text("".join(f"{y}-Q{k},100\n" for y in range(2020, 2026) for k in range(1, 5)), encoding="utf-8")
        if content is not None:
            test.write_bytes(content)
        a = argparse.Namespace(nominal_csv=str(test), cpi_csv=str(good), source_name="測試", area=None, areas=["TW"])
        try:
            load("TW", a)
        except SystemExit as e:
            return str(e.code)
    return ""


def selftest() -> int:
    nominal = quarterly("date,v\n" + "".join(f"{y}-{m:02d},{(100 + y - 2009) * 1.0}\n" for y in range(2009, 2012) for m in range(1, 13)))
    cpi = quarterly("".join(f"{y}-Q{k},100\n" for y in range(2009, 2012) for k in range(1, 5)))
    real, base = real_index(nominal, cpi)
    short, sbase = real_index({(2020, 1): 50, (2020, 2): 55}, {(2020, 1): 100, (2020, 2): 110})
    demo = {(y, k): 100.0 for y in range(2000, 2027) for k in range(1, 5)}
    demo[(2020, 1)], demo[(2026, 4)] = 200.0, 150.0
    win = window(demo, 20)
    st = stats(win)
    cases = [
        ("季度：日", parse_quarter("2026-04-01"), (2026, 2)), ("季度：月", parse_quarter("2026-12"), (2026, 4)),
        ("季度：Q", parse_quarter("2026-Q3"), (2026, 3)), ("季度：標題列", parse_quarter("observation_date"), None),
        ("缺值略過", quarterly("d,v\n2026-01-01,.\n2026-04-01,5\n"), {(2026, 2): 5.0}),
        ("基期 2010", (round(real[(2010, 1)], 6), base), (100.0, "2010 年平均＝100")),
        ("扣掉物價", (round(short[(2020, 2)], 6), sbase), (100.0, "2020 年第 1 季＝100")),
        ("最後一季不滿 3 個月不算", list(quarterly("".join(f"2026-{m:02d},1\n" for m in range(1, 6)))), [(2026, 1)]),
        ("CSV 正常", csv_error("".join(f"{y}-Q{k},90\n" for y in range(2020, 2026) for k in range(1, 5)).encode()), ""),
        *((f"CSV {n}要擋", w in csv_error(c), True) for n, c, w in (
            ("季數太少", b"2025-Q1,100\n", "只有 1 季"), ("民國年", b"114Q1,100\n", "民國年"),
            ("不是 UTF-8", "季別,指數\n2025Q1,100\n".encode("big5"), "不是 UTF-8"), ("檔案不存在", None, "讀不到"))),
        ("視窗 20 年", (min(win), max(win)), ((2006, 4), (2026, 4))),
        ("高點與年變動", (st["hi"], round(st["from_hi"]), round(st["yoy"])), ((2020, 1), -25, 50)),
        ("白話", sentence(st), ["比 20 年前漲 50%", "比近 20 年高點（2020 年）低 25%", "比一年前漲 50%"]),
    ]
    bad = [f"{n}：{g!r}，應為 {w!r}" for n, g, w in cases if g != w]
    for b in bad:
        out(f"FAIL {b}")
    out(f"selftest：{'FAIL' if bad else 'OK'}（{len(cases) - len(bad)}/{len(cases)}）")
    return 1 if bad else 0


def main() -> int:
    ap = argparse.ArgumentParser(description="實質房價指數走勢圖")
    ap.add_argument("--cc", help="國家代碼，例：jp、hk")
    ap.add_argument("--years", type=int, default=20, help="畫近幾年（預設 20）")
    ap.add_argument("--out", help=f"輸出檔，預設 <REPO>/{{cc}}_state/{OUT_NAME}")
    ap.add_argument("--area", help="CSV 要補哪一格（HK、CN…），預設第一格")
    ap.add_argument("--nominal-csv", help="名目房價指數 CSV（第 3 層：自己算）")
    ap.add_argument("--cpi-csv", help="消費者物價指數 CSV")
    ap.add_argument("--source-name", help="自己算時的來源名稱，會印在圖上")
    ap.add_argument("--font", help="中文字型檔路徑")
    ap.add_argument("--selftest", action="store_true")
    a = ap.parse_args()
    if a.selftest:
        return selftest()
    cc = (a.cc or "").lower().strip()
    if not re.fullmatch(r"[a-z]{2}", cc):
        ap.error("--cc 要 2 個英文字母，例：jp")
    if a.years < 1:
        ap.error("--years 至少要 1")
    csv_args = (a.nominal_csv, a.cpi_csv, a.source_name)
    if any(csv_args) and not all(csv_args):
        ap.error("--nominal-csv、--cpi-csv、--source-name 要一起給")
    a.areas = PANELS.get(cc, [cc.upper()])
    a.area = a.area.upper() if a.area else None
    if a.area and a.area not in a.areas:
        ap.error(f"--area 只能是 {'、'.join(a.areas)}")
    path = Path(a.out).resolve() if a.out else REPO / f"{cc}_state" / OUT_NAME
    if not path.parent.is_dir():
        sys.exit(f"[錯誤] 資料夾不存在：{path.parent}")
    panels = [load(area, a) for area in a.areas]
    now = dt.datetime.now(TZ8)
    for p in panels:
        p["data"] = window(p["data"], a.years)
        p["stats"] = stats(p["data"])
    draw(panels, path, a.font)
    title = "、".join(NAMES.get(p["area"], p["area"]) for p in panels)
    out(f"# 已輸出 {path}（{path.stat().st_size // 1024} KB）")
    for p in panels:
        last = p["stats"]["last"]
        age = (now.year - last[0]) * 12 + now.month - last[1] * 3
        out(f"- {p['area']}：{p['source']}｜{q_text(p['stats']['first'])} ～ {q_text(last)}，{len(p['data'])} 季"
            + (f"｜⚠️ 已落後 {age} 個月，檢查來源是否停更" if age > STALE_MONTHS else ""))
    out("## 貼進第一章（圖例下方，照抄）")
    out(f"![{title}房價走勢圖（已扣掉物價上漲）]({OUT_NAME})")
    out()
    for p in panels:
        who = NAMES.get(p["area"], p["area"])
        out(f"- 📈 **{who}房價長期走勢**（扣掉物價上漲後）：" + "，".join(sentence(p["stats"])) + f"（到 {q_text(p['stats']['last'])}）")
    return 0


if __name__ == "__main__":
    sys.exit(main())
