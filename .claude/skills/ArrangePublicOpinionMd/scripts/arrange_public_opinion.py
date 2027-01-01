#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""ArrangePublicOpinionMd — 各公司資料夾的「保存期限清理 + 輿情年度彙整」。

1. 保存期限（SKILL.md §4）：刪除期末日超過 3 年的年報與輿情檔、超過 1 年的季報／半年報；
   每家公司保底保留最新 2 期年報與最新 1 期季報。
2. 輿情彙整（SKILL.md §5～§6）：零散輿情 md 依年份合併成 {YYYY}_PublicOpinion.md，驗證後刪原檔。

規則以 ../SKILL.md 為準；關鍵字與 regex 以本檔為單一事實來源。

用法：
    python arrange_public_opinion.py [--root D:\\FinancialReport] [--dry-run]
                                     [--annual-years 3] [--interim-years 1] [--today YYYY-MM-DD]
    python arrange_public_opinion.py --selftest
"""

from __future__ import annotations

import argparse
import calendar
import datetime as dt
import hashlib
import re
import subprocess
import sys
import tempfile
from dataclasses import dataclass, field
from pathlib import Path

# ==========================================================================
# 常數
# ==========================================================================

# 非公司資料夾（與 Routines_Move2History.md 的 EXCLUDE_DIRS、sector_md.py 一致；改一處要三處一起改）
SKIP_DIRS = {'.git', '.github', '.claude', '.agents', 'Log', 'Prompt',
             'StkScreenerResult', 'HkReitScreenerResult', 'JpReitScreenerResult',
             'discard', 'History', 'Analysis', 'Invest', 'IndexChart'}

MERGED_RE = re.compile(r'^(\d{4})_PublicOpinion(_part\d+)?\.md$')

BODY_MARK = '<!-- body:start -->'
SOURCE_RE = re.compile(r'<!-- source-file: (.+?) \|')
MAX_BYTES = 20 * 1024 * 1024          # 超過就該切 part（SKILL.md §5.1）

KEEP_ANNUAL_MIN = 2                    # 保底：最新 2 期年報（AGENTS.md 二、§4.1）
KEEP_INTERIM_MIN = 1                   # 保底：最新 1 期季報／半年報

# ---- §3.1 黑名單：不是輿情的檔（命中即不併入；年報季報另依 §4 保存期限處理）----
BLACK_KEYWORDS = [
    'annual', '年報', 'annualreport', '有価証券報告書', 'interim', '中報', '中期報告',
    '半期報告書', 'quarter', '季報', '四半期', '決算短信', '決算説明', '適時開示',
    '10-k', '10k', '10-q', '10q', '20-f', '40-f', '6-k', '8-k', 'def 14a',
    '公告', 'announcement', '股東會', '通知書', 'notice', 'official_ir',
    '財務報告', 'financial_report', 'earnings_release', 'presentation', 'irpresentation',
    '第一季度', '第二季度', '第三季度', '第四季度', '未經審核', '營運統計',
    '業績公告', '中期業績', '年度業績',
]
BLACK_REGEX = [
    r'財報(?!狗)',                          # 「財報狗／StatementDog」是輿情來源，不可誤殺
    r'_H[12](_|\.)',                        # 半年報
    r'^S\d{3}[A-Z0-9]{4}\.md$',             # 日本 EDINET
    r'^[a-z]{2,6}-\d{8}\.md$',              # SEC XBRL 原檔名
    r'^ltn\d+\.md$',                        # 港交所公告
    r'^\d{13,}\.md$',                       # HKEX FILE_LINK 原始編號（8 碼刊發日 + 5 碼序號）
    r'^\d{8}(?![_\-\d])',                   # 8 碼日期 + 中文標題的港股/台股公告
    r'^\d{2}-[0-9A-Za-z]{2,6}-.*\.md$',     # 選股排名產出
    r'(?i)_(20F|40F|6K|8K)_',                # SEC 表單（UHS_20F_2025-12-31.md；10K／10Q 在關鍵字）
    r'(F04|FE4|FI4|FE6)(_|\.)',             # 台股年報代碼
    r'_AI[0-9A-Z](_|\.)',                   # 台股財報 AI 系列
    r'(?<![A-Za-z])[Qq][1-4](?![A-Za-z])',  # 季度（避免誤中 Xueqiu1 之類）
    r'(?i)analysis|_summary_|conversion_summary|_reconciliation_',
    r'(?i)^(readme|index|prompt|agents|claude|orange|sector)\.md$',
    r'(?i)^Routines_',
    MERGED_RE.pattern,                      # 輸出檔本身
]
SYSTEM_RULE_HINT = ('analysis', '_summary_', 'conversion_summary', 'readme', 'index',
                    'prompt', 'agents', 'claude', 'routines', '_reconciliation_',
                    'orange', 'sector')

# ---- §3.2 白名單 ----
WHITE_REGEX = [
    r'^\d{4}(0[1-9]|1[0-2])_.+\.md$',                # W1 yyyyMM_來源
    r'^\d{4}_[^\d].*\.md$',                          # W2 yyyy_來源
    r'^\d{4}-\d{2}-\d{2}.*\.md$',                    # W4 單篇抓取存檔
    r'(?i)輿情|新聞|討論|sentiment|news|feed',        # W3
    r'^20\d{2}(0[1-9]|1[0-2])[0-3]\d([01]\d|2[0-3])(\d{2})?(_\d+)?\.md$',  # W7 yyyyMMddHH[mm][_n] 手動存檔的貼文
]
SOURCE_NAMES = [  # W6，可持續擴充
    'PTT', 'Dcard', 'Mobile01', 'CMoney', '股市爆料', '財報狗', 'StatementDog',
    'Reddit', 'Twitter', 'SeekingAlpha', 'Motley', 'TipRanks', 'YahooFinance',
    'Yahoo_Finance', 'GoogleNews', 'Xueqiu', '雪球', 'Eastmoney', '東方財富',
    'Guba', 'Sina', '新浪', 'Futu', '富途', 'Moomoo', 'LIHKG', '高登', 'HKEJ',
    'HKET', 'HK01', 'Minkabu', 'Kabutan', '5ch', 'note', 'Reuters', 'Nikkei',
    'Bloomberg', 'Investing', 'MarketBeat', 'StockTitan', 'MoneyDJ', 'Cnyes',
    '鉅亨', '經濟日報', 'udn', 'anue', 'BigGo',
]

# ---- §3.3 灰色地帶內容判定 ----
CONTENT_EXCLUDE = ['合併財務報告', '會計師核閱', '會計師查核', '資產負債表', '綜合損益表',
                   '現金流量表', 'Form 10-K', 'Form 10-Q', 'ITEM 1. BUSINESS',
                   '有価証券報告書', '四半期報告書', '股東常會', '董事會決議',
                   '资产负债表', '董事会决议']
CONTENT_INCLUDE = ['輿情', '討論', '留言', '網友', '看多', '看空', '情緒', '鄉民', '貼文',
                   'Reddit', 'PTT', '雪球', 'Seeking Alpha', '來源網站', '抓取方式', '新聞',
                   '讨论', '网友', '评论', '回复@', '掲示板', '投稿']

# ---- §4 保存期限：財報種類判定 ----
NOT_REPORT_RE = re.compile(  # 簡報、分析、輿情、系統檔不在保存期限範圍
    r'(?i)presentation|説明資料|説明会|analysis|_summary_|PublicOpinion|輿情'
    r'|^(readme|index|prompt|agents|claude|orange|sector)\.md$|^Routines_')
INTERIM_RE = re.compile(  # 季報／半年報（先判，因為「3月期第3四半期」同時含年度字樣）
    r'(?i)quarter|interim|_10q_|10-q|_6k_|半期報告|四半期|中間期|中期報告|中期業績|中報|季報'
    r'|半年報|第[一二三四1-4]季|_AI[0-9A-Z](?:_|\.)|(?<![A-Za-z])Q[1-4](?![A-Za-z])'
    r'|(?<!\d)\d{4}H[12](?!\d)')
ANNUAL_RE = re.compile(
    r'(?i)annual|_10k_|10-k|_20f_|20-f|_40f_|40-f|年報|有価証券報告書|決算短信|年度業績'
    r'|(?:F04|FE4|FE6)(?:_|\.)')
SEC_RAW_RE = re.compile(r'^[a-z]{2,6}-(\d{4})(\d{2})(\d{2})\.md$')
HALF_RE = re.compile(r'(?i)interim|中期|半期|中間|半年')
MONTHS = {m.lower(): i for i, m in enumerate(calendar.month_abbr) if m}
CN_DIGITS = str.maketrans('〇零一二三四五六七八九', '00123456789')


# ==========================================================================
# 日期工具
# ==========================================================================

def now_taipei() -> dt.datetime:
    """台北時間：雲端容器是 UTC，直接用本機時間時，台北 0～8 點的報告檔名與截止日會差一天。"""
    return dt.datetime.now(dt.timezone(dt.timedelta(hours=8)))


def month_end(y: int, m: int) -> dt.date:
    return dt.date(y, m, calendar.monthrange(y, m)[1])


def shift_months(y: int, m: int, delta: int) -> tuple[int, int]:
    idx = y * 12 + (m - 1) + delta
    return idx // 12, idx % 12 + 1


def years_before(day: dt.date, n: int) -> dt.date:
    try:
        return day.replace(year=day.year - n)
    except ValueError:                  # 2/29 → 2/28
        return day.replace(year=day.year - n, day=28)


def valid_date(y: str, m: str, d: str) -> dt.date | None:
    try:
        return dt.date(int(y), int(m), int(d))
    except ValueError:
        return None


# ==========================================================================
# 分類（輿情 vs 非輿情）
# ==========================================================================

def is_black(name: str) -> str | None:
    """命中黑名單則回傳命中的規則字串，否則 None。"""
    low = name.lower()
    for kw in BLACK_KEYWORDS:
        if kw in low:
            return f'黑名單關鍵字「{kw}」'
    for pat in BLACK_REGEX:
        if re.search(pat, name):
            return f'黑名單樣式 `{pat}`'
    return None


def is_white(name: str) -> str | None:
    for pat in WHITE_REGEX:
        if re.search(pat, name):
            return f'白名單樣式 `{pat}`'
    low = name.lower()
    for src in SOURCE_NAMES:
        if src.lower() in low:
            return f'輿情來源名「{src}」'
    return None


def read_text(path: Path) -> str:
    return path.read_text(encoding='utf-8', errors='ignore')


def read_strict(path: Path) -> str:
    """合併用：不是合法 UTF-8 就報錯，因為略過壞字元再刪原檔會遺失內容。"""
    try:
        return path.read_text(encoding='utf-8')
    except UnicodeDecodeError as exc:
        raise OSError(f'不是合法 UTF-8（第 {exc.start} byte）') from exc


def sniff_content(path: Path) -> tuple[bool | None, str]:
    """灰色地帶內容判定：前 60 行 + 中段 20 行。回傳 (是否輿情, 理由)；None = 待人工確認。"""
    lines = read_text(path).split('\n')
    mid = len(lines) // 2
    sample = '\n'.join(lines[:60] + lines[mid:mid + 20])
    hit_ex = [k for k in CONTENT_EXCLUDE if k in sample]
    hit_in = [k for k in CONTENT_INCLUDE if k in sample]
    if hit_ex and not hit_in:
        return False, f'內容含財報／公告特徵：{"、".join(hit_ex[:3])}'
    if hit_in and not hit_ex:
        return True, f'內容含輿情特徵：{"、".join(hit_in[:3])}'
    if hit_ex and hit_in:
        return None, f'特徵衝突（財報：{hit_ex[0]}／輿情：{hit_in[0]}）'
    return None, '前 60 行與中段皆無明確特徵'


def ticker_of(company: str) -> str:
    """公司資料夾名稱開頭的 4 碼代號；沒有就回傳空字串。"""
    m = re.match(r'\d{4}(?!\d)', company)
    return m.group(0) if m else ''


def year_of(path: Path, today: dt.date) -> tuple[int, str]:
    """§3.4 輿情年份判定，回傳 (年份, 來源標記)。標記 'content'／'mtime' 代表推定。"""
    name = path.name
    for pat, tag in [(r'^(\d{4})(?:0[1-9]|1[0-2])_', 'yyyyMM'),
                     (r'^(\d{4})-\d{2}-\d{2}', 'yyyy-mm-dd'),
                     (r'(20\d{2})\d{4}', 'yyyymmdd'),
                     (r'^(\d{4})_', 'yyyy_')]:
        m = re.search(pat, name)
        if tag == 'yyyy_' and m and ticker_of(path.parent.name) == m.group(1):
            continue                        # 2002_reddit.md 的 2002 是代號，不是年份
        if m and 2000 <= int(m.group(1)) <= today.year + 1:
            return int(m.group(1)), tag
    head = '\n'.join(read_text(path).split('\n')[:40])
    m = re.search(r'(20\d{2})[-/年]\d{1,2}', head)
    if m and 2000 <= int(m.group(1)) <= today.year + 1:
        return int(m.group(1)), 'content'
    return dt.date.fromtimestamp(path.stat().st_mtime).year, 'mtime'


# ==========================================================================
# §4 保存期限：財報種類與期末日
# ==========================================================================

def report_kind(path: Path) -> str | None:
    """回傳 'annual'／'interim'；不是年報季報（或判不出）回傳 None。"""
    name = path.name
    if NOT_REPORT_RE.search(name):
        return None
    if INTERIM_RE.search(name):
        return 'interim'
    if ANNUAL_RE.search(name):
        return 'annual'
    if SEC_RAW_RE.match(name) and path.exists():     # SEC 原檔名看檔頭表單
        head = read_text(path)[:6000].upper()
        if re.search(r'FORM\s+(10-K|20-F|40-F)|ANNUAL REPORT PURSUANT', head):
            return 'annual'
        if re.search(r'FORM\s+(10-Q|6-K)|QUARTERLY REPORT PURSUANT', head):
            return 'interim'
    return None


def report_end(name: str, kind: str) -> tuple[dt.date, str] | None:
    """§4.2 從檔名解析報告期末日，回傳 (期末日, 依據)；解析不出回傳 None（不刪）。

    只有年度沒有月份時，一律取該年最晚可能的期末日（保守：寧可晚刪，不可早刪）。
    """
    n = re.sub(r'[〇零一二三四五六七八九]{4}(?=年)',          # 二零二五年 → 2025年
               lambda g: g.group(0).translate(CN_DIGITS), name)

    # 1. 明確期末日
    m = re.search(r'_(?:10K|10Q|20F|40F|6K)_(\d{4})-(\d{2})-(\d{2})', n, re.I)
    if m and (d := valid_date(*m.groups())):
        return d, 'SEC 期末日'
    m = SEC_RAW_RE.match(n)
    if m and (d := valid_date(*m.groups())):
        return d, 'SEC 原檔名期末日'
    if re.search(r'有価証券報告書|半期報告書|四半期報告書', n):
        dates = [d for g in re.finditer(r'(?=(20\d{2})(0[1-9]|1[0-2])([0-3]\d))', n)
                 if (d := valid_date(*g.groups()))]
        if dates:
            return dates[-1], '有報期間迄日'

    # 2. 日股「YYYY年M月期（第N四半期）」
    m = re.search(r'(\d{4})年(\d{1,2})月期(?:第([1-4])四半期)?', n)
    if m and 1 <= int(m.group(2)) <= 12:
        y, mo = int(m.group(1)), int(m.group(2))
        if kind == 'interim' and m.group(3):
            y, mo = shift_months(y, mo, -(4 - int(m.group(3))) * 3)
        return month_end(y, mo), '日股決算期'

    # 3. 台股 TWSE 原檔名
    m = re.search(r'(?<!\d)(\d{4})_\d{4,6}_\d{8}(?:F04|FE4|FE6)', n)
    if m:
        return dt.date(int(m.group(1)), 12, 31), '台股年報資料年度'
    m = re.search(r'(?<!\d)(\d{4})0([1-4])_\w+?_AI[0-9A-Z]', n)
    if m:
        return month_end(int(m.group(1)), int(m.group(2)) * 3), '台股財報季別'

    # 4. 統一命名：Q／H／決算月
    m = re.search(r'(?<!\d)(?:FY)?(\d{4})_?Q([1-4])(?!\d)', n, re.I)
    if m:
        return month_end(int(m.group(1)), int(m.group(2)) * 3), '年度+季別（以曆年季末推定）'
    m = re.search(r'(?<!\d)(\d{4})H([12])(?!\d)', n)
    if m:
        return month_end(int(m.group(1)), 6 * int(m.group(2))), '年度+半年別（以曆年推定）'
    m = re.search(r'(?<!\d)(\d{4})(' + '|'.join(MONTHS) + r')(?![a-z])', n, re.I)
    if m:
        return month_end(int(m.group(1)), MONTHS[m.group(2).lower()]), '年度+決算月'

    # 5. 中文「YYYY年年報／YYYY年中期」
    m = re.search(r'(\d{4})年(?:年報|年度)', n)
    if m:
        return dt.date(int(m.group(1)), 12, 31), '中文年度'
    m = re.search(r'(\d{4})年中期', n)
    if m:
        return dt.date(int(m.group(1)), 6, 30), '中文中期'

    # 6. 只有年份 → 該年最晚可能期末日（半年報 6/30，其他 12/31）
    m = re.search(r'(?<!\d)(20\d{2})(?!\d)', n)
    if m:
        if kind == 'interim' and HALF_RE.search(n):
            return dt.date(int(m.group(1)), 6, 30), '僅有年份的半年報（以 6/30 推定）'
        return dt.date(int(m.group(1)), 12, 31), '僅有年份（以 12/31 推定）'
    return None


# ==========================================================================
# 合併
# ==========================================================================

def month_key(name: str) -> str:
    """§5.2 排序用月份；無月份者記 12 排最後。"""
    for pat in (r'^\d{4}(0[1-9]|1[0-2])_', r'^\d{4}-(\d{2})-\d{2}', r'\d{4}(\d{2})\d{2}'):
        m = re.search(pat, name)
        if m and 1 <= int(m.group(1)) <= 12:
            return f'{int(m.group(1)):02d}'
    return '12'


def source_title(name: str) -> str:
    """章節標題：檔名去掉日期前綴與副檔名。"""
    stem = re.sub(r'\.md$', '', name)
    stripped = re.sub(r'^(\d{4}-\d{2}-\d{2}|\d{6}|\d{4})(?:[_\-]|$)', '', stem)
    return stripped or stem


def demote_headings(text: str, levels: int = 2) -> str:
    """ATX 標題下降 levels 級；程式碼區塊內不動（§5.3）。"""
    out, in_fence = [], False
    for line in text.split('\n'):
        if re.match(r'^\s*(```|~~~)', line):
            in_fence = not in_fence
        elif not in_fence:
            m = re.match(r'^(#{1,6})(\s)', line)
            if m:
                line = '#' * min(6, len(m.group(1)) + levels) + line[len(m.group(1)):]
        out.append(line)
    return '\n'.join(out)


def build_section(src: Path, year: int, today: dt.date, is_update: bool) -> str:
    raw = read_strict(src)
    sha = hashlib.sha1(raw.encode('utf-8')).hexdigest()[:12]
    title = (f'{year}-{month_key(src.name)} · {source_title(src.name)}'
             f'{" (更新)" if is_update else ""}')
    meta = (f'<!-- source-file: {src.name} | bytes: {src.stat().st_size} '
            f'| sha1: {sha} | merged-at: {today.isoformat()} -->')
    return f'\n## {title}\n\n{meta}\n\n{demote_headings(raw).strip()}\n\n---\n'


def anchor(title: str) -> str:
    slug = re.sub(r'[^\w\u4e00-\u9fff\- ]', '', title.lower()).strip().replace(' ', '-')
    return f'#{slug}'


def toc_lines(titles: list[str]) -> str:
    """目錄；同名標題依 GitHub 規則在錨點加 -1、-2，避免連到第一個同名章節。"""
    seen: dict[str, int] = {}
    out = []
    for t in titles:
        a = anchor(t)
        n = seen.get(a, 0)
        seen[a] = n + 1
        out.append(f'- [{t}]({a}{f"-{n}" if n else ""})')
    return '\n'.join(out) or '- （無章節）'


def build_header(company: str, year: int, titles: list[str], added: int, total: int) -> str:
    toc = toc_lines(titles)
    return (
        f'# [{company}] {year} 年 輿情彙整\n\n'
        f'> 本檔由 **ArrangePublicOpinionMd Skill** 自動彙整，內容為本資料夾 {year} 年度所有'
        f'「輿情／新聞／討論區」`.md` 的原文合併。\n'
        f'> 不含年報、季報、公司公告 report。\n'
        f'> 最後彙整時間：{now_taipei():%Y-%m-%d %H:%M}'
        f'｜本次併入：{added} 檔｜累計併入：{total} 檔\n\n'
        f'## 目錄\n\n{toc}\n\n{BODY_MARK}\n'
    )


def split_body(merged: Path) -> str:
    """取出既有 body；無 body 標記的舊檔整份保留為 body 前段（§5.4）。"""
    if not merged.exists():
        return ''
    text = read_strict(merged)
    return text.split(BODY_MARK, 1)[1] if BODY_MARK in text else '\n' + text.strip() + '\n'


def atomic_write(target: Path, content: str) -> None:
    """§5.4 先寫 .tmp，確認可讀後才取代正式檔。"""
    tmp = target.with_suffix(target.suffix + '.tmp')
    tmp.write_text(content, encoding='utf-8', newline='\n')
    if tmp.stat().st_size == 0 or not read_text(tmp).strip():
        tmp.unlink(missing_ok=True)
        raise IOError(f'暫存檔內容為空：{tmp.name}')
    tmp.replace(target)


def _norm(text: str) -> str:
    """去空白與 ATX 的 '#'（合併時階層會下降）。"""
    return re.sub(r'[#\s]+', '', text)


def verify(merged_text: str, merged_norm: str, src: Path) -> str | None:
    """§6.1 C2／C3／C5；通過回傳 None，否則回傳未通過的檢查代號。"""
    if f'source-file: {src.name} |' not in merged_text:
        return 'C2 缺少 source-file 註記'
    probe = _norm(read_strict(src))         # 比對全文：只比開頭會漏掉同名檔後來補寫的內容
    if not probe or probe not in merged_norm:
        return 'C3 原文內容比對失敗'
    if is_black(src.name):
        return 'C5 命中黑名單'
    return None


# ==========================================================================
# git／刪除
# ==========================================================================

def run_git(root: Path, args: list[str]) -> tuple[bool, str]:
    try:
        p = subprocess.run(['git', *args], cwd=root, capture_output=True,
                           text=True, encoding='utf-8', errors='ignore')
        return p.returncode == 0, (p.stdout or '') + (p.stderr or '')
    except OSError as exc:
        return False, str(exc)


def delete_file(root: Path, path: Path, use_git: bool) -> tuple[bool, str]:
    """逐檔刪除單一路徑；優先 git rm，保留可復原性（§6.2）。"""
    rel = path.relative_to(root).as_posix()
    if use_git:
        # --literal-pathspecs：檔名含 [ ] * ? 時不當萬用字元，否則會連帶刪到別的檔
        ok, out = run_git(root, ['--literal-pathspecs', 'rm', '--quiet', '--', rel])
        if ok:
            return True, 'git rm'
        if 'did not match' not in out:                 # 未追蹤的檔案改用檔案系統刪除
            return False, out.strip()[:200]
    try:
        path.unlink()
        return True, 'unlink'
    except OSError as exc:
        return False, str(exc)


# ==========================================================================
# 主流程
# ==========================================================================

@dataclass
class Ctx:
    root: Path
    today: dt.date
    annual_cut: dt.date          # 年報、輿情：期末日早於此日即過期
    interim_cut: dt.date         # 季報、半年報：期末日早於此日即過期
    use_git: bool
    dry_run: bool


@dataclass
class Report:
    companies: int = 0
    scanned: int = 0
    sentiment: int = 0
    excluded_report: int = 0
    excluded_system: int = 0
    merged_files: set = field(default_factory=set)
    deleted: int = 0
    detail: list = field(default_factory=list)       # 公司, 年, 彙整檔, 併入, 刪除, 備註
    excluded: list = field(default_factory=list)     # 公司, 檔名, 原因, 規則
    manual: list = field(default_factory=list)       # 公司, 檔名, 原因, 建議
    errors: list = field(default_factory=list)       # 公司, 檔名, 錯誤
    expired: list = field(default_factory=list)      # 公司, 檔名, 種類, 期末日, 依據, 結果
    protected: list = field(default_factory=list)    # 公司, 檔名, 種類, 期末日, 原因
    unknown: list = field(default_factory=list)      # 公司, 檔名, 種類
    notes: list = field(default_factory=list)


def classify(path: Path, company: str, rep: Report) -> bool:
    """§3：回傳是否為輿情檔；順帶累計排除統計。"""
    if MERGED_RE.match(path.name):
        return False
    hit = is_black(path.name)
    if hit:
        is_system = any(k in hit.lower() for k in SYSTEM_RULE_HINT)
        rep.excluded_system += is_system
        rep.excluded_report += not is_system
        rep.excluded.append((company, path.name,
                             '分析報告／系統檔' if is_system else '年報／季報／公告／財報', hit))
        return False
    if is_white(path.name):
        return True
    verdict, why = sniff_content(path)
    if verdict is True:
        return True
    if verdict is False:
        rep.excluded_report += 1
        rep.excluded.append((company, path.name, '內容判定為財報／公告', why))
        return False
    rep.manual.append((company, path.name, why, '請人工確認後手動歸檔或刪除'))
    return False


def remove(path: Path, ctx: Ctx, rep: Report, company: str) -> str:
    """刪單一檔並回傳結果字串（dry-run 只預覽）。"""
    if ctx.dry_run:
        return '預覽：將刪除'
    ok, how = delete_file(ctx.root, path, ctx.use_git)
    if ok:
        rep.deleted += 1
        return f'已刪除（{how}）'
    rep.errors.append((company, path.name, f'刪除失敗（{how}）'))
    return '刪除失敗'


def apply_retention(company: str, reports: list[tuple[Path, str]], ctx: Ctx, rep: Report) -> None:
    """§4 年報／季報保存期限：過期就刪，但保底保留最新 N 期。"""
    parsed: dict[str, list[tuple[Path, dt.date, str]]] = {'annual': [], 'interim': []}
    code = ticker_of(company)
    for path, kind in reports:
        # 先去掉開頭代號：代號可能長得像年份（2002_annual_2024.md 不是 2002 年）
        got = report_end(path.name.removeprefix(f'{code}_') if code else path.name, kind)
        if got is None:
            rep.unknown.append((company, path.name, KIND_ZH[kind]))
            continue
        parsed[kind].append((path, *got))

    for kind, items in parsed.items():
        keep_n = KEEP_ANNUAL_MIN if kind == 'annual' else KEEP_INTERIM_MIN
        cut = ctx.annual_cut if kind == 'annual' else ctx.interim_cut
        newest = sorted({d for _, d, _ in items}, reverse=True)[:keep_n]
        for path, end, how in sorted(items, key=lambda t: (t[1], t[0].name)):
            if end >= cut:
                continue
            if end in newest:
                rep.protected.append((company, path.name, KIND_ZH[kind], end.isoformat(),
                                      f'已過期，但屬最新 {keep_n} 期（保底保留）'))
                continue
            result = remove(path, ctx, rep, company)
            rep.expired.append((company, path.name, KIND_ZH[kind], end.isoformat(), how, result))


KIND_ZH = {'annual': '年報', 'interim': '季報／半年報', 'opinion': '輿情彙整檔', 'raw': '輿情原檔'}


def process_company(company_dir: Path, ctx: Ctx, rep: Report) -> None:
    company = company_dir.name
    rep.companies += 1

    by_year: dict[int, list[Path]] = {}
    reports: list[tuple[Path, str]] = []
    for path in sorted(company_dir.glob('*.md')):
        if not path.is_file():
            continue
        rep.scanned += 1
        try:
            # (a) 輿情彙整檔本身：只看保存期限
            m = MERGED_RE.match(path.name)
            if m:
                end = dt.date(int(m.group(1)), 12, 31)
                if end < ctx.annual_cut:
                    rep.expired.append((company, path.name, KIND_ZH['opinion'], end.isoformat(),
                                        '檔名年度', remove(path, ctx, rep, company)))
                continue
            # (b) 輿情原檔
            keep = classify(path, company, rep)
            year, tag = year_of(path, ctx.today) if keep else (0, '')
            if not keep:
                # (c) 非輿情：年報／季報進保存期限檢查
                kind = report_kind(path)
                if kind:
                    reports.append((path, kind))
                elif SEC_RAW_RE.match(path.name):          # SEC 原檔名但檔頭沒有表單種類
                    rep.unknown.append((company, path.name, '種類不明（檔頭無 FORM 字樣）'))
                continue
        except OSError as exc:
            rep.errors.append((company, path.name, f'讀取失敗：{exc}'))
            continue

        if path.stat().st_size == 0:
            rep.errors.append((company, path.name, '空檔（0 bytes）：不併入、不刪除'))
            continue
        end = dt.date(year, 12, 31)          # 與彙整檔同粒度：整年一起過期
        if end < ctx.annual_cut:
            if tag in ('content', 'mtime'):            # 年份是推定的 → 不自動刪
                rep.manual.append((company, path.name, f'年份 {year} 為{tag}推定且已超過保存期限',
                                   '確認年份後手動刪除或改名'))
            else:
                rep.expired.append((company, path.name, KIND_ZH['raw'], end.isoformat(),
                                    f'檔名年份（{tag}）', remove(path, ctx, rep, company)))
            continue
        rep.sentiment += 1
        by_year.setdefault(year, []).append(path)
        if tag in ('content', 'mtime'):
            rep.notes.append(f'{company}/{path.name}：年份 {year} 為 {tag} 推定')

    apply_retention(company, reports, ctx, rep)
    for year in sorted(by_year):
        merge_year(company_dir, year, by_year[year], ctx, rep)


def merge_year(company_dir: Path, year: int, sources: list[Path], ctx: Ctx, rep: Report) -> None:
    company = company_dir.name
    merged = company_dir / f'{year}_PublicOpinion.md'
    sources = sorted(sources, key=lambda p: (month_key(p.name), p.name))

    try:
        body = split_body(merged)
    except OSError as exc:
        rep.errors.append((company, merged.name, f'讀取失敗：{exc}；該年度不合併、不刪任何檔'))
        return
    norm_body = _norm(body)
    known = set(SOURCE_RE.findall(body))
    added, added_bytes, usable = [], 0, []
    for src in sources:
        try:
            probe = _norm(read_strict(src))
            if not probe:
                rep.errors.append((company, src.name, '沒有文字內容：不併入、不刪除'))
                continue
            if src.name in known and probe in norm_body:             # 已併入相同內容
                usable.append(src)
                continue
            section = build_section(src, year, ctx.today, is_update=src.name in known)
        except OSError as exc:
            rep.errors.append((company, src.name, f'讀取失敗：{exc}'))
            continue
        body += section
        norm_body += _norm(section)
        added.append(src)
        usable.append(src)
        added_bytes += src.stat().st_size

    if not usable:
        return
    if ctx.dry_run:
        rep.merged_files.add(str(merged))
        rep.detail.append((company, year, merged.name, len(added), len(usable), '預覽：將併入／刪除'))
        return

    titles = re.findall(r'^## (.+)\n\n<!-- source-file:', body, flags=re.M)
    total = len(set(SOURCE_RE.findall(body)))
    try:
        atomic_write(merged, build_header(company, year, titles, len(added), total) + body)
    except OSError as exc:
        rep.errors.append((company, merged.name, f'寫入失敗：{exc}；該年度不刪任何檔'))
        return
    rep.merged_files.add(str(merged))

    merged_text = read_text(merged)
    merged_norm = _norm(merged_text)
    size = merged.stat().st_size
    if size == 0 or (added_bytes and size < added_bytes * 0.95):        # C1／C4
        rep.errors.append((company, merged.name, 'C1/C4 未通過：併入可能不完整，該年度不刪任何檔'))
        rep.detail.append((company, year, merged.name, len(added), 0, 'C1/C4 未通過'))
        return
    if size > MAX_BYTES:
        rep.notes.append(f'{company}/{merged.name} 已超過 20 MB，請依 SKILL.md §5.1 切成 _part{{n}}')

    deleted = 0
    for src in usable:
        fail = verify(merged_text, merged_norm, src)
        if fail:
            rep.errors.append((company, src.name, f'{fail}：不刪除'))
            continue
        ok, how = delete_file(ctx.root, src, ctx.use_git)
        if ok:
            deleted += 1
            rep.deleted += 1
        else:
            rep.errors.append((company, src.name, f'刪除失敗（{how}）'))
    rep.detail.append((company, year, merged.name, len(added), deleted, '—'))


# ==========================================================================
# 報告
# ==========================================================================

def render_report(rep: Report, ctx: Ctx, git_note: str) -> str:
    def table(header: list[str], rows: list) -> str:
        if not rows:
            return '（無）\n'
        cell = lambda c: str(c).replace('|', r'\|').replace('\n', ' ')
        head = '| ' + ' | '.join(header) + ' |\n|' + '|'.join([' :--- '] * len(header)) + '|\n'
        return head + '\n'.join('| ' + ' | '.join(cell(c) for c in r) + ' |' for r in rows) + '\n'

    expired_n = sum(1 for r in rep.expired if r[-1].startswith(('已刪除', '預覽')))
    mode = '（DRY-RUN 預覽：未寫入、未刪除任何檔）' if ctx.dry_run else ''
    lines = [
        f'# ArrangePublicOpinionMd 執行報告 {now_taipei():%Y-%m-%d %H:%M}{mode}\n',
        git_note + '\n',
        f'> 保存期限：年報與輿情期末日早於 **{ctx.annual_cut}**、季報／半年報期末日早於 '
        f'**{ctx.interim_cut}** 即刪除（基準日 {ctx.today}；保底保留最新 {KEEP_ANNUAL_MIN} 期年報、'
        f'{KEEP_INTERIM_MIN} 期季報）。\n',
        '## Section 1 — 統計概覽\n',
        table(['指標', '數量'], [
            ('掃描公司資料夾數', rep.companies),
            ('掃描 `.md` 總數', rep.scanned),
            ('判定為輿情檔（併入）', rep.sentiment),
            ('排除：年報／季報／公告', rep.excluded_report),
            ('排除：分析報告／系統檔', rep.excluded_system),
            ('產生／更新的彙整檔數', len(rep.merged_files)),
            ('保存期限：過期刪除', expired_n),
            ('保存期限：保底保留', len(rep.protected)),
            ('保存期限：期別無法判定（保留）', len(rep.unknown)),
            ('實際刪除檔數（合計）', rep.deleted),
            ('待人工確認', len(rep.manual)),
        ]),
        '\n## Section 2 — 保存期限清理\n',
        '### 2.1 過期刪除\n',
        table(['公司', '檔名', '種類', '期末日', '期末日依據', '結果'], rep.expired),
        '\n### 2.2 已過期但保底保留\n',
        table(['公司', '檔名', '種類', '期末日', '原因'], rep.protected),
        '\n### 2.3 期別無法判定（保留，請人工確認）\n',
        table(['公司', '檔名', '種類'], rep.unknown),
        '\n## Section 3 — 輿情彙整明細\n',
        table(['公司', '年份', '彙整檔', '本次併入', '已刪除原檔', '備註'], rep.detail),
        '\n## Section 4 — 排除清單（非輿情，未併入）\n',
        table(['公司', '檔名', '排除原因', '命中規則'], rep.excluded),
        '\n## Section 5 — 人工確認清單\n',
        table(['公司', '檔名', '判定困難的原因', '建議'], rep.manual),
        '\n## Section 6 — 錯誤與跳過\n',
        table(['公司', '檔名', '錯誤／跳過原因'], rep.errors),
        '\n## 附註\n',
        ('\n'.join(f'- {n}' for n in rep.notes) or '（無）') + '\n',
        '\n## 復原指引\n',
        '```bash\ngit checkout HEAD -- "<公司資料夾>/<被刪檔名>"\n```\n',
    ]
    return '\n'.join(lines)


# ==========================================================================
# 自我測試（檔名規則；selftest_run 跑完整流程）
# ==========================================================================

SELFTEST_CASES = [  # (檔名, 種類, 期末日)
    ('00883_AnnualReport_2024.md', 'annual', '2024-12-31'),
    ('2971_AnnualReport_2026Jul_EDINET.md', 'annual', '2026-07-31'),
    ('8433_annual_2024.md', 'annual', '2024-12-31'),
    ('4417_2024_annual_report.md', 'annual', '2024-12-31'),
    ('2022年報2022_2245_20230613F04_20260420_120806.md', 'annual', '2022-12-31'),
    ('2024_6781_20250528FE6_20260819_231851.md', 'annual', '2024-12-31'),
    ('UHS_10K_2024-12-31.md', 'annual', '2024-12-31'),
    ('7203_FY2025_annual_results.md', 'annual', '2025-12-31'),
    ('20240415_2023年年報.md', 'annual', '2023-12-31'),
    ('202406有価証券報告書－第37期(20230401－20240331).md', 'annual', '2024-03-31'),
    ('2024有価証券報告書－第15期202401020241231.md', 'annual', '2024-12-31'),
    ('20260513_2026年3月期決算短信.md', 'annual', '2026-03-31'),
    ('2026年3月期第3四半期決算短信〔IFRS〕(連結)（1500）.md', 'interim', '2025-12-31'),
    ('00941_interim_2025.md', 'interim', '2025-06-30'),
    ('01426_InterimResults_2026.md', 'interim', '2026-06-30'),
    ('evtc-20260630.md', 'interim', '2026-06-30'),
    ('20250828二零二五年中期報告.md', 'interim', '2025-06-30'),
    ('20260811_2026年中期業績公告.md', 'interim', '2026-06-30'),
    ('00941_Quarter_2026H1.md', 'interim', '2026-06-30'),
    ('02633_Quarter_2027H1_Results.md', 'interim', '2027-06-30'),
    ('01426_Quarter_2026Q2_OpStats.md', 'interim', '2026-06-30'),
    ('4417_2026Q1_quarterly_report.md', 'interim', '2026-03-31'),
    ('7203_FY2026_Q3_results.md', 'interim', '2026-09-30'),
    ('3492_Quarter_2025Aug.md', 'interim', '2025-08-31'),
    ('UHS_10Q_2026-03-31.md', 'interim', '2026-03-31'),
    ('202504_8433_AI1_20260522_011705.md', 'interim', '2025-12-31'),
    ('202601_2881_AI1.md', 'interim', '2026-03-31'),
]
SELFTEST_NOT_REPORT = ['2971_Presentation_2026Jul.md', '4417_IRPresentation_20260915.md',
                       '00941_analysis_report.md', '202610231417.md', 'AnalysisResult.md',
                       '2026_PublicOpinion.md', '202612_輿情新聞.md', 'sector.md',
                       '20260813_2027年3月期第1四半期決算説明資料.md', '202606_Official_IR.md']


def selftest_run() -> list[str]:
    """在暫存 git repo 跑一次完整流程，確認該留的檔都還在；回傳失敗訊息。"""
    bad: list[str] = []
    today = dt.date(2026, 12, 12)
    long = '相同開頭' * 60
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp).resolve()
        co = root / '2002中鋼'
        co.mkdir()
        old = '\n## 2026-12 · 輿情新聞\n\n<!-- source-file: 202612_輿情新聞.md | x -->\n\n' + long + '\n'
        files = {'2026_PublicOpinion.md': BODY_MARK + old, '202612_輿情新聞.md': long + '\n後來補寫',
                 '2002_annual_2024.md': 'x', '2002_annual_2023.md': 'x', '2002_annual_2022.md': 'x',
                 '2002_reddit.md': '貼文 2026-11-02', '202001_a[1].md': 'x', '202001_a1.md': 'x',
                 '202611_blank.md': ' \n'}
        for n, text in files.items():
            (co / n).write_text(text, encoding='utf-8')
        (co / '202610_big5.md').write_bytes('輿情'.encode('big5'))
        git = run_git(root, ['init', '-q'])[0] and run_git(root, ['add', '-A'])[0] and run_git(
            root, ['-c', 'user.name=t', '-c', 'user.email=t@example.com', 'commit', '-qm', 't'])[0]
        ctx = Ctx(root, today, years_before(today, 3), years_before(today, 1), git, False)
        if git:                                     # 檔名含 [ ]：只刪自己
            delete_file(root, co / '202001_a[1].md', True)
            if (co / '202001_a[1].md').exists() or not (co / '202001_a1.md').exists():
                bad.append('刪 202001_a[1].md 時刪錯檔')
        process_company(co, ctx, Report())
        left = {p.name for p in co.iterdir()}
        merged = read_text(co / '2026_PublicOpinion.md')
        for ok, msg in (
                ('後來補寫' in merged and '202612_輿情新聞.md' not in left, '同名檔補寫的內容沒有併入'),
                ('202610_big5.md' in left, '非 UTF-8 的原檔被刪'),
                ('202611_blank.md' in left, '空白檔被刪'),
                ({'2002_annual_2024.md', '2002_annual_2023.md'} <= left and '2002_annual_2022.md' not in left,
                 '代號像年份時年報期別判錯'),
                ('貼文 2026-11-02' in merged, '代號像年份的輿情檔沒有併入 2026 年')):
            if not ok:
                bad.append(msg)
    p = subprocess.run([sys.executable, __file__, '--dry-run', '--today', '2026-13-01'], capture_output=True)
    if p.returncode != 2 or b'Traceback' in p.stderr:       # 日期打錯要給用法提示，不是 traceback
        bad.append(f'--today 打錯日期時應結束碼 2 且沒有 traceback，得到 {p.returncode}')
    return bad


def selftest() -> int:
    fails = 0
    for name, kind, end in SELFTEST_CASES:
        # SEC 原檔名的種類要讀檔頭，selftest 只驗期末日
        got_kind = kind if SEC_RAW_RE.match(name) else report_kind(Path(name))
        got = report_end(name, kind)
        ok = got_kind == kind and got is not None and got[0].isoformat() == end
        fails += not ok
        print(f'{"PASS" if ok else "FAIL"}  {name} → {got_kind} {got[0] if got else None}'
              f'（預期 {kind} {end}）')
    for name in SELFTEST_NOT_REPORT:
        got_kind = report_kind(Path(name))
        fails += got_kind is not None
        print(f'{"PASS" if got_kind is None else "FAIL"}  {name} → {got_kind}（預期 非財報）')
    for name in ('202607_Xueqiu.md', '2026_reddit.md', '202612_輿情新聞.md',
                 '202610231417.md', '2026121310.md', '2026120312_1.md'):
        ok = not is_black(name) and bool(is_white(name))
        fails += not ok
        print(f'{"PASS" if ok else "FAIL"}  {name} → 輿情白名單')
    for name in ('2026042200516.md', '20260627.md', 'ltn20131205481.md', '202601_2881_AI1.md',
                 '20260324以春泉產業信託的基金單位.md', '2026_PublicOpinion.md', 'AnalysisResult.md',
                 'TLK_20F_2025-12-31.md', 'TLK_6K_2026-06-30.md', 'UHS_8K_2026-06-30.md'):
        ok = bool(is_black(name))
        fails += not ok
        print(f'{"PASS" if ok else "FAIL"}  {name} → 黑名單（非輿情）')
    for msg in selftest_run():
        fails += 1
        print(f'FAIL  {msg}')
    print(f'selftest：{"OK" if not fails else f"{fails} 項失敗"}')
    return 1 if fails else 0


# ==========================================================================
# 進入點
# ==========================================================================

def main() -> int:
    if hasattr(sys.stdout, 'reconfigure'):          # Windows 輸出被導向時預設 cp950，印日文檔名會中斷
        sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    ap = argparse.ArgumentParser(description='公司資料夾保存期限清理 + 輿情年度彙整')
    ap.add_argument('--root', default=str(Path(__file__).resolve().parents[4]),
                    help='FinancialReport repo 根目錄')
    ap.add_argument('--dry-run', action='store_true', help='只預覽，不寫檔、不刪檔')
    ap.add_argument('--annual-years', type=int, default=3, help='年報與輿情保存年數（預設 3）')
    ap.add_argument('--interim-years', type=int, default=1, help='季報與半年報保存年數（預設 1）')
    ap.add_argument('--today', type=dt.date.fromisoformat, help='基準日 YYYY-MM-DD（預設今天，測試用）')
    ap.add_argument('--selftest', action='store_true', help='只跑自我測試（檔名規則＋暫存 repo 的合併與刪除）')
    args = ap.parse_args()
    if args.selftest:
        return selftest()

    root = Path(args.root).resolve()
    if not (root / 'AGENTS.md').exists():
        print(f'[中止] {root} 底下找不到 AGENTS.md，路徑可能錯誤。', file=sys.stderr)
        return 1
    if args.annual_years < 1 or args.interim_years < 1:
        print('[中止] 保存年數必須 ≥ 1。', file=sys.stderr)
        return 1
    today = args.today or now_taipei().date()
    use_git = run_git(root, ['rev-parse', '--is-inside-work-tree'])[0]
    ctx = Ctx(root, today, years_before(today, args.annual_years),
              years_before(today, args.interim_years), use_git, args.dry_run)

    git_note = ('> git 可用，刪除以 `git rm` 執行，可復原。' if use_git
                else '> [!WARNING]\n> 無 git 保護，刪除不可復原。')
    if use_git:
        dirty = [l for l in run_git(root, ['-c', 'core.quotepath=off', 'status', '--porcelain',
                                          '-uall'])[1].splitlines()
                 if l.strip().strip('"').endswith('.md')]     # 不關 quotepath 時中文路徑會跳脫成八進位
        if dirty:
            git_note += f'\n>\n> 執行前工作區有 {len(dirty)} 個未提交的 `.md` 變更。'

    rep = Report()
    for d in sorted(root.iterdir()):
        if (d.is_dir() and d.name not in SKIP_DIRS and not d.name.startswith('.')
                and not d.name.endswith('ScreenerResult') and not d.name.endswith('_state')):
            process_company(d, ctx, rep)

    text = render_report(rep, ctx, git_note)
    expired_n = sum(1 for r in rep.expired if r[-1].startswith(('已刪除', '預覽')))
    print(f'公司 {rep.companies}｜掃描 {rep.scanned}｜輿情 {rep.sentiment}｜'
          f'彙整檔 {len(rep.merged_files)}｜過期刪除 {expired_n}｜保底保留 {len(rep.protected)}｜'
          f'期別不明 {len(rep.unknown)}｜刪除合計 {rep.deleted}｜人工確認 {len(rep.manual)}')
    if ctx.dry_run:
        print(text)
        return 0
    log_dir = root / 'Log'
    log_dir.mkdir(exist_ok=True)
    out = log_dir / f'ArrangePublicOpinionMd_Summary_{today:%Y%m%d}.md'
    out.write_text(text, encoding='utf-8', newline='\n')
    print(f'報告：{out}')
    return 0


if __name__ == '__main__':
    sys.exit(main())
