# collectStk 參考：日股（含 J-REIT）

> collectStk 站點知識庫（§4）／API SOP（§5）／官網 IR 路徑（§7.3）的「日股（含 J-REIT）」部分，只在處理該市場公司時讀。抓取規則（§3）、存檔與過濾（§8）在 `../SKILL.md`。
> 每站一條，子項依序是：**做法**（先照這個做）→ **限制**（會踩的坑）→ **備援**（做法失敗時）。`[yyyy-mm]` = 最後驗證月份；維護規則見 `../SKILL.md` §10。

## §4.4 日股

依用途先挑站：財報 → EDINET、株探；新聞 → Yahoo JP ニュース、株探、日経、東洋経済；輿情 → Yahoo 掲示板、株つぶやき、5ch、note；J-REIT → JAPAN-REIT.COM、5ch「J-REIT総合」。

### 財報與開示

- **EDINET API v2** `api.edinet-fsa.go.jp/api/v2` [2026-11]
  - 做法：**日股年報／半期報第一站**，一律用 `edinet` skill 的 `edinet.py`（申報窗口掃描、全域節流與退避、檔頭內容去重、`verify`、`selftest`），流程見 `../SKILL.md` §7.4。
  - 限制：要 key（雲端以網路密鑰注入 header `Ocp-Apim-Subscription-Key`）；限流時 HTTP 200 但 JSON 內是 `StatusCode 429`；2024/4 起沒有第 1、3 四半期報告書 → Q1/Q3 用株探決算短信補。
  - 轉檔：EDINET 的 PDF（Producer = EDINET）經 `convert_pdf_to_markdown` 實測 0 個 `(cid:`（4979 半期報 25 頁、9435 半期報）。
- **株探** `kabutan.jp` [2026-11]
  - 做法：**日股決算短信（速報）最快路徑**，`curl` 可讀。`/stock/news?code={代碼}&nmode=3` 只列開示，可直接找到決算短信（含英文版）。
  - PDF：列表連結是包裝頁 `kabutan.jp/disclosures/pdf/{yyyymmdd}/{id}/`（HTML），要從該頁取出實體網址 `tdnet-pdf.kabutan.jp/{yyyymmdd}/{id}.pdf`。有価証券報告書／半期報告書的詳細版改走 EDINET。
  - 個股頁：有 PER／PBR／利回り／信用倍率（每週信用餘額明細頁不可用）；日線 `/stock/kabuka?code={代碼}` 是 SSR 表格（日期、始高安終、前日比、出来高），加 `&ashi=shin` 會回 405。
  - 新聞翻頁：第 1 頁約 1 個月，加 `&page=2`、`&page=3` 往前；大量保有報告多的公司（如 9435）與大型股決算日（如 7203，含大量市況與技術面列名稿）每頁只涵蓋數天～1 週。
  - 限制：列表 `<time>` 有時只顯示收盤時間 15:30，真實發布時間看內文開頭「yyyy年mm月dd日HH時MM分」；列表偶爾混入申報人不是該公司的報告（如 9435 頁出現 TYK／大同特鋼的申報），要核對申報人。
- **E-IR 代管的官網 IR 頁**（如小糸 `koito.co.jp/english/ir/info/earningsreport/`）[2026-10]
  - 做法：PDF 連結由 `eir-parts` JS 注入，`curl` 看不到 → 用 Playwright `browser_evaluate` 列出連結；PDF 實體在 `ssl4.eir-parts.net/doc/{代碼}/{tdnet|yuho_pdf|…}/{id}/00.pdf`，`curl` 可直接下載（`yuho_pdf` = 有価証券報告書全文）。

### 新聞與研究

- **Yahoo JP ニュース** `finance.yahoo.co.jp/quote/{代碼}.T/news` [2026-12]
  - 做法：SSR，`curl` 可讀，列表有標題、來源（ウエルスアドバイザー、FISCO、トレーダーズ・ウェブ、株探）與日期。`href` 是相對路徑 `/news/detail/{id}`，要補 `https://finance.yahoo.co.jp`；單篇時間取 JSON-LD `datePublished`。TOPIX 見直し、FISCO 銘柄コメント等常只在這裡出現。
  - 限制：列表多為技術面列名（雲抜け、MACD），要逐則核對；4 碼代號會被內文金額誤配（如「1万2971円」混進 2971 列表），標題與內文沒有社名就排除。
  - J-REIT：株探「【ＲＥＩＴ高配当利回り】ランキング」（每週六 09:40）與「注目が高まる【REIT】高利回りベスト30」（每週二 19:00）列出名次、利回り、收盤，可當同業殖利率的時間序列（2989 實測 11/25～12/18 共 8 篇）。
- **日経** `nikkei.com/nkd/company/news/?scode={代碼}&ba=1` [2026-10]
  - 做法：SSR，`curl` 可讀，日期在 `m-listItem_time`；單篇取 `datePublished` 與導言段。付費文章有標記，付費牆不必跑 MCP 鏈。
- **東洋経済オンライン** `toyokeizai.net/articles/-/{id}` [2026-11]
  - 做法：用全文搜尋 `toyokeizai.net/list/search?fulltext={關鍵字}` 找文章（SSR；關鍵字先做 UTF-8 percent-encoding，直接放日文回 400 [2026-12]）；單篇要 `curl -L`（會 302 到 `?display=b`，不加 `-L` 只拿到約 116 bytes 轉址頁），取公開段落與 `datePublished`。
  - 限制：後段付費，不必跑 MCP 鏈；`/search/?q=` 404；四季報 `shikiho.toyokeizai.net` 是 JS 外殼＋付費。
- **株予報** `kabuyoho.jp/sp/reportTarget?bcode={代碼}` [2026-12]
  - 做法：**直接用 Bright Data `web_fetch`（`format: text`）**，因為 `curl` 回 403（919 bytes）、`firecrawl_scrape` 全引擎失敗。
  - 內容：頁頭「次回発表予定 第N四半期決算：yyyy/mm 上/中/下旬」可查下次決算時點；另有アナリスト目標株価平均、人數與 PBR/PER 理論株価（含下値目途）。J-REIT 各欄皆為「--」，不必查。
- **Shared Research** `sharedresearch.jp/ja/companies/{代碼}` [2026-10]
  - 做法：小型股常是唯一的第三方研究覆蓋；J-REIT 回 404（沒有覆蓋），不必查。
- **JAPAN-REIT.COM** `japan-reit.com/meigara/{代碼}/` [2026-11]
  - 做法：**直接用 Apify `apify/rag-web-browser`**（`query` 填網址、`maxResults: 1`，約 10 秒、200）；偶回「MCP server connection lost」屬暫時性，重試 1 次即可。
  - 內容：價格、時價總額、利回り、排名（含 NOI 利回り）、業績預測、銘柄ニュース與開示清單；`/news/` 404，改用 `/topic/` 或 `/release/`。
  - 限制：`curl` 與 `firecrawl_scrape` 回 SSL 憑證鏈錯誤（站方問題；TLS 驗證保持開啟，改走上面的做法）；`WebFetch` 503、Bright Data 45 秒逾時、Apify `apify--web-fetch` 回源站 502。

### 輿情

- **Yahoo!ファイナンス 株つぶやき** `finance.yahoo.co.jp/quote/{代碼}.T/post` [2026-11]
  - 做法：**日股抓 X 貼文的最佳路徑**，SSR，`curl` 可讀，單頁約 8~16 則真實 X 貼文，保留 `x.com/{帳號}/status/{id}` 與到分鐘的時間。用 regex `https://x\.com/[A-Za-z0-9_]+/status/[0-9]+` 配對文字。
  - 配對陷阱：**HTML 中每個時間連結（`_cl_link:time`）後面接的是下一則貼文的作者與內文** → 作者以該段結尾的 `@帳號` 為準，時間用該帳號貼文網址的 status ID 還原（§4.1 X 條的公式），不沿用相鄰的時間標籤；換算結果與頁面日期差很大（如兩年前）時，該則不列入。
  - 限制：J-REIT 沒有此頁（404，不是封鎖）→ 改用 `firecrawl_search` + `site:x.com`；社名是一般名詞的公司（如「光通信」）會混入大量無關貼文與假消息，要逐則核對。
  - 垃圾帳號：「爆上げ／ストップ高／四季報上修」導流帳號（附 `kubu.luhu.jp`、`naturori.com` 等短網址）一律排除；其「自社株買い／増配／優待拡充」說法要對照株探開示清單。
- **Yahoo JP 掲示板** `finance.yahoo.co.jp/quote/{代碼}.T/forum` [2026-12]
  - 做法：SSR，`curl` 通常可讀，一次約 50~80 則，每則有 `/forum/{No}` 網址與分鐘級時間（2026-11 起為新版，無 `__PRELOADED_STATE__`）。去標籤後用直線符號串接各欄，再用 regex `\|(\d{4}/\d+/\d+ \d+:\d+)\|No\.\|(\d+)\|(.*?)\|返信\|` 切出每則。
  - 解析陷阱：2026-12 起順序是「時間 → No. → 正文」，舊寫法 `No.→時間→報告` 會 0 筆；編號可能是 4 碼（如 4979 為 No.77xx），寫死 `\d{5}` 也會 0 筆；正文到 `|返信|` 為止；被刪的編號會跳號。
  - 限制：`?page=N` 不會翻頁；熱門大型股只涵蓋約 11 小時、冷門股可涵蓋數月 → 報告註明涵蓋區間，用 5ch／株つぶやき 補足。
  - 備援：雲端 IP 偶爾被擋（約 4.8KB 錯誤頁「ご覧になろうとしているページは現在表示できません」，2026-11-27 同日先成功後失敗），此時 `firecrawl_scrape` 也回 500 → **改用 Bright Data `web_fetch`（`format: text`）**。
- **みんかぶ** `minkabu.jp/stock/{代碼}` [2026-12]
  - 做法：用 `firecrawl_scrape`；`query` 格式（參數見 `../SKILL.md` §3.1）可直接取「目標株価／株価診断／個人予想／アナリスト」一行摘要。目標株価／株価診断常與掲示板情緒相反，可當空方對照。
  - 限制：`curl` 405、Apify `rag-web-browser` 405「Human Verification」（AWS WAF）、Playwright 403；J-REIT 顯示「対象外」不可用。
  - 備援：Apify `apify/web-fetch`（2026-11 實測曾 60 秒逾時）。
- **5ch** `find.5ch.io`（`find.5ch.net` 已 301 到這裡）[2026-12]
  - 做法：`curl -L "https://find.5ch.io/search?q={公司名}"`，公司名先做 UTF-8 percent-encoding（直接放日文回 400）；結果連結是協定相對網址（`//xxx.5ch.io/test/read.cgi/...`），要補 `https:`；討論串內文是 Shift_JIS，用 `decode('cp932')`。
  - 限制：短社名常撞名（如「エスコン」= Ace Combat／エスコンフィールド），要逐串核對；ニュース速報+／嫌儲 的串標題常誇大，要比對 1 樓轉貼的原始新聞。
  - J-REIT：用全名多半 0 筆，討論集中在株式板「J-REIT総合」串（搜「{短名} REIT」或「{代碼} リート」），再 grep 社名／代號。
- **note** `note.com` [2026-10]
  - 做法：`firecrawl_scrape` 抓 `note.com/search?q=…&context=note&mode=search&sort=new`（`waitFor: 3000`）；單篇 `curl` 可讀，時間取 JSON-LD `datePublished`；付費文章只取得免費段落。
  - 限制：API 403/404；搜尋頁 `curl` 只拿到外殼。
  - 備援：Apify `apify/web-fetch`（markdown 不含文章網址，要再跑一次 `formats: ["links"]`）。

## §7.3-JP 日股官網 IR 路徑（EDINET 之外的補充來源）

- **共通**：J-REIT 經審計英文財報常在官網英文 IR 庫，無 cid 問題。決算後約 1 個月內英文頁常只有 Summary of accounts；頁頂「As of …」日期不會更新，不能判斷新舊。英文版未出時，日文 IR 庫的「資産運用報告」PDF 約決算後 3~3.5 週上架，可直接當該期年報。
- **ES-CON（2971）**：英文 `escon-reit.jp/en/ir/library.html`「Asset Management Reports」欄；日文 `escon-reit.jp/ja/ir/library.html`（`/ir/library.html` 只是殼或回 S3 403）。
- **HCM（3455）** [2026-11]
  - 英文 `hcm3455.co.jp/en/ir/library.html`「Semi-annual report」欄；日文 `hcm3455.co.jp/ja/ir/library.html`（SSR，`curl` 可讀），每期依序列「決算短信／決算説明資料／資産運用報告（HTML+PDF）／有価証券報告書」，PDF `/file/term-{hash}.pdf` 可直接 `curl`。`/ja/ir/` プレスリリース頁是 Vue 動態載入，`curl` 看不到連結。
  - **EDINET key 失效時，有価証券報告書從此下載**（決算後約 2.5 個月上架；第 23 期 10/28、4.4MB、310 頁、Creator PRONEXUS WORKS），存 `{TICKER}_AnnualReport_{YYYY}{Mon}_EDINET.pdf`，pymupdf4llm 轉檔 0 個 `(cid:`。
- **MIRARTH（3492）** [2026-11]：日文 IR 庫 `mirarth-reit.com/ja/ir/library.html`（`/ir/library.html` 回 403）列「決算短信／決算説明会資料／資産運用報告／有価証券報告書」四欄，PDF `/file/ir_library_term-{hash}.pdf`，`curl` 可下載、0 個 `(cid:`。資産運用報告約決算發表後 2.5 週上架（第 17 期：10/23 決算 → 11/9 製作），英文 `/en/ir/library.html` 晚一期以上。
- **光通信（9435）**：決算短信 PDF 固定為 `hikari.co.jp/assets/pdf/ir/{期}th/{1st|2nd|3rd|4th}_zaimu.pdf`（第 40 期＝2027 年 3 月期），`curl` 可下載。
