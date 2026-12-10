# 任務執行最終報告 - 2026/12/11

- **執行日**：2026-12-11（台北時間；輪替表第 11 日 → 2881 富邦金）
- **公司資料夾**：`2881富邦金/`

## 1. 成功紀錄

| 股號/名稱 | 資料來源 | 產生/下載的檔案 | 狀態/備註 |
| :--- | :--- | :--- | :--- |
| 2881 富邦金 | TWSE 電子書 `202603_2881_AI1.pdf`（清單 3,570,030 bytes，上傳 2026-11-30 13:46:45）；mops 路徑：清單 `list.firecrawl_stealth`（財報頁加 `check2858=Y`）→ 連結 `link.firecrawl_stealth` → PDF `pdf.apify_raw_mcp`（16 秒） | `2881_Quarter_2026Q3.md`（2026 Q3 合併財報，397 頁，985 KB） | ✅ 新增；落地位元組數與清單相同；Convert2md CID 0；`mops.py verify` 通過並補來源標頭 |
| 2881 富邦金 | TWSE 電子書 `2025_2881_20260612F04.pdf`（5,528,773 bytes，上傳 2026-05-15） | `2025_2881_20260612F04.md`（FY2025 年報） | ⏭ 已有，略過 |
| 2881 富邦金 | TWSE 電子書 `2024_2881_20250613F04.pdf`（5,771,182 bytes，上傳 2025-05-16） | `2024_2881_20250613F04.md`（FY2024 年報） | ⏭ 已有，略過 |
| 2881 富邦金 | 鉅亨 API、MoneyDJ、CMoney API、PTT、Exa、WebSearch、Firecrawl 搜尋 | `202612_輿情新聞.md`（2026-10-12 ~ 2026-12-11 增量） | ✅ 新增 |

- 每股化股數：14,007,364,952 股（TWSE OpenAPI 已發行普通股，2026-12-11；與 2026 Q3 季報 14,007,365 千股一致）。評價用股價 123.0 元（2026-12-10 收盤）。

**本期重點**：

- **利空｜Q3 單季獲利大減**：Q3 歸屬母公司淨利 298.47 億元（約每股 2.13 元），EPS 2.13 元；2025 Q3 重編後為 1,251.35 億元、EPS 8.93 元，年減 76.1%（已證實：`2881_Quarter_2026Q3.md` 綜合損益表）。主因是 Fed 9 月升息、美債殖利率反彈，壽險 FVTPL 評價與處分損失。
- **利空｜10 月單月轉虧**：10 月稅後 −7.5 億元（EPS −0.05）；富邦人壽 10 月 −64.9 億元（約每股 −0.46 元）。網友普遍預期 11 月台股修正會讓壽險再虧，11 月自結截至 12-11 尚未公布。
- **利多｜可分配盈餘創高**：前 10 月稅後 1,264.7 億元（EPS 8.75）；加計 FVOCI 股票處分利益後，對保留盈餘影響數 2,634.3 億元（官方每股 18.52 元），超過歷年全年。
- **利多｜股利政策不變**：12/02 法說會表示配發率維持「稅後純益＋OCI 股票實現利益」的 40～50%。依前 10 月每股 18.52 元試算約 7.4～9.3 元，以 123 元計殖利率約 6.0～7.5%（自行推估）。
- **利多｜銀行與證券強勁**：北富銀前 10 月 412.1 億元（約每股 2.94 元），年增 27%；前 9 月 NIM 1.32%（+13 個基點），採 IRB 法後 Q4 可釋放 1,000～1,200 億元風險性資產；富邦證券前 9 月 179 億元，年增 135%。
- **評價**：每股淨值 88.9 元，PB 約 1.38 倍；調整後（含稅後 CSM）每股淨值 114.8 元，PB 約 1.07 倍。券商 2026 EPS 預估 8.48～9.26 元，預估 PE 約 13.3～14.5 倍；目標價區間 130～173 元。
- **風險｜壽險波動放大**：富邦人壽國內股票占比從 8.5% 拉高到 13.3%；新契約 CSM margin 降到 65.7%。保險局也在引導壽險資產回流台股，會放大評價波動。
- **輕微利空｜裁罰**：北富銀被罰 200 萬元（15 家銀行房貸轉介地政士收回扣案），富邦華一被罰人民幣 230 萬元，金額都不影響獲利。
- **中性**：富邦證券私募增資 100 億元（約每股 0.71 元）由金控全額認購，不稀釋 2881 股東。

## 2. 失敗或被擋網站

- **來源**：[鉅亨網關鍵字 API](https://ess.api.cnyes.com/ess/api/v1/news/keyword?q=富邦金)｜**原因**：索引在 10-24 ~ 11-25 間空窗（漏收 10 月自結重訊）｜**已試過**：`q=富邦金`、`q=2881` 各 100 筆 → 改用 Exa、WebSearch 找到鉅亨 6663979、MoneyDJ 單篇補齊
- **來源**：[Dcard](https://www.dcard.tw/f/stock)｜**原因**：`firecrawl_search` 回 0 筆｜**已試過**：firecrawl_search → Exa 索引（只有 1 篇泛金融股提問，已依 §3.6 加註）
- **來源**：TWSE 電子書 `mtype=A` 財報清單（金控）｜**原因**：不帶 `check2858=Y` 時只回子公司選單｜**已試過**：firecrawl_scrape（html／rawHtml）、`step=2`（錯誤頁）→ `firecrawl_interact` 點選後找出隱藏欄位 → 已修 `mops.py`

## 3. 資料缺失說明

- 2026 Q3 英文版合併財報（AIA）尚未上傳；此公司英文版通常晚約 1 個月。
- 11 月自結損益截至 2026-12-11 尚未公布（依往例約在 12 月中旬）。
- 最新 2 份年報（FY2024、FY2025）與最新季報（2026 Q3）都已齊備。

## 4. 異常檔案刪除紀錄

- `2881富邦金/2881_annual_2025.md`（1,248,297 bytes）：檔名寫 FY2025，內容卻是「一一三年度年報／2024 Annual Report」，與 `2024_2881_20250613F04.md` 逐位元組相同（`cmp` 確認）→ 刪除重複檔（FY2024 內容仍保留在原檔；`AnalysisResult.md` 第 335 行已註明「實為 FY2024 複本」，下次 StockAnalysis 改寫時可移除該註記）。

## 5. MCP 預檢與使用紀錄

- **預檢結果**：可用：Firecrawl、Bright Data、Apify、Exa、Playwright、yfinance、pymupdf4llm、curl｜停用：無
- **使用者待辦**：無

| MCP 服務名稱 | 工具/函式 | 用途 |
| :--- | :--- | :--- |
| Firecrawl | `firecrawl_scrape`（stealth） | TWSE 電子書清單 A115／A114／F115／F114、step=9 下載連結、6279 參數驗證 |
| Firecrawl | `firecrawl_interact` | 在金控選單頁點選 2881，找出隱藏欄位 `check2858=Y` |
| Firecrawl | `firecrawl_search` | Dcard、Mobile01 索引 |
| Apify | `call-actor`（`apify/web-fetch` raw） | 下載 2026 Q3 財報 PDF（取回改用 `curl` 下載 dataset 簽名網址） |
| Exa | `web_search_exa` | 10 月自結補漏、Dcard 索引 |
| yfinance | `get_historical_stock_prices` | 預檢、最新收盤價 |
| pymupdf4llm | `convert_pdf_to_markdown` | 2026 Q3 財報轉 Markdown |
| Bright Data、Playwright | 預檢 | 本輪未用於抓取 |

## 6. Phase 4 Convert2md 與 check_md

- `2881_Quarter_2026Q3.pdf`（397 頁）：MCP 回「timed out after 60s」後，伺服器在背景寫完 `.md`（1,013,980 bytes，大小穩定）→ `verify_and_report.py`：成功 1、失敗 0、CID 0，PDF 已刪 → `mops.py verify` 3/3 通過（Q3 檔補來源標頭後 985 KB）。

## 7. Skill 自我檢查與修正

- **selfcheck**：0 error → 0 error（`--fix` 同步 `.claude` → `.agents`：collectStk 1 檔、mops 3 檔；刪除 `.playwright-mcp/`）；WARN：無
- **修正**：
  - `mops/scripts/mops.py` `list_urls()`：財報清單網址加 `check2858=Y`（原因：2881 的 `mtype=A` 頁只回子公司選單、0 個財報列；驗證：2881 A115／A114 帶參數後列出 5 列與 8 列財報，6279 帶參數結果不變；selftest 補案例「財報清單網址帶 check2858=Y」，全部通過）。
  - `mops/references/sources.md` §S1 清單列、`mops/SKILL.md` §10 變更紀錄：記錄上面的金控參數。
  - `mops/learned.json`：`learn --code 2881`（金控參數、上傳時程、IR 自結網址）、`list.firecrawl_stealth` 做法說明。
  - `collectStk/references/sites_tw.md`：鉅亨列補「索引中間空窗」的判斷與補救（2881 10-24 ~ 11-25 實例）；MoneyDJ 列補「搜尋只回最新約 20 則、加關鍵字無效」；CMoney 列補「大型權值股 100 則只涵蓋約 7 天」。
  - `Log/mops_error.md`：本輪 selftest 中途的鏡像不一致（改 `.claude` 版尚未同步）已標註解決。
- **未解決**：`mops.py` 的執行報告檔名用容器日期（UTC，`mops_Summary_20261210.md`），排程與本報告用台北日期（20261211），跨日時兩者會差一天。改動會牽動 `learned.json` 日期與既有 Log 命名，本輪不改，留待確認是否統一為台北時間。
