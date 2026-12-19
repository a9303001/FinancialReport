# 任務執行最終報告 - 2026/12/20

- **執行日**：2026-12-20（台北時間；輪替表第 20 日 → 4979 OAT（OATアグリオ））
- **公司資料夾**：`4979OAT/`

## 1. 成功紀錄
| 股號/名稱 | 資料來源 | 產生/下載的檔案 | 狀態/備註 |
| :--- | :--- | :--- | :--- |
| 4979 OATアグリオ | EDINET（edinet skill）docID `S100YVNY`，提出日 2026-08-10 | `4979_Quarter_2026H1.md`（半期報告書 第17期，25 頁，45 KB，CID 0） | ✅ 新增；無 `_EDINET` 並存（同期既有檔僅決算短信 `4979_Quarter_2026Q2.md`，期別命名不同） |
| 4979 OATアグリオ | EDINET `S100XSHI`（2026-03-24）、`S100VG9P`（2025-03-25） | `4979_AnnualReport_2025.md`、`4979_AnnualReport_2024.md` | ⭕ 既有，略過（verify OK） |
| 4979 OATアグリオ | 株探決算短信 | `4979_Quarter_2026Q3.md` | ⭕ 既有（2026-11-11 Q3 決算短信為最新一期，下一期為 2027 年 2 月通期決算） |
| 4979 OATアグリオ | 株探、官網、Shared Research、Yahoo JP 株つぶやき／掲示板、note、みんかぶ、株予報、Exa（英文媒體） | `4979OAT/202612_輿情新聞.md`（新建，涵蓋 2026-11-21 ~ 12-19） | ✅ |

**本期重點**（每股口徑：流通股 10,106,517 股，2026-09-30，Q3 決算短信）：
- 利多：光通信集團持股 10.01% → 11.02%（1,220,600 股，約 30.0 億日圓、約每股 297 日圓；變更報告書 12/16，純投資）。
- 利多：新殺蟎劑 RD-1802 取得 ISO 暫定通用名 isoxaflufen（12/14；異議期至 2027-06-14；非登錄許可）。
- 利多：サフオイル乳剤（11/18，芒果）、ジオゼット水和剤（12/2，草坪等）適用拡大；12/11 優待拡充（6→7 品，金額不變）。
- 利空：子公司インプランタ 外部 SaaS「Studio」遭入侵，325 筆詢問個資可能外洩（11/16 公告；業績影響精査中）。
- 利空：Q3 單季營業虧損 79 百萬日圓（約每股 −7.8 日圓），主因子公司庫存增加；note 分析者指商譽＋顧客關係資產約占自有資本 34%；みんかぶ 目標價 2,066 日圓「割高」。
- 參考：Q3 累計營收 26,051 百萬（約每股 2,578）、營業利益 3,447 百萬（約每股 341）、純益 2,020 百萬（約每股 200）；株予報 PER（會予）10.3 倍、PBR 1.23 倍（12/18 股價 2,459 日圓）。

## 2. 失敗或被擋網站
- **來源**：[株予報](https://kabuyoho.jp/sp/reportTarget?bcode=4979)｜**原因**：curl 403、Firecrawl 全引擎失敗｜**已試過**：curl → firecrawl_scrape → Bright Data `web_fetch` ✅（最終成功）
- **來源**：5ch／東洋経済 搜尋｜**原因**：URL 未 encode 回 400（自身參數問題）｜**已試過**：percent-encode 後 curl 200，⭕ 無新內容

## 3. 資料缺失說明
- EDINET 自 2024/4 起無第 1、3 四半期報告書；Q3 以株探決算短信（既有）補足。
- FY2026 通期決算尚未發布（12 月決算，預計 2027 年 2 月）。
- 5ch、東洋経済、日経、英文論壇（Reddit／Seeking Alpha／Investing.com）：11/21 以後無本公司新內容（冷門小型股）。

## 4. 異常檔案刪除紀錄
- 無（Convert2md 成功後依規則刪除來源 `4979_Quarter_2026H1.pdf`）。

## 5. MCP 預檢與使用紀錄
- **預檢結果**：可用：Firecrawl、Bright Data、Apify、Exa、Playwright、yfinance、pymupdf4llm、curl｜停用：無

| MCP 服務名稱 | 工具/函式 | 用途 |
| :--- | :--- | :--- |
| Firecrawl | `firecrawl_scrape` | 預檢；みんかぶ、note 搜尋頁；株予報（失敗） |
| Bright Data | `web_fetch` | 預檢；株予報（成功） |
| Apify | `apify--web-fetch` | 預檢 |
| Exa | `web_search_exa` | 預檢；英文媒體（isoxaflufen）、英文論壇搜尋 |
| Playwright | `browser_navigate` | 預檢 |
| yfinance | `get_historical_stock_prices` | 預檢、最新股價（4979.T，12/18 收盤 2,459） |
| pymupdf4llm | `convert_pdf_to_markdown` | 半期報告書 PDF → md |

## 6. Phase 4 Convert2md 與 check_md
- 轉檔 1 份：`4979_Quarter_2026H1.pdf` → `.md` ✅（CID 0，45 KB）；`edinet.py verify --code 4979` 3/3 通過。

## 7. Skill 自我檢查與修正
- **selfcheck**：0 error（自動修正 2：E4 鏡像同步、W3 刪 `.playwright-mcp/`）；WARN：無
- **修正**：`collectStk/references/sites_jp.md` §4.4 株予報列：curl 改為 403、Firecrawl 失敗、改用 Bright Data `web_fetch`（原因：本輪 curl 403／Firecrawl 全引擎失敗；驗證：Bright Data text 成功取得目標株價與理論株價）。
- **修正**：同檔 §4.4 5ch 列：補「公司名需 UTF-8 percent-encoding，否則 400；東洋経済 `fulltext=` 同理」（原因：本輪直接日文 → 400；驗證：encode 後 200）。
- **未解決**：無
