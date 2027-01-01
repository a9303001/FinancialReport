/goal

# IndexChart：全球股市 CAPE、三地 REIT 估值與五地實質房價走勢圖（人看在上、AI 看在下）

## 0. 一句話任務

定期抓取最新官方與權威公開統計數據，執行 `IndexChart/generate_charts.py` 產生 **13 張高解析度 PNG 圖表**（皆限 **不超過 30 年**；查不到 30 年者取能找到的最長完整區間並明講缺口），目視檢查每張 PNG 無重疊、無亂碼後，**整份重寫** `IndexChart/IndexChartResult.md`，並同步推送至 GitHub `master` 分支。

- **核心檔案與權限**：
  - 規則主檔（必遵守，優先序高於本檔）：`AGENTS.md`
  - 本 prompt（規則，執行時不修改，除非發現來源失效需更新）：`IndexChart/IndexChart.md`
  - 圖表產生腳本：`IndexChart/generate_charts.py`
  - 台灣信義房價指數基準檔（若官網有更新季度須先補入再產圖）：`IndexChart/tw_house_price_sinyi.csv`
  - 輸出圖表與統計：`IndexChart/*.png`（共 13 張 PNG）＋ `IndexChart/summary_stats.json`
  - 唯一結果報告（每輪整份重寫）：`IndexChart/IndexChartResult.md`
  - **嚴禁修改或暫存**：`Invest/checkSheet.xlsx`、`.env` 與其他非本任務檔案。

---

## 1. 鐵律（違反任一條＝本輪失敗）

1. **人看在上、越重要越上面、AI 看在下（`AGENTS.md` §六）**：
   - 上半部（第 〇～三章）只放給投資人看的白話結論、13 張 PNG 圖表、利多與風險判讀。
   - 底部（`🤖` 分隔線後的第 四 章，含 `<a id="ai-1"></a>` 等錨點）集中放所有給 AI 看的資訊：資料來源網址、實際起迄年數與未滿 30 年的原因、計算公式、口徑切換點、腳本指令與下輪更新待辦。
   - 人看章節若有對應 AI 區塊，僅在章末留一行 `> 🤖 給 AI 看：[標題](#ai-N)`；每個連結必須精準對應 1 個錨點。
2. **嚴守 30 年上限，找不到就明講年數**：
   - 每條時間序列最多涵蓋最近 30 年（`MAX_YEARS = 30`）。
   - 若公開資料不足 30 年（例如港股 REIT 2005 年底才啟動、日本 J-REIT 2001 年才啟動、BIS 中國實質房價始於 2005 Q2、Siblis 港股 CAPE 免費歷史為 10 年），直接呈現能取得的最長區間，並在圖註與 AI 區寫明實際年數與原因，絕不捏造或用模型記憶補值。
3. **同時寫利多與風險（`AGENTS.md` §1）**：
   - 每個大類（股市 CAPE、REIT 估值與利差比值、實質房價指數）與頂部 30 秒總覽都必須同時交代**投資機會（利多）**與**投資風險（利空）**。
4. **不做技術分析（`AGENTS.md` §8）**：
   - 只談估值水位、歷史中位數／百分位、現金流／殖利率與利率比值、實質購買力（扣通膨房價）與基本面風險；嚴禁寫均線、K 線、RSI／KD／MACD、支撐／壓力位、52 週高低、量價或短線籌碼。
5. **結果檔零表格**：
   - `IndexChart/IndexChartResult.md` 不可使用 Markdown 表格（`|` 開頭的行）或 HTML `<table>`，一律改用 key-value 條列。
6. **繁體中文（台灣用語）與名詞格式（`AGENTS.md` §四）**：
   - 專有名詞首次出現寫成「中文（English）」，例：席勒本益比（CAPE）、不動產投資信託（REIT）、股價淨值比（P/B）、消費者物價指數（CPI）。
7. **每張 PNG 必須目視驗收**：
   - 產圖後必須用看圖工具檢查每一張 PNG，確認中文正常顯示（無方框亂碼）、標籤與曲線不互相遮擋、軸刻度與單位清楚、數值與 `summary_stats.json` 一致。

---

## 2. 必產 13 張 PNG 清單與資料來源分層

### 2.1 五大股市席勒本益比（CAPE）— 5 張獨立 PNG

- `IndexChart/cape_tw.png`（台股 TAIEX 席勒本益比）
  - **主來源（自動抓）**：臺灣證券交易所（TWSE）市場交易月報 `C02001.zip`（1998～最新月份之加權指數與全體上市公司本益比）＋ 行政院主計總處月 CPI（`cpiidx.xls`），依標準席勒公式計算：`實質加權指數 ÷ 過去 120 個月實質隱含盈餘平均`（實質隱含盈餘 ＝ `(TAIEX ÷ PE) × (最新 CPI ÷ 當月 CPI)`）。
  - **交叉驗證**：核對 Siblis Research（`cape-ratios-by-country` 最新兩年台灣 CAPE）與財經 M 平方（MacroMicro）最新值。
- `IndexChart/cape_hk.png`（港股恒生指數 CAPE）
  - **主來源（自動抓）**：Siblis Research `https://siblisresearch.com/data/hang-seng-cape/`（公開歷史 10 年＋最新月份）。
  - **交叉驗證**：核對 GuruFocus 恒生指數 Shiller PE；若日後找到更長免費官方恒指 P/E 歷史序列，可擴充至最長 30 年。
- `IndexChart/cape_cn.png`（陸股 CAPE）
  - **主來源（自動抓）**：Siblis Research `https://siblisresearch.com/data/cape-ratios-by-country/`（公開歷史 20 年＋最新月份）。
  - **交叉驗證**：核對 GuruFocus 滬深 300（CSI 300）Shiller PE。
- `IndexChart/cape_jp.png`（日股 CAPE）
  - **主來源（自動抓）**：Siblis Research `https://siblisresearch.com/data/cape-ratios-by-country/`（公開歷史 20 年＋最新月份）。
- `IndexChart/cape_us.png`（美股 S&P 500 CAPE）
  - **主來源（自動抓）**：Robert Shiller 耶魯大學官方 `ie_data.xls`（從 `https://shillerdata.com/` 自動擷取最新下載網址），取近 30 年月資料。

### 2.2 三地 REIT 估值與利率比值 — 3 張三合一縱向對齊 PNG

每張圖由上而下對齊同一時間軸呈現三面板：① 股價淨值比（P/B 或 P/NAV）、② 股利／分配殖利率（%）、③ 殖利率 ÷ 當地 10 年期公債利率比值（倍）。

- `IndexChart/reit_hk.png`（港股 REIT）
  - **估值與殖利率**：前五大港股 REIT 市值加權籃子（領展 0823、置富 0778、冠君 2778、陽光 0435、泓富 0808，合計占全港 REIT 總市值逾八成；港股 REIT 市場始於 2005-11 領展上市），自 CompaniesMarketCap 擷取月頻殖利率、月頻市值與半年度 P/B。
  - **交叉驗證**：與恒生房地產基金指數（HSREIT）月報 factsheet 及本儲存庫 `hk_state/AnalysisResult.md` 最新平均殖利率與 P/B 核對。
  - **10 年公債利率分母**：香港金管局（HKMA）官方 API 無縫銜接（1996–2014 外匯基金債券 `efbn-yield-endperiod` → 2014–2024 政府債券 `gov-bond` 每日基準〔鍵名 `ind_pricing_10y**`〕 → 2025 基建／可持續債券 `ibpgsbp` → 2025–最新 `monetary-statistics` 與 `ibpgsbp` 每日報價）。
- `IndexChart/reit_us.png`（美股 REIT）
  - **P/B**：Nareit 官方季報 T-Tracker（`REIT_Industry_Tracker_*.xlsx`，All Equity REITs，2000 Q1 起），將百分比欄位轉小數後依嚴格會計恆等式 $\text{P/B} = \frac{1 - d_m}{d_m} \cdot \frac{d_b}{e_b}$ 計算（$d_b$＝Debt/Book Assets、$d_m$＝Debt/Market Assets、$e_b$＝Shareholders Equity/Assets）。註明美國 GAAP 折舊後帳面價值偏低，常態 P/B 高於 1 倍。
  - **殖利率**：Nareit 官方 `MonthlyHistoricalReturns.xls`（Sheet `Index Data`，All Equity REITs Dividend Yield，近 30 年月資料）。
  - **10 年公債利率分母**：FRED `GS10`（美國 10 年期公債殖利率月資料）。
- `IndexChart/reit_jp.png`（日股 J-REIT）
  - **P/NAV 與殖利率**：日本不動產證券化協會（ARES）官方最新 `ares_jreit_databook_*.xlsx`（自動自 `https://www.ares.or.jp/action/jreit/` 擷取），取 `マーケット指標` 之 `NAV倍率`（2002-02 起）與 `予想分配金利回り`（2001-09 起，完整 J-REIT 市場歷史）。
  - **10 年公債利率分母**：日本財務省（MOF）官方 `jgbcme_all.csv`（10Y JGB 月底值）。
  - **負利率／近零利率失真處理**：當 10 年 JGB ≤ 0.25%（如 2016–2022 年日銀負利率與殖利率曲線控制期間），比值因分母趨近零或為負而失去比較意義，圖上以灰底陰影遮罩並略過計算，文字亦須說明。

### 2.3 五地實質房價指數（已扣通膨，2010 年平均＝100）— 5 張獨立 PNG

- `IndexChart/real_house_price_hk.png`（香港）：BIS / FRED `QHKR628BIS`（近 30 年季資料）。
- `IndexChart/real_house_price_tw.png`（台灣）：信義房價指數全台季指數（`IndexChart/tw_house_price_sinyi.csv`，始於 2001 Q1）÷ 行政院主計總處月 CPI（`cpiidx.xls` 轉季平均），換算 `2010 年平均＝100`；更新前須檢查 `https://www.sinyinews.com.tw/quarterly` 有無新季度，並與內政部全國住宅價格指數（`pip.moi.gov.tw`）交叉檢核趨勢。
- `IndexChart/real_house_price_jp.png`（日本）：BIS / FRED `QJPR628BIS`（近 30 年季資料；標註 2008 Q2 BIS 口徑切換）。
- `IndexChart/real_house_price_us.png`（美國）：BIS / FRED `QUSR628BIS`（近 30 年季資料）。
- `IndexChart/real_house_price_cn.png`（中國）：BIS / FRED `QCNR628BIS`（始於 2005 Q2，BIS 完整歷史；標註 2016 Q1 BIS 口徑切換）。

---

## 3. 執行步驟（從 Step 0 一路做到 Step 6）

### Step 0：Git 同步與環境檢查
1. 載入 `github` Skill，執行 `git fetch origin master --prune && git merge origin/master --no-edit`，確認工作樹乾淨且取得最新 `master`。
2. 用系統指令取台北時間：`TZ=Asia/Taipei date '+%Y/%m/%d %H:%M:%S (UTC+8)'`。
3. 確認 Python 套件就緒：`matplotlib`、`xlrd`、`openpyxl` 與中文字型 `Noto Sans CJK TC`；若缺套件則安裝。

### Step 1：檢查台灣房價最新季度
1. 檢視 `https://www.sinyinews.com.tw/quarterly`（若直接連線逾時，可用瀏覽器工具或搜尋最新季度新聞稿），確認信義房價指數全台季指數有無比 `IndexChart/tw_house_price_sinyi.csv` 更新的季度；若有則補入該 CSV。
2. 同時核對 `hk_state/AnalysisResult.md` 與 `jp_state/AnalysisResult.md` 最新 REIT 與房市數據，確保跨報告口徑一致。

### Step 2：執行腳本產製 13 張 PNG
1. 執行自測與產圖：
   ```bash
   python3 IndexChart/generate_charts.py --selftest
   python3 IndexChart/generate_charts.py
   ```
2. 若單一官方來源網址改版（例如 Nareit T-Tracker 檔名或 ARES 網頁結構變動），先修好 `IndexChart/generate_charts.py` 再重跑，並把變動寫入結果檔 AI 區。

### Step 3：逐張目視檢查 PNG
1. 讀取 `IndexChart/summary_stats.json`，確認 13 組數據皆有最新日期與合理數值。
2. 用看圖工具逐張檢查 `IndexChart/*.png`（13 張），確認：
   - 標題、副標、軸標籤、圖註的繁體中文完整無方框。
   - 最新值、高點、低點與中位數文字互不重疊、不被邊框裁切。
   - 美股 REIT P/B 為正值常態區間、港股 REIT 利率比值無 2015–2024 斷層、日本 REIT 負利率遮罩清楚。
   - 若有任何視覺瑕疵，立刻微調 `IndexChart/generate_charts.py` 重產並複檢。

### Step 4：整份重寫 `IndexChart/IndexChartResult.md`
依下列固定結構整份重寫（零表格、行寬精簡、人看在上、AI 看在下；圖檔於同資料夾內使用相對路徑如 `![...](cape_tw.png)`）：
- 檔頭：`> **更新時間（Last Updated）：YYYY/MM/DD HH:MM:SS (UTC+8)**` 與一句話摘要／免責聲明。
- **## 〇、30 秒跨市場總覽（估值高低、利多與風險）**：先給 5 大股市、3 地 REIT、5 地實質房價的一眼對比，並列「整體投資利多」與「整體投資風險」。
- **## 一、五大股市席勒本益比（CAPE）走勢（上限 30 年）**：依序嵌入 `cape_tw.png`、`cape_hk.png`、`cape_cn.png`、`cape_jp.png`、`cape_us.png`，每張圖下用 key-value 條列寫明：涵蓋期間、最新值與歷史中位數／百分位、白話判讀（含利多與風險）；章末留 `> 🤖 給 AI 看：[五大股市 CAPE 資料來源與口徑](#ai-1)`。
- **## 二、港、美、日 REIT 估值與公債利率比值（上限 30 年）**：依序嵌入 `reit_hk.png`、`reit_us.png`、`reit_jp.png`，每張圖下條列最新 P/B（或 P/NAV）、殖利率、殖利率÷10 年公債利率比值與歷史中位數對照、白話判讀（含利多與風險）；章末留 `> 🤖 給 AI 看：[三地 REIT 來源、計算公式與利率缺口處理](#ai-2)`。
- **## 三、五地實質房價指數走勢（已扣通膨，上限 30 年）**：依序嵌入 `real_house_price_hk.png`、`real_house_price_tw.png`、`real_house_price_jp.png`、`real_house_price_us.png`、`real_house_price_cn.png`，每張圖下條列涵蓋期間、最新指數（2010＝100）、較起點／高點／一年前變動、白話判讀（含利多與風險）；章末留 `> 🤖 給 AI 看：[五地實質房價來源與口徑切換註記](#ai-3)`。
- **分隔線 `---` 與 `## 四、🤖 給 AI 看（資料來源、未滿 30 年說明、公式與執行紀錄）**：
  - `<a id="ai-1"></a>` 五大股市 CAPE 來源 URL、實際年數與未滿 30 年原因、台股自算公式與交叉驗證誤差。
  - `<a id="ai-2"></a>` 三地 REIT 來源 URL、美國 T-Tracker P/B 恆等式、香港前五大市值加權口徑與 `hk_state` 核對、日本負利率遮罩條件與 HKMA 利率串接細節。
  - `<a id="ai-3"></a>` 五地實質房價來源 URL、台灣信義 ÷ 主計總處 CPI 換算與內政部對照、BIS 口徑斷點（JP 2008 Q2、CN 2016 Q1）。
  - `<a id="ai-4"></a>` 重跑指令、檔案清單與下輪更新注意事項。

### Step 5：結構驗收
1. 確認 `IndexChart/IndexChartResult.md` 零 Markdown/HTML 表格、無技術分析違規詞、所有 `![...](xxx.png)` 檔案皆存在於 `IndexChart/`、所有 `#ai-N` 連結與錨點 1 對 1 對應。
2. 執行 `python3 .claude/scripts/docs_check.py check` 確認全儲存庫文件檢查通過。

### Step 6：同步與推送 GitHub
1. 執行 `git fetch origin master --prune && git merge origin/master --no-edit`。
2. 僅精準暫存本任務檔案：`git add IndexChart/`。
3. `git status --short` 確認無多餘檔案（特別確認未動到 `Invest/checkSheet.xlsx` 與 `.env`）。
4. 提交並推送至 `master`（若雲端受限則依 `github` Skill §1.3 推工作分支並開 PR）。
