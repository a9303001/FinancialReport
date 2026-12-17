# 任務執行最終報告 - 2026/12/18

- **執行日**：2026-12-18（台北時間；輪替表第 18 日 → CF CF Industries Holdings, Inc.）
- **公司資料夾**：`CF/`
- **觸發**：排程 `CollectsentimentAndReports`（舊檔名 `Routines_CollectsentimentAndReports.md` 已於 2026-11-21 改名為 `Routines_collectStk.md`，本次依新檔執行）

## 1. 成功紀錄
| 股號/名稱 | 資料來源 | 產生/下載的檔案 | 狀態/備註 |
| :--- | :--- | :--- | :--- |
| CF / CF Industries | SEC EDGAR（edgar skill `list`） | 無新檔 | 10-K FY2025（0001324404-26-000007，2026-02-25）、10-K FY2024（0001324404-25-000006，2025-02-20）、10-Q 2026Q3（0001324404-26-000025，2026-11-05，期末 2026-09-30）本機皆已有 `.md`；FY2026 10-K 預計 2027 年 2 月 |
| CF / CF Industries | SEC 8-K／Form 4、Reuters、Yahoo Finance、分析師評等、Seeking Alpha、X、Reddit、加拿大地方媒體、Bloomberg、產業法規背景 | `CF/202612_輿情新聞.md`（新建） | 資料範圍 2026-11-19 ~ 2026-12-17；最新流通股數 146,284,911 股（10-Q 封面 2026-11-02） |

**本期重點**（每股金額以 146,284,911 股計）：
- 利多：2026-11-24 宣布以 6 億美元（約每股 4.10 美元；現金 3.6 億美元約每股 2.46 美元＋2.4 億美元約每股 1.64 美元的 20 年氨供貨合約）收購 Mosaic Faustina 氨廠；稼動率 60% → 目標交割後 48 萬噸、2030 年 57 萬噸；預計 2027 上半年交割。
- 利多：Barclays 2026-12-08 維持 Overweight、目標價 135 → 140 美元；共識 Hold、平均目標價 131.46 美元（22 位）。估值 PE 約 7 倍（Trefis／Simply Wall St）。
- 利空：密蘇里州 2026-12-09 提起化肥聯合定價反壟斷訴訟（CF 為被告之一）；屬 Q3 10-Q 已揭露的堪薩斯合併訴訟與 FTC 調查之延伸，風險擴大。
- 利空：2026-12-08 Courtright（安大略）廠啟動加熱器起火，無人受傷、損失未知、未見 8-K；需追蹤是否停產。
- 利空：Seeking Alpha（Passage Research，2026-12-12）降評至 Hold、目標價 156 → 98 美元，理由為中東產能復工、尿素價格回落，2027 毛利率受壓；Morgan Stanley 2026-12-16 重申 Hold、目標價 115 美元。
- 中性：新任首席會計官 Neil Fairfield 2026-12-07 就任候任（Hoker 2027-03-03 退休，既定交接）；董事 Arzbaecher 贈與 5,000 股（非賣出）。
- 待追蹤：美國對俄 500% 關稅豁免的 60 天檢討期約 12 月中到期，本次未找到結果。

## 2. 失敗或被擋網站
- **來源**：[Reddit 單篇](https://www.reddit.com/r/HollowPointTrading/comments/1yg4jxf/)｜**原因**：`WebFetch` 回「unable to fetch from www.reddit.com」（與 references §4.1 已知行為一致）｜**已試過**：WebFetch；標題已由 Apify Actor 取得，內文未讀
- **來源**：Seeking Alpha 文章正文｜**原因**：付費牆｜**已試過**：Bright Data `web_fetch`（取得標題、日期、Summary、Quick Insights）

## 3. 資料缺失說明
- 財報：無缺漏；FY2026 10-K 尚未發布（預計 2027-02）。
- Courtright 火災：損失與停產天數未公布，CF 未回應媒體。
- 對俄關稅豁免 12 月檢討結果：本次搜尋未找到報導（可能尚未公布）。
- Morgan Stanley 2026-12-16 評等僅 stockanalysis.com 單一來源。

## 4. 異常檔案刪除紀錄
無

## 5. MCP 預檢與使用紀錄
- **預檢結果**：可用：Firecrawl、Bright Data、Apify、Exa、Playwright、yfinance、curl｜停用：無
- **MCP 自動核准（排程指示「auto approve mcp permission」）**：已生效。repo `.claude/settings.json` 的 `permissions.allow` 含 `mcp__*` 及各 MCP 的萬用字元（brightdata、firecrawl-mcp、Apify、Exa、playwright、yfinance、sec-edgar-mcp、pymupdf4llm-mcp 等），另有 `PermissionRequest` 自動允許 hook。本輪 6 個 MCP 的所有呼叫（預檢加正式抓取，共約 20 次）都直接執行，沒有出現 `MCP tool call requires approval`，也沒有核准卡片 → 不需要使用者另外處理。依 §10.3，AI 不改權限設定檔；目前設定已足夠。

| MCP 服務名稱 | 工具/函式 | 用途 |
| :--- | :--- | :--- |
| Firecrawl | `firecrawl_scrape`、`firecrawl_search` | 預檢；X、Seeking Alpha、Reuters、Bloomberg 索引；Reuters 全文、X 單篇全文 |
| Bright Data | `web_fetch` | 預檢；Seeking Alpha 文章標題／日期／摘要 |
| Apify | `apify--web-fetch`、`call-actor`（`harshmaur/reddit-scraper`）、`get-dataset-items` | 預檢；Reddit 近一個月貼文 |
| Exa | `web_search_exa` | 預檢；分析師評等彙整、Courtright 火災地方媒體、對俄關稅背景、密蘇里訴訟 |
| Playwright | `browser_navigate` | 預檢（已刪 `.playwright-mcp/`） |
| yfinance | `get_historical_stock_prices` | 預檢與參考股價 |

內建工具：`curl`（SEC EDGAR submissions／Archives）、`WebFetch`（Yahoo Finance 新聞列表與單篇）、`WebSearch`（Seeking Alpha 文章搜尋）。

## 6. Phase 4 Convert2md 與 check_md
無新 PDF（edgar `list` 顯示 2 年報 + 1 季報本機皆已有 `.md`），略過轉檔。

## 7. Skill 自我檢查與修正
- **selfcheck**：0 error → 0 error；WARN：無（自動刪除 `.playwright-mcp/`）
- **修正**：`.claude/skills/collectStk/references/sites_us_global.md` §4.1「美國地方媒體」列改寫為「工廠所在地地方媒體」：補加拿大廠（CF Courtright）地方媒體站點，以及從 Reddit 地方版發現事件 → Exa 一次取多家媒體全文的做法（原因：本次 Courtright 火災只見於加拿大地方媒體、SEC 無 8-K；驗證：Exa 查詢實際回傳 Sarnia Observer、CTV、CBC、Sarnia News Today、The Independent 共 5 篇全文與時間）；`selfcheck.py --fix` 已同步 `.agents/` 鏡像。
- **未解決**：無
