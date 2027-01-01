#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""stateAnalysis 輔助腳本（Windows / Linux / macOS，Python 3.9+，只用標準函式庫，不寫入 repo）

子命令：
  skeleton  從 references/output_template.md 產生 AnalysisResult.md 草稿（印到 stdout，自行導向檔案）
  series    讀檔內「MoM 序列」區塊，算每區累計、自高點、近 6 月均值、YoY(估)、連續達標月數、
            4／5 個月規則與「房價 × 租金」聯合判定，供第七、八章填寫
  budget    逐章行數預算：各章「實際／上限」、超標行數、距 800 行（MAX_LINES）還剩多少，並提示先砍哪裡
  check     交付實測：時間戳、前置三要素、骨架與順序、〇章七欄、行數／字元／單行上限、零表格、禁用空話與裝飾標題、
            樣板殘留、一般人區（〇～四章：大小、單行、禁用詞、⚠️／(舊)／(種子)、個股代號、NT$10 萬、
            「上次：」、好壞消息小標、3 件事）、五個強制輸出行（且放章首）、「白話重點」零術語且在章首、
            名詞小辭典涵蓋佐證區（五～十四章）術語、一行數字過多、第十章 REIT 市場必備欄位、
            〇章與第十章市場燈號一致、不得有個股燈號或逐檔區塊、長序列格式與長度、連續空行、逐章行數預算、
            第一章的房價走勢圖（RealHousePrice.png）有放且圖檔存在、
            給 AI 看的只能在最後的第十五章（第七、八、十、十一、十三、十四章最後一行放連結、錨點與小標對得上）
            --draft：寫作中使用，時間戳與樣板殘留降為 WARN
  selftest  維護自檢：SKILL.md §4.1 預算＝BUDGET、樣板骨架＝TITLES／ZERO_FIELDS／FORCED、
            樣板第十章含 MARKET_FIELDS、樣板第十五章區塊與連結、序列計算與個股代號比對、禁用詞（SKILL.md §5.8、國家模組）與腳本對得上、.claude／.agents 兩份相同

用法（路徑用絕對路徑）：
  python state_analysis_tools.py skeleton --cc jp > <SCRATCH>/draft.md   # 不可直接導向 AnalysisResult.md，會清掉長期記憶
  python state_analysis_tools.py series   --file <REPO>/jp_state/AnalysisResult.md
  python state_analysis_tools.py budget   --file <REPO>/jp_state/AnalysisResult.md
  python state_analysis_tools.py check    --cc jp [--file <OUT>] [--today YYYY-MM-DD] [--draft]
  python state_analysis_tools.py selftest
check／selftest 有 FAIL 時結束碼為 1；WARN 不影響結束碼，但要逐項看過並判斷。
"""
from __future__ import annotations

import argparse
import datetime as dt
import filecmp
import re
import sys
from pathlib import Path

TZ8 = dt.timezone(dt.timedelta(hours=8))
SKILL_DIR = Path(__file__).resolve().parents[1]  # <REPO>/.claude/skills/stateAnalysis
REPO = SKILL_DIR.parents[2]
TPL = SKILL_DIR / "references" / "output_template.md"
COPY_MARK = "<!-- COPY-START -->"

# ───────────────────────── 上限（SKILL.md §4.1、§7） ─────────────────────────
MAX_LINES, SOFT_LINES = 800, 650
MAX_CHARS = 50_000
MAX_LINE, SOFT_LINE = 200, 120
PLAIN_MAX_CHARS, PLAIN_MAX_LINE = 8_000, 120  # 一般人區（〇～四章）合計字元、單行上限
MAX_PCT_PER_LINE = 3  # 佐證區一行最多幾個百分比數字（序列月份行、十三、十四、十五章除外）
SKILL_MAX_CHARS = 25_000
THRESHOLD = -0.10  # 達標月：MoM ≥ −0.10%（＝ Idx(t) ≥ Idx(t−1) × 0.999）
EPS = 1e-9
LIST_MAX = 12  # 同類問題最多列幾處
CHART_FILE = "RealHousePrice.png"  # real_house_price_chart.py 的輸出；第一章要放這張圖
SERIES_LEN = {"40 個月": 40, "60 個月": 60}

# ───────────────────────── 骨架（references/output_template.md） ─────────────────────────
STAMP_RE = re.compile(r"^> \*\*更新時間（Last Updated）：(\d{4})/(\d{2})/(\d{2}) "
                      r"([01]\d|2[0-3]):([0-5]\d):([0-5]\d) \(UTC\+8\)\*\*\s*$")
PRE = "前置"
CHAPTERS = ["〇", "一", "二", "三", "四", "五", "六", "七", "八", "九", "十", "十一", "十二", "十三", "十四", "附", "十五"]
PLAIN = ["〇", "一", "二", "三", "四"]  # 一般人區：零術語
BODY = ["五", "六", "七", "八", "九", "十", "十一", "十二", "十三", "十四"]  # 佐證區：術語須進辭典
GLOSSARY = "附"
THERMO_CH, BUY_CH, NEWS_CH, WATCH_CH = "一", "二", "三", "四"
PRICE_CH, RENT_CH, MARKET_CH = "七", "八", "十"
AI_CH = "十五"  # 給 AI 看的全部集中在最後一章；前面各章只給人看，章末留一行連結
AI_GUIDE = "> 以下給 AI 重算、核對與下一輪更新用，投資人可以略過。"
AI_BLOCKS = {  # 來源章 → （錨點, 小標）；第十五章依這個順序寫
    "七": ("ai-7", "房價 40 個月 MoM 序列與口徑"), "八": ("ai-8", "租金 60 個月 MoM 序列與口徑"),
    "十": ("ai-10", "REIT 市場 12 個月紀錄與口徑"), "十一": ("ai-11", "法規錨點"),
    "十三": ("ai-13", "搜尋過程與來源"), "十四": ("ai-14", "待辦與本次清償"),
}
AI_ONLY = [  # 只能寫在第十五章的條目：（名稱, 規則）
    ("長序列", re.compile(r"^\s*[-*]\s.*MoM\s*序列|^\s+[-*]\s*\d{4}-\d{2}\s*[：:]")), ("口徑", re.compile(r"^\s*[-*]\s*\*\*口徑")),
    ("12 個月紀錄", re.compile(r"^\s*[-*]\s.*12 個月紀錄")), ("法規錨點", re.compile(r"^\s*[-*]\s*\*\*(?:法規錨點|L\d)")),
    ("待辦", re.compile(r"^\s*[-*]\s*P[0-2]｜")), ("本次清償", re.compile(r"^\s*[-*]\s*\*\*本次清償")),
    ("collectState／一手來源／深挖焦點", re.compile(r"^\s*[-*]\s*\*\*(?:collectState|一手|本輪深挖焦點|\(種子\))")),
]
TITLES = {
    "〇": "30 秒看結論", "一": "房市景氣溫度計", "二": "房地產信託整體適合買嗎",
    "三": "最重要的好消息與壞消息", "四": "接下來盯這 3 件事",
    "五": "景氣走到哪：四階段與 5 個進場條件", "六": "各類房地產冷熱（分板塊細節）",
    "七": "房價走勢：40 個月紀錄與 4 個月規則", "八": "租金走勢：60 個月紀錄與 5 個月規則",
    "九": "利率、物價與資金", "十": "REIT 市場整體體檢", "十一": "政策與制度會怎麼影響",
    "十二": "網路上大家怎麼說（輿情）", "十三": "資料來源與搜尋狀態", "十四": "資料缺口、待辦與行事曆",
    "附": "名詞小辭典", "十五": "給 AI 看（投資人可以略過）",
}
COUNTRY_NAME = {"jp": "日本", "hk": "香港", "tw": "台灣", "us": "美國", "sg": "新加坡", "cn": "中國"}
PRE_MUST = [("資料截至", "「資料截至 yyyy-MM-dd」"), ("台幣", "「1 台幣 = X 當地幣」匯率"),
            ("不是個人化投資建議", "免責一句")]
ZERO_FIELDS = ["一句話結論", "房市景氣", "房地產信託", "最快何時能買", "還沒買的人", "已經持有的人", "跟上次比"]
FORCED = [  # （名稱, 規則, 應出現的章）；必須放章首（章標題後 FORCED_TOP 行內）
    ("五盞燈", re.compile(r"\*\*五盞燈\*\*：\s*目前\s*(\d+)\s*綠\s*/\s*(\d+)\s*黃\s*/\s*(\d+)\s*紅"), "五"),
    ("4 個月規則", re.compile(r"\*\*4 個月規則\*\*："), "七"),
    ("5 個月規則", re.compile(r"\*\*5 個月規則\*\*："), "八"),
    ("市場燈號", re.compile(r"\*\*市場燈號\*\*："), "十"),
    ("政策結論", re.compile(r"\*\*政策結論\*\*："), "十一"),
]
FORCED_TOP = 6  # 強制行要在章標題後幾行內
PLAIN_HEAD = "白話重點"  # 佐證區每章第一句：零術語結論＋所以要怎麼做
NEED_CONCLUSION = BODY
# 第十章 REIT 市場整體必備（SKILL.md §4.3；AGENTS.md 三、§2 的市場平均版；名稱 → 任一關鍵字出現即可）
MARKET_FIELDS = {
    "市場燈號": ["**市場燈號**"], "殖利率": ["殖利率"], "利差": ["利差"],
    "股價淨值比": ["股價淨值比", "P/NAV"], "租金報酬率": ["租金報酬率"], "空租率": ["空租率", "空置率"],
    "負債比率": ["負債比率", "LTV"], "市場配息成長": ["配息成長"],
}
LIGHT_RE = re.compile(r"[🟢🟡🔴]")
# 個股代號：括號內 4～5 碼數字（2971、00823）、東證新式代號（401A）或 .T／.HK 後綴；燈號與代號同一行＝個股燈號（不允許）
TICKER_RE = re.compile(r"[（(](?:\d{4,5}|\d{3}A)(?:\.(?:T|HK))?[）)]|(?<![\d.])(?:\d{4,5}|\d{3}A)\.(?:T|HK)(?![A-Za-z])")
TICKER_SOFT = 8  # 全檔個股代號超過這個數就 WARN（個股只當市場事件一行）
BANNED = ["持續觀察", "審慎樂觀", "有待觀察", "值得關注",
          "徹底崩跌", "末日毀滅", "泡沫幻滅", "徹底粉碎", "殘酷死鎖", "致命地雷", "殘酷出清"]
DECOR_HEADING = ["本輪全新增量", "深度穿透", "穿透備忘", "⭐ 新增"]
PLACEHOLDER_RE = re.compile(r"<(?![!/\s]|table|br|a id=)[^<>\n]{1,40}>")

# 逐章行數上限（SKILL.md §4.1；空行也算）。PRE＝第一個 `##` 之前的前置行。
BUDGET = {
    PRE: 7, "〇": 10, "一": 32, "二": 24, "三": 24, "四": 6,
    "五": 45, "六": 55, "七": 14, "八": 18, "九": 26, "十": 30,
    "十一": 30, "十二": 28, "十三": 8, "十四": 14, "附": 31, "十五": 190,
}
CUT_HINT = {  # 超預算時的建議砍法（SKILL.md §7 刪減順序的章別版）
    PRE: "時間戳、主標題、兩行資訊條，中間各 1 個空行",
    "〇": "七欄各一行，不加子條目",
    "一": "每卡一行；「為什麼不同方向」≤ 3 行",
    "二": "七欄各一行，類別吃香吃虧併一行",
    "三": "兩邊各留 3 條高重要性（2 行），中重要性改一行，低刪",
    "四": "只留 3 件，各一行",
    "五": "機構預測與提早／再等理由改比較式一行",
    "六": "每卡寫到階段＋2～3 個數字＋新供給就停；深挖小節先刪",
    "七": "摘要一行一區；序列與口徑放第十五章",
    "八": "摘要一行一區；序列、口徑與回核放第十五章",
    "九": "只留會改變便宜度／借錢成本判定的指標",
    "十": "用途類別併一行；市場事件只留會改變燈號的；算法與 12 個月紀錄放第十五章",
    "十一": "非焦點 A 輪且里程碑無變化 → 全章標＝、壓到 15 行",
    "十二": "一則一行；刪低可信度且無法量化的",
    "十三": "只留白話重點與資料新鮮度；其餘放第十五章",
    "十四": "只留白話重點與 30 天行事曆；待辦放第十五章",
    "附": "只留第五～十四章真的用到的詞，一詞一行",
    "十五": "已清償的待辦刪；來源合併一行；序列與紀錄只留規定月數（40／60／12 個月），不可再少",
}

# ───────────────────────── 一般人區禁用詞（SKILL.md §5.8 共通＋references/{cc}.md 加碼） ─────────────────────────
COMMON_JARGON = [
    "REIT", "房託", "產業信託", "投資法人",
    "DPU", "分派", "可分派收入", "分配金", "殖利率",
    "NOI", "NPI", "FFO", "AFFO", "LTV", "借貸比率", "槓桿比率", "NAV", "P/NAV",
    "Cap Rate", "cap rate", "利差", "bp", "pp", "pt",
    "MoM", "YoY", "環比", "同比", "Idx", "指數化", "串接",
    "出租率", "空置率", "空室率", "空租率", "續租調整率", "租金改定率", "租金報酬率",
    "五盞燈", "階段①～④", "4 個月規則", "5 個月規則", "Focus", "A／B 組",
]
COUNTRY_JARGON = {
    "jp": ["J-REIT", "JGB", "BOJ", "日銀", "政策金利", "契約率", "REINS", "三鬼商事", "稼働率",
           "賃料改定", "巡航", "PO", "增資", "口數稀釋", "再融資懸崖", "RevPAR", "Inbound", "都心"],
    "hk": ["HIBOR", "LPR", "Fed", "FOMC", "一線", "甲辦", "去化週期", "到位資金", "PIR",
           "房價所得比", "土地使用權"],
}
JARGON_REGEX = {  # 顯示名稱 → 正規表示式（容許空白差異）
    "階段①～④": r"階段\s*[①②③④]",
    "4 個月規則": r"4\s*個月規則",
    "5 個月規則": r"5\s*個月規則",
    "A／B 組": r"(?<![A-Za-z])[AB]\s*組",
}

# ───────────────────────── 長序列格式（SKILL.md §5.4） ─────────────────────────
SERIES_HEAD_RE = re.compile(r"^\s*[-*]\s.*MoM\s*序列")
MONTH_RE = re.compile(r"^\s+[-*]\s*(\d{4})-(\d{2})\s*[：:]\s*(.*?)\s*$")
BAD_MONTH_RE = re.compile(r"^\s+[-*]\s*\d{4}\D")  # 像月份列但格式不對（2026-6、2026/06）；不報錯的話，後面的月份會被整段略過
VAL_RE = re.compile(r"([+\-−–]?)\s*(\d+(?:\.\d+)?)\s*%")


# ───────────────────────── 共用 ─────────────────────────
def out(msg: str = "") -> None:
    try:
        sys.stdout.buffer.write((msg + "\n").encode("utf-8", "replace"))
        sys.stdout.flush()
    except (BrokenPipeError, ValueError):  # 輸出被 | head 截斷時照樣做完
        pass


def read_text(path: Path) -> str:
    try:
        return path.read_text(encoding="utf-8-sig")
    except UnicodeDecodeError:
        sys.exit(f"[錯誤] 不是 UTF-8 編碼：{path}")


def brief(items: list, label: str) -> str:
    shown = "、".join(str(x) for x in items[:LIST_MAX])
    more = f"…共 {len(items)} 處" if len(items) > LIST_MAX else ""
    return f"{label}：{shown}{more}"


def pct(x, ratio: bool = False) -> str:
    if x is None:
        return "N/A"
    v = x * 100 if ratio else x
    return f"+{v:.2f}%" if v >= 0 else f"−{abs(v):.2f}%"


def mark(ok: bool) -> str:
    return "✅" if ok else "❌"


def report(title: str, fails: list[str], warns: list[str], extra: list[str] | None = None) -> int:
    out(f"- ❌ FAIL {len(fails)}｜WARN {len(warns)}" if fails else f"- ✅ 0 個 FAIL｜WARN {len(warns)}")
    if fails:
        out(f"## FAIL（全部修正後重跑 {title}）")
        for f in fails:
            out(f"  - {f}")
    if warns:
        out("## WARN（逐項看過並判斷）")
        for w in warns:
            out(f"  - {w}")
    for x in extra or []:
        out(x)
    return 1 if fails else 0


# ───────────────────────── 章節切分 ─────────────────────────
H2_RE = re.compile(r"^##(?!#)\s*(.+?)\s*$")
NUM_RE = re.compile(r"^(十五|十四|十三|十二|十一|十|〇|一|二|三|四|五|六|七|八|九|附)、\s*(.*)$")


def sections(lines: list[str]):
    """回傳 [(key, title, start, end)]；key＝'〇'…'十四'、'附'、'十五'，非骨架標題為 None。"""
    heads = []
    for i, line in enumerate(lines):
        m = H2_RE.match(line)
        if not m:
            continue
        title = m.group(1)
        mm = NUM_RE.match(title)
        heads.append((mm.group(1), mm.group(2).strip(), i) if mm else (None, title, i))
    return [(k, t, s, heads[n + 1][2] if n + 1 < len(heads) else len(lines))
            for n, (k, t, s) in enumerate(heads)]


def section_map(lines: list[str]) -> dict:
    sec = {}
    for key, _t, s, e in sections(lines):
        if key:
            sec.setdefault(key, (s, e))
    return sec


def check_skeleton(lines: list[str], fails: list[str], warns: list[str]) -> dict:
    """章節齊全、不重複、順序正確、標題照抄、前置三要素、〇章七欄。回傳 section_map。"""
    secs = sections(lines)
    expect = CHAPTERS
    keys = [s[0] for s in secs if s[0]]
    for k in expect:
        c = keys.count(k)
        label = f"## {k}、{TITLES[k]}"
        if c == 0:
            fails.append(f"缺章節：{label}")
        elif c > 1:
            fails.append(f"章節重複 {c} 次：{label}")
    firsts = list(dict.fromkeys(keys))
    if firsts != [k for k in expect if k in firsts]:
        fails.append("章節順序錯誤：" + " → ".join(firsts))
    for key, title, s, _e in secs:
        if key is None:
            warns.append(f"第 {s + 1} 行：非骨架的 `## {title}`（改成 ### 或併入骨架章節）")
        elif key in TITLES and title != TITLES[key]:
            warns.append(f"第 {s + 1} 行：標題要照抄「{key}、{TITLES[key]}」，目前是「{key}、{title}」")
    pre = "\n".join(lines[:secs[0][2]] if secs else lines)
    for must, why in PRE_MUST:
        if must not in pre:
            fails.append(f"前置（第一個 ## 之前）缺{why}")
    sec = section_map(lines)
    if "〇" in sec:
        s, e = sec["〇"]
        pos = []
        for f in ZERO_FIELDS:
            hit = next((i for i in range(s, e) if f"**{f}**" in lines[i]), None)
            if hit is None:
                fails.append(f"〇章缺欄位：**{f}**")
            else:
                pos.append(hit)
        if pos != sorted(pos):
            fails.append("〇章欄位順序不對（應為：" + "、".join(ZERO_FIELDS) + "）")
    return sec


def first_light(lines: list[str], s: int, e: int, field: str):
    """章內第一個含 `**field**` 的行裡的第一個燈號；回傳 (燈號或 None, 行號或 None)。"""
    for i in range(s, e):
        if f"**{field}**" in lines[i]:
            m = LIGHT_RE.search(lines[i].split(f"**{field}**", 1)[1])
            return (m.group(0) if m else None), i + 1
    return None, None


def check_market(lines: list[str], sec: dict, fails: list[str], warns: list[str]) -> None:
    """第十章 REIT 市場必備欄位、〇章與第十章燈號一致、不得有個股燈號或逐檔區塊。"""
    if MARKET_CH in sec:
        s, e = sec[MARKET_CH]
        text = "\n".join(lines[s:e])
        lost = [k for k, alts in MARKET_FIELDS.items() if not any(a in text for a in alts)]
        if lost:
            fails.append(f"第{MARKET_CH}章缺 REIT 市場必備欄位：" + "、".join(lost) + "（查不到寫 N/A（原因））")
        mk, mk_no = first_light(lines, s, e, "市場燈號")
        if mk_no and not mk:
            fails.append(f"第 {mk_no} 行：**市場燈號** 後面要寫 🟢／🟡／🔴")
        if "〇" in sec:
            zk, zk_no = first_light(lines, *sec["〇"], "房地產信託")
            if zk_no and not zk:
                fails.append(f"第 {zk_no} 行：〇章 **房地產信託** 要寫市場燈號 🟢／🟡／🔴")
            elif zk and mk and zk != mk:
                fails.append(f"〇章房地產信託 {zk}（第 {zk_no} 行）≠ 第{MARKET_CH}章市場燈號 {mk}（第 {mk_no} 行）")
        if BUY_CH in sec:
            bk, _ = first_light(lines, *sec[BUY_CH], "整體看法")
            if not bk:  # 有的報告把欄位名寫成「市場燈號」，照樣要比對
                bk, _ = first_light(lines, *sec[BUY_CH], "市場燈號")
            if not bk:
                warns.append(f"第{BUY_CH}章找不到 **整體看法** 的燈號 🟢／🟡／🔴，無法和第{MARKET_CH}章比對")
            elif mk and bk != mk:
                fails.append(f"第{BUY_CH}章整體看法 {bk} ≠ 第{MARKET_CH}章市場燈號 {mk}")
    per_stock, block, tickers = [], [], []
    for no, line in enumerate(lines, 1):
        hits = TICKER_RE.findall(line)
        tickers += [f"{no}:{h}" for h in hits]
        if hits and LIGHT_RE.search(line):
            per_stock.append(str(no))
        if line.startswith("###") and LIGHT_RE.search(line) and not re.search(r"好消息|壞消息", line):
            block.append(str(no))
    if per_stock:
        fails.append(brief(per_stock, "個股燈號（燈號與個股代號在同一行）；本 Skill 只判市場整體，個股交給 StockAnalysis"))
    if block:
        fails.append(brief(block, "疑似逐檔區塊（`### <燈號> …`）；刪掉，改寫成市場整體或用途類別一行"))
    if len(tickers) > TICKER_SOFT:
        warns.append(brief(tickers, f"個股代號出現 {len(tickers)} 次 > {TICKER_SOFT}（個股只能當市場事件一行）"))


def check_chart(lines: list[str], sec: dict, folder: Path, fails: list[str]) -> None:
    """第一章要有房價走勢圖，且圖檔真的在報告旁邊；畫不出來時要寫 `📈 …N/A（原因）`。"""
    if THERMO_CH not in sec:
        return  # 缺章由 check_skeleton 報
    rows = lines[slice(*sec[THERMO_CH])]
    if any("📈" in x and "N/A（" in x for x in rows):
        return
    if not any(x.startswith("![") and x.rstrip().endswith(f"]({CHART_FILE})") for x in rows):
        fails.append(f"第{THERMO_CH}章缺房價走勢圖 `![…]({CHART_FILE})`（跑 real_house_price_chart.py；畫不出來寫 📈 …N/A（原因））")
        return
    if not any("📈" in x for x in rows):
        fails.append(f"第{THERMO_CH}章有圖但缺 📈 文字摘要（照抄 real_house_price_chart.py 印出的那一行）")
    png = folder / CHART_FILE
    if not png.is_file() or png.read_bytes()[:8] != b"\x89PNG\r\n\x1a\n":
        fails.append(f"圖檔不存在或不是 PNG：{png}（跑 real_house_price_chart.py）")


# ───────────────────────── 給 AI 看的區塊 ─────────────────────────
def ai_link(ch: str) -> str:
    """第 ch 章最後一行的連結。"""
    return f"> 🤖 給 AI 看：[{AI_BLOCKS[ch][1]}](#{AI_BLOCKS[ch][0]})"


def ai_heading(ch: str) -> str:
    return f"### 第{ch}章：{AI_BLOCKS[ch][1]}"


def check_ai(lines: list[str], sec: dict, fails: list[str]) -> None:
    """給 AI 看的只能在第十五章；來源章最後一行是連結；錨點、小標各一次且順序正確。"""
    for ch in AI_BLOCKS:
        if ch in sec:
            body = [x for x in lines[sec[ch][0]:sec[ch][1]] if x.strip()]
            if body[-1].strip() != ai_link(ch):
                fails.append(f"第{ch}章最後一行要是連結：{ai_link(ch)}")
    leak = [f"{i + 1}:{name}" for k in CHAPTERS if k in sec and k != AI_CH
            for i in range(*sec[k]) for name, pat in AI_ONLY if pat.search(lines[i])]
    if leak:
        fails.append(brief(leak, f"只給 AI 看的內容寫在前面的章（移到第{AI_CH}章，原章只留連結）"))
    if AI_CH not in sec:
        return  # 缺章由 check_skeleton 報
    s, e = sec[AI_CH]
    if AI_GUIDE not in lines[s:s + 4]:
        fails.append(f"第{AI_CH}章標題下要有引言：{AI_GUIDE}")
    last = s
    for ch, (anchor, _title) in AI_BLOCKS.items():
        tag = f'<a id="{anchor}"></a>'
        at = [i for i, x in enumerate(lines) if x.strip() == tag]
        if len(at) != 1 or not last < at[0] < e:
            fails.append(f"第{AI_CH}章的錨點 `{tag}` 要剛好 1 個、依章序排（目前 {len(at)} 個）")
            continue
        last = at[0]
        nxt = next((x for x in lines[last + 1:e] if x.strip()), "")
        if nxt != ai_heading(ch):
            fails.append(f"第 {last + 1} 行錨點下一個小標應為「{ai_heading(ch)}」")
    if "12 個月紀錄（" not in "\n".join(lines[s:e]):
        fails.append(f"第{AI_CH}章缺「REIT 市場 12 個月紀錄」（查不到寫 N/A（原因））")


# ───────────────────────── 行數預算 ─────────────────────────
def chapter_usage(lines: list[str]):
    """回傳 [(key, label, used, cap)]，依檔內順序；未知 `##` 併入前一章計算。"""
    secs = sections(lines)
    usage: dict = {PRE: secs[0][2] if secs else len(lines)}
    order, last_key = [PRE], PRE
    for key, _title, s, e in secs:
        k = key if key in BUDGET else last_key
        if k not in usage:
            usage[k] = 0
            order.append(k)
        usage[k] += e - s
        last_key = k
    return [(k, k if k == PRE else f"{k}、{TITLES.get(k, '')}", usage[k], BUDGET.get(k))
            for k in order]


def budget_report(lines: list[str]) -> tuple[list[str], list[str]]:
    """回傳 (輸出行, 超標警告)。"""
    rows, warns, over_list = [], [], []
    n = len(lines)
    for k, label, used, cap in chapter_usage(lines):
        over = used - cap
        rows.append(f"  - {label}：{used}/{cap}" + (f"　⚠️ 超標 +{over}" if over > 0 else ""))
        if over > 0:
            over_list.append((over, k, label))
    blanks = sum(1 for x in lines if not x.strip())
    head = ["## 行數預算（SKILL.md §4.1；空行也算）",
            f"- 全檔 {n}/{MAX_LINES} 行（目標 ≤ {SOFT_LINES}；預算合計 {sum(BUDGET.values())}）"
            f"｜距硬上限還剩 {MAX_LINES - n} 行｜空行 {blanks} 行"]
    tail = []
    if over_list:
        over_list.sort(reverse=True)
        tail.append("- 先砍（超標多的在前）：")
        for over, k, label in over_list:
            tail.append(f"  - {label} +{over} 行 → {CUT_HINT[k]}")
            warns.append(f"{label} {over + BUDGET[k]} 行 > 預算 {BUDGET[k]}（+{over}）→ {CUT_HINT[k]}")
    if n > MAX_LINES:
        tail.append(f"- ❌ 至少要刪 {n - MAX_LINES} 行才合格；建議刪到 ≤ {SOFT_LINES}（再刪 {n - SOFT_LINES} 行）")
    elif n > SOFT_LINES:
        tail.append(f"- ⚠️ 超過目標 {SOFT_LINES}，建議再刪 {n - SOFT_LINES} 行")
    return head + rows + tail, warns


# ───────────────────────── 禁用詞比對 ─────────────────────────
def jargon_patterns(cc: str):
    pats = []
    for term in dict.fromkeys(COMMON_JARGON + COUNTRY_JARGON.get(cc, [])):
        if term in JARGON_REGEX:
            pats.append((term, re.compile(JARGON_REGEX[term])))
        elif re.fullmatch(r"[A-Za-z][A-Za-z/\- ]*", term):  # 英文術語：前後不可緊鄰英文字母
            pats.append((term, re.compile(r"(?<![A-Za-z])" + re.escape(term) + r"s?(?![A-Za-z])")))
        else:
            pats.append((term, re.compile(re.escape(term))))
    return pats


def jargon_hits(lines: list[str], first_no: int, pats) -> list[str]:
    explained, hits = set(), []
    for k, line in enumerate(lines):
        for name, pat in pats:
            for m in pat.finditer(line):
                rest = line[m.end():]
                if name not in explained and rest[:1] in ("（", "("):
                    explained.add(name)  # 第一次出現且括號白話解釋，放行一次
                    continue
                hits.append(f"{first_no + k}:{name}")
    return hits


# ───────────────────────── 長序列解析與統計 ─────────────────────────
def parse_val(cell: str):
    """回傳 (值或 None, 是否無法解讀)。N/A、—、空白 → None。"""
    c = cell.strip()
    if re.match(r"^N/?A", c, re.I):
        return None, False
    m = VAL_RE.search(c)
    if m:
        sign = -1.0 if m.group(1) in ("-", "−", "–") else 1.0
        return sign * float(m.group(2)), False
    if c in ("", "—", "－", "-"):
        return None, False
    return None, True


def ym_next(ym: str) -> str:
    y, m = map(int, ym.split("-"))
    y, m = (y + 1, 1) if m == 12 else (y, m + 1)
    return f"{y:04d}-{m:02d}"


def missing_months(months: list[str]) -> list[str]:
    if not months:
        return []
    have, miss, cur = set(months), [], months[0]
    while cur < months[-1]:
        cur = ym_next(cur)
        if cur not in have:
            miss.append(cur)
    return miss


def series_len(title: str):
    return next((n for k, n in SERIES_LEN.items() if k in title), None)


def parse_series(lines: list[str]):
    """找出所有「MoM 序列」母條目與其下的月份子條目。回傳 (blocks, errors)。"""
    blocks, errors = [], []
    i = 0
    while i < len(lines):
        if not SERIES_HEAD_RE.match(lines[i]):
            i += 1
            continue
        head = lines[i]
        title = re.sub(r"\*\*", "", head).strip().lstrip("-* ").strip()
        m = re.search(r"序列\s*[（(]([^）)]*)[）)]", head)
        regions = [r.strip() for r in re.split(r"[；;]", m.group(1))[0].split("｜") if r.strip()] if m else []
        rows, j = {}, i + 1
        while j < len(lines):
            mm = MONTH_RE.match(lines[j])
            if not mm:
                if not BAD_MONTH_RE.match(lines[j]):
                    break
                errors.append(f"第 {j + 1} 行：月份列要寫成「  - yyyy-MM：…」：{lines[j].strip()[:30]}")
                j += 1
                continue
            ym = f"{mm.group(1)}-{mm.group(2)}"
            cells = [c.strip() for c in mm.group(3).split("｜")]
            if not 1 <= int(mm.group(2)) <= 12:
                errors.append(f"第 {j + 1} 行：月份 {ym} 不存在")
            elif ym in rows:
                errors.append(f"第 {j + 1} 行：月份 {ym} 重複")
            else:
                if not regions:
                    regions = [f"區{k + 1}" for k in range(len(cells))]
                if len(cells) != len(regions):
                    errors.append(f"第 {j + 1} 行：{ym} 有 {len(cells)} 個值，母條目列了 {len(regions)} 區")
                else:
                    vals = []
                    for c in cells:
                        v, bad = parse_val(c)
                        if bad:
                            errors.append(f"第 {j + 1} 行：無法解讀「{c}」（請寫 +0.42%、−0.05% 或 N/A）")
                        vals.append(v)
                    rows[ym] = vals
            j += 1
        months = sorted(rows)
        blocks.append({"title": title, "regions": regions, "line": i + 1,
                       "months": months, "values": [rows[x] for x in months],
                       "gaps": missing_months(months)})
        i = j
    return blocks, errors


def fill_gaps(months: list[str], values: list, width: int):
    """缺的月份補一列 N/A；不補的話，中間缺月會被當成連續達標。"""
    have, full_m, full_v = dict(zip(months, values)), months[:1], values[:1]
    while full_m and full_m[-1] < months[-1]:
        full_m = full_m + [ym_next(full_m[-1])]
        full_v = full_v + [have.get(full_m[-1], [None] * width)]
    return full_m, full_v


def region_stats(months: list[str], vals: list):
    idx = [100.0]  # 首月 = 100，逐月 ×（1 + MoM）；N/A 以 0% 串接
    for v in vals[1:]:
        idx.append(idx[-1] * (1 + (v if v is not None else 0.0) / 100))
    n = len(vals)
    peak = max(range(n), key=lambda k: (idx[k], k))
    trough = min(range(n), key=lambda k: (idx[k], -k))
    last6 = [v for v in vals[-6:] if v is not None]
    streak = 0
    for v in reversed(vals):
        if v is None or v < THRESHOLD - EPS:
            break
        streak += 1
    run = worst = 0
    for v in vals[-12:]:
        run = run + 1 if v is None else 0
        worst = max(worst, run)
    eligible = worst < 3
    return {
        "cum": idx[-1] / idx[0] - 1,
        "peak_m": months[peak], "from_peak": idx[-1] / idx[peak] - 1,
        "trough_m": months[trough], "from_trough": idx[-1] / idx[trough] - 1,
        "avg6": sum(last6) / len(last6) if last6 else None,
        "last": vals[-1], "last_m": months[-1],
        "yoy": idx[-1] / idx[-13] - 1 if n >= 13 else None,
        "streak": streak, "eligible": eligible, "last5": vals[-5:],
        "pass4": eligible and streak >= 4, "pass5": eligible and streak >= 5,
    }


# ───────────────────────── skeleton ─────────────────────────
def valid_cc(raw: str) -> str:
    cc = raw.lower().strip()
    if not re.fullmatch(r"[a-z]{2,3}", cc):
        sys.exit(f"[錯誤] --cc 只收 2～3 個英文字母：{raw}")
    return cc


def template_body(cc: str) -> str:
    text = read_text(TPL)
    if COPY_MARK not in text:
        raise SystemExit(f"[錯誤] 樣板缺少 {COPY_MARK}：{TPL}")
    body = text.split(COPY_MARK, 1)[1].lstrip("\n")
    return body.replace("{國家}", COUNTRY_NAME.get(cc, cc.upper())).replace("{CC}", cc.upper())


def cmd_skeleton(a) -> int:
    sys.stdout.buffer.write(template_body(valid_cc(a.cc)).encode("utf-8"))
    return 0


# ───────────────────────── 一般人看得懂 ─────────────────────────
def first_jargon(lines: list[str], start: int, end: int, pats) -> dict:
    """回傳 {術語: 第一次出現的行號}。"""
    used: dict = {}
    for i in range(start, end):
        for name, pat in pats:
            if name not in used and pat.search(lines[i]):
                used[name] = i + 1
    return used


def check_plain_zone(lines: list[str], sec: dict, cc: str, fails: list[str]) -> tuple[int, int]:
    """一般人區（〇～四章，不含前置）：大小、單行、禁用詞、未證實標記、必備元素。回傳 (行數, 字元)。"""
    keys = [k for k in PLAIN if k in sec]
    if not keys:
        return 0, 0
    rows = [i for k in keys for i in range(sec[k][0], sec[k][1])]
    n_chars = sum(len(lines[i]) + 1 for i in rows)
    if n_chars > PLAIN_MAX_CHARS:
        fails.append(f"一般人區（〇～四章）{n_chars:,} 字元 > {PLAIN_MAX_CHARS:,}（刪掉不影響決策的句子）")
    over = [f"{i + 1}（{len(lines[i])} 字）" for i in rows if len(lines[i]) > PLAIN_MAX_LINE]
    if over:
        fails.append(brief(over, f"一般人區單行超過 {PLAIN_MAX_LINE} 字（拆成兩行或刪字）"))
    stale = [str(i + 1) for i in rows if "⚠" in lines[i] or "(舊)" in lines[i] or "（舊）" in lines[i]
             or "種子" in lines[i]]
    if stale:
        fails.append(brief(stale, "一般人區不得出現 ⚠️、(舊)、(種子)（未證實、過舊、未核對的數字只能放佐證區）"))
    pats = jargon_patterns(cc)
    hits = []
    for k in keys:
        s, e = sec[k]
        hits += jargon_hits(lines[s + 1:e], s + 2, pats)
    if hits:
        fails.append(brief(hits, "一般人區禁用詞（改白話；必要時只在第一次出現處括號解釋）"))
    codes = [f"{i + 1}:{x}" for i in rows for x in TICKER_RE.findall(lines[i])]
    if codes:
        fails.append(brief(codes, "一般人區不得出現個股代號（只談房市與房地產信託整體）"))
    musts = ((BUY_CH, "NT$10 萬", "「每投入 NT$10 萬」收益換算"), (THERMO_CH, "上次：", "溫度計「上次：X」"))
    for k, must, why in musts:
        if k in sec and must not in "\n".join(lines[sec[k][0]:sec[k][1]]):
            fails.append(f"第{k}章缺{why}")
    if NEWS_CH in sec:
        s, e = sec[NEWS_CH]
        for sub in ("### 🟢 好消息", "### 🔴 壞消息"):
            if not any(lines[i].startswith(sub) for i in range(s, e)):
                fails.append(f"第{NEWS_CH}章缺小標 `{sub}`")
    if WATCH_CH in sec:
        s, e = sec[WATCH_CH]
        n = sum(bool(re.match(r"^\d\.\s*\*\*", lines[i])) for i in range(s, e))
        if n != 3:
            fails.append(f"第{WATCH_CH}章應剛好 3 件（`1. **日期｜事件**：…`），目前 {n} 件")
    return len(rows), n_chars


def check_plain(lines: list[str], sec: dict, cc: str, fails: list[str], warns: list[str]) -> None:
    """佐證區：白話重點零術語、一行數字不過多、術語都進辭典。"""
    pats = jargon_patterns(cc)
    plain_hits, dense, used = [], [], {}
    for k in BODY:
        if k not in sec:
            continue
        s, e = sec[k]
        for i in range(s, e):
            if PLAIN_HEAD in lines[i]:
                plain_hits += jargon_hits([lines[i]], i + 1, pats)
            if k not in ("十三", "十四") and not MONTH_RE.match(lines[i]):
                n_pct = len(VAL_RE.findall(lines[i]))
                if n_pct > MAX_PCT_PER_LINE:
                    dense.append(f"{i + 1}（{n_pct} 個 %）")
        for name, ln in first_jargon(lines, s + 1, e, pats).items():
            used.setdefault(name, ln)
    if plain_hits:
        fails.append(brief(plain_hits, f"「{PLAIN_HEAD}」句含術語（這句要零術語）"))
    if dense:
        warns.append(brief(dense, f"一行超過 {MAX_PCT_PER_LINE} 個百分比數字，一般人難讀（拆行或刪掉不影響判斷的）"))
    if GLOSSARY not in sec:
        return
    gs, ge = sec[GLOSSARY]
    gloss = "\n".join(lines[gs + 1:ge])
    by_name = dict(pats)
    missing = [f"{n}（第 {ln} 行）" for n, ln in used.items() if not by_name[n].search(gloss)]
    if missing:
        fails.append(brief(missing, "第五～十四章用到、但「附、名詞小辭典」沒收的術語（補一行白話）"))
    if not any(re.match(r"^\s*-\s*\*\*", x) for x in lines[gs + 1:ge]):
        fails.append("「附、名詞小辭典」沒有詞條（`- **白話名（英文）**：意思｜怎麼看：…`）")


# ───────────────────────── check ─────────────────────────
def cmd_check(a) -> int:
    cc = valid_cc(a.cc)
    path = Path(a.file).resolve() if a.file else REPO / f"{cc}_state" / "AnalysisResult.md"
    try:
        today = dt.date.fromisoformat(a.today) if a.today else dt.datetime.now(TZ8).date()
    except ValueError:
        sys.exit(f"[錯誤] --today 要寫成 YYYY-MM-DD：{a.today}")
    if not path.is_file():
        out(f"# check\n- ❌ 找不到檔案：{path}")
        return 1
    text = read_text(path)
    lines = text.splitlines()
    fails: list[str] = []
    warns: list[str] = []
    soft_fail = warns if a.draft else fails  # 寫作中可暫緩的問題

    # 1. 時間戳
    first = lines[0] if lines else ""
    m = STAMP_RE.match(first)
    if not m:
        soft_fail.append(f"第 1 行不是時間戳樣板 `> **更新時間（Last Updated）：yyyy/MM/dd HH:mm:ss (UTC+8)**`：{first[:60]}")
    else:
        try:
            d = dt.date(int(m.group(1)), int(m.group(2)), int(m.group(3)))
            if d != today:
                soft_fail.append(f"時間戳日期 {d} 不是今天（{today}）→ 全檔寫完後重取系統時間")
        except ValueError:
            soft_fail.append(f"時間戳日期不存在：{first[:60]}")
    n_stamp = sum("更新時間（Last Updated）" in line for line in lines)
    if n_stamp != 1:
        fails.append(f"時間戳出現 {n_stamp} 次（只能 1 次，不留版本歷史）")

    # 2. 主標題
    h1 = [i for i, line in enumerate(lines[:6]) if line.startswith("# ")]
    if not h1:
        fails.append("前 6 行找不到 `# ` 主標題")
    elif f"stateAnalysis {cc.upper()}" not in lines[h1[0]]:
        warns.append(f"主標題建議含「（stateAnalysis {cc.upper()}）」：{lines[h1[0]][:60]}")

    # 3. 骨架、前置三要素、〇章七欄
    sec = check_skeleton(lines, fails, warns)

    # 4. 逐行：長度、零表格、禁用空話、裝飾標題、樣板殘留、連續空行
    too_long, soft, tables, tabs, fences, banned, decor, holders, dblank = [], 0, [], [], [], [], [], [], []
    for no, line in enumerate(lines, 1):
        if no > 1 and not line.strip() and not lines[no - 2].strip():
            dblank.append(no)
        n_chars = len(line)
        if n_chars > MAX_LINE:
            too_long.append(f"{no}（{n_chars} 字）")
        elif n_chars > SOFT_LINE:
            soft += 1
        if line.count("|") >= 2 or "<table" in line.lower():
            tables.append(no)
        if "\t" in line:
            tabs.append(no)
        if line.lstrip().startswith(("```", "~~~")):
            fences.append(no)
        banned += [f"{no}:{b}" for b in BANNED if b in line]
        if line.lstrip().startswith("#"):
            decor += [f"{no}:{w}" for w in DECOR_HEADING if w in line]
        if no > 1:  # 第 1 行由時間戳檢查負責
            holders += [f"{no}:{x}" for x in PLACEHOLDER_RE.findall(line)[:2]]
    if too_long:
        fails.append(brief(too_long, f"單行超過 {MAX_LINE} 字（拆行或刪字）"))
    if soft:
        warns.append(f"{soft} 行超過 {SOFT_LINE} 字（建議拆短）")
    if tables:
        fails.append(brief(tables, "疑似表格（ASCII `|` ≥ 2 個或 <table>，改寫成 key-value）"))
    if tabs:
        fails.append(brief(tabs, "含 Tab（疑似對齊假表格）"))
    if fences:
        fails.append(brief(fences, "含 code block（輸出檔不用 code block，引用原文改用 >）"))
    if banned:
        fails.append(brief(banned, "禁用空話／形容詞堆疊"))
    if decor:
        fails.append(brief(decor, "裝飾標題"))
    if holders:
        soft_fail.append(brief(holders, "樣板殘留 `< >`（換成真實內容或 N/A（原因））"))
    if dblank:
        warns.append(brief(dblank, "連續空行（浪費行數，刪掉）"))

    # 5. 全檔上限
    n_lines, n_text = len(lines), len(text)
    if n_lines > MAX_LINES:
        fails.append(f"全檔 {n_lines} 行 > {MAX_LINES}（看下方「行數預算」，依 SKILL.md §7 刪減順序刪到合格）")
    elif n_lines > SOFT_LINES:
        warns.append(f"全檔 {n_lines} 行 > 目標 {SOFT_LINES}")
    if n_text > MAX_CHARS:
        fails.append(f"全檔 {n_text:,} 字元 > {MAX_CHARS:,}")
    budget_lines, budget_warns = budget_report(lines)
    warns += budget_warns

    # 6. 一般人區（〇～四章）
    plain_lines, plain_chars = check_plain_zone(lines, sec, cc, fails)

    # 7. 佐證區每章「白話重點」要在章首（越重要越上面）
    no_concl = [k for k in NEED_CONCLUSION if k in sec and not any(
        PLAIN_HEAD in lines[i] for i in range(sec[k][0], min(sec[k][0] + 5, sec[k][1])))]
    if no_concl:
        warns.append(f"這些章開頭 4 行內沒有「**{PLAIN_HEAD}**：」：第" + "、".join(no_concl) + "章")

    # 7b. 佐證區：白話重點零術語；辭典涵蓋術語；一行數字不過多
    check_plain(lines, sec, cc, fails, warns)

    # 8. 五個強制輸出行（要在指定章、且放章首）
    for name, pat, want in FORCED:
        locs = [i for i, line in enumerate(lines) if pat.search(line)]
        if not locs:
            fails.append(f"缺強制輸出行：`- **{name}**：…`（格式見 references/output_template.md）")
            continue
        if want in sec:
            inside = [i for i in locs if sec[want][0] <= i < sec[want][1]]
            if not inside:
                warns.append(f"強制輸出行 **{name}** 應寫在第{want}章")
            elif inside[0] - sec[want][0] > FORCED_TOP:
                warns.append(f"強制輸出行 **{name}** 在第{want}章第 {inside[0] - sec[want][0]} 行，"
                             f"應放章首（白話重點下一行）")
        if name == "五盞燈":
            for i in locs:
                g, y, r = map(int, pat.search(lines[i]).groups())
                if g + y + r != 5:
                    fails.append(f"第 {i + 1} 行：五盞燈 {g} 綠＋{y} 黃＋{r} 紅 ≠ 5")

    # 9. 第十章 REIT 市場整體、燈號一致、不得有個股燈號
    check_market(lines, sec, fails, warns)

    # 9a. 房價走勢圖（草稿在暫存目錄時，改看 {cc}_state）
    check_chart(lines, sec, REPO / f"{cc}_state" if a.draft else path.parent, soft_fail)

    # 9b. 給 AI 看的集中在第十五章
    check_ai(lines, sec, fails)

    # 10. 長序列格式與長度
    blocks, errs = parse_series(lines)
    fails += errs
    for b in blocks:
        want = series_len(b["title"])
        n_m = len(b["months"])
        if want and n_m < want:
            warns.append(f"第 {b['line']} 行序列只有 {n_m} 個月（應 {want}）→ 缺口寫進第十五章的待辦")
        elif want and n_m > want:
            warns.append(brief(b["months"][:n_m - want], f"第 {b['line']} 行序列 {n_m} 個月 > {want}，刪最舊 {n_m - want} 個月"))
        if b["gaps"]:
            warns.append(brief(b["gaps"], f"第 {b['line']} 行序列缺月份（補 N/A 列）"))
    for label in ("房價", "租金"):
        if AI_CH in sec and not any(label in b["title"] and sec[AI_CH][0] < b["line"] <= sec[AI_CH][1] for b in blocks):
            warns.append(f"第{AI_CH}章找不到「{label} … MoM 序列」區塊（SKILL.md §5.4 格式），series 算不到")

    # 輸出
    longest = max((len(x) for x in lines), default=0)
    out(f"# check{'（draft）' if a.draft else ''} — {path}（今天 {today}｜cc={cc}）")
    plain_cap = sum(BUDGET[k] for k in PLAIN)
    out(f"- 行數 {n_lines}/{MAX_LINES}｜字元 {n_text:,}/{MAX_CHARS:,}｜最長行 {longest} 字"
        f"｜一般人區（〇～四章）{plain_lines}/{plain_cap} 行、{plain_chars:,}/{PLAIN_MAX_CHARS:,} 字元")
    return report("check", fails, warns, budget_lines)


# ───────────────────────── budget ─────────────────────────
def cmd_budget(a) -> int:
    path = Path(a.file).resolve()
    if not path.is_file():
        out(f"# budget\n- ❌ 找不到檔案：{path}")
        return 1
    lines = read_text(path).splitlines()
    out(f"# budget — {path}")
    rows, _ = budget_report(lines)
    for x in rows:
        out(x)
    return 1 if len(lines) > MAX_LINES else 0


# ───────────────────────── series ─────────────────────────
def cmd_series(a) -> int:
    path = Path(a.file).resolve()
    if not path.is_file():
        out(f"# series\n- ❌ 找不到檔案：{path}")
        return 1
    lines = read_text(path).splitlines()
    blocks, errors = parse_series(lines)
    out(f"# series — {path}")
    out(f"- 達標月：MoM ≥ {pct(THRESHOLD)}；N/A 不算達標；最近 12 個月連續 N/A ≥ 3 的地區不得參與判定")
    if errors:
        out("## 格式錯誤（先修正，結果才可信）")
        for e in errors:
            out(f"  - {e}")
    if not blocks:
        out("- 找不到「MoM 序列」區塊（格式見 SKILL.md §5.4）")
        return 1
    results = []
    for b in blocks:
        months = b["months"]
        out(f"## {b['title']}（第 {b['line']} 行）")
        if not months:
            out("- 沒有可用的月份資料")
            continue
        n_na = sum(v is None for row in b["values"] for v in row)
        out(f"- 期間：{months[0]} ～ {months[-1]}，共 {len(months)} 個月｜缺月 {len(b['gaps'])}｜N/A {n_na} 格"
            "｜Idx 以首月 = 100 串接 (估)")
        want = series_len(b["title"])
        if want and len(months) > want:
            out(f"- ⚠️ 超過 {want} 個月：寫回 <OUT> 時刪最舊 {len(months) - want} 個月（SKILL.md §5.4，序列長度固定）")
        stats = {}
        full_m, full_v = fill_gaps(months, b["values"], len(b["regions"]))
        for k, reg in enumerate(b["regions"]):
            st = region_stats(full_m, [row[k] for row in full_v])
            stats[reg] = st
            flag = "" if st["eligible"] else "｜⚠️ 最近 12 個月連續 N/A ≥ 3，不得參與判定"
            out(f"- {reg}：累計 {pct(st['cum'], True)}｜自高點 {pct(st['from_peak'], True)}（高點 {st['peak_m']}）"
                f"｜自低點 {pct(st['from_trough'], True)}（低點 {st['trough_m']}）｜近 6 月均 {pct(st['avg6'])}"
                f"｜最新 {pct(st['last'])}（{st['last_m']}）｜YoY(估) {pct(st['yoy'], True)}"
                f"｜連續達標 {st['streak']} 月 → 4 個月 {mark(st['pass4'])}｜5 個月 {mark(st['pass5'])}{flag}")
            out("  - 最近 5 個月（舊 → 新）：" + "｜".join(pct(v) for v in st["last5"]))
        for n_rule, key in ((4, "pass4"), (5, "pass5")):
            ok = [r for r, st in stats.items() if st[key]]
            out(f"- {n_rule} 個月達標：{len(ok)}/{len(stats)} 區（"
                + "、".join(f"{r}{mark(st[key])}" for r, st in stats.items()) + "）")
        results.append((b["title"], stats, months[-1]))
    price = next((r for r in results if "房價" in r[0]), None)
    rent = next((r for r in results if "租金" in r[0]), None)
    if price and rent:
        out("## 房價 × 租金聯合判定（4 個月規則）")
        if price[2] != rent[2]:
            out(f"- ⚠️ 最新月份不同：房價 {price[2]}、租金 {rent[2]}（各用自己最近 4 個月判定，正文要註明）")
        common = [r for r in price[1] if r in rent[1]]
        if not common:
            out("- 兩個序列沒有同名地區 → 地區名稱要一字不差（SKILL.md §5.4）")
        else:
            ok = [r for r in common if price[1][r]["pass4"] and rent[1][r]["pass4"]]
            for r in common:
                out(f"- {r}：房價 {mark(price[1][r]['pass4'])}｜租金 {mark(rent[1][r]['pass4'])} → 聯合 {mark(r in ok)}")
            out(f"- 聯合通過 {len(ok)}/{len(common)} 區 → " + ("≥ 3 區＝確認" if len(ok) >= 3 else "< 3 區＝未確認"))
    return 1 if errors else 0


# ───────────────────────── selftest ─────────────────────────
BUDGET_LINE_RE = re.compile(r"^- (前置|(十五|十四|十三|十二|十一|十|〇|一|二|三|四|五|六|七|八|九|附)、(.+?))：≤ (\d+) 行\s*$")


def cmd_selftest(_a) -> int:
    fails: list[str] = []
    warns: list[str] = []
    out(f"# selftest — {SKILL_DIR}")

    # 1. SKILL.md 大小與 §4.1 預算
    text = read_text(SKILL_DIR / "SKILL.md")
    if len(text) > SKILL_MAX_CHARS:
        fails.append(f"SKILL.md {len(text):,} 字元 > {SKILL_MAX_CHARS:,}（Read 工具會截斷；內容移到 references/）")
    got = {}
    for line in text.splitlines():
        m = BUDGET_LINE_RE.match(line)
        if not m:
            continue
        key = PRE if m.group(1) == "前置" else m.group(2)
        got[key] = int(m.group(4))
        if m.group(2) and m.group(3) != TITLES.get(m.group(2)):
            fails.append(f"SKILL.md §4.1 標題「{m.group(1)}」≠ TITLES「{m.group(2)}、{TITLES.get(m.group(2))}」")
    if got != BUDGET:
        diff = [k for k in list(BUDGET) + [k for k in got if k not in BUDGET] if got.get(k) != BUDGET.get(k)]
        fails.append("SKILL.md §4.1 預算與 BUDGET 不一致：" + "、".join(
            f"{k}（SKILL {got.get(k)}／BUDGET {BUDGET.get(k)}）" for k in diff))
    total = re.search(r"合計 (\d+) 行", text)
    if not total or int(total.group(1)) != sum(BUDGET.values()):
        fails.append(f"SKILL.md「合計 X 行」應為 {sum(BUDGET.values())}")

    # 2. 樣板
    if not TPL.is_file():
        fails.append(f"找不到樣板：{TPL}")
    else:
        body = template_body("jp").splitlines()
        tf: list[str] = []
        tw: list[str] = []
        sec = check_skeleton(body, tf, tw)
        fails += [f"樣板：{x}" for x in tf]
        warns += [f"樣板：{x}" for x in tw]
        for name, _pat, want in FORCED:
            locs = [i for i, x in enumerate(body) if f"**{name}**：" in x]
            if not locs:
                fails.append(f"樣板缺強制輸出行 **{name}**")
            elif want in sec and not any(sec[want][0] <= i < sec[want][1] for i in locs):
                fails.append(f"樣板的強制輸出行 **{name}** 不在第{want}章")
        rf: list[str] = []
        check_market(body, sec, rf, [])
        fails += [f"樣板第{MARKET_CH}章：{x}" for x in rf]
        af: list[str] = []
        check_ai(body, sec, af)
        fails += [f"樣板：{x}" for x in af]
        cf: list[str] = []
        check_chart([x for x in body if CHART_FILE not in x], sec, TPL.parent, cf)  # 沒放圖
        check_chart(body, sec, TPL.parent, cf)  # 有放圖，但旁邊沒有圖檔
        if len(cf) != 2 or "缺房價走勢圖" not in cf[0] or "圖檔不存在" not in cf[1]:
            fails.append("check_chart：樣板第一章要放圖；沒放圖、沒圖檔時要各報 1 個 FAIL")
        cf = []
        check_chart([x for x in body if "📈" not in x], sec, TPL.parent, cf)
        if not any("📈" in x for x in cf):
            fails.append("check_chart：有圖但缺 📈 摘要時要 FAIL")
        cut = next(i for i, x in enumerate(body) if x == ai_link(PRICE_CH))
        broken = body[:cut] + ["- **口徑**：x"] + body[cut + 1:]
        af = []
        check_ai(broken, section_map(broken), af)
        if len(af) != 2:
            fails.append("check_ai：第七章缺連結、又寫了口徑時，要各報 1 個 FAIL")
        over = [f"{label} {used}/{cap}" for _k, label, used, cap in chapter_usage(body) if used > cap]
        if over:
            fails.append("樣板本身就超出行數預算：" + "、".join(over))

    # 3. 國家模組與禁用詞
    # 國家模組檔名＝2～3 個小寫字母（SKILL.md §1）；其他參考檔（chapter_guide、maintenance⋯）不是國家
    refs = {p.stem for p in (SKILL_DIR / "references").glob("*.md") if re.fullmatch(r"[a-z]{2,3}", p.stem)}
    for cc in COUNTRY_JARGON:
        if cc not in refs:
            fails.append(f"COUNTRY_JARGON 有 {cc}，但缺 references/{cc}.md")
    for cc in sorted(refs - set(COUNTRY_JARGON)):
        warns.append(f"references/{cc}.md 存在，但 COUNTRY_JARGON 沒有 {cc}（一般人區只套共通禁用詞）")
    for cc in sorted(refs):
        ref = read_text(SKILL_DIR / "references" / f"{cc}.md")
        for must in ("REIT 市場口徑", "市場燈號國家條件", "分批建倉點", "發布行事曆", "預扣稅率",
                     "一般人區加碼禁用詞", "五盞燈", "四階段"):
            if must not in ref:
                fails.append(f"references/{cc}.md 缺「{must}」")

        line = next((x for x in ref.splitlines() if "**一般人區加碼禁用詞**" in x), "")
        lost = [w for w in COUNTRY_JARGON.get(cc, []) if w not in line]
        if lost:
            fails.append(f"references/{cc}.md「一般人區加碼禁用詞」沒寫到：" + "、".join(lost) + "（COUNTRY_JARGON 會擋）")
    ban = text.partition("### 5.8 ")[2].partition("\n## ")[0]
    lost = [w for w in COMMON_JARGON if w.lower() not in ban.lower()]
    if lost:
        fails.append("SKILL.md §5.8 沒寫到 COMMON_JARGON 的：" + "、".join(lost))

    # 4. 計算與比對
    demo = ["- **租金 60 個月 MoM 序列（甲｜乙；新 → 舊）**", "  - 2026-06：+0.10%｜−0.10%", "  - 2026-05：+0.10%｜−0.10%",
            "  - 2026-03：+0.10%｜−0.10%", "  - 2026-02：+0.10%｜−0.11%"]
    b = parse_series(demo)[0][0]
    full_m, full_v = fill_gaps(b["months"], b["values"], 2)
    if len(full_m) != 5 or region_stats(full_m, [r[0] for r in full_v])["pass4"]:
        fails.append("series：中間缺一個月時不可算連續 4 個月達標")
    demo[3:3] = ["  - 2026-04：+0.10%｜−0.10%"]
    b = parse_series(demo)[0][0]
    if [region_stats(b["months"], [r[k] for r in b["values"]])["streak"] for k in (0, 1)] != [5, 4]:
        fails.append("series：達標門檻 −0.10% 或連續月數算錯")
    for wrong in ("  - 2026-4：+0.10%｜−0.10%", "  - 2026/04：+0.10%｜−0.10%"):
        blocks, errs = parse_series(demo[:3] + [wrong] + demo[4:])
        if len(errs) != 1 or len(blocks[0]["months"]) != 4:
            fails.append(f"series：月份格式寫錯（{wrong.strip()[:8]}）要報錯，而且後面的月份要照讀")
    tick = {"某某（401A）": 1, "（00823）": 1, "2971.T": 1, "401A.T": 1, "負債 46.8%": 0, "（12-23）": 0}
    fails += [f"TICKER_RE 對「{s}」判斷錯" for s, want in tick.items() if bool(TICKER_RE.search(s)) != bool(want)]

    for field in ("整體看法", "市場燈號"):
        demo = ["## 二、x", f"- **{field}**：🟢 可分批買", "## 十、x", "- **市場燈號**：🔴 先避開"]
        got: list[str] = []
        check_market(demo, section_map(demo), got, [])
        if not any("第二章整體看法" in x for x in got):
            fails.append(f"第二章（{field}）與第十章燈號不同時要 FAIL")

    # 5. 兩份 Skill 相同
    s = SKILL_DIR.as_posix()
    twin = Path(s.replace("/.claude/", "/.agents/") if "/.claude/" in s else s.replace("/.agents/", "/.claude/"))
    if twin == SKILL_DIR or not twin.is_dir():
        warns.append(f"找不到另一份 Skill 目錄：{twin}")
    else:
        def walk(root: Path):
            return sorted(p.relative_to(root).as_posix() for p in root.rglob("*")
                          if p.is_file() and "__pycache__" not in p.parts)
        a, b = walk(SKILL_DIR), walk(twin)
        if a != b:
            fails.append("兩份 Skill 檔案清單不同：" + "、".join(sorted(set(a) ^ set(b))))
        diff = [f for f in set(a) & set(b) if not filecmp.cmp(SKILL_DIR / f, twin / f, shallow=False)]
        if diff:
            fails.append("兩份 Skill 內容不同：" + "、".join(sorted(diff)) + f"（同步到 {twin}）")

    out(f"- SKILL.md {len(text):,}/{SKILL_MAX_CHARS:,} 字元｜預算合計 {sum(BUDGET.values())} 行"
        f"｜國家模組 {', '.join(sorted(refs))}")
    return report("selftest", fails, warns)


def main() -> int:
    ap = argparse.ArgumentParser(description="stateAnalysis helper（不寫入 repo）")
    sub = ap.add_subparsers(dest="cmd", required=True)
    k = sub.add_parser("skeleton", help="產生 AnalysisResult.md 草稿（stdout）")
    k.add_argument("--cc", required=True, help="國家代碼，如 jp、hk")
    s = sub.add_parser("series", help="計算長序列 4／5 個月規則")
    s.add_argument("--file", required=True)
    b = sub.add_parser("budget", help="逐章行數預算（寫作中隨時跑）")
    b.add_argument("--file", required=True)
    c = sub.add_parser("check", help="驗證 {cc}_state/AnalysisResult.md")
    c.add_argument("--cc", required=True, help="國家代碼，如 jp、hk")
    c.add_argument("--file", help="預設 <REPO>/{cc}_state/AnalysisResult.md")
    c.add_argument("--today", help="YYYY-MM-DD，預設今天（UTC+8）")
    c.add_argument("--draft", action="store_true", help="寫作中：時間戳、樣板殘留降為 WARN")
    sub.add_parser("selftest", help="維護自檢（SKILL、樣板、腳本、兩份 Skill 同步）")
    a = ap.parse_args()
    return {"skeleton": cmd_skeleton, "series": cmd_series, "budget": cmd_budget,
            "check": cmd_check, "selftest": cmd_selftest}[a.cmd](a)


if __name__ == "__main__":
    sys.exit(main())
