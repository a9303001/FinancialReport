#!/usr/bin/env python3
"""check_result.py — 驗收 StockAnalysis 產出的 AnalysisResult.md 版面。

對應 SKILL.md：§4（段落標題與順序、第 1 段十欄）、§5.3（零表格）、§6.5（決策區每行 ≤ 120 字元、不寫空話）、
§8.3（全檔 ≤ 800 行、各段行數預算）、§3.3.3／§3.3.4（F10：第 4 段有「FCF 判讀」一行，金融業可寫 FCF 不適用；全檔不寫每股 FCF 中位數與常態 FCF Yield）、
§3.2（F11：不做技術分析，擋線型、指標、量價、52 週高低、短線籌碼用語；可能是基本面的「量能」「距高點」只提醒 W05）、
§4.4／§5.1.1（F12：口徑聲明給 AI 看，只能放第 12 段）、
§3.3.4／§4.3（F13：FCF 還原算式給 AI 看，只能放第 12 段的「第 4 段：計算過程」）、
§4.3（F14：4.1 只放結果與判讀，不寫公式與代入算式）、
§4（F15：第 1–11 段只給人看；給 AI 看的全部放第 12 段，每塊有錨點 `<a id="ai-N"></a>`；第 4–11 段最後一行是連結，第 1–3 段沒有連結；
第 5 段來源欄、第 1–11 段的本機檔名與 Skill 名稱都只能放第 12 段）、
§4.3（F16：第 4 段第一個小節是合併後的「4.1 每股數據與必備數據」，底下依序分四組，REIT 多一組）。
只檢查「看得到的版面」，不檢查數字對不對。

用法：
  python3 check_result.py <COMPANY_FOLDER 或 .md 路徑> [更多路徑 ...] [--extra N]
  python3 check_result.py selftest

  --extra N   呼叫方的 EXTRA_ANALYSIS 題數；N > 0 時要求第 2 段有「### 你問的問題」且至少 N 行答案。

結束碼：0＝全部 0 FAIL；1＝有 FAIL；2＝參數或檔案錯誤。改 SKILL.md §4 或 references/writing_rules.md §6.5／§8.3.1 時要同步改本檔常數並跑 selftest。
"""
from __future__ import annotations

import os
import re
import sys
from datetime import datetime
from pathlib import Path

REPO = Path(__file__).resolve().parents[4]  # <REPO>/.claude/skills/StockAnalysis/scripts/check_result.py
DEFAULT_NAME = "AnalysisResult.md"

TS_RE = re.compile(r"^> \*\*更新時間（Last Updated）：\d{4}/\d{2}/\d{2} \d{2}:\d{2}:\d{2} \(UTC\+8\)\*\*")
H2_RE = re.compile(r"^## (\d+)\. (.+?)\s*$")
FIELD_RE = re.compile(r"^- \*\*(.+?)\*\*：(.*)$")
TABLE_ROW_RE = re.compile(r"^\s*\|.*\|\s*$")
# SKILL.md §3.3.4：第 4 段必須有 `- **FCF 判讀**：`（給人看）
FCF_READ_RE = re.compile(r"^- \*\*FCF 判讀[^*]*\*\*：\s*\S")
# SKILL.md §3.3：已移除的指標（每股／每口／每單位 FCF 中位數，以及用它算的常態 FCF Yield）；「FCF Margin 中位數」不受影響
FCF_MEDIAN_RE = re.compile(r"(每股|每口|每單位) ?FCF ?(的 ?)?([（(]?近? ?[5五] ?年[）)]? ?(的 ?)?)?中位|常態 ?FCF ?Yield")
# SKILL.md §3.3.4：FCF 算式（FCF 還原小標，或「FY20XX：OCF … − CapEx …」逐年算式）只放第 12 段的「第 4 段：計算過程」
FCF_CALC_RE = re.compile(r"^- \*\*[^*]*FCF[^*]*(還原|OCF [−–-] CapEx，)|^\s+- (FY\d{4}|TTM)[^：]*：.*OCF.*[−–-].*(CapEx|CAPEX)")
# SKILL.md §4.3：4.1 不寫計算過程。先拿掉每股口徑（每股 ÷ 15.20 億股），再找公式字樣、代入算式、CAGR 次方式；
# 沒有代入數字的比率名稱（DPU ÷ EPU、NOI ÷ 取得價 5.6%）不算。
SEC41_RE = re.compile(r"^### 4\.1 每股數據與必備數據")
OLD4_RE = re.compile(r"^### 4\.\d (每股化總覽|必備數據)")  # 合併前的舊小節
GROUPS4 = ["#### 現在貴不貴", "#### 賺多少、長多快", "#### 財務體質", "#### 真現金"]  # 必有且順序固定；REIT 最後多一組
GROUP_REIT = "#### REIT 配息與物業"
PER_SHARE_RE = re.compile(r"(?:每(?:股|口|單位)|統一)[^｜（）]{0,6}÷ ?[\d,.]+ ?(?:億|萬|千|百萬)?(?:股|口|單位|基金單位)")
CALC41_RE = re.compile(
    r"公式[^：｜，）]{0,4}：|營業利益率 ?÷ ?稅前淨利率|÷ ?[\d(（]|\)\^\(|"
    r"\d[\d,.]*[%倍]?(?: ?(?:兆|億|百萬|萬|千))?(?: ?(?:HKD|RMB|TWD|USD|JPY|元))?[）)]? ?÷"
)
# SKILL.md §3.3.2：金融業以一行「FCF⋯：不適用」取代
FCF_NA_RE = re.compile(r"^\s*- \*\*[^*]*FCF[^*]*\*\*：\s*不適用")
# SKILL.md §4.4／§5.1.1：口徑聲明只放第 12 段，別段不可再有口徑聲明小標
CALIBER_H_RE = re.compile(r"^#{3,6} .*口徑聲明")
CALIBER_SHARES_RE = re.compile(r"^- \*\*股數[^*]*\*\*：")
TABLE_SEP_RE = re.compile(r"^\s*\|?\s*:?-{3,}:?\s*(\|\s*:?-{3,}:?\s*)+\|?\s*$")
# SKILL.md §3.2：不做技術分析。只收不會誤殺基本面寫法的用語
# （「主力產品」「量價齊揚」「移動平均法」「壓力區間」「籌碼」語意太寬，不列入）。
TECH_RE = re.compile(
    r"(?<![A-Za-z])K ?線|均線|\d+ ?日線|[月季年]線(?!上|下|圈)|黃金交叉|死亡交叉|MACD|(?<![A-Za-z])RSI(?![A-Za-z])|KD ?值|KD 指標|布林通道|"
    r"頭肩[頂底]|(?<![A-Za-z])W ?底|(?<![A-Za-z])M ?頭|三角收斂|趨勢線|支撐位|壓力位|波浪理論|費波那契|Fibonacci|超買|超賣|一目均衡|"
    r"ゴールデンクロス|デッドクロス|移動平均線|52 ?週|52-week|爆量|成交量縮|量縮至|(?<!平)均量|融資融券|融資餘額|券資比|信用倍率|"
    r"三大法人|外資買超|外資賣超|投信買超|投信賣超|技術線型|技術指標|技術分析|技術面(?!臨)|"
    r"跳空|成交量能|乖離率|(?:股價|現價|收盤價?)[^，。；｜]{0,12}[距較離自從][^，。；｜]{0,10}[高低]點|"
    r"(?:股價|現價|收盤價?)[^，。；｜]{0,6}創[^，。；｜]{0,6}新[高低]"
)
# 產能「量能」、漿價「距高點」也可能是基本面，只提醒（W05）、不擋
TECH_WARN_RE = re.compile(r"量能(?!源)|[距離](?:歷史|歷年|前波|波段|近期|年內|今年|\d+ ?月)?[高低]點")
TECH_OK = "不做技術分析"  # §3.2：回答 EXTRA_ANALYSIS 技術面提問的固定句型

# SKILL.md §4 段落標題（照抄）；第 9 段可省略；第 7 段（公式還原）與第 13 段（計算過程）都已併入第 12 段，段號不再使用
TITLES = {
    1: "投資結論（30 秒）",
    2: "本輪新事與你問的問題",
    3: "利多與風險速覽",
    4: "關鍵數字",
    5: "多空詳細",
    6: "深入分析",
    8: "財報搜尋狀態",
    9: "流通股數變化",
    10: "輿情彙整",
    11: "變更摘要與資料缺口",
    12: "給 AI 看（投資人可以略過）",
}
MERGED = {7, 13}  # 已併入第 12 段的舊段號
# SKILL.md §4：第 1–11 段只給人看，給 AI 看的集中在第 12 段，用錨點連過去
AI_SECTION = 12
AI_GUIDE = "> 以下給 AI 重算、核對與下一輪更新用，投資人可以略過。"
AI_TITLES = {4: "計算過程", 5: "逐則來源", 6: "推導算式與產業 Skill", 8: "搜尋過程與來源",
             9: "股數序列與換算", 10: "貼文編號與搜尋紀錄", 11: "資料缺口與下一輪待補"}  # 第 9 段可整段省略，只檢查有寫的
AI_ANCHOR_RE = re.compile(r'^<a id="ai-(\d+)"></a>$')
AI_HREF_RE = re.compile(r"\]\(#ai-(\d+)\)")
AI_OLD_H3 = "### 🤖 給 AI 看"  # 舊版放在各段最下面的 AI 區


def ai_link(n: int) -> str:
    """第 n 段最後一行的連結。"""
    return f"> 🤖 給 AI 看：[{AI_TITLES[n]}](#ai-{n})" + ("｜[口徑聲明](#ai-12)" if n == 4 else "")


def ai_heading(n: int) -> str:
    """第 12 段裡第 n 段那一塊的標題；12 是口徑聲明。"""
    return "### 口徑聲明" if n == AI_SECTION else f"### 第 {n} 段：{AI_TITLES[n]}"


# 只能放 AI 區的條目：標籤 → 段號
AI_ONLY = {"載入 Skill": 6, "資料缺口與待補": 11}
# 第 5 段的來源欄（含「性質／重要性／日期／來源」這種合併欄）只能放 AI 區
SOURCE_FIELD = re.compile(r"^\s*- \*\*(?:[^*]*／)?來源\*\*")
# 第 1–11 段不寫本機檔名、Skill 名稱與參數名稱，因為投資人用不到
LOCAL_FILE = re.compile(r"`[^`]+\.(?:md|pdf|html?)`")
AI_WORD = re.compile(r"EXTRA_ANALYSIS|sector\.md|sector-[a-z]+|SKILL|[Ss]kill §|`StockAnalysis`")
OPTIONAL = {9}
# SKILL.md §4.2 第 1 段十欄（順序固定）
CARD_FIELDS = [
    "結論", "一句話看懂公司", "現在貴不貴", "最大利多", "最大風險",
    "下一個關鍵日期", "還沒買的人", "已經持有的人", "跟上次比", "資料與口徑",
]
ACTIONS = ("分批買進", "買進", "續抱", "觀望", "減碼", "避開")
VAGUE = ("持續觀察", "審慎樂觀", "有待觀察", "值得關注")
NEWS_H3 = "### 本輪最重要的 3 件新事"
ASK_H3 = "### 你問的問題"
# SKILL.md §8.3.1 行數預算（建議值，超過只 WARN）；1 含時間戳與主標題（第 0–1 段合計）
BUDGET = {1: 20, 2: 30, 3: 30, 4: 90, 5: 100, 6: 180, 8: 10, 9: 12, 10: 65, 11: 15, 12: 218}
MAX_LINES = 800
DECISION_MAX = 120
OTHER_MAX = 200


def count_lines(text: str) -> int:
    """與 `awk 'END{print NR}'` 相同：末行沒換行也算一行。"""
    if not text:
        return 0
    return text.count("\n") + (0 if text.endswith("\n") else 1)


def check_text(text: str, extra: int = 0) -> tuple[list[str], list[str], str]:
    fails: list[str] = []
    warns: list[str] = []
    lines = text.split("\n")
    if lines and lines[-1] == "":
        lines = lines[:-1]
    nr = count_lines(text)

    # F01 時間戳
    if not lines or not TS_RE.match(lines[0]):
        fails.append("F01 第 1 行不是時間戳 `> **更新時間（Last Updated）：yyyy/MM/dd HH:mm:ss (UTC+8)**`（§4.1）")
    else:
        try:
            datetime.strptime(lines[0].split("：", 1)[1][:19], "%Y/%m/%d %H:%M:%S")
        except ValueError:
            fails.append(f"F01 時間戳的日期或時間不存在：{lines[0][:60]}（§4.1）")
    n_ts = sum("更新時間（Last Updated）" in ln for ln in lines)
    if n_ts > 1:
        fails.append(f"F01 時間戳出現 {n_ts} 次，全檔只能 1 行（§4）")

    # 掃描：code fence、標題位置
    in_fence = False
    fence = []
    h1_idx = None
    h2: list[tuple[int, int, str]] = []  # (行 index, 段號, 標題)
    for i, ln in enumerate(lines):
        if ln.lstrip().startswith("```"):
            in_fence = not in_fence
            fence.append(True)
            continue
        fence.append(in_fence)
        if in_fence:
            continue
        if ln.startswith("# ") and h1_idx is None:
            h1_idx = i
        m = H2_RE.match(ln)
        if m:
            h2.append((i, int(m.group(1)), m.group(2)))
        elif ln.startswith("## "):
            warns.append(f"W03 L{i+1} 未編號的 ## 標題「{ln[3:40]}」：段落標題要照 §4 清單")

    # F02 主標題
    if h1_idx is None or not lines[h1_idx].rstrip().endswith("投資分析"):
        fails.append("F02 缺主標題 `# {公司名稱}（{代碼}．{交易所}）投資分析`（§4）")

    # F03 段落標題與順序
    nums = [n for _, n, _ in h2]
    for n, title in TITLES.items():
        if n not in nums and n not in OPTIONAL:
            fails.append(f"F03 缺段落 `## {n}. {title}`（§4）")
    if len(nums) != len(set(nums)):
        fails.append(f"F03 段號重複：{nums}")
    if nums != sorted(nums):
        fails.append(f"F03 段落順序錯：{nums}，必須由小到大（§4）")
    for i, n, title in h2:
        if n in TITLES and title != TITLES[n]:
            fails.append(f"F03 L{i+1} 第 {n} 段標題應為「{TITLES[n]}」，實際「{title}」")
        if n not in TITLES:
            fails.append(f"F03 L{i+1} 未定義的段號 {n}" + ("：計算過程已併入第 12 段（§4）" if n in MERGED else ""))

    def section(n: int) -> tuple[int, int] | None:
        for k, (i, num, _) in enumerate(h2):
            if num == n:
                end = h2[k + 1][0] if k + 1 < len(h2) else len(lines)
                return i, end
        return None

    # 第 12 段拆成錨點區塊：段號 → [(錨點行, 結束行)]
    s12 = section(AI_SECTION)
    anchors = [(i, int(m.group(1))) for i in range(s12[0] + 1, s12[1]) if not fence[i]
               for m in [AI_ANCHOR_RE.match(lines[i])] if m] if s12 else []
    blocks: dict[int, tuple[int, int]] = {}
    for k, (i, n) in enumerate(anchors):
        blocks.setdefault(n, (i, anchors[k + 1][0] if k + 1 < len(anchors) else s12[1]))

    def in_ai(n: int, i: int) -> bool:
        return n in blocks and blocks[n][0] < i < blocks[n][1]

    # F15 第 1–11 段只給人看，給 AI 看的集中在第 12 段
    want = [AI_SECTION] + [n for n in AI_TITLES if n in nums]
    if s12:
        body12 = [lines[i] for i in range(s12[0] + 1, s12[1]) if lines[i].strip()]
        if not body12 or body12[0] != AI_GUIDE:
            fails.append(f"F15 L{s12[0]+1} 第 12 段標題下缺固定導讀 `{AI_GUIDE}`（§4）")
        got = [n for _, n in anchors]
        for n in want:
            if n not in got:
                fails.append(f'F15 第 12 段缺 `<a id="ai-{n}"></a>`＋`{ai_heading(n)}`（§4）')
        for n in sorted(set(got)):
            if got.count(n) > 1:
                fails.append(f"F15 第 12 段錨點 ai-{n} 出現 {got.count(n)} 次（§4）")
            if n not in want:
                fails.append(f"F15 第 12 段錨點 ai-{n} 沒有對應的段落（§4）")
        if [n for n in got if n in want] != [n for n in want if n in got]:
            fails.append(f"F15 第 12 段順序應為口徑聲明 → 第 4–11 段，實際 {got}（§4）")
        for n, (a, b) in blocks.items():
            if n not in want:
                continue
            body = [lines[i] for i in range(a + 1, b) if lines[i].strip()]
            if not body or body[0] != ai_heading(n):
                fails.append(f"F15 L{a+1} 錨點 ai-{n} 下一行應為 `{ai_heading(n)}`（§4）")
            if not any(not x.startswith("#") for x in body):
                fails.append(f"F15 L{a+1} `{ai_heading(n)}` 沒有內容；沒有就寫一行「無」（§4）")
    for n in sorted(set(nums) & set(AI_TITLES)):
        s = section(n)
        idx = [i for i in range(s[0] + 1, s[1]) if lines[i].strip()]
        if not idx or lines[idx[-1]] != ai_link(n):
            fails.append(f"F15 第 {n} 段最後一行應為連結 `{ai_link(n)}`（§4）")
        elif not any(not lines[i].startswith("#") for i in idx[:-1]):
            fails.append(f"F15 第 {n} 段連結上面沒有給人看的內容（§4）")
    ai_from = s12[0] if s12 else len(lines)
    dz = section(4)
    for i, ln in enumerate(lines):
        if fence[i]:
            continue
        for n in {int(x) for x in AI_HREF_RE.findall(ln)}:
            if s12 and n not in blocks:
                fails.append(f"F15 L{i+1} 連結 #ai-{n} 在第 12 段找不到錨點（§4）")
        for lab, n in AI_ONLY.items():
            if ln.startswith(f"- **{lab}") and not in_ai(n, i):
                fails.append(f"F15 L{i+1} 「{lab}」要放在第 12 段的「{ai_heading(n)[4:]}」（§4.4）")
        if i >= ai_from:
            continue
        if ln.startswith(AI_OLD_H3):
            fails.append(f"F15 L{i+1} 給 AI 看的內容要移到第 12 段，本段只留連結（§4）")
        if dz and i < dz[0] and AI_HREF_RE.search(ln):
            fails.append(f"F15 L{i+1} 第 1–3 段是決策區，不放給 AI 看的連結（§4）")
        s5 = section(5)
        if s5 and s5[0] < i < s5[1] and SOURCE_FIELD.match(ln):
            fails.append(f"F15 L{i+1} 「來源」欄要放在第 12 段的「{ai_heading(5)[4:]}」（§4.3）")
        elif LOCAL_FILE.search(ln):
            fails.append(f"F15 L{i+1} 給人看的部分有本機檔名「{LOCAL_FILE.search(ln).group(0)[:40]}」，移到第 12 段（§4）")
        elif AI_WORD.search(ln):
            fails.append(f"F15 L{i+1} 給人看的部分出現「{AI_WORD.search(ln).group(0)}」：改寫成白話或移到第 12 段（§4）")

    # F04 第 1 段十欄
    s1 = section(1)
    if s1:
        labels: list[tuple[str, str]] = []
        for i in range(s1[0] + 1, s1[1]):
            if fence[i]:
                continue
            m = FIELD_RE.match(lines[i])
            if m:
                labels.append((m.group(1), m.group(2)))
        names = [a for a, _ in labels]
        for f in CARD_FIELDS:
            if f not in names:
                fails.append(f"F04 第 1 段缺欄位 `- **{f}**：`（§4.2）")
        present = [n for n in names if n in CARD_FIELDS]
        if present != [f for f in CARD_FIELDS if f in present]:
            fails.append("F04 第 1 段欄位順序錯，應為：" + "→".join(CARD_FIELDS))
        val = dict(labels)
        if "結論" in val:
            v = val["結論"].strip()
            if not v.startswith(ACTIONS):
                fails.append("F04 「結論」要以動作開頭：" + "／".join(ACTIONS[1:]) + "／分批買進（§4.2）")
            if "信心度" not in v:
                fails.append("F04 「結論」缺 `信心度：高／中／低`（§4.2）")
        if any("合理價" in n or "目標價" in n for n in names):
            fails.append("F04 第 1 段不放合理價／目標價欄位：合理價由使用者自己決定（§4.2）")

    # F05 第 2 段小標
    s2 = section(2)
    if s2:
        body = lines[s2[0] + 1:s2[1]]
        if NEWS_H3 not in [b.strip() for b in body]:
            fails.append(f"F05 第 2 段缺小標 `{NEWS_H3}`（§4.3）")
        stripped = [b.strip() for b in body]
        if ASK_H3 in stripped:
            j = stripped.index(ASK_H3)
            end = next((k for k in range(j + 1, len(body)) if body[k].startswith("### ")), len(body))
            answers = sum(1 for b in body[j + 1:end] if b.startswith("- **"))  # 後面其他小節不算答案
            if extra and answers < extra:
                fails.append(f"F05 「你問的問題」只有 {answers} 題答案，EXTRA_ANALYSIS 有 {extra} 題（§4.3）")
        elif extra:
            fails.append(f"F05 EXTRA_ANALYSIS 有 {extra} 題，第 2 段缺小標 `{ASK_H3}`（§4.3）")

    # F10 第 4 段「FCF 判讀」；全檔不寫每股 FCF 中位數
    s4 = section(4)
    fcf_na = False
    if s4:
        body4 = [lines[i] for i in range(s4[0] + 1, s4[1]) if not fence[i]]
        fcf_na = any(FCF_NA_RE.match(b) for b in body4)
        if not fcf_na and not any(FCF_READ_RE.match(b) for b in body4):
            fails.append("F10 第 4 段缺 `- **FCF 判讀**：` 一行（§3.3.4）；"
                         "金融業改寫 `- **FCF Margin／每股 FCF**：不適用 —— ⋯`（§3.3.2）")
    for i, ln in enumerate(lines):
        if not fence[i] and FCF_MEDIAN_RE.search(ln):
            fails.append(f"F10 L{i+1} 出現每股 FCF 中位數或常態 FCF Yield：已移除，不再顯示（§3.3）")

    # F16 第 4 段：每股化與必備數據合成一個 4.1，底下依序分組
    if s4:
        h3 = [b for b in body4 if b.startswith("### ")]
        if not h3 or not SEC41_RE.match(h3[0]):
            fails.append("F16 第 4 段第一個小節必須是 `### 4.1 每股數據與必備數據（⋯）`（§4.3）")
        for b in h3:
            if OLD4_RE.match(b):
                fails.append(f"F16 `{b[:20]}` 是合併前的小節，內容併進 4.1（§4.3）")
        g = [b.rstrip() for b in body4 if b.startswith("#### ")]
        if [b for b in g if b in GROUPS4 + [GROUP_REIT]] not in (GROUPS4, GROUPS4 + [GROUP_REIT]):
            fails.append("F16 4.1 底下要依序分組：" + " → ".join(x[5:] for x in GROUPS4) + "（REIT 最後加「REIT 配息與物業」）（§4.3）")

    # F13 FCF 算式只在第 12 段的「第 4 段：計算過程」（缺區塊由 F15 報）
    if 4 in blocks and not fcf_na and not any(FCF_CALC_RE.match(lines[i]) for i in range(*blocks[4]) if not fence[i]):
        fails.append("F13 第 12 段「第 4 段：計算過程」沒有 FCF 還原算式（§4.3）")
    for i, ln in enumerate(lines):
        if not fence[i] and FCF_CALC_RE.match(ln) and not in_ai(4, i):
            fails.append(f"F13 L{i+1} FCF 算式要移到第 12 段「第 4 段：計算過程」：{ln.strip()[:36]}⋯（§3.3.4）")

    # F14 4.1 不寫計算過程
    in41 = False
    for i in range(s4[0] + 1, s4[1]) if s4 else ():
        if fence[i]:
            continue
        if lines[i].startswith("### "):
            in41 = bool(SEC41_RE.match(lines[i]))
        elif in41:
            m = CALC41_RE.search(PER_SHARE_RE.sub("", lines[i]))
            if m:
                fails.append(f"F14 L{i+1} 4.1 出現計算過程「{m.group(0)}」：只留結果與判讀，算式移到第 12 段（§4.3）")

    # F12 口徑聲明只在第 12 段
    if AI_SECTION in blocks and not any(CALIBER_SHARES_RE.match(lines[i]) for i in range(*blocks[AI_SECTION]) if not fence[i]):
        fails.append("F12 第 12 段口徑聲明缺 `- **股數數值**：` 一行（§5.1.1）")
    for i, ln in enumerate(lines):
        if not fence[i] and CALIBER_H_RE.match(ln) and not in_ai(AI_SECTION, i):
            fails.append(f"F12 L{i+1} 口徑聲明小標「{ln.strip()}」要移到第 12 段（§4.4）")

    # 決策區＝主標題（或第 2 行）到第 4 段之前
    dz_start = h1_idx if h1_idx is not None else 1
    dz_end = s4[0] if s4 else len(lines)
    for i, ln in enumerate(lines):
        if i == 0:
            continue
        in_dz = dz_start <= i < dz_end
        if fence[i]:
            continue
        n = len(ln)
        if in_dz:
            if n > DECISION_MAX:
                fails.append(f"F06 L{i+1} 決策區單行 {n} 字元 > {DECISION_MAX}：{ln.strip()[:36]}⋯（§6.5 第 1 條）")
            for w in VAGUE:
                if w in ln:
                    fails.append(f"F07 L{i+1} 決策區出現空話「{w}」：改寫具體日期或門檻（§6.5 第 6 條）")
            if ln.count("%") > 3:
                warns.append(f"W01 L{i+1} 決策區一行有 {ln.count('%')} 個百分比 > 3（§6.5 第 3 條）")
        elif n > OTHER_MAX:
            warns.append(f"W02 L{i+1} 單行 {n} 字元 > {OTHER_MAX}，建議拆行（§8.3）")
        # F08 表格
        if TABLE_SEP_RE.match(ln) or "<table" in ln.lower() or (TABLE_ROW_RE.match(ln) and ln.count("|") >= 3):
            fails.append(f"F08 L{i+1} 疑似表格：改成 key-value 條列（§5.3）")
        # F11 技術分析用語
        if TECH_OK not in ln:
            m = TECH_RE.search(ln)
            if m:
                fails.append(f"F11 L{i+1} 技術分析用語「{m.group(0)}」：本 Skill 不做技術分析，刪除或改寫成估值（§3.2）")
            elif TECH_WARN_RE.search(ln):
                warns.append(f"W05 L{i+1} 「{TECH_WARN_RE.search(ln).group(0)}」：講股價就刪除或改寫成估值，講產能、原料價格可保留（§3.2）")

    # F09 行數
    if nr > MAX_LINES:
        fails.append(f"F09 全檔 {nr} 行 > {MAX_LINES}：依 §8.3.3 刪減")

    # 各段行數預算（WARN）
    parts = []
    first_h2 = h2[0][0] if h2 else len(lines)
    for k, (i, num, _) in enumerate(h2):
        end = h2[k + 1][0] if k + 1 < len(h2) else len(lines)
        used = end - i + (first_h2 if num == 1 else 0)
        b = BUDGET.get(num)
        label = "0–1" if num == 1 else str(num)
        parts.append(f"{label}={used}/{b}" if b else f"{label}={used}")
        if b and used > b:
            warns.append(f"W04 第 {label} 段 {used} 行 > 預算 {b}（§8.3.1，可向別段借）")
    summary = f"行數 {nr}（上限 {MAX_LINES}）｜各段：" + " ".join(parts)
    return fails, warns, summary


def resolve(arg: str) -> Path:
    p = Path(arg)
    if not p.exists() and not p.is_absolute():
        p = REPO / arg
    if p.is_dir():
        p = p / DEFAULT_NAME
    return p


def run(paths: list[str], extra: int) -> int:
    worst = 0
    for a in paths:
        p = resolve(a)
        print(f"== {p} ==")
        if not p.is_file():
            print(f"ERROR 找不到檔案：{p}")
            worst = max(worst, 2)
            continue
        try:
            text = p.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            print(f"ERROR 不是 UTF-8 編碼，請另存成 UTF-8：{p}")
            worst = max(worst, 2)
            continue
        fails, warns, summary = check_text(text, extra)
        for f in fails:
            print("FAIL", f)
        for w in warns:
            print("WARN", w)
        print(summary)
        print(f"結果：{len(fails)} FAIL，{len(warns)} WARN")
        if fails:
            worst = max(worst, 1)
    return worst


# ---------------------------------------------------------------- selftest
GOOD = """> **更新時間（Last Updated）：2026/12/02 09:15:00 (UTC+8)**

# 測試公司（9999．東證）投資分析

## 1. 投資結論（30 秒）

- **結論**：續抱 —— 本業穩定、股價合理。信心度：中
- **一句話看懂公司**：做汽車零件，賣給日本車廠
- **現在貴不貴**：合理 —— 股價 1,000 JPY（2026-12-01），PE 10 倍（自己 5 年中位數 12、同業 13）
- **最大利多**：🟢 新廠投產 → 每股 +10 JPY（約 EPS 的 +10%，常態性）
- **最大風險**：🔴 美國關稅 → 每股 −8 JPY（約 EPS 的 −8%，常態性）
- **下一個關鍵日期**：2027-02-10｜第三季財報｜毛利率 < 20% → 改觀望
- **還沒買的人**：分 2 批買；毛利率跌破 20% 就暫停
- **已經持有的人**：續抱；關稅確定提高到 25% 再減碼
- **跟上次比**：首輪
- **資料與口徑**：資料截至 2026-12-01｜最新財報 2026 Q2｜幣別 JPY｜每股 ÷ 1,000 萬股

## 2. 本輪新事與你問的問題

### 本輪最重要的 3 件新事

- 🟢 **上半年獲利年增 10%** 🆕
  - 每股 +5 JPY（約 EPS 的 +5%，常態性）　重要性：高　資料日期：2026-11-10
  - 所以呢：支撐續抱

### 你問的問題

- **產能規劃**：三年後產能 +30%，EPS 推估 +12%｜信心度：中｜詳見 6.1

## 3. 利多與風險速覽

- 🟢 **新廠投產** 🆕
  - 每股 +10 JPY（約 EPS 的 +10%，常態性）　重要性：極高　資料日期：2026-11-10
- **所以呢**：可續抱

## 4. 關鍵數字

### 4.1 每股數據與必備數據（全部 ÷ 1,000 萬股）

- 每股賺 100、淨值 1,000 JPY；用現價 1,000 JPY 買，等於用 10 倍 PE 在買

#### 現在貴不貴

- **PE**：10 倍（股價 1,000 JPY）　判讀：便宜　資料日期：2026-12-01

#### 賺多少、長多快

- **最新 EPS**：100 JPY　判讀：穩定成長　資料日期：2026-11-10
  - 淨利：10 億 JPY｜每股 100 JPY｜年增 +10%（2026-11-10）

#### 財務體質

- **負債比率**：40%　判讀：健康　資料日期：2026-09-30

#### 真現金

- **FCF Margin 與每股 FCF（近 5 年，每股 ÷ 1,000 萬股）**
  - FY2025：FCF 9.5 億 JPY（每股 95 JPY）｜營收 95 億 JPY（每股 950 JPY）｜FCF Margin 10.0%
- **FCF 判讀**：⚪ 合格，配息有現金撐
  - FCF Margin 中位數 10.0%｜達標 3/5｜負值 0 年

> 🤖 給 AI 看：[計算過程](#ai-4)｜[口徑聲明](#ai-12)

## 5. 多空詳細

內容

> 🤖 給 AI 看：[逐則來源](#ai-5)

## 6. 深入分析

內容

> 🤖 給 AI 看：[推導算式與產業 Skill](#ai-6)

## 8. 財報搜尋狀態

內容

> 🤖 給 AI 看：[搜尋過程與來源](#ai-8)

## 10. 輿情彙整

內容

> 🤖 給 AI 看：[貼文編號與搜尋紀錄](#ai-10)

## 11. 變更摘要與資料缺口

- **本輪變更摘要**：首輪

> 🤖 給 AI 看：[資料缺口與下一輪待補](#ai-11)

## 12. 給 AI 看（投資人可以略過）

> 以下給 AI 重算、核對與下一輪更新用，投資人可以略過。

<a id="ai-12"></a>

### 口徑聲明

- **股數數值**：1,000 萬股
- **口徑種類**：期末流通在外（扣庫藏股）

<a id="ai-4"></a>

### 第 4 段：計算過程

#### 必備數據與估值

- **PE**：1,000 ÷ 100 ＝ 10 倍

#### FCF

- **FCF 還原（OCF − CapEx，億 JPY）**
  - FY2025：OCF 15.0 − CapEx 5.5 ＝ FCF 9.5（每股 95）；÷ 營收 95 ＝ 10.0%

<a id="ai-5"></a>

### 第 5 段：逐則來源

- **🟢 1. 新訂單**：`9999_Quarter_2026Q3.md` p.3

<a id="ai-6"></a>

### 第 6 段：推導算式與產業 Skill

- **載入 Skill**：`sector-autos`

<a id="ai-8"></a>

### 第 8 段：搜尋過程與來源

- **本機檔案**：`9999測試/`

<a id="ai-10"></a>

### 第 10 段：貼文編號與搜尋紀錄

- **資料夾內的輿情檔**：`2026_PublicOpinion.md`

<a id="ai-11"></a>

### 第 11 段：資料缺口與下一輪待補

- **資料缺口與待補**：無
"""


def selftest() -> int:
    cases = []
    f, _, _ = check_text(GOOD, extra=1)
    cases.append(("合格樣本 0 FAIL", not f, f))

    def expect(name: str, text: str, code: str, extra: int = 0):
        fs, _, _ = check_text(text, extra)
        cases.append((name, any(x.startswith(code) for x in fs), fs))

    expect("缺時間戳", GOOD.split("\n", 1)[1], "F01")
    expect("時間戳日期不存在", GOOD.replace("2026/12/02 09:15:00", "2026/13/45 09:15:00"), "F01")
    expect("缺主標題", GOOD.replace("# 測試公司（9999．東證）投資分析", "測試公司"), "F02")
    expect("段落順序錯", GOOD.replace("## 3. 利多與風險速覽", "## 13. 利多與風險速覽"), "F03")
    expect("段落標題改字", GOOD.replace("## 4. 關鍵數字", "## 4. 關鍵財務數據總覽"), "F03")
    expect("缺結論卡欄位", GOOD.replace("- **下一個關鍵日期**", "- **下次**"), "F04")
    expect("結論沒寫動作", GOOD.replace("**結論**：續抱", "**結論**：偏多"), "F04")
    expect("出現合理價欄位", GOOD.replace("- **最大利多**", "- **合理價區間（推估）**：1,200 JPY\n- **最大利多**"), "F04")
    expect("缺 3 件新事小標", GOOD.replace(NEWS_H3, "### 新事"), "F05")
    expect("EXTRA 題數不足", GOOD, "F05", extra=3)
    expect("後面小節的條目不算答案",
           GOOD.replace("## 3. 利多與風險速覽", "### 補充\n\n- **甲**：1\n- **乙**：2\n\n## 3. 利多與風險速覽"), "F05", extra=3)
    expect("決策區長行", GOOD.replace("做汽車零件，賣給日本車廠", "零件" * 70), "F06")
    expect("決策區空話", GOOD.replace("可續抱", "持續觀察"), "F07")
    expect("表格", GOOD.replace("## 5. 多空詳細\n\n內容", "## 5. 多空詳細\n\n| a | b |\n|---|---|\n| 1 | 2 |", 1), "F08")
    expect("超過 800 行", GOOD + "\n" * (MAX_LINES - count_lines(GOOD) + 1), "F09")
    fs, _, _ = check_text(GOOD + "\n" * (MAX_LINES - count_lines(GOOD)), 0)
    cases.append(("剛好 800 行可過", not any(f.startswith("F09") for f in fs), fs))
    read_line = "- **FCF 判讀**：⚪ 合格，配息有現金撐\n"
    expect("缺 FCF 判讀", GOOD.replace(read_line, ""), "F10")
    expect("判讀只寫在第 6 段不算", GOOD.replace(read_line, "").replace("## 6. 深入分析\n\n內容", "## 6. 深入分析\n\n" + read_line), "F10")
    expect("出現 5 年每股 FCF 中位數", GOOD.replace(read_line, read_line + "- **5 年每股 FCF 中位數**：80 JPY\n"), "F10")
    expect("中位數寫成另一種語序", GOOD.replace(read_line, read_line + "- **每股 FCF（近 5 年）中位數**：80 JPY\n"), "F10")
    expect("出現常態 FCF Yield", GOOD.replace("可續抱", "常態 FCF Yield 8%"), "F10")
    calc = GOOD[GOOD.index("- **FCF 還原"):GOOD.index('<a id="ai-5">')]
    ai4 = GOOD[GOOD.index('<a id="ai-4">'):GOOD.index('<a id="ai-5">')]
    expect("第 12 段沒有 FCF 算式", GOOD.replace(calc, "內容\n\n"), "F13")
    expect("FCF 算式放第 6 段", GOOD.replace("## 6. 深入分析\n\n內容", "## 6. 深入分析\n\n" + calc), "F13")
    expect("FCF 算式放第 4 段", GOOD.replace(read_line, read_line + calc), "F13")
    expect("FCF 算式用半形減號也要擋", GOOD.replace(read_line, read_line + "  - FY2025：OCF 15.0 - CapEx 5.5 ＝ FCF 9.5\n"), "F13")
    expect("FCF 判讀只寫在第 12 段", GOOD.replace(read_line, "").replace(calc, read_line + calc), "F10")
    expect("仍有第 7 段公式還原", GOOD.replace("## 8. 財報", "## 7. 公式還原\n\n內容\n\n## 8. 財報"), "F03")
    expect("仍有第 13 段計算過程", GOOD + "\n## 13. 計算過程（給 AI 看）\n\n內容\n", "F03")
    for n in (4, 5, 6, 8, 10, 11):
        expect(f"第 {n} 段最後一行沒有連結", GOOD.replace(ai_link(n) + "\n", ""), "F15")
        expect(f"第 12 段缺第 {n} 段的錨點", GOOD.replace(f'<a id="ai-{n}"></a>', ""), "F15")
        expect(f"第 12 段第 {n} 段標題改字", GOOD.replace(ai_heading(n), "### 其他"), "F15")
    expect("第 4 段連結漏口徑聲明", GOOD.replace("｜[口徑聲明](#ai-12)", ""), "F15")
    expect("AI 區還留在該段最下面", GOOD.replace(ai_link(5), AI_OLD_H3 + "：逐則來源\n\n- 甲\n\n" + ai_link(5)), "F15")
    expect("連結後面還有內容", GOOD.replace(ai_link(4) + "\n", ai_link(4) + "\n\n### 4.2 同業比較\n\n內容\n"), "F15")
    expect("決策區放連結", GOOD.replace("- **所以呢**：可續抱", "- **所以呢**：可續抱\n\n" + ai_link(5)), "F15")
    expect("連結沒有對應錨點", GOOD.replace("## 5. 多空詳細\n\n內容", "## 5. 多空詳細\n\n內容，見[第 9 段 AI 區](#ai-9)"), "F15")
    expect("錨點重複", GOOD.replace(ai4, ai4 + ai4), "F15")
    expect("錨點沒有對應段落", GOOD + '\n<a id="ai-9"></a>\n\n### 第 9 段：股數序列與換算\n\n- 無\n', "F15")
    expect("第 12 段順序錯", GOOD.replace(ai4, "") + "\n" + ai4, "F15")
    expect("第 12 段某塊沒有內容", GOOD.replace("- **載入 Skill**：`sector-autos`\n", ""), "F15")
    expect("第 12 段缺固定導讀", GOOD.replace(AI_GUIDE, "內容", 1), "F15")
    expect("連結上面沒有給人看的內容", GOOD.replace("## 8. 財報搜尋狀態\n\n內容", "## 8. 財報搜尋狀態"), "F15")
    expect("載入 Skill 放在給人看的部分", GOOD.replace("## 6. 深入分析\n\n內容", "## 6. 深入分析\n\n- **載入 Skill**：汽車"), "F15")
    expect("資料缺口放在給人看的部分", GOOD.replace("- **本輪變更摘要**：首輪", "- **本輪變更摘要**：首輪\n- **資料缺口與待補**：無"), "F15")
    for t in ("- **來源**：季報 p.3", "- **性質／重要性／日期／來源**：一次性｜低｜2026-11-20｜Reuters"):
        expect(f"第 5 段來源放在給人看的部分「{t}」", GOOD.replace("## 5. 多空詳細\n\n內容", "## 5. 多空詳細\n\n" + t), "F15")
    for h in ("5. 多空詳細", "6. 深入分析", "8. 財報搜尋狀態", "10. 輿情彙整"):
        for t in ("（`202612_輿情新聞.md`）", "（依 `sector-router`）", "（EXTRA_ANALYSIS 第 1 題）"):
            expect(f"「{h}」給人看的部分出現{t}", GOOD.replace(f"## {h}\n\n內容", f"## {h}\n\n內容{t}"), "F15")
    fs, _, _ = check_text(GOOD.replace("## 10. 輿情彙整\n\n內容", "## 10. 輿情彙整\n\n- **來源與時間**：PTT，2026-12-01"), 0)
    cases.append(("第 10 段「來源與時間」可放給人看的部分", not fs, fs))
    sec9 = "## 9. 流通股數變化\n\n- **變動**：+12%\n\n"
    expect("第 9 段缺連結與錨點", GOOD.replace("## 10. 輿情彙整", sec9 + "## 10. 輿情彙整"), "F15")
    fs, _, _ = check_text(GOOD.replace("## 10. 輿情彙整", sec9 + ai_link(9) + "\n\n## 10. 輿情彙整")
                          .replace('<a id="ai-10">', '<a id="ai-9"></a>\n\n' + ai_heading(9) + '\n\n- 甲\n\n<a id="ai-10">'), 0)
    cases.append(("第 9 段有連結與錨點可過", not fs, fs))
    expect("第 4 段仍是舊的兩個小節", GOOD.replace("### 4.1 每股數據與必備數據", "### 4.1 每股化總覽").replace("#### 現在貴不貴", "### 4.2 必備數據\n\n#### 現在貴不貴"), "F16")
    expect("合併後又另開必備數據", GOOD.replace(ai_link(4), "### 4.2 必備數據\n\n- 甲\n\n" + ai_link(4)), "F16")
    expect("4.1 缺分組", GOOD.replace("#### 財務體質\n\n", ""), "F16")
    expect("4.1 分組順序錯", GOOD.replace("#### 財務體質", "#### x").replace("#### 真現金", "#### 財務體質").replace("#### x", "#### 真現金"), "F16")
    fs, _, _ = check_text(GOOD.replace(ai_link(4), "### 4.2 同業比較\n\n內容\n\n" + ai_link(4)), 0)
    cases.append(("4.1 之後、連結之前可加 4.2", not fs, fs))
    fs, _, _ = check_text(GOOD.replace(ai_link(4), GROUP_REIT + "\n\n- **空租率**：3%\n\n" + ai_link(4)), 0)
    cases.append(("REIT 多一組可過", not fs, fs))
    row = "- **FCF Margin 與每股 FCF（近 5 年"
    for t in ("**PE**：6.50 倍（57.90 ÷ 8.91）", "**PB**：0.75 倍（÷ 97,863）", "**PB**：1.05 倍（57.90 ÷ BPS 55.20）",
              "**OPM**：91.9%　公式：12.4% ÷ 13.5%", "**OPM（營業利益率 ÷ 稅前淨利率）**：91.9%",
              "**負債比率**：55%（總負債 94.44 億 ÷ 總資產 171.86 億 USD）", "**淨利 CAGR**：(77.8 ÷ 52.0)^(1/5) − 1 ＝ 8.4%"):
        expect(f"4.1 出現算式「{t[:16]}」", GOOD.replace(row, f"- {t}\n{row}"), "F14")
    for t in ("**DPU ÷ AFFO**：第 17 期 90.3%", "**租金報酬率**：NOI ÷ 取得價 4.94%｜NOI ÷ 鑑定價 4.49%",
              "**負債比率**：54.95%　判讀：淨負債 ÷ EBITDA 約 2.1 倍", "**Forward EPU（每口 ÷ 457,000 口）**：3,556 JPY", "**配息（統一 ÷ 217.08 億股）**：5.42 HKD"):
        fs, _, _ = check_text(GOOD.replace(row, f"- {t}\n{row}"), 0)
        cases.append((f"4.1 比率名稱「{t[:16]}」可過", not fs, fs))
    fs, _, _ = check_text(GOOD.replace(ai_link(4), "### 4.2 SOTP\n\n- 1,000 ÷ 100 ＝ 10 倍\n\n" + ai_link(4)), 0)
    cases.append(("F14 只管 4.1，不管後面的補充小節", not fs, fs))
    expect("缺第 12 段", GOOD.split("## 12. ")[0], "F03")
    expect("第 12 段缺股數數值", GOOD.replace("- **股數數值**", "- **數值**"), "F12")
    expect("口徑聲明仍放第 4 段", GOOD.replace(ai_link(4), "### 4.2 口徑聲明\n\n- **股數數值**：1,000 萬股\n\n" + ai_link(4)), "F12")
    na = GOOD.replace("#### FCF\n\n" + calc, "").replace(read_line, "- **FCF Margin／每股 FCF**：不適用 —— 銀行業\n")
    fs, _, _ = check_text(na, 0)
    cases.append(("金融業寫 FCF 不適用、省略第 12 段 FCF 小節可過", not fs, fs))
    fs, _, _ = check_text(GOOD.replace("## 5. 多空詳細\n\n內容", "## 5. 多空詳細\n\n內容\n\n```\n| a | b |\n```"), 0)
    cases.append(("code block 內的 | 不算表格", not fs, fs))
    cases.append(("行數算法同 awk", count_lines("a\nb") == 2 and count_lines("a\nb\n") == 2, []))
    for term in ("站上季線", "MACD 翻多", "52 週低點", "外資買超 3,000 張", "爆量長紅", "跌破支撐位", "RSI 70", "週K線", "出現W底",
                 "向上跳空缺口", "成交量能不足", "乖離率過大", "股價距高點 −18%", "股價已從 7 月高點回檔 13%", "現價較歷史高點低 20%", "股價創歷史新高"):
        expect(f"技術用語「{term}」", GOOD.replace("## 5. 多空詳細\n\n內容", "## 5. 多空詳細\n\n" + f"- {term}", 1), "F11")
    ok_lines = ("主力產品出貨 +10%", "營收量價齊揚", "存貨採移動平均法", "匯損壓力區間 5.45–5.60",
                "全年線上營收 +20%", "產量縮減 5%", "平均量產良率", "11 月營收創新高", "能提供大量能源", "獲利處於歷史高點", "銅價創歷史新高", "股價反映悲觀預期，獲利創新高", "技術面臨瓶頸", "UNIVERSITY HOSPITAL 擴建", "新增 200 MW 底載電力", "**技術面怎麼看**：本 Skill 不做技術分析；改答估值 —— PE 10 倍低於 5 年中位數 12 倍")
    for t in ok_lines:
        fs, _, _ = check_text(GOOD.replace("## 5. 多空詳細\n\n內容", "## 5. 多空詳細\n\n" + f"- {t}", 1), 0)
        cases.append((f"非技術用語「{t[:12]}」可過", not fs, fs))

    for t, want in (("漿價距高點 −30%", True), ("大規模量能擴建", True), ("能提供大量能源", False), ("獲利處於歷史高點", False)):
        fs, ws, _ = check_text(GOOD.replace("## 5. 多空詳細\n\n內容", "## 5. 多空詳細\n\n" + f"- {t}", 1), 0)
        cases.append((f"W05「{t}」{'只提醒' if want else '不提醒'}", not fs and want == any(w.startswith("W05") for w in ws), fs + ws))

    cases.append(("相對路徑從 repo 根目錄找", (REPO / ".claude" / "skills").is_dir() or (REPO / ".agents" / "skills").is_dir(), str(REPO)))

    import subprocess
    import tempfile
    with tempfile.TemporaryDirectory() as tmp:
        me = str(Path(__file__).resolve())
        env = {**os.environ, "PYTHONIOENCODING": "cp950"}  # 模擬 Windows 繁中管線輸出
        f = Path(tmp) / "a.md"
        f.write_text(GOOD.replace("- 🟢 **新廠投產**", "- 🟢 **新廠投產**" + "長" * 120), encoding="utf-8")
        r = subprocess.run([sys.executable, me, str(f)], capture_output=True, env=env)
        cases.append(("cp950 輸出遇 emoji 不當掉", r.returncode == 1 and b"F06" in r.stdout and b"Traceback" not in r.stderr, r.stderr[-200:]))
        f.write_bytes("結論".encode("big5"))
        r = subprocess.run([sys.executable, me, str(f)], capture_output=True, env=env)
        cases.append(("非 UTF-8 檔回結束碼 2", r.returncode == 2 and b"Traceback" not in r.stderr, r.stderr[-200:]))

    bad = 0
    for name, ok, detail in cases:
        print(("PASS" if ok else "FAIL"), name, "" if ok else detail)
        bad += not ok
    print(f"selftest：{len(cases) - bad}/{len(cases)} PASS，{bad} 個 FAIL")
    return 1 if bad else 0


def main(argv: list[str]) -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")  # Windows 管線預設 cp950，印 🟢 會當掉
    if argv[:1] == ["selftest"]:
        return selftest()
    extra = 0
    paths = []
    it = iter(argv)
    for a in it:
        if a == "--extra":
            try:
                extra = int(next(it))
            except (StopIteration, ValueError):
                print("ERROR --extra 後面要接整數")
                return 2
        elif a in ("-h", "--help"):
            print(__doc__)
            return 0
        else:
            paths.append(a)
    if not paths:
        print(__doc__)
        return 2
    return run(paths, extra)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
