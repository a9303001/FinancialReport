# 任務執行最終報告 - 2026/12/08

- **執行日**：2026-12-08（台北時間；輪替表第 8 日 → 2832 台產）
- **公司資料夾**：`2832台產/`

## 1. 成功紀錄

| 股號/名稱 | 資料來源 | 產生/下載的檔案 | 狀態/備註 |
| :--- | :--- | :--- | :--- |
| 2832 台產 | TWSE 電子書（mops skill） | `2832_Quarter_2026Q3.md` | ✅ 新增。TWSE 原檔 `202603_2832_AI2.pdf`（IFRSs 個別財報），清單大小 3,218,558 bytes（落地位元組數相同），上傳 2026-11-11 14:31；路徑 list.firecrawl_stealth → link.firecrawl_stealth → pdf.apify_raw_mcp（第 1 次 120 秒逾時、第 2 次 58 秒成功）；詳見 `Log/mops_Summary_20261207.md`（mops 以 UTC 日期命名） |
| 2832 台產 | 本機既有 | `2832_AnnualReport_2025.md`、`2832_AnnualReport_2024.md` | ⏭ 已有，略過（TWSE `2025_2832_20260529F04.pdf`、`2024_2832_20250529F04.pdf`） |
| 2832 台產 | 鉅亨 API、MoneyDJ、CMoney API、PTT、Yahoo、Exa 索引（工商時報、Yahoo、中華信評、財報狗、FinLab、CompTW） | `202612_輿情新聞.md` | ✅ 新建，增補 2026-11-08 ～ 12-08 |

- **股數**：已發行 253,540,280 股（TWSE OpenAPI）；股價 50.50 元（2026-12-07 收盤）。

**本期重點**：

- 利多：前十月自結稅後 12.95 億元，EPS 5.11 元，已超過 2025 全年 EPS 3.91 元。10 月單月稅後 1.23 億元（每股 0.49 元），9 月是 0.88 億元。
- 利多：Q3 財報前三季淨利 11.68 億元，EPS 4.61 元，年增 19.5%。自結 11.73 億元經查核後只下修 0.05 億元（每股 0.02 元）。
- 利多：2026-11-19 中華信評確認 twAA，展望穩定，理由是資本與獲利「非常強健」。
- 利多：10 月營收 9.07 億元（每股 3.58 元），年增 5.53%；1～10 月 89.90 億元（每股 35.46 元），年增 5.77%。
- 評價：本益比 8.7、股價淨值比 1.0、殖利率 6.93%（近 12 個月股利 3.50 元）。
- 利空：Q3 單季淨利 3.24 億元，比去年同季少 13.3%。EPS 從 1.10 升到 1.28 元，是因為減資讓股數少了 25.3%。
- 利空：Q3 單季淨投資損益 1.79 億元（每股 0.70 元），年減 17.8%，匯兌與 FVTPL 都轉負。
- 利空：負債比率從 Q2 的 51% 升到 53.0%。
- 利空：中華信評指出公司規模小、業務集中台灣。財報狗整理的風險包括商業險費率下調，以及丹娜絲颱風、三元能源理賠在 Q3 後認列。
- 資料錯誤：鉅亨「營收速報」與財報狗寫 10 月營收年增 56.04%，和 MOPS 公告的 5.53% 不符，不可引用。
- 舊案：CompTW 列的勞基法罰鍰 10 萬元，處分日是 2021-03-24，不是新事件。
- 網路輿情：CMoney 只有 4 則貼文，多是轉貼數字，沒有實質多空論點。PTT、Dcard、Mobile01 沒有新文。

## 2. 失敗或被擋網站

- **來源**：TWSE PDF（`doc.twse.com.tw/pdf/…`）｜**原因**：Apify `apify/web-fetch` 第 1 次「Timed out after 120s」｜**已試過**：Apify raw 第 2 次 58 秒成功（已 `mops.py learn --fail` 記錄）
- **來源**：工商時報、Yahoo 產險比較文、中華信評、財報狗、FinLab、CompTW｜**原因**：沒有逐頁抓原文，用的是 Exa 索引摘要（工商時報搜尋頁 404；其餘依 sites_tw.md 用索引）｜**已試過**：Exa `web_search_exa`。檔內已依 §3.6 加註

## 3. 資料缺失說明

- 2026 Q3 英文版財報（AIB）尚未上傳到 TWSE；這家公司的英文版通常晚約 45 天。
- 11 月營收與自結獲利預計 2026-12-10 前後公告，本次執行時還沒出來。
- 鉅亨關鍵字索引落後：11-08 後只收錄 10 月營收 1 則，Q3 財報與 10 月自結由 MoneyDJ、Exa 補齊。
- 中華信評 2026-12-07 的「Full Analysis」全文需要訂閱，沒有取得。

## 4. 異常檔案刪除紀錄

- 無（Convert2md 成功後刪除來源 PDF `2832_Quarter_2026Q3.pdf`，屬正常流程）

## 5. MCP 預檢與使用紀錄

- **預檢結果**：可用：Firecrawl、Bright Data、Apify、Exa、Playwright、yfinance、curl｜停用：無

| MCP 服務名稱 | 工具/函式 | 用途 |
| :--- | :--- | :--- |
| Firecrawl | `firecrawl_scrape`（stealth） | 預檢；TWSE 電子書清單（A115、A114、F115、F114）與 step=9 下載連結 |
| Apify | `apify--web-fetch`、`call-actor`、`get-actor-run` | 預檢；下載 Q3 PDF（raw），dataset 用簽名網址以 curl 取回 |
| Exa | `web_search_exa` | 預檢；工商時報、Yahoo、中華信評、財報狗、FinLab、論壇索引 |
| Bright Data | `web_fetch` | 只做預檢 |
| Playwright | `browser_navigate` | 只做預檢（`.playwright-mcp/` 已刪） |
| yfinance | `get_historical_stock_prices` | 預檢與近期股價 |
| pymupdf4llm | `convert_pdf_to_markdown` | Q3 PDF 轉 Markdown |

## 6. Phase 4 Convert2md 與 check_md

- 轉檔 1 份：`2832_Quarter_2026Q3.pdf` → `.md`（238 KB，CID 0），成功，來源 PDF 已刪。
- `mops.py verify --code 2832`：3/3 通過，並補上 Q3 檔的來源標頭。

## 7. Skill 自我檢查與修正

- **selfcheck**：0 error、0 warning；自動修正 2 項（同步 `.agents` 鏡像、刪除 `.playwright-mcp/`）
- **修正**：`collectStk/references/sites_tw.md` §4.2 鉅亨網列：補上「營收速報自動稿的年增率可能錯，以 MOPS 公告為準」（原因：2832 10 月速報寫 56.04%，MOPS 寫 5.53%；驗證：鉅亨 API 公告稿 6663455 與速報 6664871 對照）
- **mops 經驗庫**：`pdf.apify_raw_mcp` 已記 1 次失敗（120 秒逾時）與 1 次成功（ingest 自動計數）
- **未解決**：無
