# collectStk 參考：美股 / 英文圈通用 / 印尼

> collectStk 站點知識庫（§4）／API SOP（§5）／官網 IR 備援（§7.3）的「美股 / 英文圈通用 / 印尼 ADR」部分，只在處理該市場公司時讀。SEC EDGAR 在 `edgar` skill。抓取規則（§3）、存檔與過濾（§8）在 `../SKILL.md`。
> 每站一條，子項依序是：**做法**（先照這個做）→ **限制**（會踩的坑）→ **備援**（做法失敗時）。`[yyyy-mm]` = 最後驗證月份；維護規則見 `../SKILL.md` §10。

## §4.1 通用 / 英文圈

### 輿情

- **Reddit** [2026-11]
  - 做法：**跳過 §3.1，直接用 Apify Reddit Actor（§5.3）**，因為內建工具回 400、Firecrawl 不支援、Playwright 與 `search.json` 回 403。
  - 備援：Apify 停用時用 Bright Data `search_engine`；兩者都停用時用 Exa `web_search_exa` 取索引並依 §3.6 註明。`WebSearch` 搭 `allowed_domains: ["reddit.com"]` 實測回 400「not accessible to our user agent」，不要用。
- **X (Twitter)** [2026-11]
  - 做法：日股先用 Yahoo 株つぶやき（§4.4）。其他用 `firecrawl_search`，query 內寫 `site:x.com`（`includeDomains` 參數會回 0 筆）找貼文，重要的再 `firecrawl_scrape` 單篇 `x.com/{帳號}/status/{id}`，2026-11 起經 Firecrawl x-com provider 回傳全文、`created_at` 與讚數（約 5 credits）。
  - 還原時間：索引沒有時間時，用網址的 status ID 算 `(id >> 22) + 1288834974657` 毫秒（UTC）。
  - 限制：未登入即封鎖，Playwright 會被導到登入頁。
  - 備援：Firecrawl 沒額度時用 `WebSearch` 搭 `allowed_domains: ["x.com", "twitter.com"]` 取索引。
- **Seeking Alpha** [2026-10]
  - 做法：`firecrawl_search` + `site:seekingalpha.com` + `tbs: qdr:m` 找文章，再用 Bright Data `web_fetch`（舊名 `scrape_as_markdown`）取標題/日期/摘要（第一次常空白，重試 1 次）。
  - 備援：搜尋改用 `WebSearch` 搭 `allowed_domains: ["seekingalpha.com"]`（可排除仿冒 SA 的垃圾頁；不加 domain 限制會混入被入侵的 `.gov.my`、`.ca.gov`、`.edu.tw`，一律排除）。讀文章改用 Apify `apify/rag-web-browser`（`query` 填文章網址），回 200，`markdown` 含發布時間、作者、Summary 與 Quick Insights。
  - 無效路徑：`firecrawl_scrape` 全引擎失敗；`WebFetch` 回 403；Bright Data `search_engine` 選 `bing` 會回原始 HTML、無法解析，所以不選 `bing`。

### 新聞與公告

- **Reuters** `reuters.com` [2026-10]
  - 做法：`firecrawl_scrape`（basic proxy）可抓公司頁與文章頁全文。
  - 限制：內建 `WebSearch` 被擋（`allowed_domains` 含 reuters.com 會直接回 400）。
  - 備援：Exa `web_search_exa` 找轉載頁（`tradingview.com/news/reuters.com,...`、`marketscreener.com`），可取標題與時間，正文多半沒有。
- **Bloomberg**：是付費牆，不是封鎖；取摘要即可，報告註明「付費牆」。
- **American City Business Journals** `bizjournals.com`（如 Washington Business Journal）[2026-12]
  - 做法：`firecrawl_scrape` 回 200 但正文在付費牆後，取 metadata（`publish-date`、`description`、`ta:card-*` 社群摘要）當摘要並註明付費牆；`WebFetch` 回「unable to fetch」。
  - 備援：正文改用 Exa `web_search_exa` 找同事件的地方電視台／校園報（FOX 5 DC、WJLA、GW Hatchet 可回全文）。
- **Yahoo Finance（美股新聞）** [2026-10]
  - 做法：`WebFetch` 抓 `finance.yahoo.com/quote/{代號}/news/`（約 12 則標題），單篇文章頁也可讀。
  - 限制：yfinance `get_yahoo_finance_news` 各市場都回「No news found」或誤配同名人物，不用。
- **MSCI 新聞稿** [2026-10]
  - 做法：抓 `msci.com/downloads/documents/press-releases/media-room/*.pdf`，`curl` + `pdftotext` 可讀全文；PDF 網址用 `WebSearch` 找。`ir.msci.com` 回 Akamai Access Denied。
- **工廠所在地地方媒體** [2026-12]：火災、勞資、訴訟常只在這裡出現，中文媒體、HKEX、SEC 8-K 不一定揭露。
  - 哪些媒體：中資美國廠如福耀 FGA → Dayton Daily News `daytondailynews.com`、WHIO `whio.com`；美股公司加拿大廠如 CF Courtright → Sarnia Observer `theobserver.ca`、CTV London、CBC Windsor、Sarnia News Today；總部在波多黎各的 EVTC → El Nuevo Día `elnuevodia.com`、News is my Business `newsismybusiness.com`（CFO 書面回覆、債務條款細節常只在這裡）、Revista Seguros。
  - 先得知事件：`firecrawl_search` + `site:x.com {公司英文名}` 找地方媒體 X 貼文，或從 Reddit 地方版（如 r/Sarnia_Ontario，§5.3 Actor 全站搜尋會帶出）。
  - 再取全文：Exa `web_search_exa`（query 寫「{公司名} {廠區地名} plant fire {月份年份}」）一次取多家媒體全文與時間；波多黎各媒體用「Evertec news {月份年份} Puerto Rico ATH Popular」。
  - 直接讀原文：都是 SSR，`curl -L` 可讀。Dayton Daily News（TNCMS）正文在 `<p>`、時間取 JSON-LD `datePublished`；WHIO（Arc）正文在 JSON `"content":"..."` 欄位。

### 評級與搜尋工具

- **美股分析師評級** [2026-11]
  - 做法：先用 yfinance `get_recommendations`（`upgrades_downgrades`），可列出券商、評等、目標價與時間；小型股常回空陣列，2026-11 對 CF、EVTC 回錯誤 `'GradeDate'` → 走備援。
  - 備援 1：`firecrawl_search`（query 寫 `site:x.com ${代號} {公司名}` 之類個股查詢），回應 `answer` 欄會附 Benzinga news/search 結構化結果：券商、評等、目標價異動標題與 UTC 時間。
  - 備援 2：Exa `web_search_exa`（query 寫「{公司名} {代號} stock news {月份年份}」），會回 MarketBeat 共識稿、`ad-hoc-news.de` 目標價異動稿、TipRanks blurbs（含其他券商同週評等）全文（皆為自動稿，引用時註明），以及 Yahoo `research/stock-forecast/{代號}/` 的 Argus 評等／目標價異動列表與 `finabase.io/symbol/{代號}/analysts` 共識 EPS／營收預估（本季、下季、本年、明年）。
  - 評級細節（理由、EBITDA 預估）：用 `WebSearch` 找 `goldesel.de` 德文轉述單篇，`WebFetch` 可讀（頁面自註為 AI 輔助撰寫）；Yahoo `research/reports/ARGUS_*_{毫秒時間戳}` 頁可見 Argus 目標價標題，網址內時間戳即報告日。
- **`firecrawl_search` 本身** [2026-10]：一個 query 放多個 `site:` 用 OR 連接會回 0 筆 → 一次只放一個 `site:`，分開查。

## §4.5 印尼（美股 ADR 的母股，如 TLK ↔ IDX `TLKM`）

- **新聞** CNBC Indonesia `cnbcindonesia.com`、Katadata `katadata.co.id`、Selular.ID `selular.id`、periskop.id `periskop.id` [2026-10]
  - 做法：用 `WebSearch`（印尼文關鍵字，如「saham {代號} anjlok」）找網址再 `curl` 單篇（SSR，JSON-LD 有 `datePublished`）。
  - 特色：Katadata 是 IDX 公告與券商觀點的主力轉述來源；periskop.id 常逐條轉述公司對 BEI 異常波動詢問的回覆（keterbukaan informasi）。
- **Stockbit** `stockbit.com/symbol/{代號}`、`stockbit.com/post/{id}` [2026-10]
  - 做法：頁面是 JS 載入 → 用 Exa `web_search_exa`（query 寫「Stockbit stream {代號} diskusi saham {月份年份}」）取單篇全文與時間，依 §3.6 標註為索引；研究摘要 `snips.stockbit.com` 也在索引內。Stockbit 自標「Potential Junk」的貼文排除。
- **Reddit 印尼版** [2026-10]：`r/finansial` 搜尋多為無關貼文，Apify 每次約 0.1 美元上限即中止 → 個股討論以 Stockbit 為主，Reddit 只取大盤情緒。

## §5.3 Reddit（Apify Actor `harshmaur/reddit-scraper`）

```json
{
  "actor": "harshmaur/reddit-scraper",
  "input": {
    "searchTerms": ["\"{公司英文全名}\"", "{代號} stock {產業詞}"],
    "searchPosts": true,
    "searchComments": false,
    "searchCommunities": false,
    "searchSort": "new",
    "searchTime": "month",
    "maxPostsCount": 10,
    "maxItems": 15
  },
  "waitSecs": 45,
  "callOptions": { "maxTotalChargeUsd": 0.1 }
}
```

- **費用上限**：`callOptions.maxTotalChargeUsd` 必填，低於 0.04 會報 `less than the allowed minimum`。
- **關鍵字**：用公司專屬詞，避開泛用詞（如單獨的 `stock` 會抓到卡車避震、商品補貨）。短代號（如 `UHS`）常誤配（`University Health Services` 等），公司全名要加引號精確比對，逐則核對是否真與該公司相關。
- **版面**：要限定時用 `withinCommunity`（依序試 `wallstreetbets`、`stocks`、`investing` 或產業版）；不限定時是全站搜尋。
- **取結果**：`get-dataset-items`（`fields: "title,communityName,postUrl,createdAt,authorName,upVotes,commentsCount"`，需要內文再取 `body`）。
- **排除**：`AutoModerator` 制式文、純表情回覆、標題與內文都沒提到該公司的貼文；r/TickerWorth、r/EverHint 等是平台自動生成文，要標明。大型雇主（如 UHS）用公司全名搜尋會被 r/jobboardsearch 徵才機器人貼文洗版（2026-12 實測 15 筆有 10 筆），一律排除 [2026-12]。
- **無實質討論時**：用 Exa 查 `adanos.com/stocks/{代號}`、`chartexchange.com/symbol/nyse-{代號}/trends/reddit/` 取 Reddit 提及數與情緒統計佐證 ⭕。
- **為什麼用這個 Actor** [2026-11]：原用的 `trudax/reddit-scraper-lite` 自 2026-11 起約 1.6 秒即 FAILED（exitCode 4，run log：「Actor is under maintainence. Runs are currently disabled.」）；本 Actor 約 20 秒完成、約 0.003 CU。看失敗原因用 `ReadMcpResourceTool` 讀 `https://api.apify.com/v2/actor-runs/{runId}/log`。
- **Actor 下架時**：用 Apify `search-actors`（keywords `Reddit posts`）挑月用量高、有評分的替代品。

## §7.3-US 美股財報來源與官網 IR

- **SEC EDGAR 一律走 `edgar` skill**（collectStk §7.6）：10-K／10-Q、ADR 的 20-F／40-F／6-K 選件、命名、轉檔、驗證與 SEC 端行為、公司特例都記在 `.claude/skills/edgar/SKILL.md` 與 `.claude/skills/edgar/references/lessons.md`，本檔不再重寫。
- edgar 被 SEC 擋或公司不在 SEC（unsponsored ADR，如 HEGIY）時的備援：② 官網 IR（Investor Relations → SEC Filings／Quarterly Results，PDF 存公司資料夾後跑 `Convert2md`）③ 財報狗 `statementdog.com/analysis/{代號}/e-report` ④ 富途 `futunn.com/hk/stock/{代號}-US/announcement`。
