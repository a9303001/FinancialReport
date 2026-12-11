# 任務執行最終報告 - 2026/12/12

- **執行日**：2026-12-12（台北時間；輪替表第 12 日 → 2249 湧盛）
- **公司資料夾**：`2249湧盛/`

## 1. 成功紀錄

| 股號/名稱 | 資料來源 | 產生/下載的檔案 | 狀態/備註 |
| :--- | :--- | :--- | :--- |
| 2249 湧盛 | TWSE 電子書（mops skill；清單 firecrawl_scrape → 連結 firecrawl step=9 → PDF Apify `apify/web-fetch` raw → curl 簽名網址 → `mops.py ingest`） | `2249_Quarter_2026Q3.md`（71 KB，CID 0） | ✅ 新增。TWSE 原始檔名 `202603_2249_AI1.pdf`，清單 1,189,385 bytes（落地位元組相符），上傳 2026-11-13；首份上櫃季報 |
| 2249 湧盛 | TWSE 電子書 | `2025_2249_20260529F04_20260621_234744.md`（FY2025 年報） | ⏭ 已有，略過 |
| 2249 湧盛 | 本機既有 | `2249_AnnualReport_2024.md`、`2249_annual_2025.md` | ⏭ 已有（TWSE 114 年 F 清單頁為空，FY2024 年報沿用本機檔） |
| 2249 湧盛 | 鉅亨 API、MoneyDJ、CMoney API、HiStock、yfinance、Exa、WebSearch | `202612_輿情新聞.md`（新建） | ✅ 增量 2026-11-24 ~ 2026-12-12 |

`mops` 細節見 `Log/mops_Summary_20261211.md`（mops.py 以 UTC 日期命名）。最新已發行股數 31,679,690 股（TWSE OpenAPI）。

**本期重點**：

- **利空｜11 月營收 2.17 億元（約每股 6.86 元），年減 21.47%**；1～11 月 18.64 億元（約每股 58.85 元），年減 20.65%。10+11 月合計 2.91 億元（約每股 9.18 元），年減 43.1%；12 月營收若低於 1.18 億元，Q4 將低於 Q3（4.09 億元），與公司「Q4 比 Q3 好」說法仍有落差。
- **利多｜11 月較 10 月明顯回溫**（月增約 195%），CMoney 網友留言「回溫」。
- **Q3 財報驗證（新下載）**：Q3 歐洲 +2.2%、美洲 −16.7%、亞洲 +43.9%；前三季歐洲 −28.0% 是全年營收下滑主因。財務成本增加來自帳款讓售費用 256 萬元，銀行借款 0（已證實先前更正）。
- **風險｜資本承諾 6.85 億元（約每股 21.63 元）**，佔 9/30 歸母權益 45%（總部大樓，2028 年底完工）；現增 2.37 億元只支應約 1/3，未來 2 年每股 FCF 承壓。
- **估值**：股價 60.0 元（2026-12-11），市值 19.0 億元；PE 約 6 倍（第三方近四季 EPS 口徑不一：FinLab 11.93、鉅亨 9.01、自算約 11.04）；第三方殖利率 3.33% 與財報附註現金股利 3.0 元（約 5.0%）不符。流動性低（日成交 16～48 張）。
- **假時效**：chiefbao.com 11/20 標示的「涌盛挂牌上柜」為 10/22 舊稿重貼。
- 11/24～12/11 除月營收外無新重訊、無 PTT／Dcard／Mobile01 新討論。

## 2. 失敗或被擋網站

- **來源**：財報狗、Goodinfo｜**原因**：本輪未直讀（財報狗只對 firecrawl e-report 穩定、本輪無新財報需核對；Goodinfo 依 references 已知逾時）｜**已試過**：WebSearch 索引
- **來源**：Bright Data（預檢）｜**原因**：`example.com` 45 秒逾時（暫時性，依 §3.0.2 列為可用但本輪未需使用）

## 3. 資料缺失說明

- FY2024 年報：TWSE 114 年 F 清單頁為空（2249 當時為興櫃），以本機既有 `2249_AnnualReport_2024.md` 代替；mops plan 顯示「年報只有 1/2 份」屬此原因。
- 12 月營收將於 2027-01-10 前公布；2026 年報 2027-03-31 前公布。

## 4. 異常檔案刪除紀錄

無。

## 5. MCP 預檢與使用紀錄

- **預檢結果**：可用：Firecrawl、Apify、Exa、Playwright、yfinance（`2249.TWO`）、Bright Data（預檢逾時，暫時性）、curl｜停用：無
- **使用者待辦**：無

| MCP 服務名稱 | 工具/函式 | 用途 |
| :--- | :--- | :--- |
| Firecrawl | `firecrawl_scrape` | 預檢；TWSE 電子書清單 4 頁與 step=9 下載連結 |
| Apify | `apify--web-fetch`、`call-actor`（`apify/web-fetch` raw） | 預檢；下載 Q3 財報 PDF |
| Exa | `web_search_exa` | 預檢；湧盛新聞索引（FinLab、領富 AI、chiefbao、工商時報） |
| Playwright | `browser_navigate` | 預檢 |
| yfinance | `get_historical_stock_prices` | 預檢、股價（評價分母） |
| pymupdf4llm | `convert_pdf_to_markdown` | Q3 PDF 轉 Markdown |
| Bright Data | `web_fetch` | 預檢（逾時） |

## 6. Phase 4 Convert2md 與 check_md

- 轉檔 1 份：`2249_Quarter_2026Q3.pdf` → `.md` ✅（CID 0，來源 PDF 已刪）。
- 驗證：`mops.py verify --code 2249` 2/2 通過，並補來源標頭（台股依 §9 第 4 步以 mops verify 取代 check_md）。

## 7. Skill 自我檢查與修正

- **selfcheck**：0 error；WARN：無（W3 `.playwright-mcp/` 已自動刪除）
- **修正**：無程式或文件錯誤；經驗回寫：`mops.py learn --code 2249`（首份上櫃季報取得路徑），路徑成敗由腳本自動記入 `learned.json`。
- **未解決**：`mops.py` 的 `Log/mops_Summary_{date}` 用容器 UTC 日期（本輪 20261211），與輪替表採台北日期（20261212）不一致；不影響功能，未修改（觀察項）。
