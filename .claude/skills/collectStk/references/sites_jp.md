# collectStk 參考：日股（含 J-REIT）

> collectStk 站點知識庫（§4）／API SOP（§5）／官網 IR 路徑（§7.3）／財報下載流程（§7.4）的「日股（含 J-REIT）」部分，只在處理該市場公司時讀。抓取規則（§3）、存檔與過濾（§8）在 `../SKILL.md`。
> 每站一條，子項依序是：**做法**（先照這個做）→ **限制**（會踩的坑）→ **備援**（做法失敗時）。`[yyyy-mm]` = 最後一次用到或驗證的月份；沒在用的條目直接刪，維護規則見 `../SKILL.md` §10。

## §4.4 日股

依用途先挑站：財報 → EDINET、株探；新聞 → Yahoo JP ニュース、株探、日経、東洋経済；輿情 → Yahoo 掲示板、株つぶやき、5ch、note；J-REIT → JAPAN-REIT.COM、5ch「J-REIT総合」。

### 財報與開示

- **EDINET API v2** `api.edinet-fsa.go.jp/api/v2` [2026-11]
  - 做法：**日股年報／半期報第一站**，一律用 `edinet` skill 的 `edinet.py`（申報窗口掃描、全域節流與退避、檔頭內容去重、`verify`、`selftest`），流程見本檔 §7.4。
  - 限制：要 key（雲端以網路密鑰注入 header `Ocp-Apim-Subscription-Key`）；限流時 HTTP 200 但 JSON 內是 `StatusCode 429`；2024/4 起沒有第 1、3 四半期報告書 → Q1/Q3 用株探決算短信補。
  - 轉檔：EDINET 的 PDF（Producer = EDINET）經 `convert_pdf_to_markdown` 實測 0 個 `(cid:`（4979 半期報 25 頁、9435 半期報）。
- **株探** `kabutan.jp` [2027-01]
  - 做法：**日股決算短信（速報）最快路徑**，`curl` 可讀。`/stock/news?code={代碼}&nmode=3` 只列開示，可直接找到決算短信（含英文版）。
  - PDF：列表連結是包裝頁 `kabutan.jp/disclosures/pdf/{yyyymmdd}/{id}/`（HTML），實體網址直接用同一組日期與 id 組出：`tdnet-pdf.kabutan.jp/{yyyymmdd}/{id}.pdf`。有価証券報告書／半期報告書的詳細版改走 EDINET。
  - 個股頁：有股價、PER／PBR／利回り。
  - 新聞翻頁：第 1 頁約 1 個月，加 `&page=2`、`&page=3` 往前；大量保有報告多的公司（如 9435）與大型股決算日（如 7203，含大量市況與技術面列名稿）每頁只涵蓋數天～1 週。
  - 被擋：同一 IP 幾分鐘內連開數頁後，個股頁與包裝頁回 403（118 bytes），PDF 網域也回 403（CloudFront，919 bytes）。所以先抓開示清單，其他頁照 §3.5 間隔 3 秒。
  - 備援（403 時，已實測可用）：PDF 用 `firecrawl_scrape`（markdown）直接取全文；網頁用 Bright Data `web_fetch`。
  - 限制：列表 `<time>` 有時只顯示收盤時間 15:30，真實發布時間看內文開頭「yyyy年mm月dd日HH時MM分」；列表偶爾混入申報人不是該公司的報告（如 9435 頁出現 TYK／大同特鋼的申報），要核對申報人。
- **Ullet** `ullet.com/{代碼}/edinet/ranking/report.html` [2026-12]
  - 何時用：**最後備援（§7.3 ⑥）**，只在 EDINET 不能用、前面來源也沒有原檔時用。
  - 清單：`firecrawl_scrape`（markdown）抓上面的網址，列有提出日、期別與 EDINET 書類編號。
  - PDF：`cdn.ullet.com/edinet/pdf/{書類編號}.pdf`，用 `firecrawl_scrape` 的 `formats: ["file"]` 下載。內容是 EDINET 原檔，實測 0 個 `(cid:`。
  - 限制：清單頁與 PDF 用 `curl` 都回 403；**清單會漏件**（例：3445 漏掉 2026-08-13 的半期報告書），所以最新一期要用 IR Bank 或株探核對提出日，不可只憑 Ullet 沒列就判定「尚未公布」。
  - J-REIT 不必查：3455、8951 的清單是空的，2971 回 404。

### 新聞與研究

- **Yahoo JP ニュース** `finance.yahoo.co.jp/quote/{代碼}.T/news` [2027-01]
  - 做法：SSR，`curl` 可讀，列表有標題、來源（ウエルスアドバイザー、FISCO、トレーダーズ・ウェブ、株探）與日期。`href` 是相對路徑 `/news/detail/{id}`，要補 `https://finance.yahoo.co.jp`；單篇時間取 JSON-LD `datePublished`。TOPIX 見直し、FISCO 銘柄コメント等常只在這裡出現。
  - 限制：列表多為技術面列名（雲抜け、MACD），要逐則核對；4 碼代號會被內文金額誤配（如「1万2971円」混進 2971 列表），標題與內文沒有社名就排除。雲端 IP 被擋時整個 `finance.yahoo.co.jp`（ニュース、株つぶやき、掲示板）都回 500，備援見下方掲示板條。
  - J-REIT：株探「【ＲＥＩＴ高配当利回り】ランキング」（每週六 09:40）與「注目が高まる【REIT】高利回りベスト30」（每週二 19:00）列出名次、利回り、收盤，可當同業殖利率的時間序列。
- **日経** `nikkei.com/nkd/company/news/?scode={代碼}&ba=1` [2027-01]
  - 做法：SSR，`curl` 可讀，日期在 `m-listItem_time`；單篇取 `datePublished` 與導言段。付費文章有標記，付費牆不必跑 MCP 鏈。
- **東洋経済オンライン** `toyokeizai.net/articles/-/{id}` [2027-01]
  - 做法：用全文搜尋 `toyokeizai.net/list/search?fulltext={關鍵字}` 找文章（SSR；關鍵字先做 UTF-8 percent-encoding）；單篇要 `curl -L`（會 302 到 `?display=b`，不加 `-L` 只拿到約 116 bytes 轉址頁），取公開段落與 `datePublished`。
  - 限制：後段付費，不必跑 MCP 鏈；四季報 `shikiho.toyokeizai.net` 是 JS 外殼＋付費。
- **株予報** `kabuyoho.jp/sp/reportTarget?bcode={代碼}` [2026-12]
  - 做法：**直接用 Bright Data `web_fetch`（`format: text`）**，因為 `curl` 回 403（919 bytes）、`firecrawl_scrape` 全引擎失敗。
  - 內容：頁頭「次回発表予定 第N四半期決算：yyyy/mm 上/中/下旬」可查下次決算時點；另有アナリスト目標株価平均、人數與 PBR/PER 理論株価（含下値目途）。J-REIT 各欄皆為「--」，不必查。
- **Shared Research** `sharedresearch.jp/ja/companies/{代碼}` [2027-01]
  - 做法：小型股常是唯一的第三方研究覆蓋；J-REIT 回 404（沒有覆蓋），不必查。
- **JAPAN-REIT.COM** `japan-reit.com/meigara/{代碼}/` [2027-01]
  - 做法：SSR，`curl` 可讀。
  - 內容：價格、時價總額、利回り、排名（含 NOI 利回り）、業績預測、銘柄ニュース與開示清單；全站新聞在 `/topic/`、`/release/`。
  - 備援（`curl` 回 SSL 錯誤時；TLS 驗證保持開啟）：Apify `apify/rag-web-browser`（`query` 填網址、`maxResults: 1`）。

### 輿情

- **Yahoo!ファイナンス 株つぶやき** `finance.yahoo.co.jp/quote/{代碼}.T/post` [2027-01]
  - 做法：**日股抓 X 貼文的最佳路徑**，SSR，`curl` 可讀，單頁約 8~16 則真實 X 貼文，保留 `x.com/{帳號}/status/{id}` 與到分鐘的時間。用 regex `https://x\.com/[A-Za-z0-9_]+/status/[0-9]+` 配對文字。
  - 配對陷阱：**HTML 中每個時間連結（`_cl_link:time`）後面接的是下一則貼文的作者與內文** → 作者以該段結尾的 `@帳號` 為準，時間用該帳號貼文網址的 status ID 還原（§4.1 X 條的公式），不沿用相鄰的時間標籤；換算結果與頁面日期差很大時，該則不列入。
  - 限制：J-REIT 沒有此頁（404，不是封鎖）→ 改用 `firecrawl_search` + `site:x.com`；社名是一般名詞的公司（如「光通信」）會混入大量無關貼文與假消息，要逐則核對。
  - 垃圾帳號：「爆上げ／ストップ高／四季報上修」導流帳號（附 `kubu.luhu.jp`、`naturori.com` 等短網址）一律排除；其「自社株買い／増配／優待拡充」說法要對照株探開示清單。
- **Yahoo JP 掲示板** `finance.yahoo.co.jp/quote/{代碼}.T/forum` [2027-01]
  - 做法：SSR，`curl` 通常可讀，一次約 50~80 則，每則有 `/forum/{No}` 網址與分鐘級時間。去標籤後用直線符號串接各欄，再用 regex `\|(\d{4}/\d+/\d+ \d+:\d+)\|No\.\|(\d+)\|(.*?)\|返信\|` 切出每則。
  - 解析陷阱：去標籤時不要保留 `<a href>` 網址，否則上面的 regex 會 0 筆（誤判成改版）；順序是「時間 → No. → 正文」，正文到 `|返信|` 為止；編號可能只有 4 碼，不可寫死 `\d{5}`；被刪的編號會跳號。
  - 限制：`?page=N` 不會翻頁；熱門大型股只涵蓋約 11 小時、冷門股可涵蓋數月（3455 在 2026-12 急跌時約 90 則只涵蓋 18 天，掉出頁面的單篇網址回 404，補不回來）→ 報告註明涵蓋區間，用 5ch／株つぶやき 補足。
  - 備援：雲端 IP 時常被擋（HTTP 500、約 4.8KB 錯誤頁），此時 `firecrawl_scrape` 也回 500 → **改用 Bright Data `web_fetch`（`format: text`）**。
- **みんかぶ** `minkabu.jp/stock/{代碼}` [2026-12]
  - 做法：用 `firecrawl_scrape`（markdown），取「目標株価／株価診断／個人予想／アナリスト」一行摘要。目標株価／株価診断常與掲示板情緒相反，可當空方對照。
  - 限制：`curl` 405、Apify `rag-web-browser` 405「Human Verification」（AWS WAF）、Playwright 403；J-REIT 顯示「対象外」不可用。
- **5ch** `find.5ch.io` [2027-01]
  - 做法：`curl -L "https://find.5ch.io/search?q={公司名}"`，公司名先做 UTF-8 percent-encoding；結果連結是協定相對網址（`//xxx.5ch.io/test/read.cgi/...`），要補 `https:`；討論串內文是 Shift_JIS，用 `decode('cp932')`。
  - 限制：短社名常撞名（如「エスコン」= Ace Combat／エスコンフィールド），要逐串核對；ニュース速報+／嫌儲 的串標題常誇大，要比對 1 樓轉貼的原始新聞。
  - J-REIT：用全名多半 0 筆，討論集中在株式板「J-REIT総合」串（搜「{短名} REIT」或「{代碼} リート」），再 grep 社名／代號。
- **note** `note.com` [2026-12]
  - 做法：`firecrawl_scrape` 抓 `note.com/search?q=…&context=note&mode=search&sort=new`（`waitFor: 3000`）；單篇 `curl` 可讀，時間取 JSON-LD `datePublished`；付費文章只取得免費段落。
  - 限制：API 403/404；搜尋頁 `curl` 只拿到外殼。
  - 備援：Apify `apify/web-fetch`（markdown 不含文章網址，要再跑一次 `formats: ["links"]`）。

## §7.3-JP 日股官網 IR 路徑（EDINET 之外的補充來源）

- **共通**：J-REIT 經審計英文財報常在官網英文 IR 庫，無 cid 問題。決算後約 1 個月內英文頁常只有 Summary of accounts；頁頂「As of …」日期不會更新，不能判斷新舊。英文版未出時，日文 IR 庫的「資産運用報告」PDF 約決算後 3~3.5 週上架，可直接當該期年報。
- **ES-CON（2971）** [2027-01]：英文 `escon-reit.jp/en/ir/library.html`「Asset Management Reports」欄；日文 `escon-reit.jp/ja/ir/library.html`（`/ir/library.html` 只是殼或回 S3 403）。
  - 借款現況（財報之間的更新）：`escon-reit.jp/ja/finance/index.html`，SSR，`curl` 可讀，逐筆列金額、利差、借入日與到期日；`loans.html` 只有圖表、沒有數字。
- **HCM（3455）** [2027-01]
  - 英文：`hcm3455.co.jp/en/ir/library.html`「Semi-annual report」欄。
  - 借款現況（財報之間的更新）：`/ja/finance/index.html`（固定比率、平均殘存年數）與 `/ja/finance/loans.html`（逐筆利率與到期日），SSR，`curl` 可讀（2026-12-27 看到的是 12-01 現況）；用來抓即將到期的低利借款。決算與付息日看 `/ja/ir/schedule.html`。
  - 日文：`hcm3455.co.jp/ja/ir/library.html`（SSR，`curl` 可讀），每期依序列「決算短信／決算説明資料／資産運用報告（HTML+PDF）／有価証券報告書」，PDF `/file/term-{hash}.pdf` 可直接 `curl`。
  - **EDINET key 失效時，有価証券報告書從此下載**（決算後約 2.5 個月上架），存 `{TICKER}_AnnualReport_{YYYY}{Mon}_EDINET.pdf`，pymupdf4llm 轉檔 0 個 `(cid:`。
- **MIRARTH（3492）** [2027-01]
  - 日文：`mirarth-reit.com/ja/ir/library.html`（`/ir/library.html` 回 403）列「決算短信／決算説明会資料／資産運用報告／有価証券報告書」四欄，PDF `/file/ir_library_term-{hash}.pdf`，`curl` 可下載、0 個 `(cid:`。
  - 時差：資産運用報告約決算發表後 2.5 週上架；英文 `/en/ir/library.html` 晚一期以上。
- **光通信（9435）** [2027-01]：決算短信 PDF 固定為 `www.hikari.co.jp/assets/pdf/ir/{期}th/{1st|2nd|3rd|4th}_zaimu.pdf`（第 40 期＝2027 年 3 月期），`curl` 可下載；網址少了 `www.` 會連線失敗（rc=35）。

## §7.4 日股：edinet skill → Convert2md（固定流程）

有価証券報告書（年報）與半期報告書（季報）一律先走 EDINET，因為拿到的是監理機關版本的詳細財報；決算短信只是摘要，用來補最新一期的速報。指令細節、錯誤種類與 edinet 自己的自我修正見 `.claude/skills/edinet/SKILL.md`。下文 `E` = `python3 <REPO>/.claude/skills/edinet/scripts/edinet.py`。

1. **自檢與 key**：`E selftest --offline`（有 FAIL → 先照 edinet §9 修好）→ `E checkkey`。
   - 雲端 session 顯示「來源：雲端網路密鑰（代理注入）」即正常。
   - 結束碼 2 = key 錯誤（已自動寫 `Log/edinet_error.md`）→ 報告寫使用者待辦，日股財報改走 §7.3 的 ②～⑥，繼續往下做。
2. **預覽**：`E list --code {TICKER}`，確認公司、期別、預定檔名。一般日股預設 2 份有報 + 1 份半期報；J-REIT 自動 3 份有報、0 份半期報，不用加參數。公司資料夾不是唯一以代碼開頭時，下一步加 `--out "<資料夾>"`。
3. **下載**：`E download --code {TICKER}`（既有檔判定與 `_EDINET` 並存見 edinet §5）。
   - 有新 PDF 時最後印 `CONVERT2MD_SCOPE=<資料夾>`；沒印就跳過第 5 步轉檔。
   - 份數不足 → 加大 `--days`（例：`--days 1200`）再跑；份數夠但最新一期沒出現 → 加 `--full-scan` 再跑（原因見 edinet §1 步驟 4）；還缺就寫進報告 §3。
4. **補最新一期速報**：EDINET 自 2024/4 起沒有第 1、第 3 四半期報告書，所以查株探開示清單（本檔 §4.4 株探條）有沒有比 EDINET 最新一份更新的決算短信（Q1/Q3、有報出來前的通期決算、J-REIT 有報出來前的決算短信）。
   - 有就下載：一般日股命名 `{TICKER}_Quarter_{FY}Q{N}`（通期決算短信 = `Q4`），J-REIT `{TICKER}_Quarter_{YYYY}{Mon}`。
   - 已存在就跳過。
5. **轉檔與驗證**：照 §9 呼叫 `Convert2md`（`<SCOPE>` = 第 3 步印出的資料夾）→ EDINET 的檔跑 `E verify --code {TICKER}`；株探決算短信跑 `check_md.py`（§9 第 3 步）。報告 §1 引用 `Log/edinet_Summary_{yyyyMMdd}.md`。
