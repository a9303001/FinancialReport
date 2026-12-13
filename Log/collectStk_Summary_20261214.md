# 任務執行最終報告 - 2026/12/14

- **執行日**：2026-12-14（台北時間；輪替表第 14 日 → 6121 新普、6781 AES-KY）
- **公司資料夾**：`6121新普/`、`AES-KY/`
- 執行方式：主代理人做 Phase 0、5、6；兩家各一個子代理人做 Phase 1～4（Convert2md 各用獨立 scratch `c2m_6121/`、`c2m_6781/`）。

---

## 6121 新普

### 1. 成功紀錄
| 股號/名稱 | 資料來源 | 產生/下載的檔案 | 狀態/備註 |
| :--- | :--- | :--- | :--- |
| 6121 新普 | TWSE 電子書 `202603_6121_AI1.pdf`（1,561,438 B，上傳 2026-11-13 08:30） | `6121新普/6121_Quarter_2026Q3.md`（144 KB） | ✅ mops 路徑：清單 firecrawl stealth → step=9 firecrawl stealth → `pdf.apify_raw_mcp`（16 s）→ curl 簽名 dataset → `ingest` 位元組相符 |
| 6121 新普 | 年報 FY2025 `2025_6121_20260529F04.pdf`、FY2024 `2024_6121_20250529F04.pdf` | 既有 md | ⏭ 已有，略過 |
| 6121 新普 | 鉅亨、MoneyDJ、經濟日報、CMoney、財報狗、HiStock 等 | `6121新普/202612_輿情新聞.md`（新建；補 2026-11-15 ~ 12-14，之前已在 `2026_PublicOpinion.md`） | ✅ |

**本期重點**（每股以流通股數 184,970,519 股換算，TPEx OpenAPI）：
- 利空：11 月營收 56.81 億元（約每股 30.71 元），年減 29.05%；1～11 月 705.79 億元（約每股 381.57 元），年減 4.98%；公司稱 Q4 為淡季；新普本業（不含 AES）營益率約 4.4%（去年同期 5.8%）。
- 利空：AES 800V 高壓 BBU 延後至 2H27 量產；越南廠 1Q27 完工、訂單未確認、尚未獲利；資本支出 27.6 億元（約每股 14.92 元）；部分客戶轉向低價中國供應鏈可能壓毛利。
- 利多：子公司 AES 11 月營收創新高 18.5 億元（約每股 10.0 元，以新普股數計），年增 25%；凱基預估非 IT 營收占比由 26% 升至 34%；鈷價下跌可能使 1Q27 電芯價格降數個百分點。
- 利多：1H26 現金股利每股 11.28 元（合計 20.86 億元），除息 12/23、發放 2027/1/21；現金＋短期投資約 368 億元（約每股 198.95 元）；負債比 41.4%（已與本機 Q3 md 核對）。
- 評價：股價 276 元（2026-12-11），PE 8.68 倍、PB 1.25 倍、殖利率 7.9%；市場 2026 EPS 預估 30.1～34.07 元高於 Q1～Q3 實績 22.45 元＋淡季 Q4 推估約 29 元 → 有下修風險。

### 2. 失敗或被擋網站
- **來源**：鉅亨關鍵字 API｜**原因**：索引空窗 09-10 ~ 12-02｜**已試過**：curl API → 改用 MoneyDJ／經濟日報補
- **來源**：經濟日報站內搜尋｜**原因**：只到 11-10｜**已試過**：curl → `firecrawl_search` 補到 12 月文章
- **來源**：Dcard、Mobile01｜**原因**：無索引結果｜**已試過**：`firecrawl_search`、Exa
- **來源**：財報狗首頁｜**原因**：會員牆，僅索引｜**已試過**：`firecrawl_scrape`（法說會頁成功）
- **來源**：TWSE step=9 直連｜**原因**：雲端 IP 封鎖（預期）｜**已試過**：curl → 改 firecrawl stealth

### 3. 資料缺失說明
- 2026Q3 英文版（AIA）TWSE 尚未上傳。

### 4. 異常檔案刪除紀錄
- 無（Q3 PDF 轉檔成功後由 Convert2md 正常刪除）。

---

## 6781 AES-KY

### 1. 成功紀錄
| 股號/名稱 | 資料來源 | 產生/下載的檔案 | 狀態/備註 |
| :--- | :--- | :--- | :--- |
| 6781 AES-KY | TWSE 電子書 `202603_6781_AI1.pdf`（1,453,467 B，上傳 2026-11-16，53 頁；董事會 11-05、會計師核閱 11-12） | `AES-KY/6781_Quarter_2026Q3.md`（113 KB） | ✅ mops 路徑：清單直連成功（42 檔）→ step=9 直連被擋 → firecrawl stealth → Apify `apify/web-fetch` raw（6.5 s）→ curl 簽名 dataset → `ingest` 位元組相符 |
| 6781 AES-KY | 年報 FY2025 `2025_6781_20260528F04.pdf`、FY2024 `2024_6781_20250528F04.pdf` | 既有 md | ⏭ 已有，略過 |
| 6781 AES-KY | 鉅亨、MoneyDJ、經濟日報、CMoney、財報狗、HiStock、Exa 索引 | `AES-KY/202612_輿情新聞.md`（新建；09-14 ~ 11-14 已在年度檔，僅列索引） | ✅ |

**本期重點**（每股以已發行 85,418,780 股換算，TWSE OpenAPI 2026-12-14）：
- 利多：11 月營收 18.50 億元（約每股 21.66 元），年增 25.0%，連 7 個月創新高；1～11 月 182.0 億元（約每股 213.11 元），已超過 2025 全年。
- 利多：Q3 合約負債（客戶預收）由 1.2 億元升至 16.76 億元（約每股 19.62 元），訂單能見度佳；Q3 營收 52.34 億元（約每股 61.28 元），年增 26.8%，EPS 12.50 元（前三季 35.95 元）；2027 有多家新 BBU 客戶。
- 利空：12-04 總經理再說 800V 高壓 BBU 因技術瓶頸慢於預期，±400V 目標 2027 年中、800V 2H27；Q3 毛利率季減 2.79 個百分點至 36.27%，EPS 略低於共識；2026 EPS 共識下修至約 47～49 元（國泰 12/08：目標價 742、EPS 48.49、中立）。
- 利空：2027 資本支出 8～10 億元（約每股 9.37～11.71 元）；短期借款升至 23.34 億元（約每股 27.33 元）；負債比 39.4%（2025 年底 32%）。
- 待確認：CMoney 網友稱「老闆年初大賣自家股票」，本機財報查不到 → 尚待公告確認。

### 2. 失敗或被擋網站
- **來源**：鉅亨關鍵字 API｜**原因**：索引落後（`q=AES-KY` 只到 09-04、`q=6781` 只到 09-16）｜**已試過**：curl API → MoneyDJ、經濟日報、Exa 補
- **來源**：Dcard、Mobile01｜**原因**：`site:` 0 筆｜**已試過**：`firecrawl_search`、WebSearch（只有舊帖）
- **來源**：TWSE step=9 直連｜**原因**：雲端 IP 封鎖（清單卻可直連）｜**已試過**：curl → firecrawl stealth

### 3. 資料缺失說明
- 2026Q3 英文版 TWSE 尚未上傳。其他媒體（工商時報、富聯網等 4 筆）只取得 Exa 索引摘要，已標 ⚠️。

### 4. 異常檔案刪除紀錄
- 無（Q3 PDF 轉檔成功後由 Convert2md 正常刪除）。

---

## 5. MCP 預檢與使用紀錄
- **預檢結果**：可用：Firecrawl、Bright Data、Apify、Exa、Playwright、yfinance、curl（doc.twse.com.tw 200）｜停用：無
- **使用者待辦**：無

| MCP 服務名稱 | 工具/函式 | 用途 |
| :--- | :--- | :--- |
| Firecrawl | `firecrawl_scrape`、`firecrawl_search` | 預檢；TWSE 清單／step=9（stealth）；財報狗法說會頁；經濟日報／Dcard／Mobile01 索引 |
| Apify | `apify--web-fetch`、`call-actor`（`apify/web-fetch` raw） | 預檢；TWSE PDF 落地 |
| Exa | `web_search_exa` | 預檢；其他媒體索引補漏 |
| pymupdf4llm | `convert_pdf_to_markdown` | Q3 PDF 轉 md（兩家） |
| Bright Data、Playwright、yfinance | `web_fetch`、`browser_navigate`、`get_historical_stock_prices` | 僅預檢（yfinance 取 6121 最新價 276） |

## 6. Phase 4 Convert2md 與 check_md
- 6121：1 PDF → 1 成功、0 CID；`mops.py verify` 3/3 通過，補來源標頭。
- 6781：1 PDF → 1 成功、0 CID；`mops.py verify` 3/3 通過，補來源標頭。
- `Log/conversion_summary.md` 只留最後一家，以上以子代理人回報為準（§2）。

## 7. Skill 自我檢查與修正
- **selfcheck**：2 error（E4 鏡像：mops、collectStk）→ 0 error；WARN：0（已刪 `.playwright-mcp/`）
- **修正**：
  - `mops/scripts/mops.py`：開頭設 `TZ=Asia/Taipei` + `time.tzset()`（原因：雲端 UTC 使台北 12-14 04:00 執行寫成 `mops_Summary_20261213`、驗證標頭與經驗日期少一天；驗證：載入後 `date.today()` = 2026-12-14、`selftest --offline` 全部通過；本輪 Log 已改名為 `mops_Summary_20261214.md`）；mops SKILL.md §10 變更紀錄加一行。
  - `collectStk/references/sites_tw.md` §4.2 財報狗列：補「法說會頁 `/analysis/{代號}/earnings-calls/{id}` basic `firecrawl_scrape` 可取逐字稿摘要」（證據：6121 子代理人 200 成功）。
  - `mops/references/sources.md` §S1（子代理人）：雲端有時清單可直連、step=9 仍封鎖；`learned.json` 補 6121、6781 公司經驗、`list.firecrawl_stealth` 筆記（Firecrawl 結果為內嵌不落檔）。
- **未解決**：
  - `mops.py` 以「清單是否直連成功」判定 `open_ip`，本輪 6781 雲端被誤判 → step=9 失敗計入 `routes.open_ip` 統計（原因：需改判定邏輯並補 selftest，留待下輪）。
  - `plan` 的英文版時差提示（「約 39 天」／「約 0 天」）與 TWSE 實際（6121 Q2 AIA 晚 2 個月、Q3 尚無）不符，未修。
  - 先前已推送的 6121 輿情檔／Q3 md 驗證標頭日期寫 2026-12-13（UTC），內容無誤，未回改。
