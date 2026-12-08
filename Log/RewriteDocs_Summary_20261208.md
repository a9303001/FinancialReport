# RewriteDocs 執行報告 — 2026-12-08（台北時間）

> 依 `Routines_RewriteDocs.md` 執行。A 組（`AGENTS.md`）已在 2026-12-02（f2aa3b5）完成，本輪完成 B～G 組。
> 分支：`ccr-442d578f-g7wblr`（每次 push 由 `.github/workflows/auto-merge.yml` 自動合併進 `master`）。

## 1. 總覽

- 範圍內檔案：根目錄 md 10 個（本檔規格 `Routines_RewriteDocs.md` 除外）＋ `.claude/skills/**/*.md` 39 個＋ `llms.txt`。
- 總行數：7,462 → 7,365（−97）。內容有改寫、但行數持平的檔案不列出。
- 行數有變的檔案：
  - `StockAnalysis/SKILL.md` 964 → 911
  - `collectStk/SKILL.md` 448 → 441
  - `ArrangePublicOpinionMd/SKILL.md` 227 → 223
  - `Convert2md/SKILL.md` 118 → 112
  - `rg/SKILL.md` 66 → 65
  - `sector-router/SKILL.md` 230 → 236（+6，原因見 §3 B 組）
  - `sector-banks` 128 → 124、`sector-semiconductors` 109 → 105、`sector-software` 103 → 100、`sector-telecom` 100 → 97、`sector-utilities` 109 → 105
  - `index.md` 429 → 415
- 行數持平但有改寫：`edinet`、`edgar`（含 `references/lessons.md`）、`hkexnews`、`mops`（含 `references/sources.md`）、`collectState`、`stateAnalysis`、collectStk 的 4 個 `references/sites_*.md`、`sector-energy`、`sector-industrials`、`sector-autos`、`sector-real-estate`、`llms.txt`。
- Commit（依組別）：G 部分（index／llms.txt）、F、B、E、D、C，最後是 G 收尾＋本報告。

## 2. 驗證結果（全部做完後實跑）

- `selfcheck.py --fix` → `0 error, 0 warning, 4 fixed`（同步 C 組鏡像）；之後再跑 `selfcheck.py` → `0 error, 0 warning, 0 fixed`
- `state_analysis_tools.py selftest` → `✅ 0 個 FAIL｜WARN 0`
- `sector_md.py check` → 結束碼 0
- `diff -rq .claude/skills .agents/skills` → 沒有輸出（鏡像完全相同）
- `edgar`／`edinet`／`hkexnews`／`mops` 的 `selftest --offline` → 4 支都是「全部通過」
- `check_result.py selftest` → `35/35 PASS`；`check_result.py UHS 02318中國平安` → 0 FAIL（E 組實跑）
- frontmatter 檢查（name ＝資料夾名、description ≤ 1024 字元）→ 30 個 Skill 全部 OK
- 引用地圖：`refs_before` 249 筆；`refs_after` 逐筆比對目標章節，唯一沒對到標題的是 `collectStk §5.1`，它是 collectStk §5 表格裡的一列，原本就是這樣，引用有效。所有被引用的編號章節都還在。
- 兩張輪替表（`Routines_collectStk.md`、`Routines_StockAnalysis.md`）的「執行日期 × 公司資料夾」逐列比對一致（32 列，另有 31 日 Skip 列）。

## 3. 各檔修改重點

### G 組（根目錄，本輪由主代理處理）
- `index.md` §6：刪掉和 `README.md`「各 AI 模型讀取指引」重複的模型表，改成引用 README，保留「共通守則」與 §6 編號；`last_updated` 改為 2026-12-08。
- `llms.txt`：index 的描述從 per-model crawl guide 改成 shared reading rules，和 index 現況一致。
- `README.md`、`Routines_collectStk.md`、`Routines_StockAnalysis.md`、`Routines_Move2History.md`、`Routines_hk_state.md`、`Routines_jp_state.md`、`hourAnalysis.md`、`CLAUDE.md`：已符合 §2 寫法標準，A～F 改完後的 Skill 名、章節號、指令都和這些檔一致，所以沒有修改。

### B 組（子代理報告原文）

#### 報告片段 — B 組（sector-router 與 18 個 sector-*）

##### 1. 各檔行數（改前 → 改後）

- sector-router：230 → 236（+6，原因見下方「待確認」第 1 項）
- sector-banks：128 → 124
- sector-semiconductors：109 → 105
- sector-software：103 → 100
- sector-telecom：100 → 97
- sector-utilities：109 → 105
- 其他 13 檔行數不變：autos 106、business-services 110、consumer-goods 101、consumer-services 112、energy 111、hardware 101、healthcare 131、industrials 116、insurance 109、materials 101、media 94、real-estate 98、reits 114
- B 組合計：2183 → 2170（−13）
- 這些資料夾沒有 SKILL.md 以外的 .md。

##### 3. 各檔修改重點

- **sector-router**：§7 重寫統一骨架：固定的開頭兩行引言範本、§8 之後的順序、結尾「參考來源／經驗補充」範本，並寫明既有例外（banks §8/§10/§11、insurance §8、reits §4 插入物業類型後順延一號）與保留編號的原因（`sector.md` scope 寫死編號）。新增「用詞」規則（主產業「載入」、副產業「加載」、引用寫成 `` `Skill` §N ``）。§1.1「不為寫 sector.md 新建資料夾」和 §1 步驟 5 重複，合併進步驟 5；§7「不在 Skill 寫個股」和 §1.1 重複，改成引用 §1.1。版面限制改成涵蓋各 `sector-*`。
- **sector-semiconductors／software／telecom／utilities**（舊格式的 4 檔）：引言改成和其他 14 檔一致的「目的與用法＋相關」（software、telecom 補了「相關」行，指向 router §4 已列出的相鄰 Skill）；`router §5` 簡寫改成 `` `sector-router` §5 ``；`StockAnalysis` 引用加上反引號；專有名詞第一次出現補成「中文（English）」（ASP、book-to-bill、ARR、NRR、GRR、RPO、DSO、CAC、RSU、PPA、VIE、ARPU、EBITDA margin、FFO、DDM、EUV、IDM 等）；拿掉參考來源／經驗補充上方的說明引言（已集中在 router §7）；semis §8「中國」改成「中國／香港」；telecom「新興市場」改成「其他新興市場」，排在最後。
- **sector-telecom／utilities**：拿掉實際公司名稱，因為 router §1.1 規定 sector-* 不寫實際個股（中國移動／中國電信／中國聯通 → 三大國營電信；中國鐵塔 → 國營電塔公司；樂天行動 → 第四家業者；印尼電信 → 東南亞國營電信；台電 → 國營電力公司；中廣核 → 核電營運商）。其中中國移動、中廣核在本 repo 都有公司資料夾。
- **sector-software §7、sector-utilities §7**：反面寫法改成正面寫法（「不要用 non-GAAP EPS 直接算 PE 而不說明」→「如果用 non-GAAP EPS 算 PE，必須寫明口徑並說明加回項目」；「不要單用 FCF yield」→「用配息 ÷ FFO 取代單看 FCF yield，因為 FCF 天生為負」），意思不變。software §6 併購成長紅旗補上「見 `sector-router` §5.5」。
- **sector-banks §8**：負債比率、OPM、FCF、5 年 ROE 四項各寫了兩遍，措辭略有不同，合併成一組四條，保留兩個版本的全部內容（OPM 替代指標同時列效率比與稅前淨利 ÷ 淨收益；FCF 行同時寫 5 年每股 FCF 中位數與不適用原因）。
- **sector-energy §7／sector-industrials §7**：「絕不」「嚴禁」改成平實語氣，補原因與引用 `sector-router` §5.6。
- **sector-autos**：引言「另載」→「加載」。**sector-real-estate**：簡體「与」→「與」。
- 其他 9 檔（business-services、consumer-goods、consumer-services、hardware、healthcare、insurance、materials、media、reits）已經符合統一骨架與用詞，檢查後不需修改。

##### 4. 刪除項目

- banks §8 的 4 條重複寫法（內容已併入保留的 4 條）。
- router §1.1 第 4 條（併入 §1 步驟 5）、router §7 第 1 條的重複敘述（改成引用 §1.1）。
- 4 個舊格式 sector 檔「參考來源」「經驗補充」上方的說明引言（同樣的內容在 router §7）。
- 經驗補充條目：18 檔原本都是「（尚無）」，沒有任何經驗條目或 [yyyy-mm] 標記被刪除。

##### 5. 規則語意變更

- 無。telecom／utilities 改成泛稱公司名稱，是為了符合既有的 router §1.1 規則，市場結構描述的意思不變。

##### 6. 範圍外修改

- 無。沒有改 sector_md.py（它只讀 `sector-*` 資料夾名稱當作合法 Skill 清單，不解析 SKILL.md 內容，因此和本次重寫相容）。沒有改 .agents/skills。

##### 7. 待使用者確認

1. router 從 230 行變成 236 行（+6）：§7 補上了原本缺少的引言／結尾範本與編號例外清單（banks、insurance、reits），因為 4 個 sector 檔就是因為缺少這些才寫出不同格式。整組 B 合計仍減少 13 行。
2. 經驗補充的日期格式：router §7 規定 `- yyyy-MM-dd｜學到什麼`，Routines_RewriteDocs 寫的是 `[yyyy-mm]` 驗證標記。目前沒有任何條目，所以保留 router 原格式，沒有改。建議統一成其中一種。
3. sector-reits 在 §4 插入「物業類型重點」，因此財報三表～檢核清單（§5～§11）和其他 17 檔差一號。為了不改編號（sector.md scope 與其他 Skill 引用 reits §3、§4），只在 router §7 寫明例外。以後如果要對齊，必須同時改所有 scope 與引用。
4. telecom／utilities 的公司名稱已改成泛稱；如果使用者希望保留具體例子，建議改寫在公司資料夾的 sector.md，不要寫在 Skill。

##### 驗證

- `python3 .claude/skills/sector-router/scripts/sector_md.py check` → 檢查 29 個，失敗 0 個，結束碼 0
- 規格 §5 步驟 3 的 frontmatter 檢查 → 19 個 sector-* 全部 OK（name 與資料夾名稱相同，description ≤1024，description 沒有修改）
- 章節編號：19 檔改前改後的編號標題清單逐一比對完全相同；被引用的 router §2、§2.3、§3、§3.2、§3.4、§5、§5.5、§5.6、§6、§6.1、§6.2、§7，以及 banks §10、autos §3.2、telecom §3/§6、utilities §9、reits §3/§4、industrials §3.4、healthcare §3.6、software §9 都還在
- `python3 .claude/skills/collectStk/scripts/selfcheck.py`（不帶 --fix）→ B 組只有 10 個 E4 鏡像差異（sector-autos、banks、energy、industrials、real-estate、router、semiconductors、software、telecom、utilities），等主代理執行 --fix 同步；其他錯誤屬於 C／D 組的鏡像（collectStk、edgar、edinet），不是 B 組造成的
- 規則清單與問題清單：$SCRATCH/rules/sector-*__SKILL.md.md（19 檔）；原檔備份：$SCRATCH/orig_B/

### C 組（子代理報告原文）

#### 報告片段 — C 組（edinet、edgar、hkexnews、mops）

##### 1. 各檔行數（改前 → 改後）
- `.claude/skills/edinet/SKILL.md`：162 → 162
- `.claude/skills/edgar/SKILL.md`：165 → 165
- `.claude/skills/edgar/references/lessons.md`：30 → 30
- `.claude/skills/hkexnews/SKILL.md`：185 → 185
- `.claude/skills/mops/SKILL.md`：181 → 181
- `.claude/skills/mops/references/sources.md`：45 → 45
- 合計 768 → 768（沒有變長）

##### 3. 各檔修改重點
- 4 個 SKILL.md 共通（統一寫法）：
  - 開頭統一成「目的段 → 輸入／產出（附錯誤報告章節）／流程（都含「既有檔略過」）／腳本 → 指令別名（補一句 macOS／Linux 可用 `python3`）」。
  - §1 標題統一為「執行流程（依序執行）」；條件句改成「如果……就……；否則……」；「經驗回寫與自我修正」步驟、「提交」步驟（被 collectStk 呼叫時由 collectStk 統一 push）寫法統一。
  - §1.1「不可違反規則」補上原因（例：key 放 repo 外是因為 `settings.local.json` 有被追蹤）。
  - §4 錯誤表「要做的事」動詞統一（用 `lookup` 確認、依 §9 自我修正）。
  - §9.2 七步統一：步驟 2「在 selftest 補案例」、步驟 3「跑線上 selftest → 預期全部 PASS」、步驟 4 鏡像同步（手動複製或 collectStk `selfcheck.py` 修正模式，見 collectStk §10）、步驟 6 commit 前綴 `fix(<skill>):`／`docs(<skill>):` 並 push、步驟 7「如果修不好，就……」；Convert2md 連帶修正的那一行統一寫法。
- edinet：「collectStk 的日股財報（§7.4）」改成明確的「collectStk §7.4」；§9.1 改成一段話寫完三種去處；`download` 參數拆成兩行好讀。
- edgar：§9.2 步驟 4 補上 selfcheck 同步方式；`lessons.md` 檔頭改寫成「用途／格式／寫入／維護」，A～D 標題與 14 條經驗原文不動（`lesson` 指令靠 key 比對改寫，所以條目字串不改）。
- hkexnews：description 拿掉 Markdown 粗體（**一律英文版優先**）；§9.1／§9.2 標題刪掉過時括號「collectStk 稱 §9A／§9B」（collectStk 現在寫 hkexnews §9、§9.1）；§8 LEARN 區塊（8 條）逐字保留。
- mops：§0 標題改「背景：為什麼這樣設計」；文中「script」統一成「腳本」（description 保留原字）；§9.2 步驟 6 補「並 push」與 `docs(mops):`；`sources.md` 檔頭改寫、§S1 第一列把「不可嘗試繞過…」從「狀況」欄移到「做法」欄（一件事只寫一次）。

##### 4. 刪除項目
- hkexnews §9.1、§9.2 標題的「（collectStk 稱 §9A）」「（collectStk 稱 §9B）」：已過時，collectStk SKILL.md 現在寫 `hkexnews §9`、`hkexnews §9.1`。
- 沒有刪任何經驗條目或規則；變更紀錄筆數都 ≤ 5（edinet 3、edgar 1、hkexnews 3、mops 1），照留。

##### 5. 規則語意變更
- mops §9.2 步驟 6：原本只寫「commit 以 `fix(mops):` 開頭」，改為「`fix(mops):`（純經驗更新用 `docs(mops):`）開頭並 push（被 collectStk 呼叫時由 collectStk 統一 push）」。依據：同檔 §1 步驟 12 原本就要 push，另外 3 個下載 Skill 也這樣寫；屬於把同檔兩處寫法對齊。
- edinet／edgar／hkexnews §9.2 步驟 4：在原本的「手動複製」之外，補上可以用 collectStk `selfcheck.py` 修正模式同步（這是 mops 原本就有的寫法，也是 selfcheck.py 的實際行為）。為了不觸發 selftest 的參數檢查，這 3 個檔不寫出 `--fix` 字樣（edinet、hkexnews 的 selftest 會把文件裡每個 `--xxx` 拿去對自己的 CLI）。
- edinet／hkexnews／mops §9.2 步驟 4：「再跑一次 selftest」明確寫成 `selftest --offline`（mops 原本就是這樣寫）。

##### 6. 範圍外修改
- 無。腳本、json、`.agents/skills/` 都沒有動。
- 附帶產物：跑 selftest 時，因為 `.agents` 鏡像還沒同步，腳本自動在 `Log/edgar_error.md`、`Log/edinet_error.md`、`Log/hkexnews_error.md`、`Log/mops_error.md` 寫了 `SELFTEST_FAIL`（鏡像不一致）紀錄。這 4 個檔目前是 untracked，有些紀錄是其他組跑 selfcheck 時產生的。建議主代理在 `selfcheck.py --fix` 之後決定刪掉或不要 commit。

##### 7. 待使用者確認
1. edinet §3 寫死雲端環境 ID（`env_01VgVNgx…`、`env_01QaMJgj…`）。這些是環境實況，無法從 repo 驗證是否仍正確，所以保留原文。
2. mops §4 路徑表 `apify_rest` 仍標 `[未驗證：2026-11 尚未設 token]`。是否已設 token，請使用者確認。
3. 4 個 Skill 的指令別名都用 `python`（Windows 習慣）。這次只補一句「macOS／Linux 可用 `python3`」，沒有全面改成 `python3`。如果要統一成 `python3`，請確認。

##### 驗證
- frontmatter 檢查（Routines_RewriteDocs §5 步驟 3 的腳本）：edinet 240 字、edgar 290、hkexnews 366、mops 337 字元，4 個都 `OK`。
- 在實際 repo 跑 `python3 .claude/skills/{edinet,edgar,hkexnews,mops}/scripts/*.py selftest --offline`：唯一的 FAIL 是「鏡像一致」（`.agents` 還沒同步，符合預期）；SKILL.md↔CLI 子指令與參數、lessons.md A～D 四節、hkexnews LEARN 標記與 13 種 `--type` 與 v2.0.0、mops 10 條路徑名全部 PASS。
- 模擬同步後驗證：把 repo 複製到 `$SCRATCH/sim`，將 4 個 Skill 同步到 `.agents`，再跑 `selftest --offline` 與線上 `selftest`，4 支都是「[selftest] 全部通過」、結束碼 0（線上 EDINET／SEC／HKEXnews／TWSE OpenAPI 都通）。驗完已刪掉 sim。
- `python3 .claude/skills/collectStk/scripts/selfcheck.py`（不帶 --fix）：8 個 error 全部是 E4 鏡像差異，以及因鏡像差異造成的 E6～E9 selftest 失敗；0 warning；沒有 § 引用斷掉。
- 章節編號：edinet／edgar／hkexnews 的 §1～§10（含 §5.x、§9.1、§9.2）、mops 的 §0～§10（含 §3.x、§4.x、§7.x、§9.x）、sources.md 的 §S1～§S4 全部保留。外部引用的 edinet §5／§9、edgar §9、hkexnews §2／§3／§8／§9／§9.1、mops §4／§9 都還在，意思沒變。

### D 組（子代理報告原文）

#### RewriteDocs — D 組報告（collectStk、Convert2md、ArrangePublicOpinionMd、rg）

##### 1. 行數（改前 → 改後）
- `.claude/skills/collectStk/SKILL.md`：448 → 441（上限 450）
- `.claude/skills/collectStk/references/sites_hk_cn.md`：50 → 50
- `.claude/skills/collectStk/references/sites_jp.md`：31 → 31
- `.claude/skills/collectStk/references/sites_tw.md`：77 → 77
- `.claude/skills/collectStk/references/sites_us_global.md`：62 → 62（references 每檔 ≤150）
- `.claude/skills/Convert2md/SKILL.md`：118 → 112
- `.claude/skills/ArrangePublicOpinionMd/SKILL.md`：227 → 223
- `.claude/skills/rg/SKILL.md`：66 → 65
- 合計 1079 → 1061

##### 2. 驗證
- `python3 .claude/skills/collectStk/scripts/selfcheck.py`（真實 repo，不帶 --fix）：11 error、0 warning；全部是鏡像差異：E4 ×8（ArrangePublicOpinionMd、Convert2md、collectStk、rg ＝本組；StockAnalysis、edgar、edinet、hkexnews ＝他組）＋ E6/E7/E8 各 1（edinet／hkexnews／edgar selftest 只 FAIL「鏡像一致」）。無 E1、E2、E3、W1、W2。
- 鏡像模擬：把 `.claude/skills` 複製到 `$SCRATCH/simD/.claude/skills` 與 `$SCRATCH/simD/.agents/skills`（加 AGENTS.md、.gitignore）後在該處跑 selfcheck → `[selfcheck] 0 error, 0 warning, 0 fixed`。
- frontmatter 檢查（規格 §5 步驟 3 的腳本）：collectStk、Convert2md、ArrangePublicOpinionMd、rg 皆 `OK`（description 長度 394／189／126／154）。
- 被引用章節：collectStk §3.0、§7.1～§7.7、§8.3、§8.5、§9、§10、§10.4 仍在 SKILL.md；§4.4（sites_jp.md `## §4.4`）、§5.1（sites_tw.md `## §5.1`）仍在 references；ArrangePublicOpinionMd §7 仍在（腳本 `arrange_public_opinion.py` 引用）。selfcheck E2（含其他 skill 對 collectStk §X 的引用）0 錯。
- 未改任何腳本，不需 py_compile。

##### 3. 各檔修改重點
- collectStk/SKILL.md：開頭改成「目的／輸入／產出」；§0 改寫成「規則＋原因」並拿掉「違反任一條 = 任務失敗」；§3.1 規則表與 §10.3 可改／不可改表改為條列；去掉「不要／不可／一定要／粗體強調」改成正面寫法並補原因（§3.3 背景下載、§9 SCOPE、§10.2 只寫有證據的修正）；§6、§7.2、§7.7、§8.1 拆成條列／編號步驟；統一「公司資料夾」「輿情與新聞」用詞；刪掉 8 條 `---` 分隔線以守住行數；§10.4 第 4 條固定編號清單補上 §3.6、§9（實際被引用）。
- collectStk/references/*.md：屬經驗庫，每一列與 `[yyyy-mm]` 原樣保留；只把「**不可**／**必帶**／**必填**／不要用」改成平實或「禁止＋替代」同句寫法（jp JAPAN-REIT TLS、hk_cn 雪球 waitFor、§5.4 指引、§7.3-HK 新浪；us_global yfinance 新聞、Reddit 關鍵字、bing；tw cnyes 舊端點、秒／毫秒、cursor）。
- Convert2md/SKILL.md：與三支腳本 `--help`／原始碼核對一致（參數、SKIP_DIRS、CID 門檻 5%／50、pdf_images 清理、報告路徑）；錯誤處理表刪掉與步驟重複的 4 列（工具不存在、清單空、檔名不同、單檔錯誤 → 已在步驟 2／1／3b 寫），「多個子代理人平行轉檔」移到步驟 1；條件句改「如果……就……」。
- ArrangePublicOpinionMd/SKILL.md：§0 固定行為表改條列；不可違反規則第 2、4 條改寫並補原因；§5.2 刪除規則補原因；與腳本 SKIP_DIRS／`endswith('ScreenerResult')`／`endswith('_state')`／`[中止]`／dirty 檢查核對一致。
- rg/SKILL.md：description 第一句改成先講做什麼並保留觸發詞（Gemini、Claude、rg、Grep、D:\Prog_install\ripgrep\rg.exe）；開頭改成目的／做法／產出；第 2 順位確認指令併入該條，刪獨立「版本確認」行。

##### 4. 刪除項目
- 無規則被刪。只刪：collectStk 8 條 `---` 分隔線；Convert2md 錯誤處理表 4 列重複（內容已在步驟內）；rg「版本確認」獨立行（併入 §1 第 2 順位）。

##### 5. 規則語意變更
- 無。

##### 6. 範圍外修改
- 無（未改腳本、未動 .agents、未執行 git 寫入）。

##### 7. 待使用者確認
1. `collectStk/SKILL.md` 第 5 行（frontmatter 後）有一行 `/goal`，自 d93b0af 建檔就存在、和 Routines_*.md 開頭相同。放在 Skill 內文會被 AI 當成內容讀到；本次保留不動，建議確認是否刪除。
2. `ArrangePublicOpinionMd` §4.1／§7 寫「超過 20 MB 切成 `_part{n}`」，但腳本只在報告提醒、不會自動切檔（文件已註明）。建議日後在腳本實作切檔，或維持人工處理。
3. `collectStk/references/sites_hk_cn.md` §5.4 指向 `hkexnews` §3、§8；C 組若調整 hkexnews 章節（§3 不在固定清單），需同步確認此引用。

### E 組（子代理報告原文）

#### 組 E — StockAnalysis 報告片段

##### 1. 行數（改前 → 改後）
- `.claude/skills/StockAnalysis/SKILL.md`：965 → 911（−54）
- 該資料夾下沒有其他 .md（只有 `scripts/check_result.py`，未修改）

##### 3. 各檔修改重點
- **SKILL.md**：
  - 「不可違反規則」改為平實語氣（拿掉「違反任一條 = 任務失敗」「硬性」「必做」「沒有例外」），註明哪幾條由 `check_result.py` 自動檢查；指令改放 code block。
  - 去除同檔重複：`check_result.py` 檢查項原本在不可違反規則、§1 Step 8、§8.1、§9、§10 重抄 4～5 次 → 只在 §1 Step 8 寫一次，§9 A 壓成一條。
  - §1 Step 1 的產業判定細節移到 §3.5（改寫成編號步驟 1 判定 → 2 套用 → 3 呈現 → 4 寫回，並補「因為公司會轉型」原因）。
  - §2 年報取得順序、搜尋狀態只引用 `AGENTS.md` 二 §4.3／§4.4，不再抄整串順序；§4.4 第 9 段改引用 `AGENTS.md` 二 §5。
  - §3.2 改為以 `AGENTS.md` 二 §8 為主檔、本節是 AnalysisResult 細則（保留比 AGENTS 更細、且對應 check_result F11 的禁寫清單）；「其他不該佔版面」與 §8.2 必刪清單合併為一行引用。
  - §8.3 將「每行 ≤120」改為引用 §6.5 第 1 條，並補上腳本實際行為（>200 字元 WARN、awk 行數算法已內建）。
  - §5.1.4 兩個 code block 合併為一個；§6.5 開頭註明「條號被 check_result.py 引用，不改順序」。
  - §9 checklist 每條改為指向對應章節，A～E 五組名稱保留（Routines_StockAnalysis.md、Analysis/gemini_hourAnalysis.md 有引用）。
- 所有編號章節（§0～§10、§3.1～§3.5、§3.3.1～§3.3.4、§3.4.1～§3.4.4、§4.1～§4.4、§5.1.1～§5.1.4、§5.2.1～§5.2.3、§5.3、§5.4、§6.1～§6.5、§8.1～§8.3.4）逐一比對：改前改後編號序列完全相同。
- 與 `check_result.py` 核對一致：11 段標題（TITLES）、第 1 段十欄（CARD_FIELDS）、六種動作（ACTIONS）、空話（VAGUE）、`### 本輪最重要的 3 件新事`／`### 你問的問題`、BUDGET 行數預算、`5 年每股 FCF 中位數` 與金融業「FCF⋯不適用」字串、§6.5 第 1／3／6 條、F11 技術用語，全部保留原字樣。

##### 4. 刪除項目
- §6.3 好壞對照中「❌ 本季 FCF 42 億美元 → ✅ 每股 2.76 美元」一例：與 §5.1.3「完整式」範例重複。
- §9 B 第 1 條「全檔搜過 |、<table> 與假表格」：已由 check_result.py F08 自動檢查，併入 §9 A 第 1 條。
- §2 年報取得順序的完整列舉（本機 → GitHub master → 官方 Skill → IR → 第三方）：改為引用 `AGENTS.md` 二 §4.3（主檔），官方下載 Skill 名稱保留。
- 其餘無規則刪除，只合併重複敘述。

##### 5. 規則語意變更
- 無。

##### 6. 範圍外修改
- 無。`scripts/check_result.py` 未修改；未動 `.agents/skills/`、公司資料夾、其他 Skill。

##### 7. 待使用者確認
1. `check_result.py` docstring 寫「§5.3（零表格）」「§8.3」等，F08 訊息引用 §5.3、F09 引用 §8.3.3 —— 皆與現行章節一致，無需改；但腳本 docstring 提到「§6.5 第 1 條、第 3 條、第 6 條」綁定 §6.5 條號順序，日後若調整 §6.5 要同步改腳本。
2. 本檔行數只減少 5.6%（965 → 911）：原檔大量是被引用的固定樣板與範例（code block 約 150 行），依規格 §2.8「用例子說明格式」保留；若希望更短，可考慮把 §3.3.4／§3.4.4／§4.2～§4.4 的樣板移到 `references/output_examples.md`（會新增檔案，本次未做）。
3. §3.2 技術分析禁寫清單與 `AGENTS.md` 二 §8 仍有部分重疊（本檔較細、且是 check_result F11 的依據），本次保留細清單並標明 AGENTS 為主檔；若要完全只留一處，需同步調整 AGENTS.md 或 F11 註解。

##### 驗證
- frontmatter：`OK StockAnalysis`（description 380 字元，未改）
- `python3 .claude/skills/StockAnalysis/scripts/check_result.py --help` → 結束碼 0
- `python3 .claude/skills/StockAnalysis/scripts/check_result.py selftest` → `selftest：35/35 PASS，0 個 FAIL`
- `python3 .claude/skills/StockAnalysis/scripts/check_result.py UHS 02318中國平安` → 兩檔皆 `0 FAIL，0 WARN`，結束碼 0（改前改後相同；只讀）
- 章節編號比對：改前／改後 `^#+ 編號` 序列 diff 無差異
- `python3 .claude/skills/collectStk/scripts/selfcheck.py`（不帶 --fix）→ 9 error 0 warning，全部是 E4/E6/E8 鏡像不一致（含其他組的檔案），待主代理 --fix 同步；無其他錯誤

### F 組（子代理報告原文）

#### 組 F 報告：collectState、stateAnalysis（含 references）

##### 1. 行數（改前 → 改後）
- `.claude/skills/collectState/SKILL.md`：171 → 171（11,676 → 約 11,900 字元，補了「因為…」原因句與命名範例）
- `.claude/skills/stateAnalysis/SKILL.md`：197 → 197（12,647 → 12,902 字元；上限 25,000）
- `.claude/skills/stateAnalysis/references/hk.md`：42 → 42（未改）
- `.claude/skills/stateAnalysis/references/jp.md`：35 → 35（未改）
- `.claude/skills/stateAnalysis/references/output_template.md`：197 → 197（未改）

##### 3. 各檔修改重點
- collectState/SKILL.md：開頭改成「目的／輸入＋產出／分工／抓取技術」；條件句統一成「如果……就……」；§2 第 4 步釐清子代理人代號 A／B／C 只用於檔名、與 §3.2 資料類別 A～F 無關（原文同字母兩種意思）；補原因（purge 先做、Convert2md 第 3 參數、`.agents` 鏡像、窗口不可短於 1 個月、§4.2 名單為 stateAnalysis 觀察名單依據）；單篇命名補正確範例；§1 窗口長度註明同步改 §7 第 4 條；§6 報告日期註明台北時間。章節 §0～§7、§3.1～§3.3、§4.1～§4.3 全部保留，§1 內容（state_tools.py 註明要同步）保留。
- stateAnalysis/SKILL.md：「做什麼」改「目的」；箭頭式條件改成「如果……就……」；補原因（時間戳用台北時間、零表格因手機跑版、〇章最後寫、`.agents` 鏡像、selftest 檢查內容）；§2 第 6 步 `check --draft` 寫成完整指令；§2 第 7 步寫明 WARN 不影響結束碼；§6 新國家流程改編號步驟；§8 push 重試寫成「間隔 2、4、8、16 秒」。§4.1 預算行格式、標題、數字、「合計 680 行」一字未動。
- references/hk.md、jp.md、output_template.md：未改。理由：hk/jp 是門檻、日期、法規、稅率等事實資料，已是一條一事的條列，重寫只會增加改錯事實的風險；output_template.md 的章名、〇章七欄、強制行、逐檔欄位由 state_analysis_tools.py 逐字驗證，已與 TITLES／ZERO_FIELDS／FORCED／REIT_FIELDS／BUDGET 一致（selftest 通過）。

##### 4. 刪除項目
- 無（沒有刪任何規則）。

##### 5. 規則語意變更
- 無。

##### 6. 範圍外修改
- 無（未改任何腳本、未動 .agents/）。

##### 7. 待使用者確認
1. `state_tools.py` 第 47～48 行註解寫「AnalysisResult.md：collectState 不讀寫」，但 collectState SKILL.md §2 第 3 步會讀它（第十四章）盤點缺口。腳本本身確實不讀，Skill 流程（AI）會讀，兩者不衝突；建議把腳本註解改成「state_tools.py 不讀寫」以免誤會（本次未改腳本）。
2. collectState §6 沒有 commit message 格式範例（stateAnalysis 有 `stateAnalysis {CC}: 第 N 輪 - …`）。git 歷史中查不到既有慣例，所以沒有自行發明；建議訂一個，例如 `collectState {CC}: 窗口 yyyy-MM-dd～yyyy-MM-dd，新增 N／刪除 N`。
3. 三個 references 檔沒有改寫（理由見第 3 點）；如果希望連開頭三行說明也統一成「目的／輸入／產出」格式，可再做，但需同步確認 selftest 必備字樣（標的池、發布行事曆、預扣稅率、一般人區加碼禁用詞、五盞燈、四階段）仍在。

##### 驗證
- `python3 .claude/skills/stateAnalysis/scripts/state_analysis_tools.py selftest`（在 scratchpad 隔離副本，.claude 與 .agents 兩份同步後）：`SKILL.md 12,902/25,000 字元｜預算合計 680 行｜國家模組 hk, jp`、`✅ 0 個 FAIL｜WARN 0`，結束碼 0。
- 同指令在 repo 內直接跑：FAIL 1＝「兩份 Skill 內容不同：SKILL.md」，屬 .agents 鏡像尚未同步（主代理 selfcheck --fix 後即消失）。
- state_tools.py 沒有 selftest 子命令（只有 window／purge／convert／finalize／check）；文件中提到的子命令與參數（--folder、--scratch、--apply、--manifest）已對照 argparse 一致。
- frontmatter 檢查：`OK collectState`（description 280 字元）、`OK stateAnalysis`（413 字元）。
- `python3 .claude/skills/collectStk/scripts/selfcheck.py`：12 error、0 warning，全部是 E4／E6 鏡像差異（含其他組的 sector-*、edinet），本組相關只有 stateAnalysis 鏡像差異。
- 被引用章節：collectState §1、§3、§4.2；stateAnalysis §4.1、§5.4、§5.5、§5.8、§7 全部仍存在、意思未變。

## 4. 刪除項目（彙整）

- 規則：無。各組報告列出的都是同檔重複的段落、和腳本自動檢查重複的說明，或已改成引用主檔的跨檔重複段落（細節見 §3 各組）。
- 經驗條目：無刪除，`[yyyy-mm]` 標記全部保留。
- `index.md` §6 的模型表（主檔是 README）。
- 執行中由 selftest 自動產生的 `Log/{edgar,edinet,hkexnews,mops}_error.md`：內容只有鏡像未同步造成的 `SELFTEST_FAIL`，未 commit 並已刪除。

## 5. 規則語意變更

- 無。

## 6. 範圍外的修改

- 無。沒有修改任何腳本、json、公司資料夾、`Analysis/`、`Prompt/`。

## 7. 待使用者確認（彙整，重要的在前）

1. `collectStk/SKILL.md` frontmatter 後面有一行 `/goal`（從建檔就在），會被 AI 當成內文讀到；建議刪除，本輪保留。
2. `sector-*` 的「經驗補充」日期格式：`sector-router` §7 規定 `- yyyy-MM-dd｜`，`Routines_RewriteDocs.md` §2.1 寫 `[yyyy-mm]`；目前沒有任何條目，建議統一成一種。
3. `ArrangePublicOpinionMd` §4.1、§7 寫超過 20 MB 切成 `_part{n}`，但腳本只會提醒、不會自動切（文件已註明）；可補腳本或維持人工切。
4. `edinet` §3 寫死的雲端環境 ID 無法在 repo 內確認，保留原文。
5. `mops` 的 `apify_rest` 路徑仍標 `[未驗證：2026-11 尚未設 token]`，請確認 token 狀態。
6. 4 個下載 Skill 的指令用 `python`（Windows 習慣），只補了一句「macOS／Linux 用 `python3`」；要不要全面改用 `python3`，請決定。
7. `sector-reits` §5～§11 和其他 17 個 sector 差一號（§4 多了物業類型）；為了不讓引用失效沒有改號，已在 router §7 寫明例外。
8. `StockAnalysis` 只減少 5.6%；如果要更短，可以把約 150 行的樣板移到新的 `references/output_examples.md`（需要新增檔案，本輪沒做）。`check_result.py` 寫死了 §6.5 第 1、3、6 條，以後調整條目順序時要一起改腳本。
9. `collectState` §6 沒有 commit message 格式範例；建議用 `collectState {CC}: 窗口 yyyy-MM-dd～yyyy-MM-dd，新增 N／刪除 N`。`state_tools.py` 的註解建議改成「state_tools.py 不讀寫 AnalysisResult.md」。
