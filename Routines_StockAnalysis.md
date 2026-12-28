/goal

# Routines — StockAnalysis 每日輪替深度分析

> **做什麼**：依台北時間「今天是幾號」，從 §7 輪替表取出當日所有公司，逐間執行 `StockAnalysis` Skill，整份重寫 `<公司資料夾>/AnalysisResult.md`，驗收通過就 commit＋push。今天沒有對應公司（§7 寫「不執行」）就直接結束。
> **讀者**：要下買賣決定的投資人。只看第 1 段（30 秒）就知道要不要動作；看完第 1–3 段（約 3 分鐘）就能做決定（§3）。
> **執行模式**：全自動，中途不停下來問使用者；遇錯記錄後繼續，依序走完 Step 0～5。
> **分工**：本檔管「今天做誰、怎麼驗收、怎麼交付」；版面與分析細節以 `.claude/skills/StockAnalysis/SKILL.md`（下稱 SKILL）為準，本檔只摘要並標出章節。
> `hourAnalysis.md` 沿用本檔 Step 2～5，所以 Step 編號不改。

---

## 1. 不可違反規則

1. **一次只做今天**：只做今天這個執行日期的所有公司（同一天可能有多間，全部做完才收工），因為跨日會打亂輪替進度。
2. **零阻塞**：遇到逾時、被擋、API 額度用盡就記錄後繼續（§5）；停下來等人等於整輪失敗。
3. **不編造**：所有財務數據都要有來源；查不到寫「查無＋原因」，不用訓練記憶補數字、日期或連結。
4. **越重要越上面、一看就懂**：段落順序與決策區寫法依 §3（SKILL §4、§6.5），因為讀者常只看開頭。
5. **整份重寫**：每輪依 SKILL §8 重寫全檔，第一行是真實系統時間戳；把新內容接在舊內容後面等於任務失敗。
6. **實測驗收**：`check_result.py` 必須印出 `結果：0 FAIL`（含全檔 ≤ 800 行）、`sector_md.py check` 結束碼 0；不可目測或估算（Step 4）。
7. **語言**：`AnalysisResult.md` 用繁體中文，專有名詞依 SKILL §6.2 直接寫英文（`EPS`、`FCF`），不做中英對照；對話回覆依 `AGENTS.md`「四、回應語言規則」。
8. **本機優先**：財報與輿情直接讀 `<REPO_ROOT>/<公司資料夾>/`，不重複從線上倉庫下載。`<REPO_ROOT>` 是 FinancialReport repo 根目錄（Windows 本機通常是 `d:\FinancialReport`）。

---

## 2. 全域參數

- `SKILL_PATH`：`.claude/skills/StockAnalysis/SKILL.md`（內容同 `.agents/skills/StockAnalysis/SKILL.md`）。
  本檔寫的「SKILL §N」有些全文在該 Skill 的 `references/`，位置見 `SKILL_PATH` §1 開頭的「章節 → 檔案」。
- `CHECKER`：`python3 .claude/skills/StockAnalysis/scripts/check_result.py`（Windows 用 `python`，下同）。
- `OUTPUT`：`<公司資料夾>/AnalysisResult.md`。Claude、Gemini 等所有執行者共用這一份，不依模型分檔、不加日期後綴。
- `ROTATION_TABLE`：本檔 §7，提供每間公司的 `COMPANY_NAME`、`MARKET`、`COMPANY_FOLDER`、`EXTRA_ANALYSIS`。
  追蹤哪些公司、公司資料夾名稱與執行日期，以 `Routines_collectStk.md` 為唯一真實依據；兩表的「執行日期 × 公司資料夾」必須一致、順序相同。
- `TIMEZONE`：`Asia/Taipei (UTC+8)`。取日期與時間戳一律用台北時間，因為雲端容器預設 UTC，會差一天、跑錯公司。

---

## 3. 成品標準：AnalysisResult.md 要長什麼樣

### 3.1 閱讀順序（越重要越上面）

段落標題與順序照抄 SKILL §4（`check_result.py` 依標題檢查），排序鍵見 SKILL §5.4：

- **第 1 段 投資結論（30 秒）**：十欄照 SKILL §4.2——動作＋信心度、靠什麼賺錢、貴不貴、最大利多、最大風險、下一個關鍵日期、
  還沒買／已持有的人各怎麼做、跟上次比、資料與口徑。
- **第 2 段 本輪新事與你問的問題**：最重要的 3 件新事；`EXTRA_ANALYSIS` 每題一句話答案，因為這是使用者自己問的，必須在第一屏看到。
- **第 3 段 利多與風險速覽**：3–5 個利多、3–5 個風險，每則都有每股影響。
- **第 4–12 段**：關鍵數字 → 多空詳細 → 深入分析 → 財報搜尋狀態 → 股數變化 → 輿情 → 變更摘要與資料缺口 → 給 AI 看（全檔最後）。沒有第 7、13 段。
  第 1–11 段只放給人看的；給 AI 看的（計算過程、代入算式、逐則來源、股數序列、貼文編號、檔案路徑、待補清單、口徑聲明）全部放第 12 段，原段最後只留一行連結（SKILL §4）。
  第 4 段把每股數據與必備數據合成一個 4.1，同一指標只寫一條，只放結果與判讀。
  股數口徑、搜尋過程、變更摘要這類查核用資訊一律放後段，不佔第一屏。

### 3.2 一看就懂（決策區第 1–3 段，全文見 SKILL §6.5）

- 每行 ≤ 120 字元；條目標題是一句白話結論，數字放下一行；每個數字附比較對象（去年、自己 5 年中位數或同業）。
- 時間寫具體日期，不寫「持續觀察」這類空話；推估標「推估」＋一個假設；股價漲跌本身不算利多利空。
- 全檔不寫自訂合理價、目標價或買賣價位，因為合理價由使用者自己決定（SKILL §4.2）。

### 3.3 自我測試（交付前，用「沒讀過這家公司的人」的角度做一次）

- **30 秒測試**：只讀第 1 段，能說出「要不要買、現在貴不貴、最怕什麼、下一個看哪一天」。
- **3 分鐘測試**：讀完第 1–3 段，能說出「它靠什麼賺錢、這次發生什麼、我問的每一題答案、最重要的利多與風險」。
- **位置測試**：最會改變買賣決定的前 10 則資訊都在第 1–3 段。

---

## 4. 執行流程

```
Step 0  取今日日期（UTC+8）＋同步 master
Step 1  讀輪替表 → 鎖定今日公司（可能多間）
Step 2  無對應公司 → 結束；有 → 每間做前置盤點
Step 3  逐間執行 StockAnalysis Skill（深度分析 → Final Rewrite）
Step 4  逐間驗收（不過 → 就地修正後重跑本步）
Step 5  逐間 commit & push → 全部做完後回覆摘要（§6）
```

### Step 0 — 取日期與同步

1. 實際執行指令取台北時間，不憑印象：
   ```
   TZ=Asia/Taipei date "+%Y/%m/%d %H:%M:%S"      # Linux / macOS
   [TimeZoneInfo]::ConvertTimeBySystemTimeZoneId((Get-Date),'Taipei Standard Time').ToString('yyyy/MM/dd HH:mm:ss')   # Windows PowerShell
   ```
2. 同步最新資料：`git fetch origin master && git merge --no-edit FETCH_HEAD`（雲端 feature 分支也能拿到 `master` 最新內容；本機在 `master` 上用 `git pull` 也可以）。
   - 如果有未提交變更，就先 `git stash`，同步後 `git stash pop`。
   - 如果網路失敗，就重試最多 4 次（間隔 2／4／8／16 秒）；仍失敗就記錄後用本機資料繼續。

### Step 1 — 鎖定今日公司

- 取「日」（1～31），在 §7 找標題為「執行日期 {日}」的小節，取出底下**所有**公司（例：1 日、14 日各有 2 間），依表上順序執行。
- 如果該小節寫「不執行」，就直接結束。

### Step 2 — 前置盤點（每間公司各做一次；缺東西也不停下）

1. **公司資料夾**：列出 `<REPO_ROOT>/<公司資料夾>/`。如果不存在，就先查 `History/<公司資料夾>/`：
   有就讀它當資料來源，並在摘要註記「資料夾與輪替表不同步，請跑 `Routines_Move2History.md`」；兩處都沒有就建立空資料夾，記下「本機無資料，全靠 deep research」。
   報告一律寫到根目錄的 `OUTPUT`。
2. **年報／季報**：依 `index.md` §3 的檔名樣式找（新制 `*_AnnualReport_*.md`、`*_Quarter_*.md`；另有舊制、港股中期報告、台股 MOPS 原檔、美股 10-K／10-Q 等樣式）。
   缺檔照樣分析，並在第 8、11 段寫明缺哪一期與可能原因。
3. **輿情檔**：找 `{YYYY}_PublicOpinion.md`、`{yyyyMM}_輿情新聞.md`。缺檔就用 web search 補足並記錄。
4. **上一版報告**：找 `AnalysisResult.md`。不存在 → 首輪（第 1 段「跟上次比」寫 `首輪`）；存在 → 記下上一版的結論與貴不貴，供「跟上次比」使用。
5. **`EXTRA_ANALYSIS` 題數 N**：數編號題目；值為「無」時 N＝0。Step 4 驗收要用。

### Step 3 — 執行 StockAnalysis Skill

載入並執行 `SKILL_PATH`（有 `Skill` 工具就呼叫，沒有就直接讀該檔照做），參數直接取自 §7（`COMPANY_NAME`、`MARKET`、`COMPANY_FOLDER`、`EXTRA_ANALYSIS`；值為「無」時留空），輸出覆寫 `OUTPUT`。下列 § 都指 SKILL：

- **產業 Skill（必做）**：即使已有 `sector.md`，本檔每次都依 `sector-router` §2 用最新財報重新判定產業，再載入 `sector-*` Skill（§3.5），因為只有本檔負責更新已存在的 `sector.md`。
- **分析內容**：七大基本面支柱（§3.1）＋近 5 年 FCF Margin／每股 FCF 整理表與 FCF 判讀（§3.3；所有計算過程放第 12 段，不寫每股 FCF 中位數）；REIT 加配息品質（§3.4）；
  只做基本面、不做技術分析（§3.2）。同時套用 `AGENTS.md`「二、個股分析規則」，REIT 另加「三、REIT 分析規則」。
- **每股化與幣別**：所有金額每股化（§5.1）；港股／中股以 HKD 為主要幣別，`EXTRA_ANALYSIS` 明確指定其他幣別時從其指定（§5.2.1，例：87001 用人民幣）。
- **版面**：段落順序照 §4、第 1 段十欄照 §4.2、決策區寫法照 §6.5、全檔零表格（§5.3）。
- **`EXTRA_ANALYSIS`**：每題在第 2 段寫一句話答案，在第 6 段 6.1 小節寫完整六欄、代入算式放第 12 段（§4.4）；查不到也要寫「查無＋原因」。
- **其他 md**：同資料夾其他 md 有錯就就地修正（§7）。
- **Final Rewrite**：依 §8 整份重寫；第 1–2 段最後寫，因為它們是全文的濃縮；最後才蓋真實時間戳（§4.1）。
- **寫 `sector.md`（必做；不存在就建立、已存在就更新；全 repo 只有本檔可以更新已存在的檔）**：`AnalysisResult.md` 寫好後、commit 之前，依 `sector-router` §3 的格式，
  把本輪產業判定寫進 `<公司資料夾>/sector.md`；產業與比重要和報告第 6 段「產業檢核」一致，並和 `AnalysisResult.md` 放在同一個 commit。

### Step 4 — 驗收（Definition of Done）

1. **跑檢查器**（N＝Step 2 數到的題數）：
   ```bash
   python3 .claude/skills/StockAnalysis/scripts/check_result.py <公司資料夾> --extra N
   python3 .claude/skills/sector-router/scripts/sector_md.py check <公司資料夾>
   ```
   - 預期：第一個印出 `結果：0 FAIL`（結束碼 0），第二個結束碼 0。
   - 有 FAIL 就依訊息括號裡的章節修正後重跑；檢查項目清單見 SKILL §9 A。
   - WARN 逐項看：改了會更好讀就改，為了保留必要資訊而超過的可以留。
2. **人工確認**（檢查器只看版面，看不到內容對錯）：
   - [ ] 通過 SKILL §9 交付前總檢查（A 結構與時間／B 版面／C 每股化與幣別／D 內容／E 汰除與行數）。
   - [ ] 第 1 段的動作、貴不貴、最大風險互相一致（SKILL §4.2）。
   - [ ] `EXTRA_ANALYSIS` 每題都有答案與數字（查不到寫原因），第 2 段與 6.1 小節的答案一致。
   - [ ] 通過本檔 §3.3 三個自我測試；今日每間公司都做完（多公司的日期不可漏）。

### Step 5 — 交付（每完成一間就 commit＋push）

```bash
git add <公司資料夾>/
git commit -m "StockAnalysis: 執行日期 {日} - {COMPANY_NAME}"   # 例：StockAnalysis: 執行日期 7 - UHS Universal Health Services
```

- 只 add 該公司資料夾（`AnalysisResult.md`、`sector.md`、SKILL §7 修正過的同資料夾 md），不用 `git add -A`，避免帶進暫存檔或別的變更。
- **推送**依 `github` Skill §1.3：先 merge 最新 `master`，雲端推工作分支並開 PR（會自動合併進 `master`），本機推 `master`。不 force push。
- push 被拒 → `git fetch origin <分支> && git merge --no-edit FETCH_HEAD` 後重推；網路失敗的重試規則同 Step 0 第 2 點。
- （選配）執行日誌 `Log/StockAnalysis_Summary_{yyyyMMdd}.md`：本輪公司、成功／失敗、檢查器結果與實測行數、資料缺口。

---

## 5. 錯誤處理（零阻塞）

- **網頁抓取被擋或逾時** → 依 `.claude/skills/collectStk/SKILL.md` §3.1 的固定順序換工具（站點捷徑 → 內建 → Firecrawl → Bright Data → Apify → Playwright → 搜尋索引）；
  MCP 額度用盡就停用該工具改用下一個。全部失敗就寫「查無＋原因」。
- **本機沒有年報／季報** → 照樣分析，缺口寫進第 8、11 段（可用 `edinet`／`hkexnews`／`edgar`／`mops` 補下載，見 `AGENTS.md` 二 §4.3）。
- **檢查器 FAIL 修不完**（例：行數壓不下來）→ 依 SKILL §8.3.3 順序刪減，保護項目（SKILL §8.3.2）最後才動。
- **某公司整段失敗** → 標 ❌ 並記錄原因，繼續下一間，不中斷整輪。
- **git 同步或 push 失敗** → 依 Step 0／Step 5 的重試規則；仍失敗就記錄錯誤，在摘要標 ❌。

---

## 6. 最終對話回覆格式

全部公司做完後依下列格式回覆（涵蓋 SKILL §10 第 4 條要求）；每間公司的重點直接取自報告第 1 段，讓使用者不開檔也知道結論：

```
✅ StockAnalysis — YYYY-MM-DD HH:MM（UTC+8）
- 本輪：執行日期 {日}（{公司清單}）
- {COMPANY_NAME}：✅ {公司資料夾}/AnalysisResult.md {NNN} 行｜check 0 FAIL｜產業 {主 Skill}／{副 Skill}（sector.md 新建／更新；產業有無變更）
  - 結論：{動作}（信心度：{高／中／低}）｜跟上次比：{＝ 沒變／從 X 變 Y}
  - 估值：現價 {P}（{日期}）｜{主要倍數} {X} 倍（5 年中位數 {Y}、同業 {Z}）→ {便宜／合理／偏貴}
  - 最大風險：{一句話}（每股 {±X}，約 EPS 的 {±Y%}）
  - 下一個關鍵日期：{yyyy-MM-dd} {看什麼}
  - FCF：{🟢／⚪／🔴} FCF Margin 中位數 {M%}、達標 {x}/5；最新每股 FCF {W}（FCF Yield {Y%}）；缺年 {無／FY20XX}；金融業寫不適用
  - 資料缺口：{一句話}
- Git：✅ 已 push {分支}（PR #{N}；本機 push master 時省略）
- 下一輪：執行日期 {日+1}（{下輪公司}）
```

---

## 7. 每日輪替表（Rotation Table）

> 與 `Routines_collectStk.md` 的「執行日期 × 公司資料夾」一致、順序相同。增刪公司時先改那張表，再同步本表（見 `README.md`「新增一間公司」）；`EXTRA_ANALYSIS` 是使用者自己指定的問題，照原文傳入，不改寫。

### 執行日期 1

**02318中國平安**
- `COMPANY_NAME`：02318 中國平安（中股: 601318 中國平安）
- `MARKET`：港股/中股
- `COMPANY_FOLDER`：02318中國平安
- `EXTRA_ANALYSIS`：
  1. 市佔率、競爭對手
  2. 房地產曝險分析，每股化
  3. 中國平安各獲利來源佔 EPS 的比重
  4. 如果財務數據單位是人民幣時，要轉成港幣
  5.過去5年，每年OPAT，港幣


**2971ES-CON日本REIT**
- `COMPANY_NAME`：2971 ES-CON日本REIT
- `MARKET`：日股
- `COMPANY_FOLDER`：2971ES-CON日本REIT
- `EXTRA_ANALYSIS`：
  1. 物件都在哪裡？市中心嗎？

### 執行日期 2

**00941中國移動**
- `COMPANY_NAME`：00941 中國移動（中股: 600941 中國移動）
- `MARKET`：港股/中股
- `COMPANY_FOLDER`：00941中國移動
- `EXTRA_ANALYSIS`：
  1. 如果財務數據單位是人民幣時，要轉成港幣
  2. AI 算力佔營收多少%？EPS 多少？

### 執行日期 3

**01426春泉Reit**
- `COMPANY_NAME`：01426 春泉產業信託 REIT
- `MARKET`：港股
- `COMPANY_FOLDER`：01426春泉Reit
- `EXTRA_ANALYSIS`：
  1. 每股營業現金流量、每股營運現金流（FFO）、每股調整後營運現金流（AFFO）
  2. 所有財務數據都要換算成每股多少港幣
  3. 每年收的管理費用是怎麼算的，佔淨值百分比是多少？
  4. 土地使用權到期後，到時續期要每股多少錢？有什麼風險？如果無法續期，每股可拿回多少錢？
  5. 預期何時 EPS 可以回正？

### 執行日期 4

**9435光通訊**
- `COMPANY_NAME`：9435 光通訊
- `MARKET`：日股
- `COMPANY_FOLDER`：9435光通訊
- `EXTRA_ANALYSIS`：
  1. 新增/減少哪些投資標的

### 執行日期 5

**3445RS**
- `COMPANY_NAME`：3445 RS科技
- `MARKET`：日股
- `COMPANY_FOLDER`：3445RS
- `EXTRA_ANALYSIS`：
  1. 未來三年總產能規劃，總產能增加百分比（%），EPS 預估

### 執行日期 6

**7203Toyota**
- `COMPANY_NAME`：7203 Toyota（美股 ADR: TM）
- `MARKET`：日股/美股
- `COMPANY_FOLDER`：7203Toyota
- `EXTRA_ANALYSIS`：
  1. 自駕車計劃？中國與特斯拉自駕車對 TM 未來 EPS 的影響？TM 有無因應計劃？
  2. 美國關稅對 EPS 影響？關稅稅率是多少？
  3. 每股日元化
  4. 未來 2 年 EPS 預估

### 執行日期 7

**UHS**
- `COMPANY_NAME`：UHS Universal Health Services
- `MARKET`：美股
- `COMPANY_FOLDER`：UHS
- `EXTRA_ANALYSIS`：
  1. 大而美法案（One Big Beautiful Bill Act）對 UHS 影響，EPS 會掉多少？
  2. 未來 3 年 EPS 預估

### 執行日期 8

**2832台產**
- `COMPANY_NAME`：2832 台產
- `MARKET`：台股
- `COMPANY_FOLDER`：2832台產
- `EXTRA_ANALYSIS`：
  1. 台北火車站前館前路都更完會貢獻多少 EPS
  2. 承德路新總部進度
  3. 未來 3 年 EPS 預估

### 執行日期 9

**8433弘帆**
- `COMPANY_NAME`：8433 弘帆
- `MARKET`：台股
- `COMPANY_FOLDER`：8433弘帆
- `EXTRA_ANALYSIS`：
  1. 未來 3 年 EPS 預估
  2. US 關稅對 EPS 影響
  3. 產線轉移到東南亞進度？效益？
  4. 越南輸美關稅對 EPS 影響
  5. 弘帆前 5 大客戶是誰？營收集中度多少？
  6. 髮飾配件 vs 小家電/電子代工之營收占比與毛利率差異？
  7. 新台幣每升值 1% 對 EPS 影響多少？（匯率敏感度）
  8. 自有品牌（Daylite 等）占比與毛利率 vs OEM 業務差異？
  9. 越南廠什麼時候蓋的？每股折舊多少？預估何時折舊結束？
  10. 越南廠獲利為每股多少？

### 執行日期 10

**4417金洲**
- `COMPANY_NAME`：4417 金洲
- `MARKET`：台股
- `COMPANY_FOLDER`：4417金洲
- `EXTRA_ANALYSIS`：
  1. 未來三年魚網訂單預估對 EPS 影響
  2. 挪威未來 3 年訂單展望對 EPS 影響

### 執行日期 11

**2881富邦金**
- `COMPANY_NAME`：2881 富邦金
- `MARKET`：台股
- `COMPANY_FOLDER`：2881富邦金
- `EXTRA_ANALYSIS`：
  1. 未來 2 年 EPS 預估
  2. 最新累積 EPS

### 執行日期 12

**2249湧盛**
- `COMPANY_NAME`：2249 湧盛
- `MARKET`：台股
- `COMPANY_FOLDER`：2249湧盛
- `EXTRA_ANALYSIS`：
  1. 湧盛前 5 大客戶是誰？
  2. 出口比重多少？
  3. 未來三年 EPS 預估
  4. 未來電動車時代對其 EPS 影響？

### 執行日期 13

不執行（無對應公司）。

### 執行日期 14

**6121新普**
- `COMPANY_NAME`：6121 新普
- `MARKET`：台股
- `COMPANY_FOLDER`：6121新普
- `EXTRA_ANALYSIS`：
  1. 未來三年 EPS 預估
  2. 未來三年世界筆電預估銷售量
  3. AES-KY 佔 EPS 比重？

**AES-KY**
- `COMPANY_NAME`：6781 AES-KY
- `MARKET`：台股
- `COMPANY_FOLDER`：AES-KY
- `EXTRA_ANALYSIS`：無

### 執行日期 15

**87001匯賢Reit**
- `COMPANY_NAME`：87001 匯賢產業信託 REIT
- `MARKET`：港股
- `COMPANY_FOLDER`：87001匯賢Reit
- `EXTRA_ANALYSIS`：
  1. 最新一期配息（人民幣）換算出來的年殖利率是多少
  2. 人民幣負債佔總負債比重（%）
  3. 港幣負債佔總負債比重（%）
  4. 港幣債務轉置成人民幣債務計劃，對配息影響
  5. 港幣債務還剩多少（單位: 人民幣）？多久可還完
  6. 所有財務數據都要換算成每股多少人民幣（e.g. 債務每股多少人民幣）
  7. 每年收的管理費用是怎麼算的，佔淨值百分比是多少？
  8. 土地使用權到期後，到時續期要每股多少錢？有什麼風險？如果無法續期，每股可拿回多少錢？
  9. 預期何時 EPS 可以回正？

### 執行日期 16

**3451東誠REIT**
- `COMPANY_NAME`：3451 東誠REIT
- `MARKET`：日股
- `COMPANY_FOLDER`：3451東誠REIT
- `EXTRA_ANALYSIS`：
  1. 租金佔配息比重
  2. 配息佔EPS比重
  3. 風險

### 執行日期 17

**1521大億**
- `COMPANY_NAME`：1521 大億
- `MARKET`：台股
- `COMPANY_FOLDER`：1521大億
- `EXTRA_ANALYSIS`：
  1. 跟小糸製作所（Koito，7276）關係
  2. 吳家未來還會繼續經營大億嗎？
  3. 經營權交給小糸製作所後，EPS還會弱化嗎？毛利率會變低嗎？
  4. 為什麼EPS從2019高峰掉到2026 1.X
  5. 外銷和內銷各佔營收及EPS比重
  6. 前五大客戶各佔營收和EPS比重
  7. 外銷只能賣給小糸製作所嗎？毛利率多少?跟內銷毛利率比呢
  8. 以後會被小糸製作所併購嗎？
  9. Stellantis（北美）車燈都跟誰買？為什麼會跟大億買？各佔比重

### 執行日期 18

**CF**
- `COMPANY_NAME`：CF Industries
- `MARKET`：美股
- `COMPANY_FOLDER`：CF
- `EXTRA_ANALYSIS`：無

### 執行日期 19

**EVTC**
- `COMPANY_NAME`：EVTC EVERTEC
- `MARKET`：美股
- `COMPANY_FOLDER`：EVTC
- `EXTRA_ANALYSIS`：
  1. 收購 Sinqia 與 Dimensa 帶來的 D&A 攤銷、債務與整合成本對 GAAP EPS 的衝擊
  2. 主要客戶 Popular 續約折扣與 2026 年資安集體訴訟事件對 GAAP EPS 的影響

### 執行日期 20

**4979OAT**
- `COMPANY_NAME`：4979 OAT Agrio
- `MARKET`：日股
- `COMPANY_FOLDER`：4979OAT
- `EXTRA_ANALYSIS`：
  1. 各產品市占率？
  2. 各產品各提供多少 EPS
  3. 競爭對手
  4. 國際和日本市占率
  5. 產品銷往哪些國家？比重？
  6. 各國市占率？
  7. 前五大客戶？都是哪些國家
  8. 綠色商品是指什麼？
  9. 有什麼投資風險嗎？
  10. 輿情對 4979 OAT 產品的評價，優缺點

### 執行日期 21

**2989東海道REIT**
- `COMPANY_NAME`：2989 東海道REIT
- `MARKET`：日股
- `COMPANY_FOLDER`：2989東海道REIT
- `EXTRA_ANALYSIS`：
  1. 物件都在哪裡

### 執行日期 22

**03606福耀玻璃**
- `COMPANY_NAME`：03606 福耀玻璃（中股: 600660 福耀玻璃）
- `MARKET`：港股/中股
- `COMPANY_FOLDER`：03606福耀玻璃
- `EXTRA_ANALYSIS`：
  1. 未來 5 年產能規劃，對 EPS 影響
  2. AI 自駕車對玻璃需求影響？對 EPS 影響？
  3. 每股化，港幣

### 執行日期 23

**01816中廣核電力**
- `COMPANY_NAME`：01816 中廣核電力（中股: 003816 中廣核電力）
- `MARKET`：港股/中股
- `COMPANY_FOLDER`：01816中廣核電力
- `EXTRA_ANALYSIS`：
  1. 未來 10 年每年新增核電機組，每機組貢獻多少 EPS
  2. 未來 10 年 EPS 預估
  3. 未來 10 年每股配息預估
  4. 每股化，港幣

### 執行日期 24

**3492MIRARTH**
- `COMPANY_NAME`：3492 MIRARTH不動產投資法人
- `MARKET`：日股
- `COMPANY_FOLDER`：3492MIRARTH
- `EXTRA_ANALYSIS`：
  1. 物件都在哪裡

### 執行日期 25

**6279胡連**
- `COMPANY_NAME`：6279 胡連
- `MARKET`：台股
- `COMPANY_FOLDER`：6279胡連
- `EXTRA_ANALYSIS`：無

### 執行日期 26

**1264德麥**
- `COMPANY_NAME`：1264 德麥
- `MARKET`：台股
- `COMPANY_FOLDER`：1264德麥
- `EXTRA_ANALYSIS`：無

### 執行日期 27

**3455醫療保健投資法人**
- `COMPANY_NAME`：3455 醫療保健投資法人
- `MARKET`：日股
- `COMPANY_FOLDER`：3455醫療保健投資法人
- `EXTRA_ANALYSIS`：
  1. REIT 配息品質與「REIT分析規則」必備數據（依 SKILL §3.4）

### 執行日期 28

**01044恒安國際**
- `COMPANY_NAME`：01044 恒安國際（美股 ADR: HEGIY）
- `MARKET`：港股
- `COMPANY_FOLDER`：01044恒安國際
- `EXTRA_ANALYSIS`：
  1. 七度空间：卫生巾評價，有什麼負評（缺點）嗎？
  2. 心相印：生活用纸評價，有什麼負評（缺點）嗎？
  3. 安儿乐/Q·MO：婴儿纸尿裤品評價，有什麼負評（缺點）嗎？

### 執行日期 29

**00883中國海洋石油**
- `COMPANY_NAME`：00883 中國海洋石油（中股: 600938 中國海洋石油）
- `MARKET`：港股/中股
- `COMPANY_FOLDER`：00883中國海洋石油
- `EXTRA_ANALYSIS`：
  1. 油價對 EPS 的影響
  2. 油價 50 美元，預估 EPS 多少
  3. 油價損益平衡點
  4. 未來油價預估
  5. 未來三年 EPS 預估
  6. 與 00857 中石油、00386 中石化兩家公司比較投資價值

### 執行日期 30

**02633雅各臣科研製藥**
- `COMPANY_NAME`：02633 雅各臣科研製藥
- `MARKET`：港股
- `COMPANY_FOLDER`：02633雅各臣科研製藥
- `EXTRA_ANALYSIS`：
  1. 為什麼 PE 這麼低？
  2. 競爭對手有誰？市佔率？
  3. 提供學名藥嗎？為什麼香港市佔率這麼高？沒人跟他搶市場嗎？
  4. 香港有健保嗎？是怎麼跟雅各臣科研製藥買藥？為什麼只跟他買？
  5. 滿貫集團（Tycoon Group，03390）與 YNBY（00030）投資衝擊，對 EPS 和淨值影響

### 執行日期 31

不執行（無對應公司）。
