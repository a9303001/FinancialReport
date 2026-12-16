# 任務執行最終報告 - 2026/12/17

- **執行日**：2026-12-17（台北；輪替表第 17 日 → 1521 大億）
- **公司資料夾**：`1521大億/`

## 1. 成功紀錄
| 股號/名稱 | 資料來源 | 產生/下載的檔案 | 狀態/備註 |
| :--- | :--- | :--- | :--- |
| 1521 大億 | TWSE 電子書清單（mops skill，Firecrawl stealth 取 A115／A114／F115／F114 四頁） | 無新檔 | 年報 `2025_1521_20260611F04.pdf`（2,094,608 bytes，上傳 2026-05-20）、`2024_1521_20250610F04.pdf`（2,255,381 bytes，上傳 2025-05-20）、季報 `202603_1521_AI1.pdf`（597,197 bytes，上傳 2026-11-09）皆已有 `.md`；`mops.py verify` 3/3 通過。詳見 `Log/mops_Summary_20261217.md` |
| 1521 大億 | 鉅亨 API、MoneyDJ、富果、BigGo（索引）、ElevenFlo、Marelli／MIMIT（索引）、CMoney、Yahoo、HiStock、PTT、Dcard/Mobile01、車市（索引） | `1521大億/202612_輿情新聞.md`（新建） | 資料範圍 2026-11-17 ~ 2026-12-17 |

**本期重點**（股數 76,230,000 股，TWSE OpenAPI）：
- 利多：11 月營收 340,084 仟元（約每股 4.46 元），年增 8.05%；10~11 月連 2 月年增，Q4 前兩月合計 706,563 仟元（約每股 9.27 元）較去年同期 +7.1%；1~11 月 3,538,896 仟元（約每股 46.42 元），年增 6.79%。
- 利多：12-03 台新證券線上法說：前三季 EPS 1.18 元（去年 0.34 元）；軌道（Alstom 認證）、航太（漢翔、爭取 Boeing）、ADB 智慧車燈為中長期題材。
- 利空：前三季毛利率 15%（去年 16%），公司未說明原因、無數字指引；獲利跳升主因業外由 −39,190 仟元轉 +12,609 仟元（差額約每股 0.68 元），本業營益率約 3%。北美（Stellantis）營收 1,210,513 仟元（約每股 15.88 元）佔比升到 42.74%。
- 利空／治理：董事大緯投資 11-23 向國泰世華設質 300 張，累積質押 20,800 張（約佔股本 27.3%；10-29 剛解質 300 張，看來是換質權行）。法說「無投資人提問」，流動性低（近 5 日成交 9~52 張）。
- 產業：Marelli 重整計畫 12-16 聲請法院認可（14 張優先債權票全數同意），但 exit 融資尚未承諾、DIP 12-31 到期；Stellantis 擬承接 Marelli 義大利懸吊業務並吸收 Venaria 車燈廠約 800 人（該廠將停產）。對大億北美業務的影響尚待公司說明。

## 2. 失敗或被擋網站
- **來源**：TWSE 電子書直連｜**原因**：雲端 IP 被封鎖（947 bytes 安全性頁，已知）｜**已試過**：mops.py 偵測 blocked_ip → 改 Firecrawl stealth 成功
- **來源**：BigGo、AlphaMemo、Marelli 官網、MIMIT、askanews、Bloomberg Law、kingautos｜**原因**：本輪未逐頁抓原文，以 Exa／WebSearch 索引取得｜**已試過**：Exa `web_search_exa`、`WebSearch`（已依 §3.6 加註）

## 3. 資料缺失說明
- 財報無缺口：FY2026 年報預計 2027-03 才會上傳。
- 1521 季報英文版只在 Q4（年度財報）出，且約晚中文 65 天；Q3 英文版不存在屬正常。
- 大緯投資實際持股數未取得，質押比率無法計算（需年報董監持股表）。
- Marelli 12-16 認可聽證結果在本次收集時（台北 12-17 04:30）尚未公布。
- PTT、Dcard、Mobile01、CMoney 近一個月無網友實質討論（冷門股）。

## 4. 異常檔案刪除紀錄
無（`Log/mops_error.md` 的 SELFTEST_FAIL 為修改 mops.py 後鏡像未同步，`selfcheck.py --fix` 同步後已解決，故刪除該暫時性紀錄）。

## 5. MCP 預檢與使用紀錄
- **預檢結果**：可用：Firecrawl、Bright Data、Apify、Exa、Playwright、yfinance、curl｜停用：無

| MCP 服務名稱 | 工具/函式 | 用途 |
| :--- | :--- | :--- |
| Firecrawl | `firecrawl_scrape`、`firecrawl_search` | TWSE 電子書清單 4 頁（stealth）、富果法說備忘錄、ElevenFlo 案件頁、Dcard/Mobile01 索引 |
| Exa | `web_search_exa` | 預檢、法說會報導與 Marelli 新聞索引 |
| yfinance | `get_historical_stock_prices` | 預檢＋最新股價（評價分母） |
| Bright Data、Apify、Playwright | `web_fetch`、`apify--web-fetch`、`browser_navigate` | 僅預檢 |

## 6. Phase 4 Convert2md 與 check_md
無新 PDF，略過 Convert2md；既有 3 份財報 md 經 `mops.py verify` 3/3 通過（CID 0）。

## 7. Skill 自我檢查與修正
- **selfcheck**：0 error（--fix 同步鏡像 2 個 skill、刪 `.playwright-mcp/`）→ 0 error；WARN：無
- **修正 1**：`mops/scripts/mops.py` `en_lag_days()`／`plan`：季報「英文版尚未上傳（通常晚約 N 天）」原本用年報＋財報混算的時差，1521 年報中英同日上傳 → 誤報「0 天」；實際財報英文版晚 65 天（2025Q4 AI1 03-16、AIA 05-20）。改為 `kind` 參數，另存 `en_lag_days_fin`，提醒只用財報時差；selftest 補案例；`mops/SKILL.md` §7 說明與 §10 變更紀錄更新。驗證：1521 plan 重跑顯示「65 天」，`selftest --offline` 全過。
- **修正 2**：`collectStk/scripts/inventory.py` `latest_date()`：輿情檔「最新日期」原本取全文最大日期，1521 被內文提到的已過期限日（Marelli 重整方案期延到 2026-12-11）誤判為 12-11，實際上次收集到 11-17；另用 UTC 日期會把台北當天標記排除。改為優先取「抓取時間／最後更新／資料範圍／整理日期／查詢時間」行的日期，並用台北日期。驗證：1521 `2026_PublicOpinion.md` → 2026-11-17、新檔 → 2026-12-17。
- **未解決**：`plan --html` 同輪重跑會把 `list.firecrawl_stealth` 成功次數多計 1 次（本輪為了驗證修正 1 重跑），影響輕微，未改。
