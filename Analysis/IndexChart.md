/goal

# IndexChart：全球股市 CAPE、三地 REIT 估值與五地實質房價排程圖表（人看與圖表置頂、AI 資料全收最底）

## 0. 一句話任務與排程模式

本檔為**全自動排程執行（Scheduled Run）**任務：不中途提問，從 Step 0 一路執行到 Step 6。每輪自動抓取最新官方與權威公開統計數據，執行 `Analysis/IndexChart/generate_charts.py` 產製 **13 張高解析度 PNG 圖表**（皆限 **不超過 30 年**；查不到 30 年者取公開能取得的最長完整區間並明講年數與原因），驗收圖表與版面後，**整份重寫** `Analysis/IndexChartResult.md` 並推送至 GitHub `master` 分支。

- **排程容錯原則（Scheduled Run Resilience）**：
  - 單一外部來源暫時逾時、維護或改版時，**絕不中止整輪任務、絕不刪除既有舊圖**；腳本預設保留舊 PNG 與上一輪數據、於 `summary_stats.json` 記錄錯誤，並將異常寫入結果檔最底部 AI 區供下輪修復。
  - 若所有資料與上一輪日期完全相同（尚未發布新月／新季數據），仍更新時間戳並在底部 AI 區註明「本輪無新增期別」後正常結束。
- **核心檔案與權限**：
  - 規則主檔（必遵守，優先序高於本檔）：`AGENTS.md`
  - 本 prompt（規則，僅在來源失效需修訂時修改）：`Analysis/IndexChart.md`
  - 圖表產生腳本：`Analysis/IndexChart/generate_charts.py`
  - 台灣信義房價指數基準檔（每輪檢查官網有無新季並補入）：`Analysis/IndexChart/tw_house_price_sinyi.csv`
  - 輸出圖表與統計：`Analysis/IndexChart/*.png`（共 13 張 PNG）＋ `Analysis/IndexChart/summary_stats.json`
  - 唯一結果報告（每輪整份重寫）：`Analysis/IndexChartResult.md`
  - **嚴禁修改或暫存**：`Invest/checkSheet.xlsx`、`.env` 與其他非本任務檔案。

---

## 1. 鐵律（違反任一條＝本輪失敗）

1. **圖片放最上面、人看結論居中、讓 AI 看的資料放最下面（`AGENTS.md` §六）**：
   - **最上面（第一章：13 張圖表置頂）**：標題與時間戳後**直接呈現全部 13 張 PNG 圖表**（依序：5 大股市 CAPE → 3 地 REIT 三合一 → 5 地扣通膨實質房價），圖前不放長文，打開檔案第一眼即看圖。
   - **中段（第二章：人看總覽與利多／風險判讀）**：只放給投資人看的跨市場比較、利多與風險判讀；不放原始 URL、公式推導、檔案路徑、抓檔紀錄或除錯明細。
   - **最底部（`---` 分隔線後的第三章 `## 三、🤖 給 AI 看`，含 `<a id="ai-1"></a>` 等錨點）**：集中放所有給 AI 看的資訊：資料來源網址、實際起迄年數與未滿 30 年的原因、計算公式、口徑斷點、交叉驗證誤差、排程執行狀態與錯誤紀錄、下輪待辦。
   - 人看章節若有對應 AI 區塊，僅在章末留一行 `> 🤖 給 AI 看：[標題](#ai-N)`；每個連結必須精準對應 1 個錨點；全部 13 張 PNG 必須全數位於第二章（文字判讀）與第三章（AI 區）之前。
2. **嚴守 30 年上限，找不到就明講找到幾年**：
   - 每條時間序列最多涵蓋最近 30 年（`MAX_YEARS = 30`）。
   - 若公開資料不足 30 年，直接呈現最長可驗證區間，並在圖註、人看區期間欄位與底部 AI 區寫明實際年數與原因，絕不捏造或用模型記憶補值。
3. **同時寫利多與風險（`AGENTS.md` §1）**：
   - 頂部 30 秒總覽與每個大類／圖表下方皆須同時交代**投資機會（利多）**與**投資風險（利空）**。
4. **不做技術分析（`AGENTS.md` §8）**：
   - 只談估值水位、歷史中位數／百分位、殖利率與利率比值、實質房價（扣通膨）與基本面風險；嚴禁寫均線、K 線、RSI／KD／MACD、支撐／壓力位、52 週高低、量價或短線籌碼。
5. **結果檔零表格**：
   - `Analysis/IndexChartResult.md` 不可使用 Markdown 表格（`|` 開頭的行）或 HTML `<table>`，一律用 key-value 條列。
6. **繁體中文（台灣用語）與名詞格式（`AGENTS.md` §四）**：
   - 專有名詞首次出現寫成「中文（English）」，例：席勒本益比（CAPE）、不動產投資信託（REIT）、股價淨值比（P/B）、消費者物價指數（CPI）。
7. **每張 PNG 必須驗收**：
   - 產圖後必須用看圖工具檢查有更新的 PNG（首輪或改版檢查全部 13 張），並跑 `python3 Analysis/IndexChart/generate_charts.py --verify-result` 驗收結果檔結構。

---

## 2. 必產 13 張 PNG 清單與資料來源分層

### 2.1 五大股市席勒本益比（CAPE）— 5 張獨立 PNG

- `Analysis/IndexChart/cape_tw.png`（台股 TAIEX 席勒本益比）
  - **主來源（自動抓）**：臺灣證券交易所（TWSE）市場交易月報 `C02001.zip`（1998～最新月份之加權指數與全體上市公司本益比）＋ 行政院主計總處月 CPI（`cpiidx.xls`），依標準席勒公式計算：`實質加權指數 ÷ 過去 120 個月實質隱含盈餘平均`。
  - **交叉驗證**：核對 Siblis Research（`cape-ratios-by-country` 最新兩年台灣 CAPE）與財經 M 平方（MacroMicro）。
- `Analysis/IndexChart/cape_hk.png`（港股恒生指數 CAPE）
  - **主來源（自動抓）**：Siblis Research `https://siblisresearch.com/data/hang-seng-cape/`（公開免費歷史 10 年＋最新月份）。
  - **交叉驗證**：核對 GuruFocus 恒生指數 Shiller PE；若日後出現免費官方長序列可擴充至最長 30 年。
- `Analysis/IndexChart/cape_cn.png`（陸股 CAPE）
  - **主來源（自動抓）**：Siblis Research `https://siblisresearch.com/data/cape-ratios-by-country/`（公開免費歷史 20 年＋最新月份）。
- `Analysis/IndexChart/cape_jp.png`（日股 CAPE）
  - **主來源（自動抓）**：Siblis Research `https://siblisresearch.com/data/cape-ratios-by-country/`（公開免費歷史 20 年＋最新月份）。
- `Analysis/IndexChart/cape_us.png`（美股 S&P 500 CAPE）
  - **主來源（自動抓）**：Robert Shiller 耶魯大學官方 `ie_data.xls`（自 `https://shillerdata.com/` 自動擷取最新下載網址），取近 30 年月資料。

### 2.2 三地 REIT 估值與利率比值 — 3 張三合一縱向對齊 PNG

每張圖對齊同一時間軸呈現三面板：① 股價淨值比（P/B 或 P/NAV）、② 股利／分配殖利率（%）、③ 殖利率 ÷ 當地 10 年期公債利率比值（倍）。

- `Analysis/IndexChart/reit_hk.png`（港股 REIT）
  - **估值與殖利率**：前五大港股 REIT 市值加權籃子（領展 0823、置富 0778、冠君 2778、陽光 0435、泓富 0808，占全港 REIT 總市值逾八成；港股 REIT 市場始於 2005-11 領展上市），自 CompaniesMarketCap 擷取月頻殖利率、月頻市值與半年度 P/B。
  - **交叉驗證**：核對恒生房地產基金指數（HSREIT）月報與 `hk_state/AnalysisResult.md`。
  - **10 年公債利率分母**：香港金管局（HKMA）官方 API 無縫銜接（`efbn-yield-endperiod` → `gov-bond/instit-bond-price-yield-daily`〔鍵名 `ind_pricing_10y**`〕→ `ibpgsbp` → `monetary-statistics` 與 `ibpgsbp` 每日報價）。
- `Analysis/IndexChart/reit_us.png`（美股 REIT）
  - **P/B**：Nareit 官方季報 T-Tracker（`REIT_Industry_Tracker_*.xlsx`，All Equity REITs，2000 Q1 起），將百分比轉小數後依嚴格會計恆等式 $\text{P/B} = \frac{1 - d_m}{d_m} \cdot \frac{d_b}{e_b}$ 計算；註明美國 GAAP 折舊後帳面值偏低、常態 P/B 高於 1 倍。
  - **殖利率**：Nareit 官方 `MonthlyHistoricalReturns.xls`（All Equity REITs Dividend Yield，近 30 年月資料）。
  - **10 年公債利率分母**：FRED `GS10`。
- `Analysis/IndexChart/reit_jp.png`（日股 J-REIT）
  - **P/NAV 與殖利率**：日本不動產證券化協會（ARES）官方最新 `ares_jreit_databook_*.xlsx`（自 `https://www.ares.or.jp/action/jreit/` 自動擷取），取 `NAV倍率`（2002-02 起）與 `予想分配金利回り`（2001-09 起，J-REIT 完整市場歷史）。
  - **10 年公債利率分母**：日本財務省（MOF）官方 `jgbcme_all.csv`（10Y JGB 月底值）。
  - **負／近零利率遮罩**：當 10 年 JGB ≤ 0.25%（2016–2022 年日銀負利率與殖利率曲線控制期間），比值因分母趨近零或為負而失真，圖上以灰底陰影遮罩並略過計算。

### 2.3 五地實質房價指數（已扣通膨，2010 年平均＝100）— 5 張獨立 PNG

- `Analysis/IndexChart/real_house_price_hk.png`（香港）：BIS / FRED `QHKR628BIS`（近 30 年季資料）。
- `Analysis/IndexChart/real_house_price_tw.png`（台灣）：信義房價指數全台季指數（`Analysis/IndexChart/tw_house_price_sinyi.csv`，始於 2001 Q1）÷ 行政院主計總處月 CPI（`cpiidx.xls` 轉季平均），換算 `2010 年平均＝100`；每輪先查 `https://www.sinyinews.com.tw/quarterly` 有無新季度，並與內政部全國住宅價格指數交叉核對。
- `Analysis/IndexChart/real_house_price_jp.png`（日本）：BIS / FRED `QJPR628BIS`（近 30 年季資料；標註 2008 Q2 口徑切換）。
- `Analysis/IndexChart/real_house_price_us.png`（美國）：BIS / FRED `QUSR628BIS`（近 30 年季資料）。
- `Analysis/IndexChart/real_house_price_cn.png`（中國）：BIS / FRED `QCNR628BIS`（始於 2005 Q2，BIS 完整歷史；標註 2016 Q1 口徑切換）。

---

## 3. 排程全自動執行步驟（Step 0 ～ Step 6）

### Step 0：Git 同步、時間戳與環境確認
1. 載入 `github` Skill，執行 `git fetch origin master --prune && git merge origin/master --no-edit`，取得最新 `master`。
2. 實取台北時間：`TZ=Asia/Taipei date '+%Y/%m/%d %H:%M:%S (UTC+8)'`。
3. 確認 `matplotlib`、`xlrd`、`openpyxl` 與中文字型 `Noto Sans CJK TC` 可用；缺少套件即自動安裝。
4. 讀回上一版 `Analysis/IndexChart/summary_stats.json`（若存在）記錄上輪日期，供本輪比對更新進度。

### Step 1：更新台灣信義房價最新季度
1. 查詢 `https://www.sinyinews.com.tw/quarterly`（若直接連線逾時，改用瀏覽器工具或搜尋「信義房價指數」最新季度公告），若有比 `Analysis/IndexChart/tw_house_price_sinyi.csv` 更新的季度，補入該 CSV。
2. 順手讀 `hk_state/AnalysisResult.md` 與 `jp_state/AnalysisResult.md` 頂部摘要，確認跨報告 REIT 與房市最新數據無矛盾。

### Step 2：執行腳本產製 13 張 PNG
1. 執行自測與產圖（預設容錯模式，單一來源異常時保留舊圖並於 `summary_stats.json` 記錄 `errors`）：
   ```bash
   python3 Analysis/IndexChart/generate_charts.py --selftest
   python3 Analysis/IndexChart/generate_charts.py
   ```
2. 若 `summary_stats.json` 的 `errors` 非空且為來源結構改版（非短暫網路逾時），先修正 `Analysis/IndexChart/generate_charts.py` 並重跑對應 `--only` 大類；若是遠端暫時維護，記錄至底部 AI 區並保留舊圖繼續。

### Step 3：目視驗收 PNG
1. 讀取 `Analysis/IndexChart/summary_stats.json`，確認 13 組數據最新日期與數值合理（美股 REIT P/B > 0、港股 REIT 利率比值無斷層、日本負利率區間已遮罩）。
2. 用看圖工具檢查有異動的 PNG（首輪或改版檢查全 13 張），確認繁體中文無方框、標籤不重疊、無邊框裁切。

### Step 4：整份重寫 `Analysis/IndexChartResult.md`
嚴格維持「**全部 13 張圖片放最上面 → 人看結論與利多／風險居中 → 讓 AI 看的資料全放最下面**」（零表格、無技術分析；圖檔使用相對路徑 `IndexChart/xxx.png`）：
- 檔頭：`> **更新時間（Last Updated）：YYYY/MM/DD HH:MM:SS (UTC+8)**` 與 1～2 行簡短導言。
- **## 一、13 張總經與估值長期走勢圖（圖表置頂，上限 30 年）**：檔頭後立刻展示全部 13 張 PNG，不插長段文字：
  - `### 1.1 五大股市席勒本益比（CAPE）`：`IndexChart/cape_tw.png`、`cape_hk.png`、`cape_cn.png`、`cape_jp.png`、`cape_us.png`
  - `### 1.2 港、美、日 REIT 估值與公債利率比值`：`IndexChart/reit_hk.png`、`reit_us.png`、`reit_jp.png`
  - `### 1.3 五地實質房價指數（已扣通膨）`：`IndexChart/real_house_price_hk.png`、`real_house_price_tw.png`、`real_house_price_jp.png`、`real_house_price_us.png`、`real_house_price_cn.png`
- **## 二、30 秒跨市場總覽與利多／風險判讀（給人看）**：
  - `### 2.1 跨市場核心利多與風險`（整體估值對照＋利多與風險）
  - `### 2.2 五大股市 CAPE 判讀`（每市場涵蓋期間、最新值對中位數／百分位、利多與風險；末行 `> 🤖 給 AI 看：[五大股市 CAPE 資料來源、未滿 30 年說明與自算核對](#ai-1)`）
  - `### 2.3 港、美、日 REIT 判讀`（每地涵蓋期間、P/B 或 P/NAV、殖利率、殖利率÷公債比值、利多與風險；末行 `> 🤖 給 AI 看：[三地 REIT 資料來源、公式與利率處理細節](#ai-2)`）
  - `### 2.4 五地實質房價指數判讀`（每地涵蓋期間、最新指數與變動、利多與風險；末行 `> 🤖 給 AI 看：[五地實質房價資料來源、換算公式與口徑斷點](#ai-3)`）
  - 末行另留 `> 🤖 給 AI 看：[排程執行紀錄、腳本指令與下輪待辦](#ai-4)`
- **分隔線 `---` 與 `## 三、🤖 給 AI 看（資料來源、未滿 30 年說明、公式與排程紀錄）**：
  - `<a id="ai-1"></a>` 五大股市 CAPE 來源網址、未滿 30 年原因、台股自算公式與交叉驗證。
  - `<a id="ai-2"></a>` 三地 REIT 來源網址、美股 P/B 恆等式、港股前五大市值加權核對、HKMA 10Y 串接與日本負利率遮罩條件。
  - `<a id="ai-3"></a>` 五地實質房價來源網址、台灣信義 ÷ 主計總處 CPI 換算與內政部核對、BIS 口徑斷點。
  - `<a id="ai-4"></a>` 排程執行紀錄（本輪時間、較上輪異動、錯誤清單）、重跑指令、檔案清單與下輪待辦。

### Step 5：自動驗收
1. 執行結果檔驗收：
   ```bash
   python3 Analysis/IndexChart/generate_charts.py --verify-result
   ```
2. 執行全儲存庫文件檢查：
   ```bash
   python3 .claude/scripts/docs_check.py check
   ```

### Step 6：同步與推送 GitHub
1. 執行 `git fetch origin master --prune && git merge origin/master --no-edit`。
2. 僅精準暫存本任務檔案：`git add Analysis/IndexChart.md Analysis/IndexChartResult.md Analysis/IndexChart/`。
3. 執行 `git status --short` 確認未誤動 `Invest/checkSheet.xlsx` 與 `.env`。
4. 提交並推送至 `master`（若雲端環境推送 `master` 受限，依 `github` Skill §1.3 推工作分支並建立 PR）。
