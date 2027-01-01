/goal

# IndexChart：全球股市 CAPE、三地 REIT 估值與五地實質房價排程圖表

> **目的**：抓取最新公開官方與權威統計，產製 13 張上限 30 年的高解析度 PNG 圖表，並整份重寫 `IndexChart/IndexChartResult.md` 後推送至 GitHub `master`。
> **執行模式**：全自動排程（Scheduled Run），中途不停下來提問，從 Step 0 一路做到 Step 6。
> **規則優先序**：`AGENTS.md` ＞ 本檔（`IndexChart/IndexChart.md`）＞ 各 Skill。
> **執行 Skill**：有 `Skill` 工具就呼叫；沒有（例：Gemini）就直接讀 `.claude/skills/<名稱>/SKILL.md` 照做。

---

## 0. 目錄配置與容錯原則

### 0.1 目錄精簡配置（必守）

- **`IndexChart/` 根目錄（只保留展示與入口檔）**：
  - `IndexChart/IndexChart.md`（本排程規則；僅在來源改版或規則調整時修改）
  - `IndexChart/IndexChartResult.md`（唯一結果報告，每輪整份重寫）
  - `IndexChart/*.png`（固定 13 張 PNG 圖表，詳見 §2）
- **`IndexChart/material/`（所有程式、原始檔與中繼資料）**：
  - `IndexChart/material/generate_charts.py`（抓資料、畫圖、離線自測與結果驗收腳本）
  - `IndexChart/material/tw_house_price_sinyi.csv`（台灣信義房價指數全台季基準檔）
  - `IndexChart/material/summary_stats.json`（每輪最新統計摘要與錯誤紀錄）
  - 日後新增任何腳本、原始資料、快取或中繼檔，一律放進 `IndexChart/material/`，不得散落於 `IndexChart/` 根目錄。
- **禁止動用的檔案**：`Invest/checkSheet.xlsx`、`.env` 與其他非本任務檔案不可修改也不得暫存。

### 0.2 排程容錯原則

- 單一外部來源逾時、維護或改版時，不中止整輪任務，也不刪除既有舊圖。
- 腳本預設保留舊 PNG 與上一輪數據、將錯誤寫入 `IndexChart/material/summary_stats.json`，並由結果檔底部 AI 區記錄待辦。
- 若本輪所有資料最新期別皆與上一輪相同，仍更新時間戳並在底部 AI 區註明「本輪無新增期別」後正常結束。

---

## 1. 不可違反規則

1. **目錄精簡**：`IndexChart/` 根目錄只留 `IndexChart.md`、`IndexChartResult.md`、13 張 PNG 與 `material/` 子資料夾。
2. **版面順序（`AGENTS.md` 六）**：`IndexChart/IndexChartResult.md` 必須依序為「最上方 13 張 PNG 置頂 → 中段三大類人看判讀 → 最底部 `## 三、🤖 給 AI 看`」。
   - 圖表前不放長文，且全部 13 張 PNG 必須全數位於 `## 二、` 之前、`## 三、🤖 給 AI 看` 不得放圖。
   - 中段人看區只寫水位、利多與風險，不另增跨市場總覽重複摘要，也不放 URL、公式、路徑或除錯細節。
   - 每個有對應 AI 區塊的章節末行只留 `> 🤖 給 AI 看：[標題](#ai-N)`，並與底部 `<a id="ai-N"></a>` 一對一吻合。
3. **30 年上限與缺口透明**：每條序列最多取近 30 年（`MAX_YEARS = 30`）；不足 30 年時取公開可驗證最長區間，並在圖註、人看區與 AI 區寫明實際年數與原因，不用模型記憶補值。
4. **利多與風險並陳（`AGENTS.md` 二 §1）**：每個市場皆須同時寫出投資機會（利多）與投資風險（利空）。
5. **不做技術分析（`AGENTS.md` 二 §8）**：只談估值水位、中位數／百分位、殖利率與利率比值、實質房價與基本面；禁寫均線、K 線、RSI／KD／MACD、支撐／壓力位、52 週高低、量價或籌碼。
6. **零表格與檔案上限**：`IndexChartResult.md` 禁用 Markdown 表格（`|` 開頭）與 HTML `<table>`，一律用 key-value 條列，且須 ≤ 800 行、≤ 46,080 bytes。
7. **繁體中文台灣用語（`AGENTS.md` 四）**：專有名詞首次出現寫成「中文（English）」，例：席勒本益比（CAPE）、不動產投資信託（REIT）、股價淨值比（P/B）、消費者物價指數（CPI）。
8. **雙重驗收**：產圖後必須目視檢查有異動的 PNG（首輪或改版查全 13 張），並執行 `--verify-result` 與 `docs_check.py check` 皆為 0 錯才推送。

---

## 2. 13 張 PNG 清單與資料來源

### 2.1 五大股市席勒本益比（CAPE）— 5 張

- `IndexChart/cape_tw.png`（台股 TAIEX）
  - 主來源：臺灣證券交易所（TWSE）月報 `C02001.zip`（1998～最新之加權指數與全體上市公司本益比）＋ 行政院主計總處月 CPI（`cpiidx.xls`）。
  - 公式：`實質加權指數 ÷ 過去 120 個月實質隱含盈餘平均`；因需 10 年前置盈餘，有效起點為 2007-12。
  - 交叉驗證：Siblis Research（`cape-ratios-by-country` 最新兩年台灣 CAPE）與財經 M 平方（MacroMicro）。
- `IndexChart/cape_hk.png`（港股恒生指數）
  - 主來源：Siblis Research `https://siblisresearch.com/data/hang-seng-cape/`（免費歷史 10 年＋最新月份）。
  - 交叉驗證：GuruFocus 恒生指數 Shiller PE；日後若出現免費官方長序列再擴充至最多 30 年。
- `IndexChart/cape_cn.png`（陸股）與 `IndexChart/cape_jp.png`（日股）
  - 主來源：Siblis Research `https://siblisresearch.com/data/cape-ratios-by-country/`（免費歷史 20 年＋最新月份）。
- `IndexChart/cape_us.png`（美股 S&P 500）
  - 主來源：Robert Shiller 耶魯大學官方 `ie_data.xls`（自 `https://shillerdata.com/` 自動擷取最新下載網址），取近 30 年月資料。

### 2.2 三地 REIT 估值與利率比值 — 3 張三合一圖

每張對齊同一時間軸呈現三面板：① 股價淨值比（P/B 或 P/NAV）、② 股利／分配殖利率（%）、③ 殖利率 ÷ 當地 10 年期公債利率（倍）。

- `IndexChart/reit_hk.png`（港股 REIT）
  - 估值與殖利率：前五大港股 REIT 市值加權籃子（領展 0823、置富 0778、冠君 2778、陽光 0435、泓富 0808，占全港 REIT 總市值逾八成；市場始於 2005-11），自 CompaniesMarketCap 擷取月頻殖利率、市值與半年度 P/B。
  - 10 年公債分母：香港金管局（HKMA）官方 API 串接（`efbn-yield-endperiod` → `gov-bond/instit-bond-price-yield-daily`〔`ind_pricing_10y**`〕→ `ibpgsbp` → `monetary-statistics` 與 `ibpgsbp` 每日報價）。
  - 交叉驗證：恒生房地產基金指數（HSREIT）月報與 `hk_state/AnalysisResult.md`。
- `IndexChart/reit_us.png`（美股 REIT）
  - P/B：Nareit 季報 T-Tracker（`REIT_Industry_Tracker_*.xlsx`，All Equity REITs，2000 Q1 起），百分比轉小數後依 $\text{P/B} = \frac{1 - d_m}{d_m} \cdot \frac{d_b}{e_b}$ 計算；註明美國 GAAP 折舊使常態 P/B 高於 1 倍。
  - 殖利率與分母：Nareit `MonthlyHistoricalReturns.xls`（近 30 年月資料）與 FRED `GS10`。
- `IndexChart/reit_jp.png`（日股 J-REIT）
  - P/NAV 與殖利率：日本不動產證券化協會（ARES）官方 `ares_jreit_databook_*.xlsx`（自 `https://www.ares.or.jp/action/jreit/` 動態擷取），取 `NAV倍率`（2002-02 起）與 `予想分配金利回り`（2001-09 起）。
  - 10 年公債分母：日本財務省（MOF）`jgbcme_all.csv`（10Y JGB 月底值）。
  - 負／近零利率遮罩：10Y JGB ≤ 0.25%（2016–2022）時比值失真，以灰底陰影遮罩並略過計算。

### 2.3 五地實質房價指數（已扣通膨，2010 年平均＝100）— 5 張

- `IndexChart/real_house_price_hk.png`（香港）：BIS / FRED `QHKR628BIS`（近 30 年季資料）。
- `IndexChart/real_house_price_tw.png`（台灣）：`IndexChart/material/tw_house_price_sinyi.csv`（信義全台季指數，2001 Q1 起）÷ 主計總處月 CPI（`cpiidx.xls` 轉季平均），換算 `2010 年平均＝100`。
  - 每輪先查 `https://www.sinyinews.com.tw/quarterly` 有無新季度，並與內政部全國住宅價格指數交叉核對。
- `IndexChart/real_house_price_jp.png`（日本）：BIS / FRED `QJPR628BIS`（近 30 年；標註 2008 Q2 口徑切換）。
- `IndexChart/real_house_price_us.png`（美國）：BIS / FRED `QUSR628BIS`（近 30 年）。
- `IndexChart/real_house_price_cn.png`（中國）：BIS / FRED `QCNR628BIS`（2005 Q2 起，BIS 完整歷史；標註 2016 Q1 口徑切換）。

---

## 3. 全自動執行步驟（Step 0 ～ Step 6）

### Step 0：Git 同步、時間戳與環境確認

1. 依 `github` Skill §1.1 同步最新 `master`：
   ```bash
   python3 .claude/skills/github/scripts/github_ops.py preflight
   git fetch origin master --prune && git merge origin/master --no-edit
   ```
2. 實取台北時間，並確認 `matplotlib`、`xlrd`、`openpyxl` 與中文字型 `Noto Sans CJK TC` 可用（缺套件或字型即自動安裝）：
   ```bash
   TZ=Asia/Taipei date '+%Y/%m/%d %H:%M:%S (UTC+8)'
   python3 -c "import matplotlib, xlrd, openpyxl; print('deps OK')"
   ```
3. 讀取上一版 `IndexChart/material/summary_stats.json`（若存在），記錄各指標上輪最新日期，供本輪比對異動。

### Step 1：更新台灣信義房價最新季度與跨報告核對

1. 查 `https://www.sinyinews.com.tw/quarterly`（若連線逾時，改用瀏覽器工具或上網搜尋「信義房價指數」最新季報）。
   - 若有新季度，按 `YYYY-Q#,<數值>`（例：`2026-Q4,169.10`）補入 `IndexChart/material/tw_house_price_sinyi.csv`。
2. 讀取 `hk_state/AnalysisResult.md` 與 `jp_state/AnalysisResult.md` 頂部摘要，確認跨報告 REIT 與房市數據無矛盾。

### Step 2：執行腳本產製 13 張 PNG

1. 執行離線自測與全自動產圖：
   ```bash
   python3 IndexChart/material/generate_charts.py --selftest
   python3 IndexChart/material/generate_charts.py
   ```
   - 預期：`selftest: OK (10/10)`，且 13 張 PNG 輸出至 `IndexChart/`、統計寫入 `IndexChart/material/summary_stats.json`。
2. 檢查 `summary_stats.json` 的 `errors` 欄位：
   - 若為來源結構改版（非短暫逾時），先修正 `IndexChart/material/generate_charts.py`，再重跑 `python3 IndexChart/material/generate_charts.py --only {cape|reit|house}`。
   - 若為遠端暫時維護，保留舊圖並把錯誤記進結果檔底部 AI 區。

### Step 3：數據檢核與目視驗收 PNG

1. 讀 `IndexChart/material/summary_stats.json`，確認 13 組數據最新日期與數值合理（美股 REIT P/B > 0、港股 REIT 利率比值無斷層、日本負利率區間已遮罩）。
2. 用看圖工具（Claude 用 `Read`、Gemini 用 `view_file`）檢查本輪異動的 PNG（首輪或改版查全 13 張），確認繁體中文無方框、標籤不重疊、無裁切。

### Step 4：整份重寫 `IndexChart/IndexChartResult.md`

依 §1 版面規則整份重寫，圖檔與結果檔同在 `IndexChart/`，一律用相對路徑 `xxx.png`：

- **檔頭**：`> **更新時間（Last Updated）：YYYY/MM/DD HH:MM:SS (UTC+8)**`、H1 標題與 1～2 行導言。
- **`## 一、13 張總經與估值長期走勢圖（圖表置頂，上限 30 年）`**：檔頭後立刻接全部 13 張 PNG：
  - `### 1.1 五大股市席勒本益比（CAPE）`：`cape_tw.png`、`cape_hk.png`、`cape_cn.png`、`cape_jp.png`、`cape_us.png`
  - `### 1.2 港、美、日不動產投資信託（REIT）估值與公債利率比值`：`reit_hk.png`、`reit_us.png`、`reit_jp.png`
  - `### 1.3 五地實質房價指數（已扣通膨，2010 年平均＝100）`：`real_house_price_hk.png`、`real_house_price_tw.png`、`real_house_price_jp.png`、`real_house_price_us.png`、`real_house_price_cn.png`
- **`## 二、各類指標重點判讀（給人看）`**：
  - `### 2.1 五大股市席勒本益比（CAPE）判讀`（期間、最新值對中位數／百分位、利多與風險；末行連 `#ai-1`）
  - `### 2.2 港、美、日 REIT 估值與公債利率比值判讀`（期間、P/B 或 P/NAV、殖利率、利率比值、利多與風險；末行連 `#ai-2`）
  - `### 2.3 五地實質房價指數（已扣通膨）判讀`（期間、最新指數與變動、利多與風險；末行連 `#ai-3` 與 `#ai-4`）
- **分隔線 `---` 與 `## 三、🤖 給 AI 看（資料來源、未滿 30 年說明、公式與排程紀錄）`**：
  - `<a id="ai-1"></a>` 五大股市 CAPE 來源網址、未滿 30 年原因、台股自算公式與交叉驗證。
  - `<a id="ai-2"></a>` 三地 REIT 來源網址、美股 P/B 恆等式、港股籃子核對、HKMA 10Y 串接與日本負利率遮罩。
  - `<a id="ai-3"></a>` 五地實質房價來源網址、台灣信義 ÷ CPI 換算與內政部核對、BIS 口徑斷點。
  - `<a id="ai-4"></a>` 排程執行紀錄（時間、較上輪異動、錯誤清單）、重跑指令（指向 `IndexChart/material/`）、檔案清單與下輪待辦。

### Step 5：自動驗收

兩項指令都必須回傳 0 錯才可提交：

```bash
python3 IndexChart/material/generate_charts.py --verify-result
python3 .claude/scripts/docs_check.py check
```

### Step 6：同步、提交與推送 GitHub

依 `github` Skill §1.2～§1.3 執行：

```bash
git fetch origin master --prune && git merge origin/master --no-edit
git add -A IndexChart/
git status --short          # 確認只有 IndexChart/ 檔案，未誤動 Invest/checkSheet.xlsx 或 .env
```

- 提交訊息格式：`chore(IndexChart): YYYY-MM-DD 更新 13 張圖表與結果報告`（規則或結構調整用 `refactor(IndexChart): ...`）。
- 推送目的地依 `github` Skill §1.3：本機直推 `git push origin master`；雲端或被指定工作分支時推工作分支並開 PR 交給 `auto-merge.yml`。
