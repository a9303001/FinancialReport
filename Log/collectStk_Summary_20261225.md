# 任務執行最終報告 - 2026/12/25

- **執行日**：2026-12-25（台北時間；輪替表第 25 日 → 6279 胡連）
- **公司資料夾**：`6279胡連/`
- **排程檔名**：排程指定的 `Routines_CollectsentimentAndReports.md` 已不存在，改用同名排程對應的 `Routines_collectStk.md` 執行。

## 1. 成功紀錄
| 股號/名稱 | 資料來源 | 產生/下載的檔案 | 狀態/備註 |
| :--- | :--- | :--- | :--- |
| 6279 胡連 | TWSE 電子書（直連，第 2 次成功，解析 43 個檔） | 無新下載 | FY2025 年報 `2025_6279_20260526F04.pdf`（14,823,000 bytes，上傳 2026-04-24）、FY2024 年報 `2024_6279_20250626F04.pdf`（3,706,420 bytes，2025-05-23）、2026Q3 `202603_6279_AI1.pdf`（1,586,330 bytes，2026-11-11）都已有 `.md`；細節見 `Log/mops_Summary_20261225.md` |
| 6279 胡連 | 鉅亨、MoneyDJ、經濟日報、財報狗、CMoney、Yahoo、工商時報等 | `202612_輿情新聞.md`（新建） | 涵蓋 2026-11-26 ~ 12-25；更早的三個月內容已在 `2026_PublicOpinion.md` |

**本期重點**（每股金額用已發行股數 119,015,736 股，來源 TWSE／TPEx OpenAPI）：
- 利多：首次實施庫藏股，最多 1,200 張（1.01%），上限 1.44 億元（約每股 1.21 元），至 2027-01-26。
- 利多：12/10 法說會目標 2027 年營收雙位數成長（不含併購）、上半年毛利率朝 30% 努力；新增 BMW、比亞迪、東風定點。
- 利多：前三季自由現金流 3.35 億元（約每股 2.81 元）轉正，2022～2025 年皆為負。
- 利空：11 月營收 10.73 億元（約每股 9.02 元）年增只剩 3.28%，10 月為 4.0%，Q3 為 26%。
- 利空：Q3 毛利率 26.87%；公司預告 2027 Q1 營收會低於 Q4；中國占營收 77.7%。
- 利空：2026、2027 年資本支出各約 16～17 億元（約每股 13.44～14.28 元），股利配發率短期難提高。
- 中性：12/23 公告人事異動，執行長張子傑交出研發主管兼職給廖文華；台北生產副總趙菁山轉任特助，未公告接任者。

## 2. 失敗或被擋網站
- **來源**：[TWSE 電子書](https://doc.twse.com.tw)｜**原因**：第 1 次直連回 947 bytes 封鎖頁｜**已試過**：依 mops §1 重跑一次即成功
- **來源**：[工商時報](https://www.ctee.com.tw)、[DIGITIMES](https://www.digitimes.com.tw)｜**原因**：本輪只取索引，未抓原頁｜**已試過**：Exa

## 3. 資料缺失說明
- 2026Q3 英文版尚未上傳（此公司通常比中文版晚約 41 天）；中文版已有，不影響分析。
- PTT、Dcard、Mobile01 三個月內沒有胡連的新討論（冷門中型股）。
- 庫藏股實際買回張數、LA PUNTA 是否完成交割，都還沒有公告。
- 財報狗的法說會頁取自 Exa 索引，沒有對照原始錄音。

## 4. 異常檔案刪除紀錄
無

## 5. MCP 預檢與使用紀錄
- **預檢結果**：可用：Firecrawl、Bright Data、Apify、Exa、Playwright、yfinance、curl｜停用：無

| MCP 服務名稱 | 工具/函式 | 用途 |
| :--- | :--- | :--- |
| Firecrawl | `firecrawl_scrape`、`firecrawl_search` | 預檢、財報狗首頁、Dcard／Mobile01 索引 |
| Exa | `web_search_exa` | 法說會內容、工商時報、DIGITIMES、論壇索引 |
| Bright Data | `web_fetch`、`search_engine` | 預檢、近一個月 Google 索引 |
| Apify | `apify--web-fetch` | 僅預檢 |
| Playwright | `browser_navigate` | 僅預檢 |
| yfinance | `get_historical_stock_prices` | 股價（最新有效收盤 2026-12-23 為 100.0 元） |

## 6. Phase 4 Convert2md 與 check_md
無新 PDF，略過轉檔；`mops.py verify` 結果見第 7 節。

## 7. Skill 自我檢查與修正
- **mops verify**：3/3 通過（既有檔）。
- **selfcheck**：0 error；`docs_check.py check`：0 個 FAIL；WARN：無
- **修正**：`references/sites_tw.md` §4.2 經濟日報：正文改取 `<section class="article-body__editor` 之後的 `<p>`（原因：同名字串先出現在 CSS，照舊寫法抓到樣式碼；驗證：2 篇重抓都取得正文）
- **經驗庫**：`mops/learned.json` 由腳本自動更新直連成敗次數
- **未解決**：無
