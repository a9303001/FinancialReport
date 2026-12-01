# 任務執行最終報告 - 2026/12/02

- **執行日**：2026-12-02（台北時間；輪替表第 2 日 → 00941 中國移動）
- **公司資料夾**：`00941中國移動/`
- **排程備註**：排程指名的 `Routines_CollectsentimentAndReports.md` 已於 2026-11-21 改名為 `Routines_collectStk.md`，本次依新檔執行（建議把排程提示改成新檔名）。

## 1. 成功紀錄

| 股號/名稱 | 資料來源 | 產生/下載的檔案 | 狀態/備註 |
| :--- | :--- | :--- | :--- |
| 00941 中國移動 | HKEXnews（hkexnews skill） | `00941_AnnualReport_2024.md` | HKEX 2025041100488，刊發 2025-04-11，英文版 180 頁；取代中文版 `00941_annual_2024.md`（已刪） |
| 00941 中國移動 | HKEXnews | `00941_Quarter_2026H1.md` | HKEX 2026082700252（Interim Report 2026），刊發 2026-08-27，英文版 50 頁；取代中文版 `00941_Quarter_2026Q2.md`（已刪） |
| 00941 中國移動 | HKEXnews | `00941_Quarter_2026Q3.md` | HKEX 2026102000963（前三季業績公告），刊發 2026-10-20，英文版；取代中文版（已刪） |
| 00941 中國移動 | 既有 | `00941_annual_2025.md` | 已是英文版 FY2025 年報，略過 |
| 00941 中國移動 | 多來源 | `202612_輿情新聞.md`（新建，24KB） | 涵蓋 2026-11-02 ~ 12-01 |

- 詳見 `Log/hkexnews_Summary_20261202.md`（verify 4/4 通過）。
- **股數**：港股 20,799,483,156 + A 股 902,767,867 = 21,702,251,023 股（HKEX 月報表，截至 2026-10-31）。

**本期重點**：
- 利多：2026-11-19 會計估計變更（動力配套折舊 5-10 年→6-15 年、建築物 30→50 年），2026 年折舊減少約人民幣 12 億元（約每股人民幣 0.055 元）；與母公司機房租賃年度上限由人民幣 25 億元上調至 70 億元（約每股人民幣 0.32 元），反映算力業務擴張；花旗稱 2026 年交付 1.5GW AIDC、明年儲備最高 3.5GW；美銀（HK$98）、花旗（HK$97）、富瑞（HK$96.2）維持買入，瑞銀改列首選、預測股息率 6.5%；港股大戶在科技股急跌時淨買入（息率約 6.7~7 厘）。
- 利空：第三季服務收入按年跌 5.1%（富瑞，增值稅上調＋國企 AI 採用慢）；2026 年資本開支上調至約人民幣 1,500 億元以上（約每股人民幣 6.9 元）、2027 年算力投資逾人民幣 1,000 億元（約每股人民幣 4.6 元），市場憂慮股東回報與 ROIC；折舊延長只是會計調整、不增加現金流；FCC 擬禁中資電訊取得美國號碼資源；A/H 溢價約 50%。
- 價格：H 股 HK$78.50（12-01），PE(TTM) 11.30、PB 1.02、股息率(TTM) 6.97%（雪球頁面）。

## 2. 失敗或被擋網站
- **來源**：[Reuters](https://www.reuters.com)｜**原因**：`WebSearch` 回 400（not accessible to our user agent）｜**已試過**：WebSearch → Bright Data `search_engine`（僅取得索引，Reuters 本期無中移動專題）
- **來源**：[東方財富 H 股吧 hk00941](https://guba.eastmoney.com/list,hk00941.html)｜**原因**：2.8KB 空殼｜**已試過**：curl（A 股吧 600941 加 Referer 重試成功，作為備援）
- **來源**：東方財富單篇帖文｜**原因**：4 篇中 3 篇回 2.8KB 空殼（已知行為）｜**已試過**：curl + Referer、間隔 4 秒
- **來源**：香港經濟日報｜**原因**：付費牆，只取得導言｜**已試過**：WebSearch 取網址 → firecrawl_scrape

## 3. 資料缺失說明
- 2026 年第三季只有業績公告（港股無第三季完整報告，屬正常）。
- 新浪港股新聞列表熱門期只涵蓋約 1 天（11-30 ~ 12-01），11 月中旬以 AAStocks（11-09 起）、富途、股吧補足。
- LIHKG、HKEX 權益披露本期無新內容。

## 4. 異常檔案刪除紀錄
- 無異常檔案。依 hkexnews `verify --prune-zh` 刪除被英文版取代的中文重複檔：`00941_annual_2024.md`、`00941_Quarter_2026Q2.md`、舊中文版 `00941_Quarter_2026Q3.md`（英文版改名接手）。轉檔成功的 3 個來源 PDF 由 Convert2md 刪除。

## 5. MCP 預檢與使用紀錄
- **預檢結果**：可用：Firecrawl、Bright Data、Apify、Playwright、yfinance、pymupdf4llm、curl｜停用：Exa（session 連線失敗 429，非帳號設定問題；本次未需要）
- **使用者待辦**：無（無核准卡片或帳號級錯誤）

| MCP 服務名稱 | 工具/函式 | 用途 |
| :--- | :--- | :--- |
| Firecrawl | `firecrawl_scrape` | 預檢；雪球（stealth）、香港經濟日報、moomoo 社區 |
| Bright Data | `web_fetch`、`search_engine` | 預檢；英文媒體索引 |
| Apify | `apify--web-fetch` | 預檢 |
| Playwright | `browser_navigate`、`browser_network_requests`、`browser_network_request` | 預檢；富途新聞列表、LIHKG 搜尋 API |
| yfinance | `get_historical_stock_prices` | 預檢＋最新股價 |
| pymupdf4llm | `convert_pdf_to_markdown` | PDF 轉 Markdown |

## 6. Phase 4 Convert2md 與 check_md
- 掃描 3 個 PDF，成功 3、失敗 0，CID 0（`Log/conversion_summary.md`）。
- 180 頁年報 MCP 回「timed out after 60s」，依 Convert2md 錯誤處理等待背景寫完（455KB）再沿用原 `convert_tasks.json` 跑 verify，PDF 正常刪除。
- `hkexnews.py verify --code 00941 --prune-zh`：4/4 通過。

## 7. Skill 自我檢查與修正
- **selfcheck**：0 error → 0 error；WARN：無（自動同步 `.agents/` 鏡像、刪除 `.playwright-mcp/`）
- **修正**：
  - `collectStk/scripts/inventory.py` content_kind：①先移除 MdClean `<!-- AI-META ... -->` 檔頭（區塊內含 `<!-- p.N -->` 範例，要比對到獨立一行的 `-->`）②「年報」pattern 排除「半年報」與「Semi-Annual Report」③港股業績公告 pattern 認得「本公告之內容」。（原因：`00941_interim_2025/2026.md` 被誤標為「年報」；驗證：重跑 00941 → 中期報告／港股業績公告；02318、2971、87001 回歸檢查分類正常）
  - `collectStk/references/sites_hk_cn.md` moomoo 列：補 2026-12 實測 `firecrawl_scrape`（basic）在開過富途頁後仍可取討論流，並提醒權重股討論流多為恒指覆盤。（驗證：本輪實際抓取成功）
- **未解決**：排程提示仍指向舊檔名 `Routines_CollectsentimentAndReports.md`（排程設定只有使用者能改）。
