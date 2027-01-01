---
name: collectState
description: 國家層級 REIT 情報收集 — 指令如 `jp /collectState`、`hk /collectState`（或 `/collectState jp`）。只收最近 1 個月：先刪 {cc}_state/ 內發布日超過 1 個月的資料，再收集該國最近 1 個月發布的總經／房地產／REIT 官方數據、研究報告、新聞、REIT 公告與多平台輿情（hk 加中國房地產），已收過的不重抓；全部轉 Markdown、重建 0.Index.md 並 push。只負責收集，不做分析（分析交給 stateAnalysis，產出 AnalysisResult.md）。
argument-hint: "<國家代碼：jp | hk | tw | us | sg …>"
---
/goal
# collectState — 國家層級 REIT 情報收集（只收最近 1 個月）

- **做什麼**：替指定國家 ① 刪掉窗口外的舊資料 ② 只收最近 1 個月發布的原始資料（官方數據、研究報告、新聞、REIT 公告、輿情）③ 全部轉 Markdown ④ 寫執行報告並 push。
- **什麼時候用**：使用者下 `{cc} /collectState`，或 `stateAnalysis` 發現 `{cc}_state/` 沒資料、最新月檔早於 1 個月前時。
- **輸入**：`$ARGUMENTS`＝國家代碼。如果空白或不像國家代碼，就從使用者訊息解析；仍沒有就詢問使用者，不要猜。
- **產出**：`{cc}_state/` 內的單篇 `.md`、月檔、`0.Index.md`，以及 `Log/collectState_{CC}_Summary_{yyyyMMdd}.md`。
- **分工**：本 Skill 只「收」，不寫分析或結論；判斷由 `stateAnalysis` 讀這些檔後寫 `{cc}_state/AnalysisResult.md`。
- **抓取技術**：沿用 `collectStk`（§3 抓取規則、§4 站點知識庫、§5 API／SOP、§8.3 過濾、§8.5 失敗寫法；§4、§5 依市場放在 `collectStk/references/sites_*.md`），本檔只寫國家層級的差異。

## 0. 不可違反規則

1. **窗口**：只收「原文發布日」落在 `WINDOW_START ～ TODAY` 的內容。`TODAY` 用台北時間（UTC+8），因為雲端容器預設 UTC，會差一天；`WINDOW_START`＝TODAY − 1 個月，由 `window` 子命令算。查不到發布日就視為窗口外，不收。
2. **防幻覺**：只記錄真實抓到的內容，附真實 URL 與發布日；抓不到就寫失敗原因，不用訓練記憶補。
3. **先清後收、不重抓**：先跑 `window` → `purge`，再收集；`state_known_urls.txt` 裡的 URL 不再下載。
4. **全轉 Markdown**：結束時 `{cc}_state/` 只剩 `.md` 與 `RealHousePrice.png`；轉不了的原檔保留，並寫進報告。
5. **即時存檔**：每抓完一份就寫檔並記 manifest，因為中途斷線時已抓的資料才不會遺失。
6. **檔案隔離**：只寫 `{cc}_state/`（其中 `AnalysisResult.md`、`RealHousePrice.png` 只讀）、`Log/collectState_*`、`Log/conversion_summary.md` 與本 Skill；其他目錄只讀。

## 1. 參數與路徑

- `cc`：2～3 個小寫字母（`jp`、`hk`、`tw`…；別名 japan→jp、hong kong→hk、taiwan→tw）。如果是 `hk`（或「hk and china」），就加跑 §5 中國房地產。資料夾用小寫 `{cc}`，檔名與標題用大寫 `{CC}`。
- `<REPO>`：repo 根目錄。`<SCRATCH>`：暫存目錄（必須在 repo 外）。`<FOLDER>`＝`<REPO>/{cc}_state`（不存在就建立）。`<TOOLS>`＝`<REPO>/.claude/skills/collectState/scripts/state_tools.py`（Gemini 用 `.agents/` 同名檔）。
- 指令寫 `python3`；Windows 改用 `python`。
- 窗口長度只在 `state_tools.py` 的 `WINDOW_MONTHS = 1` 設定；改它要同步改本節與 §7 第 4 條。

### `{cc}_state/` 內容
- **單篇資料**：`{yyyyMMdd}_{類型}_{來源}_{短標題}.md`，例 `20261115_Report_CBRE_JapanOfficeQ3.md`。
  - `yyyyMMdd`＝原文發布日；短標題 ≤ 30 字，不含空白與 `\/:*?"<>|`；不建子資料夾。
  - 類型：`Data`（官方統計）、`Policy`（政策／央行）、`Report`（研究報告）、`News`、`REIT`（REIT 市場數據與影響整體市場的事件）、`Sentiment`（長文輿情）。
- **月度彙整檔（下稱月檔）**：`{yyyyMM}_{CC}_輿情新聞.md`（格式見 §3.3）。
- **`0.Index.md`**：由 `finalize` 自動產生，不手改。
- **`RealHousePrice.png`**：`stateAnalysis` 畫的房價走勢圖，受保護；不改、不刪、不轉檔。
- **`AnalysisResult.md`**：`stateAnalysis` 的輸出，受保護。本 Skill 只在 §2 第 3 步盤點時讀它，不改、不刪。
- 同一內容只下載一種格式（PDF ＞ HTML ＞ 其他）；如果 MCP 直接回 Markdown 正文，就直接存 `.md`。

### manifest
每存一檔，就追加一筆到 `<SCRATCH>/state_manifest.jsonl`（平行子代理人各寫 `state_manifest_{A|B|C}.jsonl`）：
`{"file": "20261115_Report_CBRE_JapanOfficeQ3.pdf", "url": "https://...", "title": "...", "publisher": "CBRE Japan", "published": "2026-11-15", "type": "Report", "note": "付費牆僅摘要"}`
`file`＝存檔時的原始檔名；`published` 必填，且必須等於檔名的日期前綴，因為 `finalize` 用它補來源標頭與比對窗口。

## 2. 流程

1. **準備**：解析 `cc` → 建 `<FOLDER>` → `git fetch origin master && git merge --no-edit FETCH_HEAD`（失敗就記錄後繼續）。
2. **窗口與清理**（必須在收集前做，因為窗口外的檔不該被拿來去重或盤點）：
   - `python3 <TOOLS> window --folder <FOLDER> --scratch <SCRATCH>` → 印出窗口與月檔檔名，並輸出 `<SCRATCH>/state_known_urls.txt`。
   - `python3 <TOOLS> purge --folder <FOLDER>`（預設 dry-run，只列出）→ 確認清單都是窗口外的檔 → 加 `--apply` 實際刪除。
     - 依檔名日期前綴判斷；沒有前綴才看 git 首次加入日，再沒有才看 mtime，所以看到「無日期前綴」警告要先改檔名。
     - `0.Index.md`、`AnalysisResult.md`、`RealHousePrice.png` 受保護，不會刪。
3. **盤點**（決定這次補什麼）：已收 URL 清單；`AnalysisResult.md` 第十五章「第十四章：待辦與本次清償」的 P0～P2（優先補）與第十四章的 30 天行事曆；當月（或上月）月檔中每個來源最後收到的日期；REIT 市場口徑見 §4 與 `stateAnalysis/references/{cc}.md`。
4. **收集**（§3、§4、§5）：可分 2～3 個子代理人平行：A＝官方＋報告、B＝新聞＋REIT、C＝輿情。這裡的 A、B、C 只用來區分檔名，與 §3.2 的資料類別 A～F 無關。各子代理人寫單篇檔、manifest 與 `<SCRATCH>/digest_{A|B|C}.md`；月檔只由主代理人寫，避免互相覆蓋。
5. **轉 Markdown**：
   - PDF → 呼叫 `Convert2md` Skill：`python3 <REPO>/.claude/skills/Convert2md/scripts/scan_pending.py <REPO> <SCRATCH> <FOLDER>`。
     - 第 3 個參數 `<FOLDER>` 必填，因為不填會轉到 repo 其他 PDF。
     - 如果出現 CID 亂碼或文字過少，就換英文版、HTML 版或換來源；都沒有就保留 PDF。
   - 其他格式 → `python3 <TOOLS> convert --folder <FOLDER> --scratch <SCRATCH>`。
     - 依序試 markitdown → pandoc → BeautifulSoup；封鎖頁、過短、CID 亂碼判失敗並保留原檔。
     - 圖片要先把數字寫進 `.md`，再手動刪圖。缺套件時跑 `pip install "markitdown[all]" beautifulsoup4 markdownify`。
   - `python3 <TOOLS> finalize --folder <FOLDER> --manifest "<SCRATCH>/state_manifest*.json*"` → 補來源標頭、重建 `0.Index.md`。它列出的警告都要處理完：如果沒有 manifest 紀錄，就補記後重跑；如果發布日在窗口外，就刪檔；如果檔名前綴 ≠ 發布日，就改檔名。
6. **自檢**：`python3 <TOOLS> check --folder <FOLDER>` 必須結束碼 0（只剩 `.md`、日期在窗口內、有來源標頭、非空檔、無封鎖頁／CID、當月月檔存在）；如果不是 0，就依列出的問題修正後重跑。
7. **報告與 push**：見 §6。

## 3. 收集規則

### 3.1 先驗日期再下載
- 依 §4、§5 的慣例發布時點，只抓本窗口應該有新一期的指標。如果季報或年度指標本期沒出，就在月檔記 `⭕ 窗口內無新發布（最新一期 YYYY-MM-DD）`，不下載舊期。
- 下載前用列表日期、URL 內日期、`curl -sI` 的 `Last-Modified` 或搜尋結果的 `publishedDate` 確認在窗口內。
- 搜尋要加時間限制：Firecrawl 用 `tbs: "qdr:m"`；WebSearch／Exa 在查詢字加「{YYYY}年{M}月」並以發布日過濾；論壇只取窗口內貼文。
- 去重：已收 URL 跳過；同一事件多家轉載只存最完整的一篇，其餘只在月檔列連結。
- 如果 MCP 回「requires approval」，就視同未連線，改用 Exa `web_search_exa`／`web_fetch_exa` 補位，並標「索引」。

### 3.2 每類目標（達不到就寫原因，不灌水）
- **A 官方數據／政策**：§4 清單逐項確認，有新一期就存單篇（`Data`／`Policy`）。
- **B 研究報告**：≥ 3 份公開報告（PDF 優先），存單篇（`Report`）。
- **C 新聞**：≥ 10 則房地產／利率／REIT 相關，摘要進月檔，重要的 3～5 則存全文（`News`）。
- **D REIT 市場**：只收市場層級，因為 `stateAnalysis` 只判 REIT 整體。
  - 要收：REIT 指數與用途別子指數、市場平均殖利率、平均 NAV 倍率／LTV／出租率（協會、指數公司或研究機構月報）、資金流（央行、外資、指數納入剔除）。
  - 個別 REIT 只收會影響整體市場的事件（新上市、除牌、合併、TOB、大型增資），存單篇（`REIT`）。
  - 不收：逐檔決算與配息公告（個股由 `collectStk` 負責）。
- **E 輿情**：§4 列的平台每個都試，成功 ≥ 5 個，寫進月檔。每則標 🟢 利多／🔴 利空／⚪ 中性；與官方數據矛盾標「⚠️ 與 {來源} 不符」；內容農場或 AI 稿要標明或排除；轉載數字互相矛盾標 `⚠️ 未經證實`。
- **F 中國房地產**（僅 hk）：§5 逐項。

### 3.3 月檔 `{yyyyMM}_{CC}_輿情新聞.md`
- 標題 `# [{CC} 國家層級] REIT／房地產輿情與新聞整理 ({YYYY}/{MM})`，下一行 `> 資料窗口：WINDOW_START ～ TODAY`。
- 章節固定：`## 一、官方數據與政策` → `## 二、研究報告摘要` → `## 三、新聞` → `## 四、REIT 市場與個別 REIT` → `## 五、中國房地產`（僅 hk）→ `## 六、輿情（依平台）`。
- 每個來源一個 `### [來源名稱]`：抓取時間、方式、結果（✅／⚠️ 僅索引／❌／⭕）。每則寫連結、發布日、核心內容摘錄、🟢🔴⚪。只記錄事實與原文觀點，不寫自己的投資結論。
- 用 Append 模式：已存在的章節只補在末尾。REIT 市場金額附年增率或占市場市值比例。

## 4. 各國來源清單

> 標 `[未驗證]` 的站點首次使用後，依結果改成 `[yyyy-mm]`。`collectStk` §4 已有的站點（日經、株探、Yahoo JP、5ch、note、JAPAN-REIT.COM、HKEXnews、AAStocks、新浪、雪球、股吧、LIHKG、moomoo…）照該處做法。括號內是慣例發布時點。

### 4.1 日本（jp）

**A 官方／政策**
- 日銀 `boj.or.jp`：金融政策會合（年 8 次）、短觀（4/7/10/12 月）
- 10 年 JGB：財務省 `mof.go.jp/jgbs/reference/interest_rate/jgbcm.csv`（當月）、`…/data/jgbcm_all.csv`（歷史），cp932（每營業日）[2026-12]
- CPI（含民営家賃）：`stat.go.jp/data/cpi/sokuhou/tsuki/pdf/zenkoku.pdf` 固定網址每月覆寫（20 日前後）[2026-12]
- 國交省 `mlit.go.jp`：不動產價格指數（月底，落後約 3～4 個月）、地價公示／基準地價（3/9 月）、建築著工 `mlit.go.jp/report/press/content/kencha{令和年}{月2碼}.pdf`（月底）[2026-12]
- 不動產經濟研究所新築公寓：列表 `fudousankeizai.co.jp/mansion`，PDF 在 `/share/mansion/{id}/…pdf`（中旬）[2026-12]
- 東日本 REINS 月例速報：`reins.or.jp` 用 curl／Exa／Firecrawl 都失敗（憑證鏈不完整；TLS 驗證保持開啟）→ 改用 `jutaku-s.com`＋`prbase-realestate.com` 交叉核對（10 日前後）[2026-12]
- 毎月勤労統計 `mhlw.go.jp/toukei/itiran/roudou/monthly/…/houdou*.pdf`（上旬）、內閣府 GDP `esri.cao.go.jp/…/gaiyou*.pdf`（季後中旬）[2026-12]
- 經產省商業動態 `meti.go.jp/statistics/tyo/syoudou/`：首頁「更新情報」列最新一期，`curl` 要帶完整瀏覽器 User-Agent，否則回 403（速報月底、確報次月中旬）[2026-12]
- 東京 Kantei：`kantei.ne.jp/report/`，租金 `report/rent/{id}/`（月中）、70㎡ 價格 `report/70m2/{id}/`（下旬）[2026-12]
- 三鬼商事都心 5 區辦公室 ⭐：`e-miki.com/rent/assets/prt/21_{yyyyMM}.pdf`（號數月＝內容前月）[2026-12]。多為每月第 2 個週四更新，確切日看 `e-miki.com/rent/` 首頁「次回更新」。同期可補オフィスビル総研、ザイマックス總研空室月報（月初，PDF 可 curl）[2026-12]
- JNTO 訪日外客：`jnto.go.jp/news/press/{yyyyMMdd}_monthly.html`（中旬）。`curl` 用預設 User-Agent 可讀，帶瀏覽器 User-Agent 反而回 403；備援用 Exa `web_fetch_exa` [2026-12]
- 稅制大綱（12 月）、金融廳法規（不定期）

**B 研究報告**（券商報告只收公開摘要）
- 每月固定抓、可 curl [2026-12]：
  - ARES 月報 `ares.or.jp/action/monthly/pdf/ares_monthly_report_{yyyyMM}.pdf`（每月 11 日前後）
  - JPX 東證 REIT 指數 factsheet `jpx.co.jp/markets/indices/factsheets/files/102_fac2_REIT.pdf`（看 `Last-Modified`）
  - ニッセイアセット J-REIT 月報 `nam.co.jp/news/mpdf/{yyMMdd}_tjj.pdf` [2026-12]
- 智庫，官網可 curl、自行找最新一篇 [2026-12]：第一生命經研 `dlri.co.jp`、信金中金 `scbri.jp`、JREI `reinet.or.jp`、ニッセイ基礎研 `nli-research.co.jp`、三井住友トラスト基礎研 `smtri.jp`、大和總研 `dir.co.jp`。
- 顧問行：Cushman & Wakefield 東京 MarketBeat 可 curl [2026-11]；CBRE、JLL、Savills、Colliers 用搜尋找公開摘要 [2026-12]。
- 大和AM 英文月報只能取 Exa 索引 [2026-11]。

**C 新聞**：日經、Reuters／Bloomberg、東洋経済、住宅新報 `jutaku-s.com`、株探 J-REIT 市況、Yahoo JP ニュース。

**D REIT 市場**（口徑見 `stateAnalysis/references/jp.md`「REIT 市場口徑」）
- 要收的數字：
  - 東證 REIT 指數（含用途別子指數）、市場平均殖利率與 NAV 倍率（JAPAN-REIT.COM）。
  - 市場平均 LTV、出租率、增資額（ARES 月報）；日銀持有與賣出；指數納入剔除。
  - JPX 投資部門別 REIT 売買（外資、銀行、投信）：`jpx.co.jp/markets/statistics-equities/investor-type/03.html`（每月第 8 營業日 15:30，可 curl）[2026-12]。
- 指數日次：`stock-marketdata.com/reit.html`，先 curl；雲端常被重設連線，就改用 Exa `web_fetch_exa`。再交叉核對日經（日經頁是 JS）[2026-12]。
- 市場事件（增資、合併、TOB）：株探開示列表 `kabutan.jp/stock/news?code={代碼}&nmode=3`，真實發布日看連結路徑 `/disclosures/pdf/{yyyymmdd}/` [2026-11]。

**E 輿情**：5ch、X、Yahoo JP 掲示板、note、Reddit、PTT／Dcard／Mobile01。
- 5ch：板列表 `mao.5ch.io/stockb/subback.html`（cp932）找標題含「J-REIT総合」的現行串，再讀 `mao.5ch.io/test/read.cgi/stockb/{討論串 ID}/`；以貼文時間過濾窗口 [2026-12]。
- X：用 `firecrawl_search site:x.com` 找帖，再 scrape 或 Alexandria `x-com posts/lookup` 取全文。
- note：firecrawl 偶遇障害頁，加 `maxAge:0` 重抓；Reddit：r/JapanFinance 經 arctic-shift API。
- 不必試：みんかぶ沒有 J-REIT 掲示板；PTT 日本 REIT 文停在 2024 [2026-12]。

### 4.2 香港（hk）— 另跑 §5

**A 官方／政策**
- HKMA API，前綴 `https://api.hkma.gov.hk/public/market-data-and-statistics/`（路徑打錯會回 `API not found`）[2026-12]：
  - 每日隔夜／1M HIBOR、基本利率：`daily-monetary-statistics/daily-figures-interbank-liquidity?pagesize=10&sortby=end_of_date&sortorder=desc`
  - 3M HIBOR：`monthly-statistical-bulletin/er-ir/hk-interbank-ir-daily`（有延遲）
  - 連不上時改讀銀行公會 API `hkab.org.hk/api/hibor?year={YYYY}&month={M}&day={D}`（JSON，全天期當日定盤；`curl` 要帶完整瀏覽器 User-Agent，否則回 403）[2026-12]
- HKMA 貨幣與按揭統計新聞稿（每月）[2026-11]
- 差估署 RVD Excel：`rvd.gov.hk/doc/en/statistics/his_data_{n}.xls`（3 住宅租金、4 住宅售價、8 寫字樓租金、9 寫字樓售價、12 零售；「所有類別」第 29 欄；`Last-Modified`＝發布日；需 `xlrd`）（月底）[2026-12]
- 土地註冊處、統計處（零售、失業、GDP、CPI）新聞稿：經 `info.gov.hk/gia/general/{yyyyMM}/{dd}.htm` 按日索引找（只掃窗口內約 30 頁，請求最少）[2026-12]
- 中原 CCL：`hk.centanet.com/CCI/index`，漲跌號解析 `window.__NUXT__`（每週五）[2026-12]
- 美國 FOMC：`federalreserve.gov/newsevents/pressreleases/monetary{yyyyMMdd}a.htm`（年 8 次）[2026-12]
- 旅發局訪港旅客：官方數字常找不到，只有媒體摘要（月中）[2026-11]
- 施政報告、預算案、印花稅／樓市措施：`info.gov.hk`（不定期）

**B 研究報告** [2026-12]
- 可 curl：萊坊 `content.knightfrank.com` 與 Savills `pdf.savills.asia`（都要完整 PDF 網址，根目錄回 400／403）、JLL 新聞稿 `jll.com.hk`、戴德梁行新聞稿 `media-outreach.com/news/industry/property/`。
- 只能取索引：CBRE、高力（回 403）、中原研究頁（擋 `curl`）。
- 評級機構對港 REIT 的公開評論。

**C 新聞**：香港經濟日報、信報、明報、AAStocks、新浪港股、Reuters／Bloomberg、智通財經、KPMG 稅務快訊。AAStocks 冷門 REIT 列表常停在數月前 → 改用 Exa [2026-11]。

**D REIT 市場**：只收市場層級（口徑見 `stateAnalysis/references/hk.md`「REIT 市場口徑」）：全名單收盤、殖利率、市值，以及新上市、除牌、合併、大型增資等影響整體市場的 HKEXnews 公告。
- 上市 REIT 11 檔 [2026-12-24 核對]：00823 領展、02778 冠君、00778 置富、00435 陽光、00808 泓富、00405 越秀、01881 富豪、87001 匯賢（RMB）、01426 春泉、01503 招商局商業、02191 順豐（2026-12-24 最後交易，尚未除牌）。
  - 每次執行都核對新上市／除牌並改寫上一行，因為 `stateAnalysis/references/hk.md` 的市場範圍以這一行為準。
  - 02191：12-29 完成出售全部物業，終止預計 2027-01-11 前生效。
    - 清盤預計在終止後 12 個月內完成，除牌日要等清盤完成並獲港交所核准。每次執行查終止生效與除牌公告。
    - 最後交易日之後沒有市價，所以不計入市場平均殖利率與市值加權（用其餘 10 檔）；HKEXnews 公告除牌生效後才從名單刪除。
- 公告：用 `hkexnews` skill 搜尋再下載。
  - 搜尋：`hkexnews.py search --code {代號} --from {WINDOW_START} --type all --json`
  - 下載：`hkexnews.py fetch --url {search 回傳的 url} --dest {路徑} --code {代號}`。網址一律用 `search` 回傳的 `url`，因為中文版編號＝英文 +1 且多 `_c`，自己組會 404（見 hkexnews §4.1）；`Log/hkexnews_error.md` 出現 `URL_FIXED` 就代表有人自己組了網址。
- 名單＋收盤＋殖利率＋市值 [2026-12]：
  - 首選 `curl` `etnet.com.hk/www/tc/stocks/sector_reit.php`（伺服器渲染的報價、市值、周息率，一次請求）。
  - 核對 HKEX：curl `hkex.com.hk/market-data/securities-prices/real-estate-investment-trusts`，grep `return "evL…"` 取 token。
    - 再打（Referer `hkex.com.hk`）：`www1.hkex.com.hk/hkexwidget/data/getreitfilter?lang=eng&token={token}&sort=5&order=0&all=1&qid=1&callback=cb`
- 恒生 REIT 指數（HSREIT）月底值與殖利率：`curl -L` `hsi.com.hk/static/uploads/contents/en/dl_centre/factsheets/reite.pdf`（每月 PDF，只有 3 檔成分股）；日值沒有免授權來源，以上面的報價表代替 [2026-12]

**E 輿情**
- 平台：LIHKG（地產台、財經台）、香港討論區 `discuss.com.hk`、高登、雪球、東方財富股吧（`hk00823` 等）、moomoo／長橋社區、X、Reddit（r/HongKong，經 Apify）、Mobile01。PTT 不必試，因為幾乎沒有港 REIT 討論。
- 抓取工具要授權而用不了時，用 Exa 取 `discuss.com.hk/archiver/?tid-{id}.html`、LIHKG `lihkg.com/category/37` 標題快照、雪球 `/S/{代號}/news` [2026-11]。

### 4.3 其他國家（首次執行時新增 `### 4.N {國家}` 小節）
- A 官方：央行（政策利率、房貸）、統計局（CPI 房租、營建）、住房主管機關（房價、交易量）、10 年公債
- B 報告：當地 REIT 協會（Nareit、REITAS、證交所 REITs 專區）、四大顧問行季報
- C 新聞：當地主流財經媒體 2～3 家｜D REIT：交易所全名單與窗口內公告｜E 輿情：`AGENTS.md`「二、個股分析規則」§6 列的該國平台

## 5. 中國房地產（hk 必跑；cn 也適用）

優先序：官方 ＞ 國際投行／評級 ＞ 專業機構 ＞ 媒體 ＞ 論壇。同樣只收窗口內發布的資料。
- **房價**：NBS 70 城新建／二手（逐城）`stats.gov.cn/sj/zxfb/{yyyyMM}/t{yyyyMMdd}_{id}.html`，解讀頁 `/sj/sjjd/`（多在每月 15～18 日；2027 年例外：2 月 21 日、10 月 20 日）[2027-01]
- **銷售／開發**：NBS 銷售面積與金額、開發投資、新開工、到位資金、待售面積（同上）；**2 月不發布**，1～2 月合併在 3 月中旬公布
- **NBS 確切日期**：每年 12 月底公布次年「主要统计信息发布日程表」，2027 年版 `stats.gov.cn/xw/tjxw/tzgg/202612/t20261227_1966161.html` [2027-01]
- **民間價格與租金 ⭐**：中指 `cih-index.com/news/…`：百城價格、50 城租金（月初）；NBS CPI 房租（多為 9～12 日；2027 年 2 月 16 日、10 月 14 日例外）[2027-01]
- **房企**：克而瑞百強（月底）[2026-12]；萬科、碧桂園、恒大、融創等展期／重組（HKEXnews、財新、Reuters）
- **信貸**：PBOC 居民中長期貸款（月中）、LPR（20 日）
- **政策**：收儲、白名單、限購、城中村改造、土地制度（`gov.cn`、`mohurd.gov.cn`、`mnr.gov.cn`）
- **財政**：財政部土地出讓收入 `gks.mof.gov.cn/tongjishuju/…`（每月 19～20 日）[2026-12]
- **一線商辦**：萊坊各城季報 PDF、JLL、高力、戴德梁行、CBRE（季後 2～4 週）
- **機構預測**：Fitch、S&P、Moody's、UBS、GS、MS、Reuters Poll
- **輿情**：雪球、東方財富股吧房地產板塊、淘股吧、新浪股吧、X、Reddit

## 6. 執行報告與 push

1. 報告寫到 `<REPO>/Log/collectState_{CC}_Summary_{yyyyMMdd}.md`（日期用台北時間），依序包含：
   1. 窗口、資料夾檔數（新增 N／刪除 N）
   2. 各類（A～F）新增檔數與代表檔；本期重要新資料 3～5 點（只列事實與數字，附發布日）
   3. 失敗或被擋網站（來源、原因、已試過什麼）
   4. 資料缺口（窗口內無新發布的來源與最新一期日期、去重略過數）
   5. purge 刪除清單
   6. 轉檔統計（Convert2md＋convert＋保留的原檔）
   7. 使用的 MCP 與帳號級錯誤
   8. 本次 Skill 維護（沒有就寫「無」）
2. Commit `{cc}_state/`（含刪除）、`Log/collectState_*`、`Log/conversion_summary.md`、本 Skill 的修改。Commit 前跑 `git diff --cached --name-only`，確認只含 §0 第 6 條允許寫的檔。
3. Push：依 `github` Skill §1.3（先 merge 最新 `master`；雲端推工作分支並開 PR，本機推 `master`）。

## 7. Skill 維護

1. 站點有新行為（封鎖、新 API、網址改變、發布日改變）→ 改寫 §4、§5 對應那一行；合併不追加。用到某個來源就把 `[yyyy-mm]` 改成當月；失效或沒在用的直接刪。個股站點寫回 `collectStk` §4（`collectStk/references/` 對應市場檔）。
2. 只改 `.claude/`，再跑 `python3 .claude/scripts/docs_check.py sync` 鏡像到 `.agents/`，因為 Gemini 讀 `.agents/`，兩份必須完全相同。
3. `AnalysisResult.md`、`RealHousePrice.png` 列在 `state_tools.py` 的 `PROTECTED`；如果 `stateAnalysis` 改輸出檔名，就同步改這裡。
4. 窗口不可短於 1 個月，因為 `stateAnalysis` 會讀當月與上月月檔。
5. 改過 `state_tools.py` 後跑 `python3 <TOOLS> selftest`，預期 `selftest：OK`。
6. 本 Skill 依賴 `Convert2md` 的 `scripts/scan_pending.py` 第 3 個參數（掃描範圍）。
7. `*_state` 不是公司資料夾；會掃描根目錄的 Skill／Routine 要排除它。
