---
name: collectStk
description: 收集個股「最新財務報告（2 年報 + 1 季報）」與「近三個月輿情討論/新聞」，存入公司資料夾，轉 Markdown 後產出執行報告並 push。輸入 COMPANY_TICKER 與 COMPANY_NAME。日股年報／季報詳細版（有価証券報告書、半期報告書）一律先用 edinet skill 下載、港股年報／中期報告／最新業績一律先用 hkexnews skill 下載、美股（含 ADR）10-K／10-Q／20-F／6-K 一律先用 edgar skill 下載、台股年報／季報（TWSE 電子書／MOPS）一律先用 mops skill 下載，再用 Convert2md 轉 md。開工先做 MCP 預檢（§3.0）；收工前必跑自我檢查（§10），發現本 Skill、腳本或相依 skill 有錯就直接修正並驗證。
---
/goal
# collectStk — 執行指南

> **目的**：對一家公司依序做 ⓪ MCP 預檢 → ① 建公司資料夾並盤點 → ② 補齊最新財報（2 份年報 + 1 份季報）→ ③ 收集近三個月輿情與新聞 → ④ 轉 Markdown 並驗證 → ⑤ 自我檢查並修正 Skill → ⑥ 寫執行報告並 push。
> **輸入**：`COMPANY_TICKER`、`COMPANY_NAME`（§1）。**產出**：公司資料夾內的財報 PDF／`.md`、`{yyyyMM}_輿情新聞.md`，以及 `Log/collectStk_Summary_{yyyyMMdd}.md`（§11）。
> 適用所有 AI（Claude、Gemini，含輕量模型）。照章節順序做，每個 Phase 完成再進下一個。

## 0. 不可違反規則

1. **只記錄真實內容**：每筆都附真實 URL 與頁面上的真實發布時間；抓不到就照 §8.5 如實記錄，因為下游分析會直接引用這些內容，用訓練資料補的連結或日期會變成錯誤結論。
2. **只從原始來源收集**：財報與新聞向官方或原始網站取得；本 repo 的線上倉庫（GitHub `a9303001/FinancialReport`）與 `macrotrends.net` 不當來源。本機公司資料夾已有的檔案可以盤點與回查（§7.1、§8.3）。
3. **即時存檔**：每下載完一份財報、每抓完一個來源，就立刻寫檔，因為 session 可能中途中斷。
4. **不卡死**：照 §3 的固定順序與次數上限抓取，不無限重試、不空等背景任務；預檢判定停用的 MCP 整輪不再呼叫。
5. **帳號設定交給使用者**：連接器權限、登入、額度只有使用者能改。AI 只偵測、改走替代路徑，並在報告寫明修法（§3.0.3）。
6. **發現錯誤當輪修正**：執行中發現本 Skill、`references/`、`scripts/`、`edinet`、`hkexnews`、`edgar`、`mops`、`Convert2md` 的指示或程式有錯（網址失效、參數錯、腳本崩潰、命名規則與實際不符），收工前照 §10 修正並重新驗證，報告只記錄修了什麼。

## 1. 參數、工具與檔案

| 參數 | 說明 | 範例 | 缺少時 |
| :--- | :--- | :--- | :--- |
| `COMPANY_TICKER` | 股票代碼（港股補齊 5 碼） | `2881`、`UHS`、`3445`、`02318` | 必填；排程由 `Routines_collectStk.md` 輪替表帶入，互動執行缺少時詢問使用者 |
| `COMPANY_NAME` | 公司名稱 | `富邦金`、`Universal Health Services` | 用代碼搜尋查出 |

下表的工具名代表「動作」；用你手上對應的工具完成，名字對不上就找功能相同的工具。

| 動作 | Claude | Gemini／其他 |
| :--- | :--- | :--- |
| 網路搜尋 | `WebSearch` | `search_web`／`google_search` |
| 抓網頁 | `WebFetch` | `read_url`／`read_url_content` |
| 指令、下載、跑腳本 | `Bash`（`curl`、`python` 等） | `run_command`（Gemini CLI：`run_shell_command`） |
| 讀寫檔 | `Read`／`Edit`／`Write` | `read_file`（舊名 `view_file`）／`write_file`／`edit_file` |
| MCP 爬取 | `firecrawl_*`、Bright Data `web_fetch`／`search_engine`、`mcp__Apify__*`、`mcp__playwright__*`、Exa `web_search_exa` | 已連接的同名 MCP 工具 |
| 呼叫其他 Skill | `Skill`（`edinet`、`hkexnews`、`edgar`、`mops`、`Convert2md`） | 直接讀該 skill 的 `SKILL.md` 照做 |

- **內建工具** = `WebSearch`、`WebFetch`、`curl` 這類原生工具。
- `<UA>`＝`Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/125.0 Safari/537.36`；`curl` 一律帶 `-A "<UA>"`。
- Claude 的 MCP 工具如果是延遲載入（deferred），先用 `ToolSearch`（例：`select:mcp__brightdata__web_fetch`）載入再呼叫；搜不到才算「環境沒連上」。
- 路徑代號：`<REPO>` = repo 根目錄；`<SK>` = `<REPO>/.claude/skills/collectStk`（Claude 與 Gemini 都用這個路徑）；`<SCRATCH>` = 暫存目錄；`<資料夾>` = 公司資料夾的絕對路徑。
- 指令寫 `python3`；Windows 改用 `python`。

本 Skill 的檔案（`.claude/skills/collectStk/` 是唯一編輯來源，`.agents/` 是鏡像）：

| 檔案 | 用途 | 何時讀／跑 |
| :--- | :--- | :--- |
| `SKILL.md` | 流程與通用規則 | 每次 |
| `references/sites_{us_global,tw,hk_cn,jp}.md` | 各市場財報下載流程（§7.4～§7.7）、站點、API SOP、官網 IR 補充（哪一節在哪個檔見 §4.0） | 只讀該公司市場的檔；查 X／Reuters／Reddit 時加讀 `us_global` |
| `references/mcp_precheck.md` | MCP 探測、判讀、修法、替代路徑（§3.0） | Phase 0 |
| `references/filing_rules.md` | 財報命名與下載驗證（§7.1、§7.2） | Phase 2 |
| `references/opinion_template.md` | 財務事件查證（§8.3）、輿情檔範本（§8.4、§8.5） | Phase 3 |
| `references/self_check.md` | 自我檢查與修正細節（§10.1、§10.2、§10.4） | Phase 5 |
| `references/report_template.md` | 執行報告範本 | Phase 6 |
| `scripts/inventory.py` | 盤點公司資料夾已有的期別、輿情涵蓋到哪天 | Phase 1 |
| `scripts/check_md.py` | 財報 md 驗證（大小、CID、公司名）＋清圖片連結＋補來源 | Phase 4 |
| `scripts/selfcheck.py` | Skill 自我檢查（路徑、§引用、腳本編譯、鏡像同步、過期標記） | Phase 5 |
| `edinet.py`（日）、`hkexnews.py`（港）、`edgar.py`（美）、`mops.py`（台），在 `.claude/skills/<同名>/scripts/` | 下載、驗證、自檢、經驗回寫（細節見各 skill） | Phase 2、4、5（hkexnews 另供 Phase 3 查公告） |

MCP 分「本機 MCP」（repo `.mcp.json` 啟動）與「claude.ai 連接器」（使用者帳號設定）兩類，故障原因與修法不同，見 `references/mcp_precheck.md`。

## 2. 流程總覽

| Phase | 內容 | 章節 |
| :--- | :--- | :--- |
| 0 | MCP 預檢，建立本輪「可用工具表」；開 `<SCRATCH>/collectStk_issues.md` 隨手記「Skill 寫的和實際不符」的地方 | §3.0、§10.1 |
| 1 | 建立／確認公司資料夾，跑 `inventory.py` 盤點；讀該市場的 `references/` 檔 | §6、§7.1 |
| 2 | 下載最新財報（日股 edinet、港股 hkexnews、美股 edgar、台股 mops） | §7 |
| 3 | 收集近三個月輿情與新聞 | §8 |
| 4 | 呼叫 `Convert2md` 轉 Markdown，跑下載 skill 的 `verify` 或 `check_md.py` 驗證 | §9 |
| 5 | 自我檢查並修正 Skill／腳本（`selfcheck.py --fix` + 修 issues 清單） | §10 |
| 6 | 寫執行報告、commit、push | §11 |

多家公司同日執行：每家一個子代理人做 Phase 1～4，主代理人統一做 Phase 0、5、6，並把可用工具表（§3.0）交給每個子代理人；沒有子代理工具時依序一家一家做。

- 子代理人呼叫 `Convert2md` 時照該 skill 步驟 1 改用自己的 `<SCRATCH>/c2m_{TICKER}/`，否則共用的 `convert_tasks.json` 會被另一家覆寫、刪錯公司的 PDF [2026-12]。
- `Log/conversion_summary.md` 只會留下最後一家，所以報告 §6 以各子代理人的回報為準。

## 3. 通用抓取規則（Phase 2、3 共用，全篇唯一的抓取標準）

### 3.0 Phase 0 — MCP 預檢（開工前做，約 1 分鐘）

**先讀 `references/mcp_precheck.md`**，照它做完三件事再進 Phase 1：

1. 對 Firecrawl、Bright Data、Apify、Exa、Playwright、yfinance 各送一次最小探測（§3.0.1）。
2. 依回應判讀：帳號級錯誤 → 該 MCP 本輪全程停用（§3.0.2）；停用後的替代路徑見 §3.0.4。
3. 把結果寫成一行放進報告 §5；「需要核准」的修法寫給使用者，AI 不處理（§3.0.3）。

### 3.1 固定順序

1. **先查 §4 站點知識庫**：該站有已驗證的免 MCP 捷徑（官方 API、SSR 頁、替代站）就直接用，成功即止。
2. **內建工具**：`curl`／`WebFetch`。
3. **MCP 鏈**：`firecrawl_scrape` → Bright Data `web_fetch` → Apify → Playwright，依序遞補，成功即止；預檢停用的略過。
   - Apify 抓一般網頁用 `apify--web-fetch` 或 `apify/rag-web-browser`（`query` 填網址、`maxResults: 1`，一次約 0.01 CU）。
   - `firecrawl_scrape` 只要指定段落的原文時，用 `formats: ["markdown"]`、`onlyMainContent: true`，再挑要的段落 [2026-12]。
4. **索引**：整條鏈失敗，或 §4 註明「只能取索引」時，用 `firecrawl_search`／Bright Data `search_engine`／Exa `web_search_exa`／`WebSearch`（搭 `site:` 或 `allowed_domains`），依 §3.6 標註。
   - Bright Data `search_engine` 要寫 `engine: "google"`，預設是 `bing`。
   - `firecrawl_scrape`、`firecrawl_search`、`web_search_exa` 必填 `objective`：一句話寫查詢目的，不放個人資料。

執行規則：
- **次數上限**：每個工具最多 2 次（失敗只重試 1 次），然後換下一個。
- **可用的 MCP 都要試**：只有預檢停用或環境沒連上才跳過，並在報告註明。
- **「不支援此站」也算失敗**：例如 Firecrawl 對 `reddit.com` 回「we do not support this site」→ 換下一個工具，不代表該站抓不到。
- **執行中才出現帳號級錯誤**：依 §3.0.2 立刻停用該 MCP，整輪不再呼叫。
- **可用工具全部失敗**才放棄該站，照 §8.5 記錄後換下一個來源。

### 3.2 什麼算「抓取失敗」（往下一步走，不是放棄理由）

- 空白、只剩選單框架、`<title>Document` 之類的 JS 外殼。
- 網站封鎖：`not accessible to our user agent`、HTTP 403／429／567、Cloudflare `Just a moment...`、Akamai `Access Denied`。
- 例外：HTTP 404 或「路徑不存在」不是封鎖，代表站方沒有這個頁面；不跑 MCP 鏈，直接換來源。

### 3.3 純網路錯誤 → 零重試、直接換來源

`Read Timeout`、連線超過 10 秒、`EOF`、`Connection reset`、`forcibly closed`、`ECONNREFUSED`、`EHOSTUNREACH` 等 socket 錯誤：放棄這個 URL，刪掉殘留暫存檔（如 `.tmp`），換下一個來源。下載一律在前景完成，因為開背景下載後空等或反覆重試會卡住整輪。

### 3.4 Playwright 收尾

Playwright 的 snapshot、console log 會寫進 repo 根目錄 `.playwright-mcp/`；`browser_network_request` 的 `filename` 也只能寫在 repo 內。需要的內容移出後，push 前刪除 `.playwright-mcp/`。

### 3.5 請求頻率

- 同一網域兩次請求至少間隔 3 秒；多站輪流抓（A → B → C → A）。
- 一般網頁同一網域單次任務最多 5 頁；官方 API 分頁不受此限。

### 3.6 搜尋摘要的使用條件

只有 §3.1 可用工具都失敗、或 §4 註明「只能取索引」時，才可用搜尋摘要，且該筆必須加註：「⚠️ 為搜尋索引摘要，非原始頁面逐字引述」。索引標示的日期不等於發布日（新聞農場會把舊聞標成當天，見 §4.3），要用原文或官方資料核對。

## 4. 站點知識庫（依市場拆在 `references/`）

> 每個站點一條，子項依序是「做法 → 限制 → 備援」，`[yyyy-mm]` 是最後一次用到或驗證的月份。只讀本次公司所屬市場的檔，加上英文圈通用檔。

### 4.0 章節索引

| 章節 | 內容 | 檔案 |
| :--- | :--- | :--- |
| §4.1 | 通用／英文圈（Reddit、X、Reuters、Seeking Alpha、分析師評級、Yahoo Finance…） | `references/sites_us_global.md` |
| §4.2 | 台股（財報狗、鉅亨、MoneyDJ、PTT、Dcard…；TWSE 電子書／MOPS 在 mops skill） | `references/sites_tw.md` |
| §4.3 | 港股／中國（HKEX 權益披露、富途、AAStocks、新浪、雪球、股吧、LIHKG…） | `references/sites_hk_cn.md` |
| §4.4 | 日股（Yahoo JP、株探、みんかぶ、5ch、note、JAPAN-REIT.COM…） | `references/sites_jp.md` |

## 5. 已驗證的 API／站點 SOP（同樣在 `references/`）

| 章節 | 內容 | 檔案 |
| :--- | :--- | :--- |
| §5.1 | 鉅亨網關鍵字 API（台股新聞 + MOPS 重訊全文） | `references/sites_tw.md` |
| §5.2 | 股市爆料同學會（CMoney）官方 API | `references/sites_tw.md` |
| §5.3 | Reddit（Apify Actor） | `references/sites_us_global.md` |
| §5.5 | 東方財富股吧 | `references/sites_hk_cn.md` |
| §5.6 | 雪球 | `references/sites_hk_cn.md` |

財報官方 API 在各下載 skill，流程見 §7.4～§7.7。

## 6. Phase 1 — 建立公司資料夾

- 台股、日股、港股：`<REPO>/{代碼}{名稱}/`（例：`2881富邦金/`）；美股：`<REPO>/{代碼}/`（例：`UHS/`）。
- 如果 `Routines_collectStk.md` 輪替表寫了資料夾名稱，就以表上為準；資料夾不存在就建立。

## 7. Phase 2 — 最新財報

目標：最新 2 份年報 + 1 份季報（只有半年報的公司，用最新半年報代替季報）。找到一份就下載、驗證、存檔，再找下一份。

### 7.1 先盤點，再下載

```bash
python3 <SK>/scripts/inventory.py "<資料夾>" --ticker {TICKER}
```

輸出依「年報／季報／決算短信／輿情」分組，列出期別、大小、檔頭內容實際是哪種文件（日股舊檔常把決算短信存成 `_Quarter_`）、輿情檔最新日期、未轉檔 PDF、可疑小檔。

- 已有的期別直接跳過（已有 `.md` 視為已下載）。
- 新檔命名：年報 `{TICKER}_AnnualReport_{FY}.{ext}`、季報 `{TICKER}_Quarter_{FY}Q{N}.{ext}`、半年報 `{TICKER}_Quarter_{FY}H1.{ext}`；`{FY}` 是財報所屬年度，不是下載日。
- J-REIT、同名檔、3 月決算公司與舊檔名的規則，先讀 `references/filing_rules.md` §7.1。

### 7.2 下載驗證（每份下載完立刻做）

檔案 < 10KB、前 4 頁沒有公司名稱或代碼、開頭不是 `%PDF`、或 `(cid:` 過多 → 刪除並換來源。門檻、處置與語言版本見 `references/filing_rules.md` §7.2。

### 7.3 搜尋來源（依序，找到即停）

| 市場 | 順序 | 細節 |
| :--- | :--- | :--- |
| 台股 | mops skill（§7.7）：TWSE 電子書 → 官網 IR，路徑順序由 mops 經驗庫決定；「是否已公告」用 §5.1 鉅亨確認，索引落後時改查 MoneyDJ（§4.2）。興櫃只有半年報與年報 | `references/sites_tw.md` §7.7；`.claude/skills/mops/SKILL.md` |
| 美股 | ① SEC EDGAR（§7.6，edgar skill：10-K／10-Q；ADR 20-F／6-K）② 官網 IR（SEC Filings 頁）③ 財報狗 ④ 富途 `{代號}-US/announcement`；未在 SEC 註冊的 ADR（如 HEGIY）走母國市場 | `references/sites_us_global.md` §7.6、§7.3-US |
| 港股 | ① hkexnews skill（§7.5，年報、中期報告與最新業績公告）② 富途 `{5碼}-HK/announcement` ③ 官網 IR | `references/sites_hk_cn.md` §7.5、§7.3-HK |
| 日股 | ① EDINET（§7.4）② 株探開示清單（決算短信）③ 官網 IR ④ IR Bank `irbank.net/{代碼}/ir` ⑤ 富途 `{代碼}-JP/announcement` ⑥ Ullet | `references/sites_jp.md` §7.4、§4.4、§7.3-JP |

日股各來源的用途：

- ① EDINET：年報與半期報的詳細版。
- ② 株探：EDINET 沒有的 Q1/Q3，與最新一期速報。
- ⑥ Ullet：最後備援，EDINET 不能用時拿有報／半期報原檔 PDF；不含 J-REIT。

### 7.4 日股：edinet skill → Convert2md（固定流程）

有価証券報告書與半期報告書先走 EDINET，再用株探決算短信補最新一期速報。步驟見 `references/sites_jp.md` §7.4。

### 7.5 港股：hkexnews skill → Convert2md（固定流程）

年報、中期報告與最新業績公告先走 HKEXnews，英文版優先。步驟見 `references/sites_hk_cn.md` §7.5。

### 7.6 美股：edgar skill → Convert2md（固定流程）

10-K／10-Q（ADR：20-F／40-F／6-K）先走 SEC EDGAR，轉檔加 `--html`。步驟見 `references/sites_us_global.md` §7.6。

### 7.7 台股：mops skill → Convert2md（固定流程）

股東會年報與財務報告書一律呼叫 `mops` skill，`mops.py verify` 取代 `check_md.py`。步驟見 `references/sites_tw.md` §7.7。

## 8. Phase 3 — 近三個月輿情與新聞

### 8.1 存檔規則

1. 檔名：`<資料夾>/{yyyyMM}_輿情新聞.md`（`yyyyMM` = 執行當月（台北時間），內容的發布日在去年也寫進當月檔，例：`2881富邦金/202612_輿情新聞.md`），一個月一檔、所有來源合併。
2. **起日**：執行日往回推 3 個月，跨年照算（例：2027-01-01 執行 → 2026-10-01 起）。
   - 開始前先看 `inventory.py` 列出的輿情檔「最新日期」，再讀公司資料夾內的當月檔、前幾個月還沒合併的月檔與 `{YYYY}_PublicOpinion.md`（`ArrangePublicOpinionMd` 合併的年度檔），確認上次收集到哪一天，只補新內容。
   - 1～3 月執行時，必須連前一年的 `{YYYY}_PublicOpinion.md` 一起讀，因為上一季的內容都在那裡；只看今年會以為沒收過而重抓。
3. 用 append 模式寫入：如果檔案不存在，就建立並寫標頭；如果來源章節不存在，就在末尾新增 `## [來源名稱]`；如果章節已存在，就補在該章節末尾。舊內容一律保留。每抓完一個來源立刻寫入。

### 8.2 來源（依市場；抓不到照 §3 處理並照 §8.5 記錄，不當成「沒資料」略過）

- **台股**：鉅亨網（§5.1）、MoneyDJ、經濟日報、PTT 股市板、Dcard、Mobile01、股市爆料同學會（§5.2）、財報狗；HiStock 只用來取股數與 PE／PB，沒有可用的討論區（§4.2）。
- **美股**：Yahoo Finance（§4.1）、Reuters、Bloomberg、Seeking Alpha、Reddit（§5.3）、X、分析師評級（§4.1）。ADR 另查母國公告（SEC 6-K）與母國媒體／社群。
- **港股／中國**：富途、AAStocks、新浪港股新聞、HKEX 權益披露、雪球（§5.6）、東方財富股吧（§5.5）、moomoo、LIHKG、香港經濟日報。
- **日股**：日經、Yahoo JP 掲示板／株つぶやき／ニュース、株探、みんかぶ、5ch、note、Shared Research、東洋経済；J-REIT 加 JAPAN-REIT.COM。
- 雙重上市公司主市場來源不足時，再查另一邊市場。

### 8.3 過濾與查證

1. 只記錄實質的基本面、事件與觀點；略過純漲跌數字、表情符號，以及只談線型、技術指標、量價、法人買賣超、融資融券的技術面文章，因為分析端不做技術分析（見 `AGENTS.md` 二 §8）。
2. 每筆都要和該公司直接相關；排除標題與內文都沒提到公司或代號的貼文、媒體自我介紹文、仿冒／垃圾站。
3. 寫出原作者的核心論點與細節，不能只貼網址。
4. 平台 AI 生成的內容（如 CMoney Readmo、新浪 `/aiassist/`）標明「AI 生成」，不當網友輿情。
5. 明顯誇大或與官方資料矛盾的說法，註明「與 {官方來源} 不符」，原文照引、不自行改寫。
6. **具體財務事件要回查本機財報**：網友或媒體提到可驗證的事件（貸款到期、回購、增發、收購、管理費），先用內建 Grep 工具（沒有時用 `rg` 或 `grep -rn`）搜尋公司資料夾內的年報／季報 md。
   - 查得到就註明「已證實（{報告} {段落/附註}）」，查不到才寫「尚待公告確認」；債務到期日推算見 `references/opinion_template.md`。
7. **新聞日期要核對**：頁面標示當天、內容卻是舊公告（新聞農場重貼）→ 註明「假時效，與 {官方來源} 不符」，不當新事件。

### 8.4 範本

第一次寫檔前讀 `references/opinion_template.md` §8.4，照抄標頭與每筆欄位（來源連結、發布時間、核心觀點、關鍵要點）。

### 8.5 失敗與無新內容的寫法（每個來源章節都要有內容）

- 抓不到：寫 `❌ 失敗`，列出已嘗試的工具與各自錯誤，不用 AI 補內容。
- 查得到站、但三個月內沒有新內容：寫 `⭕ 無新內容` 與搜尋方式（關鍵字、頁面）。
- 範本見 `references/opinion_template.md` §8.5。

## 9. Phase 4 — 轉 Markdown 並驗證

1. **有新檔才做**：下載腳本（`edinet.py`／`hkexnews.py`／`edgar.py download`、`mops.py download`／`ingest`）印出 `CONVERT2MD_SCOPE=`，或 `inventory.py` 列出「尚未轉 Markdown 的 PDF」。都沒有就略過，並在報告註明。
   - `edgar.py` 另印 `CONVERT2MD_HTML=1` 時，`scan_pending.py` 加 `--html`。
2. 呼叫 `Convert2md` Skill，並給 `<SCOPE>` = `<資料夾>`，因為不給會掃整個 repo，連 `History/`、`Prompt/` 等不相干資料夾的 PDF 也轉掉並刪除。
   - `save_path` 填完整 `.md` 檔案路徑（如 `<資料夾>/{TICKER}_Quarter_2026Q3.md`）；150 頁以上逾時不重送，細節見 `.claude/skills/Convert2md/SKILL.md` 步驟 3b 與錯誤處理表 [2026-11]。
3. 株探決算短信、官網 IR、富途等**不是下載 skill 抓的**新 `.md`，跑 `check_md.py`（同時清掉指向暫存 `pdf_images/` 的圖片連結、補來源標頭）：
   ```bash
   python3 <SK>/scripts/check_md.py --names "{公司名},{英文名},{TICKER}" --source "{原始網址}" "<資料夾>/{檔名}.md"
   ```
   `FAIL` → 依 §7.2 處置（刪 md 與 PDF、換英文版或換來源），寫進報告 §4。CID 亂碼的 md 已被 `Convert2md` 刪掉、PDF 保留 → 換來源後刪該 PDF。
4. 其他檔：
   - 下載 skill 抓的檔跑各自的 `verify`：`edinet.py`（§7.4）、`hkexnews.py`（§7.5）、`edgar.py`（§7.6）、`mops.py`（§7.7）。
   - SEC 的 HTML／iXBRL 一律用 `Convert2md --html`（`.claude/skills/Convert2md/scripts/html2md.py`）轉、再跑 `edgar.py verify`，不自己手轉。
   - 其他不經 Convert2md 的 Markdown 同樣要跑第 3 步。

## 10. Phase 5 — 自我檢查與自動修正（每次都做，push 前）

目的：讓 Skill 越跑越準。每次執行都可能發現「Skill 寫的」和「實際發生的」不一樣，當輪修好，不留給下一輪。

### 10.1 執行中：隨手記錄

遇到「Skill 寫的」和實際不符，立刻在 `<SCRATCH>/collectStk_issues.md` 記一行並附證據；格式與要記的狀況見 `references/self_check.md` §10.1。

### 10.2 收工前：修正流程

1. 讀 `references/self_check.md` §10.2（ERROR／WARN 代號意義、找根因、驗證方法）。
2. 跑 `python3 <SK>/scripts/selfcheck.py --fix`，逐條修 issues 清單與 ERROR，重跑到 `0 error`；WARN 列進報告。

### 10.3 可以改／不可以改

- **可以改**：`collectStk/` 全部檔案；`edinet`、`hkexnews`、`edgar`、`mops`、`Convert2md` 的 SKILL.md 與腳本（`learned.json` 只用 `mops.py learn` 寫）；`.gitignore`（只增不減）；`collectState`、`stateAnalysis` 裡引用本檔章節的字。
- **只能寫進報告請使用者處理**：`.claude/settings*.json`、`.mcp.json`、`.claude/mcp_config.json`（權限與 MCP 設定）；claude.ai 連接器權限、帳號、額度、環境網路密鑰；其他 skill 的內容（上述引用字樣除外）；`Routines_*.md` 輪替表、公司資料夾內既有分析檔。

### 10.4 寫法規則

改 Skill 前先讀 `references/self_check.md` §10.4：放對位置、合併不追加、刪過時內容、章節編號固定、只改 `.claude/skills/`。

## 11. Phase 6 — 執行報告與 push

報告寫到 `<REPO>/Log/collectStk_Summary_{yyyyMMdd}.md`（同日多家公司寫在同一份，每家一節）。

1. 照 `references/report_template.md` 的範本填寫，七個章節（成功紀錄、失敗網站、資料缺失、異常檔案刪除、MCP 預檢與使用、Convert2md 與 check_md、Skill 自我檢查與修正）都要有，沒有內容就寫「無」。
2. 「本期重點」利多與利空都要寫；提到金額時附每股金額，並寫明股數來源。

**完成條件**：報告寫完後，把所有新增與變更的檔案（含 §10 修正的 Skill 檔與 `.agents/` 鏡像）commit 並 push，任務才算完成。

1. push 前確認 `selfcheck.py` 為 `0 error`、`.playwright-mcp/` 已刪（§3.4）。
2. 雲端 session 或被指定 feature 分支 → push 該分支並開 PR（auto-merge workflow 會合併進 `master`）；本機直接執行 → push `master`。分支受限時照這條處理，不停下來詢問使用者。
