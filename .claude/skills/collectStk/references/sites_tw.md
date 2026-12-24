# collectStk 參考：台股

> collectStk 站點知識庫（§4）／API SOP（§5）的「台股」部分（輿情、新聞、籌碼），只在處理該市場公司時讀。台股財報（年報／季報／法說簡報）在 mops skill。抓取規則（§3）、存檔與過濾（§8）在 `../SKILL.md`。
> 每站一條，子項依序是：**做法**（先照這個做）→ **限制**（會踩的坑）→ **備援**（做法失敗時）。`[yyyy-mm]` = 最後驗證月份；維護規則見 `../SKILL.md` §10。

## §4.2 台股

依用途先挑站：新聞與重訊 → 鉅亨（§5.1）、MoneyDJ；輿情 → CMoney（§5.2）、PTT、Dcard、Mobile01；籌碼 → HiStock、富聯網；財報 → mops skill。

### 新聞與重訊

- **鉅亨網** [2026-12]
  - 做法：**台股新聞與 MOPS 重訊全文第一站**，有官方關鍵字 API，照 §5.1。
  - 月營收：「營收速報」自動稿的年增率可能錯（2832 2026-10：速報寫 56.04%，MOPS 公告 5.53%；財報狗同源），一律以 `台股公告` 類 MOPS 轉載為準。
  - 索引落後／空窗：關鍵字索引可能落後數月（4417 最新只到 09-14）或中間整段漏收（2881 2026-12-11 查：10-24 ~ 11-25 一則都沒有，漏收 10 月自結重訊 6663979，但單篇頁仍可讀）→ 如果最新日期離今天超過 1 個月，或清單有超過 2 週的空窗，就用 Exa `web_search_exa`／`WebSearch` 查「{公司名} {月份} 自結」等關鍵事件補網址，再抓鉅亨或 MoneyDJ 單篇。
  - 興櫃股：董事會重訊會漏收（2245 11-24 重訊只在 MoneyDJ），一律再查 MoneyDJ。
  - 重新上架：同一公告可能換新 `newsId`、新 `publishAt` 再出現（2245 10 月營收 6650415 於 11-06、6675905 於 11-30）→ 依標題＋內文去重，不當新事件。
  - 備援（API 故障，2026-12-09 所有查詢都回 HTTP 500 `statusCode 1001 未知的錯誤`，各 MCP 同樣 500 或逾時；12-10 恢復）：先用 `q=台積電` 測 1 次確認，故障就不跑 MCP 鏈、改用 MoneyDJ。`api.cnyes.com/media/api/v1/search`（500／4008）與 `www.cnyes.com/search/news`（JS 外殼）不能替代。
- **MoneyDJ** `moneydj.com` [2026-11]
  - 做法：搜尋 `kmdj/search/list.aspx?_QueryType_=NW&_Query_={公司名}`（SSR，含到秒的時間）；單篇 `kmdj/news/newsviewer.aspx?a={GUID}`（SSR），時間取 JSON-LD `datePublished`、正文取 JSON-LD `articleBody`。
  - 搜尋陷阱：少了 `_QueryType_=NW` 會 302 回首頁；關鍵字含連字號（如 `AES-KY`）也會 302，改查 `AES` 或代號；會命中名稱相近的其他公司，要逐則核對。
  - 限制：**只回最新約 20 則、無法翻到舊稿，多加關鍵字（如「富邦金 自結」）結果不變**（2881 2026-12）→ 舊稿用 Exa／`WebSearch` 找單篇網址。
  - 財報公布日：有兩篇 MOPS 轉載：「董事會通過第N季合併財務報告」重訊（累計營收至 EPS、期末總資產／總負債／權益）與「第N季綜合損益表，每股盈餘X元」（含單季、去年同季、本期累計、去年同期累計全表），財報 PDF 抓不到時可當損益表來源。收錄常早於鉅亨關鍵字索引（2026-11 對 2249 鉅亨晚 10 天仍未收錄 Q3 重訊）。
  - 籌碼：每日「投信買賣超排行」「鉅額交易」「上市櫃公司董監質設異動公告」是多家合併表格，在正文搜尋公司名取該列（身份、設質/解質/累積張數、質權人）；每季「櫃買中心：Q{N}上櫃認購/售權證標的」名單的「減少公司」可看出是否因流動性被剔除；「上櫃認購(售)權證彙總表」可看到新發行的個股權證。
- **經濟日報** `money.udn.com` [2026-11]
  - 做法：搜尋頁 `search/result/1001/{關鍵字}` 與單篇 `money/story/{cate}/{id}` 皆 SSR，`curl` 可讀；正文在 `article-body__editor`，時間取 JSON-LD `datePublished`。
  - 限制：-KY 股關鍵字要去掉「-KY」（`AES-KY` 只回舊文，`AES` 才有新文）。備援：`WebSearch` 搭 `site:money.udn.com`。
- **Yahoo 股市** `tw.stock.yahoo.com/quote/{代號}.TW` / `.TWO` [2026-11]
  - 做法：SSR，上市櫃股的 `/news` 可讀，可當新聞備援。**發布時間取各單篇 JSON-LD `datePublished`**，不按位置配對 HTML 內的 `pubtime` 毫秒，因為它和文章 URL 的順序不固定。
  - 限制：月營收自動稿標題固定寫「年增」，負值（如「年增-68.63%」）即年減；興櫃股的 `/news` 會 302 回個股頁，且「成交」可能是造市商報價、總量可能為 0，判斷價格要同時看總量。
- **工商時報** `ctee.com.tw/search?q=`、**旺得富** `wantrich.chinatimes.com/search?q=` [2026-10]：搜尋路徑 404（站方沒有此頁）→ 不跑 MCP 鏈，用 `firecrawl_search` / Bright Data `search_engine` 搭 `site:` 找個別文章。

### 輿情

- **股市爆料同學會** `cmoney.tw/forum/stock/{代號}` [2026-12]
  - 做法：頁面是空殼，**直接打官方 API**，照 §5.2。
  - 限制：大型權值股貼文量大（2881：100 則只涵蓋 7 天，且多為線型／分點自動稿），三個月輿情要靠鉅亨、PTT 補，CMoney 只當最近一週的情緒樣本。
  - 備援（`curl` 無法出站時）[2026-11]：`firecrawl_scrape`（`waitFor: 4000`、`query` 格式，參數見 `../SKILL.md` §3.1）取首屏約 8 則（作者、時間、內文、`forum/article/{id}` 網址），無法翻頁；確切時間取單篇頁 meta `publishedTime`（+08:00）。
- **CMoney Readmo** `cmoney.tw/forum/readmo/{uuid}` [2026-10]：SSR，`curl` 可讀，正文在 Nuxt state `content`，JSON-LD 有 `datePublished`。**屬平台 AI 自動生成文章**，引用時標為 AI 內容，不可當網友輿情。
- **PTT** `ptt.cc/bbs/{板名}/search?q={關鍵字}` [2026-10]：SSR，`curl` 帶 cookie `over18=1` 可讀；列表含標題、`M.{秒}.A.xxx.html` 網址與月/日（不含年份，從網址內 Unix 秒數換算）。冷門股多年無新文是常態；Stock 板查完可再查產業板（如 `Bicycle`）。
- **Dcard** [2026-11]
  - 做法：`firecrawl_search` + `site:dcard.tw {公司名} {代號}` 取索引（含發文日期），單篇用 `firecrawl_scrape`（basic）讀全文；搜尋 API、Apify `rag-web-browser`、Playwright 皆 403 Cloudflare。
  - 備援：Exa `web_search_exa` 或 `WebSearch` 索引確認有無新文，依 §3.6 加註。
- **Mobile01** [2026-11]
  - 做法：`firecrawl_search` + `site:mobile01.com {公司名} {代號}` + `tbs: qdr:m` 找文章（只放兩字公司名會被「胡搞瞎搞」之類字串誤配），再 `firecrawl_scrape` 單篇（含發文時間）；`curl`、Playwright 皆 403（Akamai）。
  - 備援：Apify `rag-web-browser` 用 Google 搜尋模式（`query` 填關鍵字；直接給網址會 403），或 Exa `web_search_exa` 取索引。

### 籌碼、報價與研究

- **財報狗** `statementdog.com/analysis/{代號}/...` [2026-12]
  - 做法：只有 `firecrawl_scrape`（basic proxy）可取得頁面。e-report 穩定，能列出 `doc.twse.com.tw` 原始檔名以核對年度/季別（用法見 `.claude/skills/mops/references/sources.md` §S3）；法說會頁 `/analysis/{代號}/earnings-calls/{id}` 回 200 且含逐字稿摘要（6121 2026-12-14 驗證），可當法說會內容來源。
  - 個股首頁 `/analysis/{代號}` 時好時壞（2026-11 同日一次全引擎失敗、一次 basic + `query` 格式（參數見 `../SKILL.md` §3.1）成功取得市場共識 EPS 與本益比／殖利率），失敗 2 次即記 ❌。
  - 限制：`curl` 回 202 空內容；Apify `rag-web-browser` 回 202 + `x-amzn-waf-action: challenge`（AWS WAF）；Playwright 403；Bright Data 45 秒逾時；亮點／風險內文為會員牆，社群討論抓不到。Firecrawl 沒額度時無替代路徑（Exa 索引的 e-report 版本落後，不可用來判斷是否有新財報）。
- **HiStock** `histock.tw/stock/{代號}` [2026-11]：個股頁 `curl` 可讀，只用來取已發行股數、PE/PB、三大法人、融資券、借券。舊討論區 `/stock/{代號}/討論` 404、`news.aspx` 渲染後仍空白；新聞/重訊區更新時好時壞（對 6781 已同步到當週，其他股曾落後數月），判斷近期公告以 §5.1 鉅亨為準。
- **富聯網** `ww2.money-link.com.tw/RealtimeNews/NewsContent.aspx?SN={id}&PU=0010` [2026-11]：SSR，`curl` 可讀，是興櫃冷門股的籌碼參考（轉載時報資訊《興櫃市場》委買／委賣前 10 名：委買張、委賣張、成交張、股價、漲跌）。用 `firecrawl_search`（`"{公司名}" 興櫃`、`tbs: qdr:m`）找網址；正文是全形空白對齊的表格，去標籤後在公司名附近取該列；發布時間在標題下方（到分鐘）。屬自動排行稿，無分析內容。
- **ToAlpha 法說 memo** `toalpha.tw/memo/{代號}/{yyyy-MM-dd}` [2026-11]：SSR，`curl` 可讀，公開段落有管理層語氣與一句話指引摘要（Q&A 需登入）；列表頁 `toalpha.tw/memo` 有法說隔天漲跌幅。重訊頁 `toalpha.tw/stock/{代號}/material` 對 `curl` 回 Cloudflare「Just a moment」→ 改用 Exa `web_search_exa` 索引（含重訊全文、發言時間與當日漲跌）。
- **TPEx 申請上櫃清單** `tpex.org.tw/openapi/v1/tpex_esb_applicant_companies` [2026-10]：JSON API，`curl` 可讀，含申請日、審議會日、董事會核准日、主辦承銷商；查興櫃股是否申請轉上櫃用這個。
- **yfinance 台股日線**（`{代號}.TW` / `.TWO`）[2026-10]：`Date` 欄是前一天 UTC 16:00 → 加 8 小時（即日期 +1）才是台北交易日。
- **Goodinfo** `goodinfo.tw` [2026-10]：Bright Data 60 秒逾時 → 用 `firecrawl_search` 取索引，備援 Exa `web_search_exa`，依 §3.6 加註。
- **券商承銷公告頁**（嘉實資訊 iframe）[2026-09]：Firecrawl 只拿到 iframe 外殼 → 新股申購/承銷日程改抓 HiStock 公開申購頁（靜態表格）。
- **MOPS／TWSE 電子書／法說會簡報 PDF／官網 IR 財報** [2026-11]：一律用 mops skill（`.claude/skills/mops/SKILL.md`；站點行為在 `.claude/skills/mops/references/sources.md`、路徑成敗在 `learned.json`），本檔不維護。

## §5.1 鉅亨網關鍵字 API（台股新聞 + MOPS 重訊全文）

```bash
# 步驟 1：清單（q 可填公司中文名或代號，中文要 URL-encode；limit 上限 100，可加 page=N）
curl -s -A "<UA>" "https://ess.api.cnyes.com/ess/api/v1/news/keyword?q={公司名或代號}&limit=30"
# 步驟 2：單篇全文（SSR）
curl -s -A "<UA>" "https://news.cnyes.com/news/id/{newsId}"
```

- 公司名、代號、常用簡稱（如 `AES-KY` 與 `AES`）各查一次，用 `newsId` 去重 [2026-11]，因為：
  - 代號常命中盤後速報，公司名常命中重訊；代號索引可能落後數週，不可只查代號。
  - 純數字代號會命中內文含該數字的無關文章（如「鏈文」加密貨幣稿），依 `category` 與標題逐則排除。
  - KY 股可能沒有中文名，不可拿相似名稱查詢（6781 AES-KY ≠ 4931 新盛力）。
- `items` 欄位：`newsId`、`title`、`summary`、`publishAt`（秒級 timestamp，直接使用、不除以 1000）、`category[].name`（`台股公告` = MOPS 重訊轉載）。
- 用中文名查時 `title` / `summary` 會被包上 `<mark>`，寫檔前用 regex 移除 `</?mark>`。
- 全文取頁面 JSON-LD 的 `"articleBody"`（純文字）。引用網址：`https://news.cnyes.com/news/id/{newsId}`。
- `api.cnyes.com/media/api/v1/newspage/{newsId}` 已失效，一律用上面的 `news.cnyes.com` 單篇頁。查不到時改用較短的簡稱或代號。
- 超出三個月的項目不必抓全文。

## §5.2 股市爆料同學會（CMoney）官方 API

```bash
# 步驟 1：訪客 token（免登入，access_token 效期約 24 小時）
curl -s -X POST "https://www.cmoney.tw/api/identity/token" \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "grant_type=guest&client_id=cmstockcommunity-web"
# 步驟 2：貼文列表（X-Version: 3.0）
curl -s "https://www.cmoney.tw/api/mach/api/Article/Stocks/{代號}/AllLatest?fetchCount=20" \
  -H "Authorization: Bearer {access_token}" -H "X-Version: 3.0"
# 步驟 3：留言（X-Version: 2.0，參數是 fetch/offset）
curl -s "https://www.cmoney.tw/api/mach/api/Article/{文章id}/Comments?fetch=50&offset=0" \
  -H "Authorization: Bearer {access_token}" -H "X-Version: 2.0"
```

- 回傳 `{articles, hasNext, nextCursor}`；分頁只能用 `&cursor={nextCursor}`（`skipCount`/`offset` 無效，會一直回同一頁），並用 `id` 去重。
- 型別段：`AllLatest`（抓輿情用）、`AllHottest`、`news`。美股端點 `.../Article/USStocks/{代號}/{型別}`（未逐一驗證）。
- 欄位：`id`、`content.text`、`createTime`（毫秒，要除以 1000）、`commentCount`、`emojiCount`。原文網址：`https://www.cmoney.tw/forum/article/{id}`。
- 只對 `commentCount > 0` 的文章抓留言。

| 症狀 | 修法 |
| :--- | :--- |
| 回 HTML 而不是 JSON | base 必須是 `www.cmoney.tw/api/mach/api/...` |
| 400 `UnsupportedApiVersion` | 補 `X-Version`（列表 3.0、留言 2.0） |
| 401 | 缺 Bearer 或 token 過期 → 重拿 token |
| 400 `不支援的類型` | 型別段拼錯 |
| 每頁內容都一樣 | 改用 `cursor` 分頁 |

## §7.3-TW 台股財報來源與官網 IR

- **已移到 mops skill**：財報來源順序、TWSE 電子書操作、各公司官網 IR 路徑見 `.claude/skills/mops/references/sources.md`（§S1～S4），公司專屬經驗用 `mops.py lessons --code {代號}` 查。新發現的台股財報來源寫到那裡，不寫回本檔（collectStk §10.4）。
