# 任務執行最終報告 - 2026/11/28

- **執行日**：2026-11-28（輪替表第 28 日 → 01044 恒安國際）
- **公司資料夾**：`01044恒安國際/`

## 1. 成功紀錄
| 股號/名稱 | 資料來源 | 產生/下載的檔案 | 狀態/備註 |
| :--- | :--- | :--- | :--- |
| 01044 恒安國際 | HKEXnews（hkexnews skill） | 無新檔：2025 年報（`2026041500183`，04-15）、2024 年報（`2025041401458`，2025-04-14）、2026 中報（`2026090900115`，09-09）皆已存在 md | 略過；無比 2026H1 更新的業績公告（港股半年報制，FY2026 全年業績預定 2027-03-24）。詳見 `Log/hkexnews_Summary_20261128.md` |
| 01044 恒安國際 | HKEXnews 公告／HKEX 權益披露／MSCI／AAStocks／新浪／富途／股吧／雪球／英文圈 | `01044恒安國際/202611_輿情新聞.md`（新建） | 範圍 2026-10-29 ~ 11-28 |

- **股數**：已發行（不含庫存）1,145,425,917 股；庫存 16,695,000 股；總發行 1,162,120,917 股（HKEX 翌日披露報表 2026-11-25）。

**本期重點**：
- 利多：11-09 ~ 11-25 連續 13 個交易日場內回購 989.5 萬股、HK$2.159 億（約每股 HK$0.19），佔已發行股份 0.86%；全部持作庫存股（不註銷，但不配息、不計 EPS 分母）。
- 利多：10-28 許清流（47 歲）任主席、施煌剑任副主席，許施二代共治；策略為出海與數位化／AI 轉型。估值 PE 約 8.8 倍、PB 約 0.95 倍、殖利率約 7.75%（Yahoo）。
- ⚠️ 利空：**新主席許清流 11-05 出售個人名下全部 1,336.35 萬股，均價 HK$21.32、約 HK$2.85 億（約每股 HK$0.25，佔股本 1.15%）**，持股由 24.57% 降至 23.42%；家族信託（安平控股）271,892,733 股未動。出售原因未公告（DI Form 3A DA20261105E00355）。
- ⚠️ 利空：**MSCI 11 月季檢把恒安剔出 MSCI 中國指數，2026-11-30 收市生效**（轉入小型股指數）→ 被動資金賣壓；AAStocks 顯示沽空比率 34.6%，偏高。
- 中性：9 家券商 2 買入／7 持有，目標價均值約 HK$25.2；10-29 後無新評級變動。股價 11-09 HK$21.98 → 11-27 HK$20.88，回購未能止跌；11-20 曾跌逾 5%（同日恒指 -2.2%）。
- 社群：股吧、雪球討論冷清，散戶關注「回購會不會註銷」；英文圈（Reddit／X）、LIHKG 近三個月無新討論。

## 2. 失敗或被擋網站
- **來源**：[雪球](https://xueqiu.com/S/01044)｜**原因**：Bright Data `web_fetch` 45 秒逾時｜**已試過**：Bright Data → 改 `firecrawl_scrape`（stealth）成功
- **來源**：[新浪財經內文](https://finance.sina.com.cn/roll/2026-11-05/doc-inixsrrw9431753.shtml)｜**原因**：curl rc=35｜**已試過**：curl → `firecrawl_scrape`（query）成功
- **來源**：[LIHKG thread 937949](https://lihkg.com/thread/937949/page/1)｜**原因**：帖子頁停在「載入中」｜**已試過**：Playwright（舊帖，不影響結論）
- **來源**：moomoo 社區｜**原因**：本輪未抓（同 session 已開富途頁，依經驗會 403）｜**已試過**：無

## 3. 資料缺失說明
- 港股無 Q3 季報；最新財報仍為 2026 中期報告（2026-06-30）。
- 新浪自媒體稿引用的期末現金 278.33 億元、淨現金 64.4 億元，本次未逐項核對中報附註。

## 4. 異常檔案刪除紀錄
無

## 5. MCP 預檢與使用紀錄
- **預檢結果**：可用：Firecrawl、Bright Data、Apify、Exa、Playwright、yfinance、curl｜停用：無

| MCP 服務名稱 | 工具/函式 | 用途 |
| :--- | :--- | :--- |
| Firecrawl | `firecrawl_scrape` | 預檢；新浪兩篇內文；雪球個股討論流（stealth） |
| Bright Data | `web_fetch` | 預檢；雪球（逾時） |
| Apify | `apify--web-fetch` | 預檢 |
| Exa | `web_search_exa` | 預檢；MSCI 季檢名單、許清流減持報導、11-20 異動、分析師共識、Reddit |
| Playwright | `browser_navigate` | 預檢；LIHKG 搜尋 |
| yfinance | `get_historical_stock_prices` | 預檢；最新股價 |

## 6. Phase 4 Convert2md 與 check_md
無新 PDF，免轉檔（hkexnews download 未印 `CONVERT2MD_SCOPE=`）。

## 7. Skill 自我檢查與修正
- **selfcheck**：0 error → 0 error；WARN：W2 SKILL.md 460 行（> 450），留待後續精簡
- **修正**：`collectStk/SKILL.md` §1、§3.0.1、§3.0.3、§3.1 與 `references/sites_hk_cn.md` §5.6：Bright Data 抓頁工具名由 `scrape_as_markdown` 改為 `web_fetch`（保留舊名註記）（原因：本 session Bright Data MCP 只提供 `mcp__brightdata__web_fetch`，工具清單無 `scrape_as_markdown`；驗證：預檢用 `web_fetch` 抓 example.com 回 `Example Domain`）
- **修正**：`references/sites_hk_cn.md` §5.6 第 1 步：補 2026-11 `S/01044` 也 45 秒逾時、連續失敗可直接跳第 2 步（Firecrawl stealth 本輪一次成功）
- **鏡像**：`selfcheck.py --fix` 已同步 `.agents/skills/collectStk`
- **未解決**：無
