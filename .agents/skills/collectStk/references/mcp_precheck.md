# collectStk 參考：MCP 預檢（§3.0）

> **何時讀**：Phase 0 開工前，每次必讀。多家公司同日執行時由主代理人探測；子代理人直接用主代理人給的可用工具表，有工具停用時只讀 §3.0.2 與 §3.0.4。其他章節在 `../SKILL.md`。

MCP 分兩類，故障原因與修法不同：

| 類型 | 成員 | 設定位置 | 常見故障 |
| :--- | :--- | :--- | :--- |
| 本機 MCP | Playwright、yfinance、sec-edgar-mcp（只查 XBRL／8-K）、pymupdf4llm-mcp（`convert_pdf_to_markdown`） | repo `.mcp.json`（與 `.claude/mcp_config.json` 同內容），session 啟動時在本機起程序 | 啟動失敗、逾時 |
| claude.ai 連接器 | Firecrawl、Bright Data、Apify、Exa | 使用者 claude.ai 帳號的 Connectors 設定，每個工具各自有權限 | 跳出核准卡片／`MCP tool call requires approval`、需重新登入、額度用盡 |

## §3.0.1 怎麼測

測「真正要用的抓取工具」，不測統計或目錄類工具，因為連接器權限逐工具設定：`session_stats`、`search-actors` 能用，不代表 `web_fetch`、`apify--web-fetch` 能用。

在同一則回應內平行送出（目標都用 `https://example.com`，花費最低）：

| MCP | 探測呼叫 | 成功判準 |
| :--- | :--- | :--- |
| Firecrawl | `firecrawl_scrape`（url `https://example.com`、`formats: ["markdown"]`、`objective` 必填） | 回傳含 `documentation examples`，或 `metadata.title` 為 `Example Domain` |
| Bright Data | `web_fetch`（只填 url） | 回傳 `title` 為 `Example Domain` |
| Apify | `apify--web-fetch`（`GET /`，query `url=https://example.com`）；沒有此工具就用 `call-actor` 跑 `apify/rag-web-browser` | 同上 |
| Exa | `web_search_exa`（`numResults: 1`、`objective` 必填，查該公司名） | 有結果 |
| Playwright | `browser_navigate` 到 `https://example.com` | 頁面標題 `Example Domain` |
| yfinance | `get_historical_stock_prices`（該公司代碼、`period: 5d`） | 有資料（順便取最新價） |

- yfinance 探測成功只代表股價、股利、財報三表可用；`get_stock_info` 與 `get_recommendations` 時好時壞，要用時各試 1 次 [2026-12]。
- 如果 `get_stock_info` 只回 `{"trailingPegRatio": null}`、`get_recommendations` 報 `'GradeDate'`，是 Yahoo 擋這類查詢（401 Invalid Crumb），不是該公司沒資料。
  - 不重試；PE 等用股價與財報自己算，評等改用搜尋。

## §3.0.2 怎麼判讀（帳號級錯誤 → 該 MCP 本輪全程停用）

| 回應 | 意義 | 本輪處置 |
| :--- | :--- | :--- |
| 成功 | 可用 | 列入可用工具表 |
| 跳出核准卡片（互動式 session） | 該工具在 claude.ai 被設成「需要核准」 | 使用者按允許就繼續用；報告仍照 §3.0.3 提醒改成一律允許，否則排程執行會失敗 |
| `MCP tool call requires approval`（排程／無人值守） | 同上，但沒有人能按核准 | 停用該 MCP，也不換同連接器的其他抓取工具重試（通常整組一起被擋）；照 §3.0.4 走替代路徑 |
| `needs you to sign in again`、`Customer is not active`、401 | 連接器授權過期或帳號停用 | 停用，報告請使用者重新登入／檢查帳號 |
| Firecrawl `HTTP 402`、`Insufficient credits` | 額度用盡 | 停用 Firecrawl |
| Apify `Monthly usage hard limit exceeded` | 月額度用盡 | 停用所有 Actor |
| Bright Data `Residential Failed (bad_endpoint)` | 帳號未完成 KYC | 只停用需要 residential 的站（雪球單篇，改走 `references/sites_hk_cn.md` §5.6 第 2 步），其他照用 |
| Bright Data `502 origin_bad_gateway` | 閘道暫時故障，不算帳號級 | 照 §3.1 試 2 次即換，不空等 `retry_after` |
| Bright Data 預檢 `Page timed out ... did not load within 45 s`（連 `example.com` 也逾時） | 暫時性逾時，不是帳號級（2026-12-05 預檢逾時後，同輪仍成功抓到雪球單篇） | 列為「可用（預檢逾時）」，本輪照用；個別站點再失敗才照 §3.1 換工具 [2026-12] |
| 雲端代理回 `connect_rejected`（`curl` rc=56，host 未放行） | 環境網路政策擋直連，不是網站封鎖 | 本輪該 host 改走 MCP；新聞與公告頁用 `firecrawl_scrape` 只取正文（參數見 §3.1）；財報 PDF 無法落地時，報告列檔名與網址供下次補抓 |

預檢結果寫成一行並寫進報告 §5，例：`可用：Firecrawl、Bright Data、Exa、Playwright、yfinance、curl｜停用：Apify（Monthly usage hard limit exceeded）`。

## §3.0.3 「需要核准」的根因與修法（寫進報告給使用者；AI 不處理）

- **根因**：claude.ai 連接器的工具權限設成「需要核准（Needs approval）」時，claude.ai 會把 `always_ask` 政策推給 session，這一層高於 repo 設定：
  - `.claude/settings.json` 的 `permissions.allow`（已含 `mcp__brightdata__*`、`mcp__firecrawl-mcp__*` 等）與 `PermissionRequest` 自動允許 hook 都管不到。
  - `defaultMode: bypassPermissions` 寫在 repo 裡也沒用，因為 Claude Code 只認使用者層級的設定，雲端 session 則一律忽略。
  - 所以 repo 設定維持現狀，修法只在使用者帳號端。
- **修法（使用者做一次，之後所有雲端與排程執行都生效）**：
  1. 開 `https://claude.ai/customize/connectors` → 點 **Firecrawl** → 工具權限（Tool permissions）設為「一律允許（Always allow）」；**Bright Data**、**Apify**、**Exa** 同樣處理。
  2. 可整個連接器設一律允許；最少要開：Firecrawl `firecrawl_scrape`、`firecrawl_search`；Bright Data `web_fetch`、`search_engine`；Apify `apify--web-fetch`、`call-actor`、`get-dataset-items`；Exa `web_search_exa`。
  3. 選項是灰色 = 組織管理員鎖住，要請管理員開。
- **需重新登入**：同一頁面點該連接器重新連線。**額度**：到該服務後台加值或等下個計費週期。

## §3.0.4 連接器被停用時的替代路徑

| 停用 | 改走 |
| :--- | :--- |
| 只有 Firecrawl | 鏈上改 Bright Data → Apify `rag-web-browser` → Playwright；`site:` 索引改 Bright Data `search_engine` 或 `WebSearch` |
| Firecrawl＋Bright Data＋Apify 全停 | 照下面 5 步 |
| Exa 也停 | 索引只剩 `WebSearch`；雪球記 ❌ 並寫明原因 |

三個都停時：

1. §4、§5 的免 MCP 捷徑（官方 API、SSR 頁、`curl`）照常是第一站，不受影響：港股 HKEX／AAStocks／新浪／股吧、台股鉅亨／CMoney、日股株探／Yahoo JP。
2. JS 頁改 Playwright（富途新聞、moomoo 已驗證；LIHKG 自 2026-12 起 Playwright 也回 403，見 `references/sites_hk_cn.md` §4.3）。
3. Playwright 也被擋的站（雪球 567、X 登入牆、Dcard、Mobile01、Seeking Alpha）改 Exa `web_search_exa` 取索引，依 §3.6 標註。
4. `site:` 搜尋改 `WebSearch`（`allowed_domains`）。
5. Reddit 改 Exa `web_search_exa` 取索引，因為 `WebSearch` 對 reddit.com 回 400。
