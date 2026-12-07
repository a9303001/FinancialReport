# 任務執行最終報告 - 2026/12/07

- **執行日**：2026-12-07（台北時間；輪替表第 7 日 → UHS Universal Health Services）
- **公司資料夾**：`UHS/`

## 1. 成功紀錄
| 股號/名稱 | 資料來源 | 產生/下載的檔案 | 狀態/備註 |
| :--- | :--- | :--- | :--- |
| UHS Universal Health Services | SEC EDGAR（edgar skill `list`） | 無新下載 | 10-K FY2025（0001193125-26-071676，2026-02-25，期末 2025-12-31）、10-K FY2024（0000950170-25-027785，2025-02-26）、10-Q 2026Q3（0001193125-26-451866，2026-11-06，期末 2026-09-30）本機皆已有 `.md`（舊檔名 `UHS_10K_*`／`UHS_10Q_*`），無 `_EDGAR` 並存。最新流通股數 57,652,117 股（10-Q 封面，2026-10-31） |
| UHS 輿情 | SEC 8-K／Form 4、GlobeNewswire、Investing.com、MarketBeat、Becker's、Fierce、FOX 5 DC、WJLA、GW Hatchet、WBJ、Seeking Alpha、Barchart、Zacks、yfinance、X、Reddit | `UHS/202612_輿情新聞.md`（新建） | 範圍 2026-11-07 ~ 2026-12-06 |

**本期重點**（每股以 57,652,117 股計）：
- 利多：8-K（2026-11-24）以約 5 億美元出售 Aiken Regional Medical Centers 給 Piedmont（每股約 8.67 美元），交割最早 2027-01-31，需先從 UHT 取回物業。
- 利多：UBS 醫療大會（2026-11-10）CFO 表示 2027 年資本支出下降，約多出 2 億美元（每股約 3.47 美元）現金流，可能用於回購，回購至少維持；三家虧損院所 2026 年虧損 8,000 萬–1 億美元（每股約 1.39–1.73 美元），2027 年有望收復。
- 利空：2027 年非經常性 Medicaid DPP 補助消失 1.75–2 億美元（每股約 3.04–3.47 美元）；交易所病患轉無保險，2026 年影響上修至 8,500 萬美元（每股約 1.47 美元）。
- 利空：賣方下修 2027 EPS（Zacks 24.25→22.69 美元；共識月減 5.56%）；RBC 目標價 183→207 美元；共識平均目標價 191.41 美元。
- 利空（監理／聲譽）：華府候任市長暫停由 UHS 營運急診部的 Fletcher-Johnson 案；Cedar Hill 獲一次性補助最高 1,000 萬美元（每股約 0.17 美元），但附臨時醫師比例條款。
- 其他：季配息 0.20 美元維持（SA 快訊網址寫「decreases dividend 73.3%」為 UHT 混淆）；CEO／董事長 Form 4 為選擇權行使＋代扣，不是賣股。

## 2. 失敗或被擋網站
- **來源**：[Washington Business Journal](https://www.bizjournals.com/washington/news/2026/12/01/janeese-lewis-george-fletcher-johnson-er.html)｜**原因**：`WebFetch` 無法抓取；Firecrawl 回 200 但正文在付費牆後｜**已試過**：WebFetch → firecrawl_scrape（取到 metadata）；正文改用 FOX 5 DC／WJLA／GW Hatchet 全文
- **來源**：Seeking Alpha 文章全文｜**原因**：登入牆｜**已試過**：firecrawl_scrape（取到 Summary 與 metadata）

## 3. 資料缺失說明
- 財報：已齊全，無缺漏。2026 年 10-K 預計 2027 年 2 月下旬才會申報。
- Reddit：本期只有徵才機器人貼文，沒有實質個股討論（⭕）。
- Reuters／Bloomberg：本期沒有 UHS 專題（⭕）。
- Aiken 醫院的單院營收與 EBITDA 未揭露，出售對獲利的影響尚待公司公告。

## 4. 異常檔案刪除紀錄
無。

## 5. MCP 預檢與使用紀錄
- **預檢結果**：可用：Firecrawl、Bright Data、Apify、Exa、Playwright、yfinance、curl（SEC 直連 200）｜停用：無

| MCP 服務名稱 | 工具/函式 | 用途 |
| :--- | :--- | :--- |
| Firecrawl | `firecrawl_scrape`、`firecrawl_search` | 預檢；X 單篇（x-com provider）、Seeking Alpha、WBJ metadata；`site:` 搜尋 X／SA／Reuters |
| Bright Data | `web_fetch` | 預檢 |
| Apify | `apify--web-fetch`、`call-actor`（`harshmaur/reddit-scraper`）、`get-dataset-items` | 預檢；Reddit |
| Exa | `web_search_exa` | 預檢；UBS 逐字稿、Becker's、Fierce、華府媒體全文、Reddit 統計索引 |
| Playwright | `browser_navigate` | 預檢 |
| yfinance | `get_historical_stock_prices`、`get_recommendations` | 股價（評價分母）、分析師評等異動 |

## 6. Phase 4 Convert2md 與 check_md
無新 PDF／HTML，略過轉檔。

## 7. Skill 自我檢查與修正
- **selfcheck**：0 error → 0 error；WARN：無（自動同步 `.agents` 鏡像、刪除 `.playwright-mcp/`）
- **修正**：
  - `collectStk/references/sites_us_global.md` §5.3：補上「r/jobboardsearch 徵才機器人洗版要排除」，以及沒有討論時改用 adanos／ChartExchange 統計佐證 ⭕（原因：本輪 Apify 15 筆有 10 筆是徵才貼文；驗證：Exa 實際回傳 adanos 與 ChartExchange 頁）。
  - `collectStk/references/sites_us_global.md` §4.1：新增 `bizjournals.com` 一列（WebFetch 被擋、Firecrawl 只拿到付費牆 metadata，改用 Exa 找地方電視台全文；驗證：本輪實測）。
- **未解決**：無
