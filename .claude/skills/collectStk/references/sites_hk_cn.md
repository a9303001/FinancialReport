# collectStk 參考：港股 / 中國

> collectStk 站點知識庫（§4）／API SOP（§5）／官網 IR 路徑（§7.3）的「港股 / 中國」部分，只在處理該市場公司時讀。抓取規則（§3）、存檔與過濾（§8）在 `../SKILL.md`。
> 每站一條，子項依序是：**做法**（先照這個做）→ **限制**（會踩的坑）→ **備援**（做法失敗時）。`[yyyy-mm]` = 最後驗證月份；維護規則見 `../SKILL.md` §10。

## §4.3 港股 / 中國

依用途先挑站：財報與公告 → HKEXnews、東方財富公告 API（A 股）；大股東異動 → HKEX 權益披露；新聞 → AAStocks、富途、新浪；輿情 → moomoo（先開）、雪球（§5.6）、股吧（§5.5）、LIHKG。

### 官方來源

- **HKEXnews 披露易** [2026-11]
  - 做法：**港股財報與公告第一站**，有官方 JSON API，一律用 `hkexnews` skill（財報 `download`、任意公告 `search`／`fetch`）；API 細節與經驗庫都在該 skill。
- **HKEX 權益披露** `di.hkex.com.hk` [2026-11]
  - 做法：SSR，`curl` 可讀。入口 `NSSrchCorpList.aspx?sa1=cl&scsd=dd/mm/yyyy&sced=dd/mm/yyyy&sc={5碼}&src=MAIN&lang=EN` → `NSAllFormList.aspx` → 明細 `NSForm2.aspx` / `NSForm3A.aspx?fn=...`。核實「大股東增持」類新聞最準。
  - 交易代碼 3104「Services」：以單位支付酬金，不是自掏腰包買進。
  - 代碼 1203（A+H 股公司的 A 股類別大股東減持，如 01816 廣東恆健）：附代價 CNY 且第 27 欄寫「可交换公司债券进入换股期」時，是可交換債持有人換股，不是二級市場拋售。
  - 代碼 1201「sale」搭代價 3102「Assets other than cash」：要看大股東 Form 2 第 27 欄 Supplementary information（例：春泉管理人以基金單位派實物股息）；新浪／智通自動快訊一律寫成「減持」，不可直接當市場拋售。
- **東方財富公告 API** `np-anotice-stock.eastmoney.com/api/security/ann?sr=-1&page_size=40&page_index=1&ann_type=A&client_source=web&stock_list={A股代碼}` [2026-11]
  - 做法：**A 股公告／季報第一站**（子公司為 A 股時也適用，如 3445 ↔ 688432），JSON，`curl` 可讀；取 `list[].notice_date`、`art_code`、`title`。PDF 實體 `https://pdf.dfcfw.com/pdf/H2_{art_code}_1.pdf`，`curl` 可直接下載、`pdftotext` 0 個 `(cid:`。

### 新聞與報價

- **AAStocks** [2026-11]
  - 做法：列表 `aastocks.com/tc/stocks/analysis/stock-aafn/{代號}/0/hk-stock-news/1` 用 `curl -L` 抓（SSR，約 20 則；`http://` 會 302）；單篇 `.../stock-aafn-con/{代號}/{來源}/{ID}/hk-stock-news` 正文就在 SSR HTML（`og:description` 只有約 50 字，不要只取它）。頁頭附沽空金額與比率。
  - 異動快訊：`aastocks.com/tc/stocks/news/aamm-content/{id}/price-dropped`（`id` 如 `aad2611022327`，前 6 碼為 yyMMdd）不在個股新聞列表內 → 用 `WebSearch`「{公司名} {代號} 急跌 {月日}」找網址，`curl -L` 可取標題與分鐘級時間；約 3 週後頁面只剩框架，只能引用搜尋標題。
  - 限制：`/hk-stock-news/2` 回傳與第 1 頁相同，無法翻頁。
- **富途新聞列表** `futunn.com/hk/stock/{5碼}-HK/news` [2026-11]
  - 做法：`curl` 有 SSR 時解析 `li.news-item` 的 `news-title`、`news-source` 與時間 span（已是香港時間，不換算）。只回約 11KB `<title>Document` JS 外殼時直接改 Playwright：snapshot 存在 `.playwright-mcp/page-*.yml`，用 `grep "link "` 取各則標題、摘要、來源與時間（UTC，+8 小時）。
  - 限制：只列最新 20 則（財報後熱門期約 1~2 天，冷門期約 1 個月），較早期間改看 AAStocks／股吧；很多連結只指向騰訊通用殼頁（無文章 ID）；智通回購/CCASS 快訊偶爾漏日，要與 HKEX 披露交叉核對。
- **富途內文與個股頁** `news.futunn.com/hk/post/*`、`/quote`、`/announcement` [2026-10]
  - 做法：都是 JS 外殼，內文用 Playwright 可取全文（MT Newswires 文章仍需登入）；渲染出的發文時間是 UTC，+8 小時才是香港時間。`/community` 導向登入頁。
- **新浪港股新聞** `stock.finance.sina.com.cn/hkstock/news/{代號}.html` [2026-11]
  - 做法：SSR，`curl`（gb18030 解碼）可讀，含券商研報標題。研報頁 `stock.finance.sina.com.cn/stock/go.php/vReport_Show/kind/search/rptid/{id}/`（SSR，gb18030）正文在 `div.blk_container`、機構/研究員/日期在 `div.creab`。
  - 報價：`curl -H "Referer: https://finance.sina.com.cn" https://hq.sinajs.cn/list=rt_hk{5碼}`（gb18030），逗號分隔依序為英文名、中文名、開、前收、高、低、現價、漲跌、漲跌%、買、賣、成交額、成交量…日期、時間；yfinance 港股最新一日 OHLC 常為空值，用它補。
  - 限制：只列約 30 則（財報後熱門期約 2 天，冷門期約 1 個月）。
- **新浪財經內文** `finance.sina.com.cn`、`t.cj.sina.cn`、`cj.sina.cn` [2026-11]
  - 做法：先 `curl -m 10` 試 1 次；正文在 `id="artibody"` 之後、時間在 `span.date`。可讀的路徑：`/stock/relnews/`、`/stock/aiassist/`（平台 AI 稿）、`/jjxw/`（2026-11 新華財經稿可讀）與研報頁。
  - 限制：`/stock/hkstock/marketalerts/`、`/stock/hkstock/hkstocknews/`、`/stock/aigc/`、`/roll/` 與 `cj.sina.cn/articles/view/*` 常回 curl rc=35（SSL connect error／agent-proxy `ws_closed_mid_exchange`）。
  - 備援（rc=35 時依序）：① `firecrawl_scrape`（basic，`query` 格式，參數見 `../SKILL.md` §3.1），2026-11 對 `cj.sina.cn`／`/roll/`／`/jjxw/` 4/4 成功，可取正文與 `publishedTime` ② 轉載全文：智通「港股異動」稿在富途 `news.futunn.com/hk/post/*`；A+H 股的上證報／證券時報轉載稿常在東方財富股吧單篇（§5.5）③ Exa `web_search_exa`（依 §3.6 標註為索引）④ 都沒有才只引用列表標題。
- **香港經濟日報** `hket.com` [2026-11]
  - 做法：用 `WebSearch` 搭 `allowed_domains: ["hket.com"]` 找網址，再 `firecrawl_scrape`（basic proxy）取標題、作者、發布日期與導言；網址要帶搜尋結果中的完整 slug，只填 `article/{id}` 會全引擎失敗。
  - 限制：後段是會員牆，不必再跑 MCP 鏈；`inews` 回 HTTP 405 真人驗證；`invest.hket.com/article/{id}` 用 `curl` 回 200 但只有約 1.3KB 外殼；搜尋頁 404。

### 輿情

- **moomoo 社區** `moomoo.com/hk/stock/{5碼}-HK/community` [2026-12]
  - 做法：**直接用 Playwright，且要排在富途新聞之前開**，因為兩站同屬 Futu，連續請求會觸發頻率限制。會導向 `/hant/stock/...`；snapshot 內含作者、`yyyy/MM/dd HH:MM` 時間連結與貼文摘要。
  - 過濾：頁面下半部「Moomoo Insights」與熱門文章是平台推薦、與個股無關，要排除；大型權重股（如 00941）討論流多為恒指覆盤專欄、只把個股當成份股標註，要逐篇確認有無個股論點；冷門港股常數月才一則。
  - 備援：`firecrawl_scrape`（basic、`waitFor: 4000`、markdown），2026-12 實測在 Playwright 開過富途新聞頁約 1 分鐘後仍可取得討論流（作者、`MM/dd HH:mm` 或「N小時前」、專欄全文摘要）。被導到 `moomoo.com/403`「Operations too frequent」試 2 次即記 ❌。
  - 無效路徑：Bright Data 回 403「Operations too frequent」或 `Document` 外殼；Apify `rag-web-browser` 回 200 但只有 `Document` 外殼、`apify--web-fetch`（wait 5000）60 秒逾時；剛用 Playwright 開過富途頁後，Playwright 與 `firecrawl_scrape` 曾都被導到 403。
- **雪球** `xueqiu.com/S/{代號}` [2026-12]
  - 做法：照 §5.6（`firecrawl_scrape` stealth 可取討論流）。
  - 無效路徑：Apify `rag-web-browser` 只拿到 WAF JS 外殼；Playwright 回 HTTP 567「请求异常已被安全策略拦截」（對 AI Agent 限制數小時，2026-11 依舊）；Bright Data 個股頁逾時或只回行情框。
- **東方財富股吧** `guba.eastmoney.com` [2026-11]：第一頁是 SSR，但會連續回空殼 → 照 §5.5。
- **LIHKG** [2026-12]
  - 做法：**先用 `firecrawl_scrape`**（basic、`waitFor: 4000`、markdown）抓 `lihkg.com/search?q={關鍵字}&sort=desc_create_time`，可取標題、作者、相對時間（「N 個月前」）與頁數（2026-12-15 實測成功）。
  - 備援：Firecrawl 不可用時才試 Playwright（開搜尋頁後在頁內 `browser_evaluate` 自行 fetch `api_v2/thread/search`，回 `success:1`、`create_time` 為 Unix 秒；`error_code 100`「沒有相關文章」= 記 ⭕），403 試 2 次即記 ❌（收尾見 §3.4）。
  - 限制：2026-12 起 Playwright 開搜尋頁回 Cloudflare「Just a moment...」HTTP 403，頁內 `fetch('/api_v2/thread/search...')` 也 403；`api_v2` 直接打回 `error_code 5`。

### 假時效來源（不採用頁面日期）

- **新聞農場**（如爽報 `yesdaily.com`）[2026-11]：Exa／搜尋常把它排在最前，頁面「发布时间」自動標成抓取當天，內容是多年前的舊公告重貼 → 一律不當新聞；若收錄須註明「假時效，與 {官方來源} 不符」（例：87001「長實 30%→70% 增持管理人」實為舊交易，2026 中報已是長實 100%）。
- **GMT EIGHT 快訊** `gmt8press.com/flash/detail/{id}` [2026-12]：頁面日期顯示的是「開啟當天」（01816 舊稿 `1580893` 索引標 12-23、實開標 12-22，文中股價 3.45 與當日收盤 3.205 不符）→ 用文中股價核對收盤價，對不上就記「假時效」，改找智通原稿。

## §5.4 HKEXnews 官方 JSON API（港股財報/公告）

**已移到 `hkexnews` skill**（`.claude/skills/hkexnews/SKILL.md`）：API 參數、分類代碼、中英文版差異與踩過的坑都只寫在該 skill §3、§8。

- 港股財報：走 collectStk §7.5。
- 任意公告清單：`hkexnews.py search --code {代號} --from {起日}`。
- 單份 PDF：`hkexnews.py fetch --url {search --json 的 url} --dest {路徑} --code {代號}`；網址不可自己組（見該 skill §4.1）。

## §5.5 東方財富股吧（A 股代碼）

- **列表**：`curl -A "<UA>" https://guba.eastmoney.com/list,{A股代碼}.html`，頁內 `var article_list = {...}` 含約 40 筆（`post_id`、`post_title`、`post_publish_time`、點閱/留言數）。港股也有股吧，代碼寫 `hk{5碼}`（如 `list,hk00546.html`），格式相同。
- **單篇**：`https://guba.eastmoney.com/news,{A股代碼},{post_id}.html`，用 `json.JSONDecoder().raw_decode` 解析 `post_article` 之後的 JSON，取 `post_content`。
- **單篇回空殼**（約 2.8KB、無 `post_article`）[2026-10]：帶 `Referer: https://guba.eastmoney.com/list,{代碼}.html`、間隔 4 秒重試 1 次。連抓約 3 篇後常整批回空殼且重試無效，所以每吧單篇最多抓 3~4 篇，雙重上市股兩個吧輪流抓；抓不到全文就只引用列表標題。
- **列表回空殼**（約 2.8KB、無 `article_list`）[2026-11]：H 股吧與 A 股吧都可能發生，而且時好時壞（`hk03606` 曾空殼而 600660 正常，2026-11 `hk03606` 又第 1 次即成功；`003816` 空殼而 `hk01816` 正常），所以雙重上市股兩邊互為備援；純港股（無 A 股）或單一 A 股吧（如 688432）兩次皆空殼時，用 `firecrawl_scrape`（basic proxy）取完整列表表格（閱讀、評論、標題、最後更新）。

## §5.6 雪球

1. **單篇長文** `xueqiu.com/{用戶id}/{貼文id}`：用 Bright Data `web_fetch`（舊名 `scrape_as_markdown`，`text` 格式；可跳過內建工具），第一次常回空白，重試 1 次即可取得全文與「发布于」時間 [2026-12]。個股頁不用 Bright Data，因為 2026-11 對 `S/SZ003816`、`S/01044` 皆 45 秒逾時，2026-12-22 對 `S/SH600660` 回 200 但只有行情框、沒有討論流。
2. **個股頁討論流** `https://xueqiu.com/S/{代號}`（單篇的 Bright Data 失敗或回 `bad_endpoint`（KYC）時也走這步）[2026-12]：
   - 用 `firecrawl_scrape`，`proxy: stealth`、`formats: ["markdown"]`、`waitFor: 5000`（必須帶：不帶時只回行情頁框、沒有討論流），可取作者、相對時間（「N小时前」或 `MM-DD HH:MM`）、單篇網址與摘要。
   - 2026-11 曾用 `formats: ["query"]` directQuote 成功，但 2026-11-30 該格式回空，改用 markdown。Apify 與 Playwright 略過（見 §4.3 雪球條）。
3. **第 1、2 步的工具不可用**（預檢停用或失敗）→ 直接用 Exa `web_search_exa`（query 寫「雪球 {公司名} {代號} 讨论 {年月}」）[2026-11]：
   - 會回傳雪球單篇頁的索引全文，含「发布于 YYYY-MM-DD HH:MM」、回覆數與部分留言（Exa `Published` 欄位標 `Z` 但實為北京時間，以「发布于」為準）。
   - 也常回傳個股的 `/S/{代號}/hots?page=N` 與 `/S/{代號}/time?page=1` 索引頁，列出最近十幾則討論的作者、`MM-DD HH:MM` 與摘要，可用來確認「最新一則是哪天」；索引可能落後數天，查不到新貼文時寫「索引內無新貼文，不能排除漏抓」。
   - 依 §3.6 標註為索引；逐則確認是否屬該公司（留言頁常是其他個股的討論串）。
4. **互為備援**：雙重上市公司的 A 股頁（`SH601318`）與 H 股頁（`02318`）都可以用。
5. **時間要校準** [2026-12]：一律以單篇頁的「发布于 YYYY-MM-DD HH:MM」（北京時間）為準。討論流的時間由 Firecrawl 以 `America/New_York` 渲染：美東夏令（3 月第 2 個週日～11 月第 1 個週日）＋12 小時、冬令＋13 小時 = 北京時間（實測：討論流 `11-02 22:34` = 單篇「发布于 2026-11-03 11:34」）。
6. **只抓討論**，不從雪球抓財報。

## §7.3-HK 港股財報來源

- **港股**：① `hkexnews` skill（collectStk §7.5）② 富途 `{5碼}-HK/announcement` ③ 官網 IR。（新浪 `/hkstock/notice/` 已停更，不列入）
