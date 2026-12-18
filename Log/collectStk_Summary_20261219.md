# 任務執行最終報告 - 2026/12/19

- **執行日**：2026-12-19（台北時間 04:06；輪替表第 19 日 → EVTC EVERTEC, Inc.）
- **公司資料夾**：`EVTC/`
- **觸發**：排程 `CollectsentimentAndReports`（舊檔名 `Routines_CollectsentimentAndReports.md` 已於 2026-11-21 改名為 `Routines_collectStk.md`，本次依新檔執行）

## 1. 成功紀錄
| 股號/名稱 | 資料來源 | 產生/下載的檔案 | 狀態/備註 |
| :--- | :--- | :--- | :--- |
| EVTC / EVERTEC | SEC EDGAR（edgar skill `selftest`／`checkua`／`list`） | 無新檔 | 10-K FY2025（0001559865-26-000012，2026-03-02）、10-K FY2024（0001559865-25-000007，2025-03-03）、10-Q 2026Q3（0001559865-26-000054，2026-11-04，期末 2026-09-30）本機皆已有 `.md`；FY2026 10-K 預計 2027 年 2～3 月 |
| EVTC / EVERTEC | SEC Form 4／144、Yahoo Finance、Investing.com、El Nuevo Día、News is my Business、Revista Seguros、MarketBeat／Benzinga／TipRanks／Finviz／Argus、Reddit、X、Seeking Alpha、Reuters、Bloomberg | `EVTC/202612_輿情新聞.md`（新建） | 資料範圍 2026-11-20 ~ 2026-12-18；最新流通股數 59,252,142 股（10-Q 封面 2026-10-28） |

**本期重點**（每股金額以 59,252,142 股計）：
- 利多：Citizens JMP 2026-11-23 首次涵蓋，Market Outperform、目標價 38 美元（對 12/17 收盤 28.50 美元約 +33%）；共識轉為 Moderate Buy、平均目標價約 36～37 美元。
- 利多：CEO 12/15 接受 Investing.com 專訪：智利 Transbank 是 Popular 以外最大合約，2027 下半年開始貢獻、2028 年貢獻大部分；Popular 10% 折扣已滿一年，2027 年 Business Solutions 基期正常化；Dimensa 綜效 2027 年變明顯。
- 利多（小）：Banco Popular 12/15 導入 Evertec 的 TAPio（手機刷卡），擴大小微商戶收單滲透；費率未揭露，無法量化。
- 估值：Zacks forward P/E 9.42（產業 17.23）、P/CF 8.19、Rank #2；Simply Wall St（AI 生成）5 年 ROE 中位數 16.07%。
- 利空：合併 Adj. EBITDA margin 由 40.5% 降到 39%，CEO 承認拉美比重升高帶來 mix pressure、季度間不會線性改善。
- 利空：法務長 Rodriguez-Gonzalez 12/02 賣出 31,707 股（約 102 萬美元，均價 32.18 美元，持股減少約 39%），接續 CEO 11/04 賣 14.5 萬股；內部人持續減持。
- 利空：債務時程——Term B 貸款 8.75 億美元（約每股 14.77 美元）2030-10-30 到期，若未在到期前 91 天再融資，TLA 3.88 億美元（約每股 6.55 美元）與循環額度會提前到期；新增 1 億美元額度可用於併購，後續舉債併購可能提高槓桿（目前淨槓桿約 2.46～2.5 倍）。
- 利空（輿情）：r/PuertoRico 12/02 熱門貼文（65 讚、61 留言）稱 ATH Móvil 收商家的費用比 Visa 還高；單一轉述、可信度中低，但顯示在地品牌形象壓力。
- 前九月併購支出 1.87 億美元（約每股 3.16 美元）、回饋股東 9,200 萬美元（約每股 1.55 美元）。

## 2. 失敗或被擋網站
- **來源**：Seeking Alpha｜**原因**：近一個月無新作者文（非封鎖）｜**已試過**：`WebSearch`（`allowed_domains: seekingalpha.com`）
- **來源**：Argus 量化報告全文｜**原因**：付費｜**已試過**：Exa 索引（只取標題、日期、當時股價）
- **來源**：r/PuertoRico 貼文留言｜**原因**：本輪 Actor 設定 `searchComments: false`，只取主文｜**已試過**：Apify `harshmaur/reddit-scraper`

## 3. 資料缺失說明
- 財報：無缺漏；FY2026 10-K 尚未發布。
- 2026-11-20 之後 SEC 無新 8-K（只有 Form 144／Form 4 各 1 份）；下一次季息宣告預計 2027 年 1～2 月。
- ATH Móvil 商家費率：本機財報與官方新聞稿未揭露，網友說法無法驗證。
- Reuters、Bloomberg 近一個月無 Evertec 報導。

## 4. 異常檔案刪除紀錄
無

## 5. MCP 預檢與使用紀錄
- **預檢結果**：可用：Firecrawl、Bright Data、Apify、Exa、Playwright、yfinance、curl｜停用：無
- **MCP 自動核准（排程指示「auto approve mcp permission」）**：已生效。本輪所有 MCP 呼叫（預檢加正式抓取）都直接執行，沒有出現 `MCP tool call requires approval` 或核准卡片 → 不需要使用者另外處理。依 §10.3，AI 不改權限設定檔。

| MCP 服務名稱 | 工具/函式 | 用途 |
| :--- | :--- | :--- |
| Firecrawl | `firecrawl_scrape`、`firecrawl_search` | 預檢；MarketBeat 單篇全文；X、Reuters、Bloomberg 索引 |
| Bright Data | `web_fetch` | 預檢 |
| Apify | `apify--web-fetch`、`call-actor`（`harshmaur/reddit-scraper`）、`get-dataset-items` | 預檢；Reddit 近一個月貼文 |
| Exa | `web_search_exa` | 預檢；分析師評等彙整、波多黎各在地媒體全文 |
| Playwright | `browser_navigate` | 預檢（已刪 `.playwright-mcp/`） |
| yfinance | `get_historical_stock_prices` | 預檢與參考股價 |

內建工具：`curl`（SEC EDGAR submissions／Archives）、`WebFetch`（Yahoo Finance 新聞列表與單篇）、`WebSearch`（Seeking Alpha）。

## 6. Phase 4 Convert2md 與 check_md
無新 PDF（edgar `list` 顯示 2 年報 + 1 季報本機皆已有 `.md`），略過轉檔。

## 7. Skill 自我檢查與修正
- **selfcheck**：0 error → 0 error；WARN：無（`.playwright-mcp/` 已刪）
- **修正**：`.claude/skills/collectStk/references/sites_us_global.md` §4.1「工廠所在地地方媒體」列：補總部所在地（波多黎各，EVTC）在地媒體 El Nuevo Día、News is my Business、Revista Seguros 與 Exa 查詢寫法（原因：本輪 CFO 書面回覆的債務 springing maturity 條款、TAPio 上線只見於在地媒體，SEC 無 8-K；驗證：Exa 查詢實際回傳 5 篇在地媒體全文與時間）；`selfcheck.py --fix` 已同步 `.agents/` 鏡像。
- **未解決**：無
