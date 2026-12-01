# RewriteDocs 執行報告（2026-12-01，台北時間）

> 依 `Routines_RewriteDocs.md` 執行。分支 `ccr-442d578f-uo512r`，共 9 個 commit（B1、F、F 鏡像、D、B2、E、G、C，加上本報告）。
> 第 3～4 節依組別彙整，各組的逐檔明細在文末附錄 B1～G。

## 1. 總覽

- 改寫的檔案：根目錄 7 個（index、README、Routines_StockAnalysis、Routines_collectStk、Routines_Move2History、hourAnalysis、llms.txt），Skill `.md` 43 個（30 個 SKILL.md 和 references）。
- 未修改：`AGENTS.md`（已符合 §2 寫法，規則屬使用者偏好，不動）、`CLAUDE.md`（固定為 `@AGENTS.md`）、`Routines_hk_state.md`、`Routines_jp_state.md`（內容已清楚）、`Routines_RewriteDocs.md`（本檔）。
- 總行數（根目錄 .md 加上 Skill .md）：7,589 → 7,399。所有檔案的行數都持平或減少。
- 行數有變的檔案（改前 → 改後）：
  - `.claude/skills/Convert2md/SKILL.md`：131 → 118
  - `.claude/skills/StockAnalysis/SKILL.md`：833 → 822
  - `.claude/skills/collectStk/SKILL.md`：449 → 447
  - `.claude/skills/edinet/SKILL.md`：164 → 162
  - `.claude/skills/mops/SKILL.md`：182 → 181
  - `.claude/skills/rg/SKILL.md`：83 → 66
  - `.claude/skills/sector-autos/SKILL.md`：113 → 112
  - `.claude/skills/sector-business-services/SKILL.md`：113 → 112
  - `.claude/skills/sector-consumer-goods/SKILL.md`：107 → 106
  - `.claude/skills/sector-consumer-services/SKILL.md`：116 → 115
  - `.claude/skills/sector-hardware/SKILL.md`：109 → 108
  - `.claude/skills/sector-industrials/SKILL.md`：125 → 123
  - `.claude/skills/sector-insurance/SKILL.md`：119 → 117
  - `.claude/skills/sector-real-estate/SKILL.md`：109 → 107
  - `.claude/skills/sector-reits/SKILL.md`：128 → 124
  - `.claude/skills/sector-router/SKILL.md`：264 → 259
  - `.claude/skills/sector-software/SKILL.md`：104 → 103
  - `.claude/skills/sector-utilities/SKILL.md`：111 → 109
  - `README.md`：294 → 213
  - `Routines_Move2History.md`：130 → 127
  - `Routines_StockAnalysis.md`：537 → 500

## 2. 驗證結果（§5 步驟 4，全部做完後重跑）

- `selfcheck.py --fix`：同步 1 個檔（collectStk 最後一處引用修正）。再跑 `selfcheck.py`：`0 error, 0 warning, 0 fixed`。
- `state_analysis_tools.py selftest`：`✅ 0 個 FAIL｜WARN 0`（SKILL.md 字元數 ≤ 25,000）。
- `sector_md.py check`：結束碼 0。
- `diff -rq .claude/skills .agents/skills`：沒有輸出。
- frontmatter 檢查：30 個 Skill 全部 OK（`name` 等於資料夾名、description ≤ 1024 字元）。
- `edinet`／`edgar`／`hkexnews`／`mops` 的 `selftest --offline`：4 支都是 0 FAIL、結束碼 0。
- 引用地圖：`refs_after` 裡每個「Skill／根目錄檔 §編號」都對得到目標章節。腳本比對標出 2 筆，人工確認都是誤報：collectStk 的 §10 存在（標題寫成 `## 10.`）；§5.1 本來就在 `references/sites_tw.md`，由 SKILL.md 的 §5 索引表指過去。`.env` 路徑是 gitignore 的機密檔，本來就不會在 repo 裡。
- 兩張輪替表：32 列，日期 × 資料夾與順序完全相同。index §9 的 61 個 percent-encoded 網址全部重算過，沒有錯誤。
- 清理：改寫進行到一半時跑過一次 selftest，當時鏡像還沒同步，產生了 4 個 `Log/*_error.md`（SELFTEST_FAIL）。同步後重跑全過，所以把這 4 個暫時性錯誤檔刪掉了，沒有 commit。

## 3. 各組修改重點（逐檔明細見附錄）

- A（AGENTS.md、CLAUDE.md）：未修改。
- B（sector-router 與 18 個 sector-*）
  - 開頭的「用法」句統一。
  - KPI 子分組改成真正的 `### 3.x` 標題，讓 `sector-industrials §3.4` 這類跨檔引用 grep 得到。
  - §8 以後各節的名稱和順序統一，「市場別注意」排序統一。
  - router 新增 §1.1「不可違反規則」，§3.4 寫明參數與結束碼。
- C（edinet、edgar、hkexnews、mops）
  - 4 份文件統一成：開頭的目的／輸入／產出 → §1 編號步驟加 §1.1 不可違反規則 → §2 參數依 `--help` 分組 → §9.1 經驗回寫、§9.2 自我修正。
  - hkexnews 原本的 §9A／§9B 改成 §9.1／§9.2。collectStk 裡的引用已一併改成 `hkexnews §9.1`。
- D（collectStk、Convert2md、ArrangePublicOpinionMd、rg）
  - collectStk 仍在 450 行上限內（447 行）。§5 索引補上 §5.4。
  - 雪球 Firecrawl 抓法的兩種寫法統一（依較新的 commit 7b18305）。
  - ArrangePublicOpinionMd 有 2 處和腳本不一致，改成描述腳本的實際行為。
- E（StockAnalysis）
  - 和 AGENTS.md「二、個股分析規則」重複的段落改成引用，寫法統一為「AGENTS.md 二 §x」，因為 AGENTS 有好幾個 §4，只寫 §4 會不明確。
  - 檔內重複的段落合併。§0～§10 的編號全部保留。
- F（collectState、stateAnalysis）
  - 開頭改成目的／輸入／產出，§0 改名「不可違反規則」。
  - 一處失效引用改正：「collectState §3 盤點」→「§2 第 3 步」。
- G（根目錄）
  - README 294 → 213 行，和 index、AGENTS 重複的段落改成引用。
  - llms.txt 範例檔名改成實際存在的 `02318_AnnualReport_2025.md`。
  - Routines_StockAnalysis 537 → 500 行，引用精確到 StockAnalysis §6.2。
  - Move2History 合併說明裡寫死的來源路徑改成 `<來源路徑>`。

## 4. 刪除項目

- 沒有刪除任何規則。被刪掉的只有重複段落（已改成引用主檔）和超過 5 筆的舊變更紀錄。逐項見附錄。

## 5. 規則語意變更（都是在處理矛盾）

1. sector-telecom：原本 FCF 定義是「OCF − CapEx − 租賃本金」，和 StockAnalysis §3.3.1 衝突。改以 StockAnalysis 為準，telecom 原本的指標改名「扣租賃本金後 FCF」，保留為產業 KPI。
2. sector-software：SBC 稀釋門檻由「< 10%」改成「未超過 10%」，對齊 AGENTS.md 二 §5 的「≤ 10%」。
3. sector-reits：「P/B」改成「P/B 或 P/NAV」，和 AGENTS.md 三 §2 原文一致。
4. stateAnalysis references/hk.md：完整版每檔「≤ 16 行」改成 15 行，依 SKILL §5.5 和腳本的 `REIT_MAX`。
5. edgar：範例 `TM_Quarter_2027Q2` 改成 `_2027H1`，依腳本 selftest 和 lessons.md B。
6. index §5 Step 4：「最新年報」改成「最新兩年年報」，依 AGENTS 二 §4.1。

## 6. 範圍外的修改

- `.claude/skills/stateAnalysis/scripts/state_analysis_tools.py`：只改一處 docstring（「供第七、八章」改成「供第九、十章」）。py_compile 和 selftest 都通過。
- 其他腳本、`Analysis/`、`Prompt/`、公司資料夾都沒有改動。

## 7. 待使用者確認（重要的放前面）

1. **股數變化 ≤ 10% 的寫法**：AGENTS 二 §5 要求整段省略，StockAnalysis 第 9 段要求寫 1～2 行。目前依 AGENTS 開頭的優先順序（輸出檔依 Skill）保留 Skill 的寫法並加註。建議在 AGENTS 二 §5 補一句「`AnalysisResult.md` 依 StockAnalysis §4.4」。軟體業 SBC 也有同樣的問題。
2. **stateAnalysis hk.md 的 16 行**：如果原意是讓港股多留一行寫土地年期，需要把腳本的行數上限改成依國家區分。目前依腳本統一 15 行。
3. **下載 Skill 的 §9.1「本次無新經驗」回報**：這次從 hkexnews 推廣到 4 個 Skill。另外，「被 collectStk 呼叫時由 collectStk 統一 push」目前只有 mops 寫，要不要 4 個都補，請決定。
4. sector-router §4 的 consumer-services 那一條沒列「郵輪」，但該 Skill 的 description 有。建議補上。
5. 「經驗補充」的日期格式：sector-* 用 `yyyy-MM-dd`，routine 規範寫 `[yyyy-mm]`。這次照原樣保留，是否統一請決定。
6. edgar 變更紀錄寫「`list` 少 `--no-create` → 已修」，但目前 `list` 沒有這個參數（只有 download 有）。原文保留。
7. collectStk/SKILL.md 第 5 行有一行 `/goal`，請確認是否刻意。ArrangePublicOpinionMd 的「超過 20 MB 自動切檔」腳本沒有實作，目前只會提醒。
8. `History/7736虎山` 還有 3 個 PDF 沒轉檔。index §3 的 `_EDGAR` 檔名樣式目前 repo 裡沒有實例。
9. jp_state 資料已過期（`state_tools.py check` 不通過），建議跑一次 `jp /collectState`。
10. 有幾個日期類事實沒查證，照原文保留：TW-ICS／IFRS 17 在 2026 年上路、CBAM 2026 年開始收費。

## 8. 使用者決定（2026-12-01 追加）

1. 股數變化 ≤ 10%：依 `AGENTS.md` 二 §5 整段省略，不寫 1～2 行。已改 `StockAnalysis` 第 9 段與行數預算；`sector-software` 的 SBC 一行也改成只在 > 10% 時拆出。
2. 港股 REIT 完整版每檔上限改為 20 行（日股維持 15 行）：`state_analysis_tools.py` 新增 `REIT_MAX_CC = {"hk": {"完整版": 20}}`，`check` 依 `--cc` 套用；同步改 `SKILL.md` §5.5 與 `references/hk.md`。
3. 4 個下載 Skill 都寫「本次無新經驗」與「被 collectStk 呼叫時由 collectStk 統一 push」：edinet、edgar、hkexnews 的「提交」步驟補上後者（mops 原本就有）。

---

# 附錄：各組逐檔明細

## 附錄 B1

### report_B1 — sector-router + 8 個 sector-*（.claude/skills 內）

統一結構說明：$S/sector_convention.md（B2 照用）；機械化腳本 $S/norm_b1.py、$S/market_order.py（只在 scratchpad）。
原檔備份：$S/orig_b1/<skill>.md。規則清單與打勾：$S/rules/<skill>__SKILL.md。

## 各檔（行數 前 → 後）

### sector-router/SKILL.md　264 → 259
- 開頭改成「目的／原因／輸入／產出」4 行；§1 步驟改成「如果…就…；否則…」並補「因為公司會轉型」的原因。
- 新增 §1.1「不可違反規則」（集中：每次重判、不在 Skill 寫個股、數字要有出處不可用訓練記憶、無資料夾不建立）；§6.2 原本重複的「不可用訓練記憶補數字」改成引用 §1.1。
- §3.4 寫明 3 個子指令的完整參數與結束碼，並註明「腳本不解析 sector-* 的 SKILL.md 內容」（已讀 sector_md.py 確認：valid_skills() 只取 `.claude/skills/sector-*` 資料夾名，排除 sector-router）。
- §7 加「sector-* 檔案結構」說明（主檔化，各 sector 檔不再各自寫維護規則）、經驗補充格式 `- yyyy-MM-dd｜…`、同步指令改寫成 `selfcheck.py --fix` ＋ `diff -rq`（selfcheck.py E4 確實以 .claude 為準同步）。
- 刪除章節之間的 `---` 分隔線（純排版，換取行數）。
- 被引用的 §2、§3、§3.2、§3.4、§5、§5.5、§6、§6.1 編號與意思不變；§1.1 是新增編號。

### 8 個 sector-*（共通改動）
- 「用法」行統一為：`由 sector-router 判定產業後載入。先過 router §5 共通框架，再用本檔做加碼檢查；輸出依 router §6。`（刪掉重抄 router §0/§1 的括號說明；保留 `router §5`／`router §6` 字樣）。
- §1～§7 標題文字統一；標題括號副標移成標題下第一條「**重點**：…」（banks §1、energy §2、healthcare §2）；healthcare §3「（依子產業）」直接刪，因為 `### 3.x` 子標題已表達。
- KPI 子分組 `**3.x 名稱**` → `### 3.x 名稱`（編號、文字不變），讓 `grep "^#.*3.4"` 能驗證跨檔引用（如 business-services 引用 `sector-industrials` §3.4、autos 引用 `sector-banks` §10）。
- 參考來源的 2 行維護說明 → 1 行「新增書籍的方式見 sector-router §7」；經驗補充 placeholder 改成引用 router §7（格式 yyyy-MM-dd 不變）。
- 市場別注意條列統一排序：台灣 → 日本 → 中國／香港（或香港／澳門）→ 美國 → 其他（autos、business-services、consumer-goods、energy、healthcare 有重排；內容不變）。
- 行數：autos 113→112、banks 130→130、business-services 113→112、consumer-goods 107→106、consumer-services 116→115、energy 118→118、hardware 109→108、healthcare 143→143。
- banks：§8 標題改「必備數據的銀行業寫法（AGENTS.md 二、§3）」（與 B2 的保險同一寫法）；§10 標題保留原文（被 sector.md `scope: §10` 與 router §2.3 引用）。

## 刪除項目
- router：章節間 `---` 分隔線（排版）；§6.2「照 AGENTS.md 一、§4…不可用訓練記憶補數字」→ 移到 §1.1（合併重複，非刪除）。
- 各 sector：「用法」行的括號說明（重複 router §0/§1）；參考來源 blockquote 的維護說明（已在 router §7）；healthcare §3 標題「（依子產業）」（子標題已表達）。
- 經驗補充：8 個檔原本都沒有實際條目，無條目被刪。

## 規則語意變更
- 無。逐行比對原檔，所有規則行都保留（原文或改寫）。

## 範圍外修改／腳本
- 無腳本修改。`python3 .claude/skills/sector-router/scripts/sector_md.py check` → 「檢查 4 個，失敗 0 個」，結束碼 0。
- frontmatter 檢查 9 檔全部 OK（name = 資料夾名、description 未改）。
- sector_md.py 不解析任何 sector-* SKILL.md 內容（只讀資料夾名），所以標題調整不影響腳本。

## 待使用者確認
1. router §4 `sector-consumer-services` 清單沒列「郵輪」，但該 Skill description 有郵輪；建議在 router §4 補「郵輪」與關鍵字（未改，避免改判定關鍵字）。
2. 經驗補充日期格式 `yyyy-MM-dd` 與 Routines_RewriteDocs §2.1 說的 `[yyyy-mm]` 標記不同；照原檔保留 `yyyy-MM-dd`。建議確認要不要統一。
3. `.agents/skills/` 尚未同步（依 brief 由 lead 跑 `selfcheck.py --fix`）。

## 附錄 B2

### report_B2 — sector-* 10 檔（industrials, insurance, materials, media, real-estate, reits, semiconductors, software, telecom, utilities）

依 B1 的 `$S/sector_convention.md` 統一結構；只動 `.claude/skills/sector-*/SKILL.md`（10 檔），未動 router、.agents、其他檔。
原檔備份：`$S/b2_orig/`；規則清單與打勾：`$S/rules/sector-*__SKILL.md`。

## 所有 10 檔共同修改
- 用法行改成 convention 標準句（保留 `router §5`、`router §6` 字樣）；刪掉「StockAnalysis 與對話中的個股分析都要；判定結果記在 sector.md」（router §0、§1 已寫）。
- 粗體偽標題 `**3.1 …**` → `### 3.1 …`（編號與文字不變；industrials §3.1–§3.5、insurance §3.1–§3.3），讓 `sector-industrials §3.4`（被 business-services 引用）可被 grep 驗證。
- §8+「市場別注意」條列統一順序：台灣 → 日本 → 中國／香港 → 美國 → 其他（內容不變）。
- 結尾「參考來源」「經驗補充」說明改成引用 `sector-router` §7（不重抄新增書籍／經驗格式）；經驗補充原本無條目，改為 `- （尚無）`。
- 跨行條列合併為單行（純排版，內容不變），以抵銷 footer 多出的 1 行。
- 章節編號全部不變；frontmatter name/description 未動（frontmatter 檢查全 OK）。

## 各檔
- sector-industrials 125 → 123：上述共通修改；「相關」補上與 `sector-business-services` 互相參照（對應 business-services 既有的 §3.4 引用）。
- sector-insurance 119 → 117：§8 標題改為「必備數據的保險業寫法（AGENTS.md 二、§3）」（依 convention）；FCF 行加註來源 StockAnalysis §3.3.2。
- sector-materials 106 → 106：§1、§2 括號副標移入條列（「景氣循環是最大問題」併入原「景氣循環」條、「唯一可靠的護城河是成本優勢」併入「低成本生產者」條）；紅旗「高峰追高」加引用 router §5.6；§7「不要用高峰…」改正面寫法「用循環中段盈餘，不用高峰或谷底單年盈餘」。
- sector-media 97 → 97：§7「PE」與「版權資產」兩條合併為一行（為守行數；內容不變）。
- sector-real-estate 109 → 107：僅共通修改。
- sector-reits 128 → 124：§3 標題副標「（共通）」改成首條說明「本節是所有物業類型共通的 KPI；各物業類型見 §4」；與 AGENTS.md 三、StockAnalysis §3.4 對齊：
  - 分工欄與 §10：P/B → 「P/B 或 P/NAV」（與 AGENTS.md 三、§2 一致）；補「依 AGENTS.md 三、§1 同時跑完二、個股分析規則」（引用，非新規則）。
  - §10 負債比率補口徑「總負債 ÷ 總資產（AGENTS.md 二、§3.1），與 §3 的 LTV 分開列」——原檔只寫「負債比率」，容易和 LTV 混用。
  - §10「必做 §3.4」、§11「（§3.4）」改成「StockAnalysis §3.4」，消除與本檔 §3 混淆的模糊引用；利率敏感度加引用 StockAnalysis §3.4.3。
  - 本檔 §4「物業類型重點」等例外章節照原號保留（§5 財報、§6 附註、§7 紅旗、§8 評價、§9 市場、§10 對接、§11 檢核）。
- sector-semiconductors 109 → 109：紅旗「高峰低 PE」加引用 router §5.6。
- sector-software 104 → 103：§9「第 9 段股數變化」改為「股數變化（第 9 段）」，「< 10%」改「未超過 10%」並補原因（SBC 稀釋是持續性成本）。
- sector-telecom 100 → 100：§1 副標「電信經濟學」併入首條；§3「FCF（OCF − CapEx − 租賃本金）」改名「扣租賃本金後 FCF」並註明 StockAnalysis 主序列仍用 OCF − CapEx（§3.3.1），§9 加引用 §3.3.1。
- sector-utilities 111 → 109：§1 副標「監管、監管、還是監管」改成首條「監管決定一切：費率、准許報酬率、成本能否轉嫁都由監管機關決定，分析時先看監管」。

## 刪除項目
- 無規則刪除。只刪：各檔用法行中與 router §0／§1 重複的說明；footer 中與 router §7 重複的「新增書籍／經驗格式」說明（改為引用）。

## 規則語意變更（衝突處理）
1. sector-telecom：原「FCF ＝ OCF − CapEx − 租賃本金」與 StockAnalysis §3.3.1（FCF 不扣租賃本金；租賃本金 > OCF 10% 才加列扣租賃版）定義衝突 → 依 StockAnalysis（主檔）為準，telecom 的指標改稱「扣租賃本金後 FCF」，保留為產業 KPI。
2. sector-software：「< 10%」→「未超過 10%（≤ 10%）」，與 AGENTS.md 二、§5、StockAnalysis §4.4 的門檻口徑一致（10% 整的邊界情況從「不必寫」變「要寫一行」）。
3. sector-reits：必備數據「P/B」→「P/B 或 P/NAV」，跟 AGENTS.md 三、§2 原文一致。

## 範圍外修改／腳本
- 無。`python3 .claude/skills/sector-router/scripts/sector_md.py check` → 檢查 4 個、失敗 0、exit 0。frontmatter 檢查 19 個 sector 檔全 OK。

## 待使用者確認
1. sector-software §9：軟體業 SBC 稀釋「≤ 10% 仍寫一行」只寫在「對接 StockAnalysis」，對話回覆是否也要（AGENTS.md 二、§5 說 ≤ 10% 整段省略）？建議：只在 AnalysisResult.md 寫（StockAnalysis §4.4 第 9 段 ≤ 10% 本來就保留 1–2 行），對話依 AGENTS.md。
2. 時效性事實沒有查證、照原文保留：insurance「TW-ICS 2026 年起實施／IFRS 17 自 2026 接軌」、materials「CBAM 自 2026 年進入正式付費階段」、telecom「配息率承諾以最新年報為準」。建議下次分析該產業時順手驗證並在經驗補充記錄。
3. insurance 沒有「對接 StockAnalysis」章節（其他檔都有）；不加以免改號／增行。如要補，建議在 §10 之後加 §11（不可插入中間）。
4. industrials／insurance 的 `### 3.x` 標題後面沒有空行（為守行數上限）；Markdown 渲染正常。

## 附錄 C

### RewriteDocs 報告 — 組 C（edinet、edgar、hkexnews、mops）

## 總覽（行數 改前 → 改後）
- `.claude/skills/edinet/SKILL.md`：164 → 162
- `.claude/skills/edgar/SKILL.md`：165 → 165
- `.claude/skills/edgar/references/lessons.md`：30 → 30
- `.claude/skills/hkexnews/SKILL.md`：185 → 185
- `.claude/skills/mops/SKILL.md`：182 → 181
- `.claude/skills/mops/references/sources.md`：45 → 45
- frontmatter（name、description）4 檔皆未變動；腳本、json、.env.example 未動。

## 統一後的共同骨架（4 個下載 Skill）
- 開頭：一句目的 + 輸入／產出（公司資料夾 `.md`、執行報告 `Log/<x>_Summary_{YYYYMMDD}.md`、錯誤報告 `Log/<x>_error.md`）／流程／腳本與 `.agents` 鏡像；縮寫 `E`/`G`/`H`/`M` 統一在開頭定義。
- §1「執行流程（照順序做，不跳步）」：原本的步驟表改成編號步驟（自檢 → 清單 → 下載 → 轉檔 → 驗證 → 回報 → §9 → 提交），每步寫「成功就…；失敗就…」；新增 §1.1「不可違反規則」集中硬性規則（key/token/UA 不入 repo、既有檔不覆蓋＋後綴並存、摘要不能頂替完整版、不放寬 selftest、只改 .claude 再同步 .agents）。
- §2 指令參考：參數分「list／download 共用」與「只有 download」（依各腳本 `--help` 校正：edinet 的 `--format/--out/--no-create/--ticker/--force`、edgar 的 `--no-create/--force`、hkexnews 的 `--no-create/--force` 只屬 download）。
- §4 錯誤報告表：欄名統一「種類｜意義｜要做的事」，`SCRIPT_BUG`／`SELFTEST_FAIL` 合為一列指向 §9。
- §5（mops 為 §3）既有檔判定小節標題統一「已涵蓋就略過（不重複下載）」，檔名表都含「被佔用時加後綴」範例列。
- §9 統一為「執行後經驗回寫與自我修正」＝ §9.1 經驗回寫 + §9.2 自我修正（觸發條件一段、修正流程 7 步同一寫法，第 7 步統一「停止修改，回報使用者，並在 Log/<x>_error.md 留紀錄」）。
- 編號：所有原有 § 編號與意義保留（edinet/edgar/hkexnews §1～§10、mops §0～§10）；只新增 §1.1、§9.1、§9.2（edgar 原已有 9.1/9.2；hkexnews 原 A/B 改為 9.1/9.2 並在標題註明「collectStk 稱 §9A／§9B」以免 collectStk 的引用失效）。
- 去掉粗體／「強制」「絕對」「⚠️」等強調，改為平實語氣並補原因（例：edgar BLOCKED 不重試的原因＝封鎖約 10 分鐘）。

## 各檔修改重點
- edinet/SKILL.md：流程表→編號步驟；參數依 --help 分 list/download；key 讀取順序壓縮；`_EDINET` 併入檔名表；變更紀錄 v2.0.0 子項合併（內容保留）。
- edgar/SKILL.md：同上骨架；`lesson --section` 可用值補上（來自 --help）；修正命名範例矛盾（見下）。
- edgar/references/lessons.md：只改檔頭說明（加「--section 對應 A～D 節」「A～D 標題由 edgar.py 讀取，不可改名」）；14 條經驗與 [yyyy-mm] 全保留。
- hkexnews/SKILL.md：同上骨架；§8 經驗庫 LEARN 標記與 8 條經驗原樣保留，說明加「標記由腳本讀取不可刪改」；search --type 13 種全保留（selftest 會檢查）。
- mops/SKILL.md：同上骨架；§1 步驟由 0～11 改為 1～12（§4.2 第 5 步「回到 §1 步驟 7」同步改成「步驟 8」；已確認腳本與其他 skill 沒有引用 mops 步驟號）；§6 改寫「後四種（含 PARSE_ERROR）」這種模糊說法為明確列出 4 種。
- mops/references/sources.md：檔頭說明補「§S1～S3 站點、§S4 IR」；拿掉粗體強調，「不要用」改寫成「改走 Apify raw」；17 條 [2026-11] 標記全保留。

## 刪除項目
- 無規則被刪。只刪重複：edgar 原 1.1 草稿中的「下載全文一律用本 skill」只留在 §8（原本也只在 §8）；mops §7 的「目的」句併入章節標題。

## 規則語意變更 / 衝突處理
1. edgar §5.2 6-K 範例 `TM_Quarter_2027Q2` → `TM_Quarter_2027H1`：與同表規則「只有半年資料 → H1」、lessons.md B「TM 半年 → TM_Quarter_2027H1」及 edgar.py selftest（「TM 型半年報 → H1」）矛盾，依腳本實際行為改為 H1。
2. edinet、mops 新增 §9.1「經驗回寫」小節（為了 4 個 skill 結構一致）：edinet 版只是把原 §9 第 2 步「新行為補 selftest」與「寫進本檔」明文化；mops 版指向原 §7。另 4 個 skill 都加了一句「沒有新發現就在回報寫『本次無新經驗』」（原本只有 hkexnews 有）→ 待使用者確認。
3. edinet/edgar/hkexnews 參數改標成「只有 download」：依 --help，list 沒有這些參數（原文寫 list/download 共用，屬文件錯誤）。

## 範圍外修改 / 腳本
- 無。未改任何腳本、json、.agents。

## 測試結果
- 改前：4 支腳本 `selftest`（線上）在 repo 內全部通過；離線版在沙盒（$S/C_sbx，.claude 與 .agents 同步複本）全部通過：edinet 54 PASS、edgar 72、hkexnews 136、mops 95，0 FAIL。
- 改後：沙盒 `selftest --offline` 4 支全部通過（54/72/136/95 PASS、0 FAIL）；含「SKILL.md↔CLI 子指令與參數一致」「lessons.md A–D 四節」「LEARN 標記」「§10 有 v2.0.0」「mops 路徑名全寫進 §4」。
- 改後在 repo 內直接跑 `--offline`：只有「鏡像一致」FAIL（edinet SKILL.md；edgar SKILL.md、lessons.md；hkexnews SKILL.md；mops SKILL.md、sources.md），因為依指示不動 .agents；lead 跑 `selfcheck.py --fix` 同步後即會通過。改後未跑線上 selftest（遵守不連網；文件變更不影響線上檢查項目）。
- 測試腳本：$S/C_sbx.sh（建沙盒並跑 4 支離線 selftest）。

## 待使用者確認
1. 「本次無新經驗」回報句已推廣到 4 個 skill（原只有 hkexnews）—建議保留，讓回報格式一致。
2. collectStk/SKILL.md 第 262 行引用「hkexnews §9A」：建議組 D 改成「hkexnews §9.1」（目前 hkexnews 標題已註明「collectStk 稱 §9A」相容）。
3. edinet／edgar 原本沒寫「被 collectStk 呼叫時由 collectStk 統一 push」（mops 有）；本次未擅自加到 edinet/edgar/hkexnews，若 collectStk 實際也是統一 push，建議 4 個一起補。
4. edgar 變更紀錄寫「`list` 少 `--no-create` 參數 → 已修」，但目前 `list --help` 沒有 `--no-create`（只有 download 有）；推測當時的修法是文件不再對 list 寫這個參數。保留原文未改。

## 附錄 D

### RewriteDocs 組 D 報告（collectStk、Convert2md、ArrangePublicOpinionMd、rg）

## 行數（改前 → 改後）
- .claude/skills/collectStk/SKILL.md：449 → 447（≤450，W2 OK）
- collectStk/references/sites_hk_cn.md 50 → 50；sites_jp.md 31 → 31；sites_tw.md 77 → 77；sites_us_global.md 61 → 61（皆 ≤150）
- .claude/skills/Convert2md/SKILL.md：131 → 118
- .claude/skills/ArrangePublicOpinionMd/SKILL.md：227 → 227
- .claude/skills/rg/SKILL.md：83 → 66

## 各檔修改重點
- collectStk/SKILL.md：開頭補「輸入／產出」；§0「六條底線」改名為「不可違反規則」、改平實語氣（嚴禁 → 正向寫法）；§5 索引表補上 §5.4（references 裡有、索引漏列）；§7.2 pdftotext 改為正向寫法並附原因；§10.4 第 4 條把被跨檔引用的章節（§3.0、§7.1～§7.7、§10、§10.4）補齊；結尾 [!IMPORTANT] 改成「完成條件」條列。刪兩條 `---` 分隔線以守 450 行。章節號全部未動（§3.0、§4.4、§5.1、§7.1–§7.7、§10、§10.4 皆在）。
- references/sites_hk_cn.md：雪球 §4.3 列與 §5.6 第 2 步矛盾（§4.3 寫 2026-11-30 起 `query` 格式回空、要用 markdown；§5.6 仍寫 query 成功）→ 依 git log 較新者（commit 7b18305）把做法統一寫在 §5.6，§4.3 列改為摘要＋「照 §5.6」，去重。
- references/sites_us_global.md：Seeking Alpha 列的 Bright Data `scrape_as_markdown` 改成 `web_fetch`（舊名 `scrape_as_markdown`），與 SKILL.md 用詞一致。
- references/sites_tw.md：MoneyDJ、ToAlpha 兩列漏句號導致兩句黏在一起，補斷句。
- Convert2md/SKILL.md：整份重寫：開頭目的／何時用／輸入／產出；硬規則集中到「不可違反規則」；略過資料夾清單依 scan_pending.py 實際 SKIP_DIRS 補齊（node_modules、__pycache__、.venv）；補 `<SCOPE>` 不在 REPO 內會印 [錯誤] 結束、html2md 結束碼 1 = 有檔失敗、verify_and_report 最後刪 pdf_images（皆來自腳本 --help／原始碼）；錯誤處理表加原因。已核對三支腳本 --help，用法一致。
- ArrangePublicOpinionMd/SKILL.md：整份重寫，§0～§8 編號與子節不變（§7 保留）。「三條底線」＋灰色地帶句併成「不可違反規則」；補目的、預期輸出、結束碼。
- rg/SKILL.md：整份重寫，三順位改成編號步驟、加原因；合併重複的指令範例段。

## 刪除項目
- rg：「使用方式」與「常用範例」兩段重複的 bash/PowerShell 範例合併成一段（內容不少）。
- Convert2md：「名詞」與「規則」之間重複的「轉換失敗時絕不刪來源檔」併入不可違反規則第 5 條。
- 無其他規則刪除；references 每一列站點經驗都保留，[yyyy-mm] 未改（雪球 §5.6 第 1、2 步因併入 2026-12 的新驗證結果而標 [2026-12]，原 [2026-10] 的單篇做法併入同一步）。

## 規則語意變更（衝突處理）
1. ArrangePublicOpinionMd §2「工作區不乾淨 → 提醒使用者、使用者堅持則繼續」與 §0「不反問使用者」矛盾 → 依腳本實際行為：繼續執行，在報告開頭寫未提交 .md 數量。
2. ArrangePublicOpinionMd §7「彙整檔 > 20 MB → 切 _part{n}」：腳本實際只在報告提醒、不自動切 → 文件改寫為描述腳本行為（切檔需另外處理）。
3. ArrangePublicOpinionMd §4.1 舊檔遷移：補「沒有 git 就直接改名」（腳本行為）。
4. collectStk 雪球 Firecrawl 格式：query → markdown（stealth、waitFor 5000），依較新 commit。

## 範圍外修改／腳本
- 無。沒有改任何腳本或 .agents/。

## 驗證
- `python3 .claude/skills/collectStk/scripts/selfcheck.py`（無 --fix）：25 error，全部是 E4 鏡像差異（.agents 尚未同步，預期內）；E1/E2/E3/E5、E6～E9（edinet/hkexnews/edgar/mops selftest --offline）全過；0 warning（W1、W2 皆過）。
- frontmatter 檢查：4 個 SKILL.md 皆 OK（name = 資料夾名；description 長度 394／189／126／138）。
- Convert2md：scan_pending.py、html2md.py、verify_and_report.py 的 --help 與 SKILL.md 一致。

## 待使用者確認
1. collectStk/SKILL.md 第 5 行（frontmatter 後）有一行 `/goal`，看起來像誤貼的指令；`Routines_RewriteDocs.md` 開頭也有。未刪，建議確認是否刻意（若否可刪）。
2. ArrangePublicOpinionMd 超過 20 MB 的自動切檔：腳本未實作，只提醒。建議日後在腳本補實作，或維持現狀（目前資料量遠低於 20 MB）。
3. collectStk references 中有「美股端點 `.../Article/USStocks/...`（未逐一驗證）」等未驗證描述，保留原文；下次實際用到時再驗證。

## 附錄 E

### RewriteDocs — 組 E（StockAnalysis）報告

## .claude/skills/StockAnalysis/SKILL.md
- 行數：833 → 822（StockAnalysis/ 底下沒有其他 .md）
- 規則清單：$S/rules/StockAnalysis__SKILL.md（411 條，全部打勾；25 條是人工核對：改寫、合併或改成引用 AGENTS.md）
- 章節編號：§0–§10 與所有小節（含 §3.3.1–§3.3.4、§3.4.x、§3.5、§4.1–§4.4、§5.1.x、§5.2.x、§5.3、§5.4、§6.x、§8.1–§8.3.4、§9 A–E）都保留，編號和意思不變。用 `grep "^#"` 比對過，和原檔完全相同。
- frontmatter：name=StockAnalysis；description 沒動（257 字元）。

### 修了什麼
1. 開頭改成「做什麼／什麼時候用／輸入／產出／讀者」，並加一行說明和 AGENTS.md 怎麼分工：共用規則以 AGENTS.md 二為主檔；如果兩邊衝突，AnalysisResult.md 依本 Skill，對話回覆依 AGENTS.md。這段照抄 AGENTS.md 開頭寫的優先順序。
2. 「十條硬規則」改名為「不可違反規則」，並把 §2 的防幻覺規則收進去，成為第 11 條（內容沒變，只是移到這裡）。拿掉「絕對」、❌ 這類喊叫式的寫法，§3.2、§8.3.4 改成一般條列。
3. 跟 AGENTS.md 重複的地方改成引用：
   - §2：deep research、缺口透明 → 改引用 AGENTS.md 一 第 2～4 條；年報搜尋順序 → AGENTS.md 二 §4.3；搜尋狀態回報 → 二 §4.4。
   - §3.1：必備數據與公式 → 二 §3、§3.1～§3.3；REIT 必備數據 → 三 §2。
   - §5.1：每股化 → 二 §2；§6.4 和第 10 段的輿情平台 → 二 §6；§3.5 → 二 §7；第 5 段 → 二 §1、§4.2。
   - 原本寫成 `@AGENTS.md §4.3`，這種寫法不明確（AGENTS.md 有好幾個 §4），全部改成「AGENTS.md 二 §4.3」這種格式。
4. 合併同一檔案內的重複：
   - §3.3.3「投資型燒錢 vs 本業失血」併進「FCF 為負」那一條。
   - §6.3 兩條 FCF 的好壞對照合成一條。
   - §3.2 的 5 條合成 3 條，並改成引用 §8.2。
   - §3.1 的「股數變化」改成指向第 9 段（§4.4）。
   - §9 D 的 FCF 檢查改成引用 §3.3.1／§3.3.3。
   - §10 改成編號步驟，並寫出 `sector_md.py check` 的預期結束碼 0。
5. §3.3.1 的 LaTeX 公式改成一行文字公式，意思一樣，在純文字閱讀器也能看。

### 刪除項目
- 「你的角色：專業的 AI 股票基本面研究 Agent」併進開頭「做什麼」那一行，所以這一行刪掉。
- 跟 AGENTS.md 內容完全相同的段落（必備數據清單的公式內文、搜尋順序細項、deep research 與缺口透明原則）改成引用；AGENTS.md 有寫的就不再重抄。
- 除此之外，沒有刪掉任何一條規則或門檻數字。

### 規則語意變更
- 原則上沒有。有一處順手修正：年報搜尋順序原本漏了 AGENTS.md 二 §4.3 的第 2 步「本 repo 雲端版 GitHub `master`」，現在改成引用 AGENTS.md，等於補上這一步。原文本來就寫「同 AGENTS.md §4.3」，所以算是修正抄寫遺漏，不是改規則。
- 已知的差異（保留原樣，並寫明理由）：AGENTS.md 二 §5 說股數變化 ≤ 10% 時「整段省略」，本 Skill 第 9 段則說 ≤ 10% 時「壓成 1–2 行」。AGENTS.md 開頭寫明 Skill 輸出檔依 Skill，所以保留本 Skill 的寫法，並在第 9 段就地註明這個分工。

### 引用檢查
- 外部引用本檔的編號都還在：§3.3.1、§3.3.2、§3.3.3、§3.4、§3.5、§6、§4、§4.1、§5.1–§5.4、§8、§8.1 的 Step 8、§8.3、§8.3.3、§9。這些引用來自 sector-* 各 Skill、sector-router、Routines_StockAnalysis.md、Analysis/gemini_hourAnalysis.md、index.md、README.md。
- §9 A–E 分組和 §8.2「必刪清單 13 項」的編號也維持不變。
- 檢查了 Analysis/、Prompt/ 和根目錄的 md，沒有引用失效。另外引用的外部檔 `Analysis/gemini_StkScreener.md` §4.4 確實存在。

### 範圍外修改與 selftest
- 沒有。本 Skill 沒有腳本，也沒有 selftest。

### 待使用者確認
1. 股數變化 ≤ 10% 時怎麼寫：AGENTS.md 二 §5 說「省略」，StockAnalysis 第 9 段說「壓成 1–2 行」。建議維持現狀（輸出檔依 Skill），或在 AGENTS.md 二 §5 加一句「AnalysisResult.md 依 StockAnalysis §4.4」，讓兩邊互相指向。
2. 根目錄的 Routines_StockAnalysis.md 第 3 條寫「依 SKILL.md §6 直接寫英文」，實際應指向 §6.2 第 1 條；原本那樣寫也不算錯，建議組 G 視情況改成 §6.2。
3. Analysis/gemini_hourAnalysis.md 的 PowerShell 取時間指令是 `Get-Date -Format ...`，沒有指定台北時區；本 Skill §4.1 用的是明確指定台北時區的版本。兩者在 Windows 本機（時區設為台北）結果一樣，不在本組範圍內，所以沒改。

## 附錄 F

### report_F — collectState、stateAnalysis（含 references）

## 行數（改前 → 改後）
- .claude/skills/collectState/SKILL.md：171 → 171
- .claude/skills/stateAnalysis/SKILL.md：197 → 197（12,444 → 12,647 字元，上限 25,000）
- .claude/skills/stateAnalysis/references/output_template.md：197 → 197（只改 COPY-START 之前的 4 行說明；骨架一字未動）
- .claude/skills/stateAnalysis/references/jp.md：35 → 35
- .claude/skills/stateAnalysis/references/hk.md：42 → 42

## 各檔修改重點
- collectState/SKILL.md：開頭改成「做什麼／輸入／產出／分工／抓取技術」條列；§0 改名「不可違反規則」（編號不變），拿掉「違反任一＝任務失敗」與 ⚠️，補上原因（即時存檔、先清後收、月檔只由主代理人寫、scan_pending 第 3 參數）；統一「月度彙整檔（下稱月檔）」；purge 步驟寫清楚「確認清單都是窗口外 → --apply」；finalize 警告處理改成條件句；§6 改成編號步驟，「§0-6」改寫為「§0 第 6 條」；§4.3 輿情平台引用改成 `AGENTS.md`「二、個股分析規則」§6（原寫 `AGENTS.md` §6，模稜兩可）；§4.1 jp REINS「不可關 TLS 驗證」改為正面句「TLS 驗證保持開啟」；標的池引用寫完整路徑 `stateAnalysis/references/jp.md`。§3、§4.2 與全部站點條目、[yyyy-mm] 標記保留。
- stateAnalysis/SKILL.md：開頭改成條列，新增「產出」一行；§0 改名「不可違反規則」（十條內容不變，第 1、7 條補原因）；§2 流程改成「如果…就…」；check 寫出預期結果（`0 個 FAIL`、結束碼 0）；§7 標題「（強制）」→「（每次都做）」；§4.1 預算 17 行與「合計 680 行」逐字保留。
- output_template.md：只潤飾 header 說明 4 行；COPY-START 之後骨架完全不動。
- jp.md／hk.md：header 3 行改清楚（標明 cc 值、增刪禁用詞要跑 selftest）；`gemini_*.md §10` 改成完整路徑 `Analysis/gemini_*.md` §10。條目內容不動。

## 刪除項目
- 無規則被刪。只刪強調字眼（「違反任一＝任務失敗」「⚠️」「**唯一**」粗體、「**要求**」粗體）。

## 規則語意變更／衝突處理（依 Routines §4.1 以腳本為準）
1. hk.md「完整版加欄（仍守每檔 ≤ 16 行）」與 SKILL.md §5.5「完整版 ≤ 15 行」及腳本 `REIT_MAX["完整版"]=15`（含 ### 標題行，超過即 FAIL）矛盾 → 改為「含標題仍守每檔 ≤ 15 行」。樣板範例 14 行＋土地年期 1 行＝15，剛好合格。
2. stateAnalysis §4.3「一行最多 3 個百分比（序列除外）」→ 依腳本 `MAX_PCT_PER_LINE` 註解改為「序列月份行、十三、十四章除外」。
3. 失效引用：stateAnalysis §8 維護第 6 條「要同步 collectState §3 盤點步驟」——盤點其實在 collectState §2 第 3 步（§3 是收集規則）→ 改為「`collectState` §2 第 3 步（盤點）」。

## 範圍外／腳本修改
- `.claude/skills/stateAnalysis/scripts/state_analysis_tools.py` docstring：`series` 說明「供第七、八章填寫」→「供第九、十章填寫」（長序列在九、十章，舊章號殘留）。只改註解；`py_compile` 通過。

## 測試結果
- 改前：`state_analysis_tools.py selftest` → 0 FAIL、WARN 0。
- 改後（在 scratch 建立 `.claude`＋`.agents` 兩份相同的副本模擬鏡像同步後）：0 FAIL、WARN 0。
- 改後直接在 repo 跑：1 FAIL＝「兩份 Skill 內容不同（.claude vs .agents）」——預期中，因為本組不可動 `.agents/skills/`；lead 跑 `selfcheck.py --fix` 同步後即消失（請同步後重跑確認）。
- `check --cc jp --draft`（現有 jp_state/AnalysisResult.md）結束碼 0。
- collectState 無 selftest 子命令（只有 window/purge/convert/finalize/check）；`--help` 與 SKILL.md 內子命令、參數一致。順手跑 `state_tools.py check --folder jp_state` 回報資料面問題（窗口外 20261030 檔、缺 202612 月檔），這是 jp_state 資料過期，不在本次範圍。
- frontmatter 檢查：collectState、stateAnalysis 皆 OK（description 280／413 字元，未改）。

## 待使用者確認
1. hk.md 的「≤ 16 行」是否原本想放寬港股完整版（因多一行土地年期）？若是，要改腳本 `REIT_MAX` 成依國家區分；目前依腳本統一為 15。
2. hk.md 政策錨點跳過 L4（L1～L3、L5～L9），jp.md 有 L4。推測是刻意保留 gemini_HkState.md 的編號，未動；如要補請確認來源。
3. jp_state 目前 `state_tools.py check` 不通過（資料過期），建議下次排程跑 `jp /collectState`。

## 附錄 G

### 報告 — 組 G（根目錄 index.md、README.md、Routines_*.md、hourAnalysis.md、llms.txt）

驗證腳本：$S/verify_G.py（公司數、AnalysisResult 有無、兩張輪替表比對、§9 網址用 urllib.parse.quote 重算、README/llms/index 內 raw 網址目標存在）
最終結果：現役 32、封存 29；輪替表 32 列 IDENTICAL（日期×資料夾、順序）且 = 根目錄公司資料夾集合；§9 61 條網址 0 錯；§9 區塊與原檔 diff 完全相同。
規則清單（改前）：$S/rules/root__*.md；原檔備份：$S/rules/orig__*。

## 各檔
### index.md 429 → 429
- 保留 §0～§10 編號、`#s3`/`#s9` 錨點；§9 一字未改（diff 驗證）。
- §3 補 J-REIT `{YYYY}{Mon}` 檔名與 `_EDINET`/`_EDGAR` 並存檔（事實取自 collectStk §5.1 表、edinet SKILL）；無分析檔的實測日期改 2026-12-01（仍是現役 0、封存 7 家，與 §9.2 標記一致）。
- §5 檢索流程補「判定產業／載入 sector-*」步驟（與 AGENTS 二、§7、README 原有流程一致；原 index 缺），Step 4 改「最新兩年年報＋最新季報」對齊 AGENTS §4.1。
- §7 加「產業檢核」列並標各項 AGENTS 章節；§8 FAQ 收進原 README 獨有的兩題（2027 檔名、更新頻率）。
- §10 依各 Skill 現行 frontmatter 更新說明（edgar 含 40-F、mops 經驗庫加 references/sources.md、sector_md.py 子指令 check/list/missing、Routines 列加 RewriteDocs）。日期 last_updated/dateModified/footer → 2026-12-01。
- 語言守則引用改為 `StockAnalysis` Skill §6.2（依 lead／E 組建議）。
- 刪除：§7 公式區塊（4 行，主檔是 AGENTS 二、§3.1～§3.3，改為引用）；§1 表「AI 爬取政策」列（與 system_context 第 6 點、§8 FAQ 重複）；⚠️ 與「NEVER/嚴禁」強調語氣。

### README.md 294 → 213
- 定位為給人看的總覽；重複內容改引用主檔：檔名規則表 → index §3；標準流程 9 步 → index §5；讀取管道 → index §2；必備數據／公式／股數 >10%／輿情平台 → AGENTS 二、§3～§7（摘要在 index §7）；共通守則 → index §6；FAQ → index §8（所有題目都已在 index §8 或 §5）。
- Skills 表依現行 frontmatter 同步（StockAnalysis 流程、collectStk §3.0/§10、edinet/edgar 錯誤 log、edgar 40-F、sector-* 加「產業本質」）；Routines 表與目錄結構補 `Routines_RewriteDocs.md`（實際存在）。
- 新增公司步驟補 `collectStk` 取財報、`sector.md` 建立、percent-encoding 產生指令（python urllib.parse.quote）。
- 刪除：sector-* 列的「書籍觀點只作參考…可持續補充其他書」（Skill 內部維護規則，留在 sector-router §7/結尾，非 README 事實）；標題 emoji。

### llms.txt 41 → 41（只同步事實）
- 修失效範例路徑：`02318中國平安/02318_annual_2025.md`（不存在）→ `02318_AnnualReport_2025.md`。
- index／README／AGENTS 三行說明同步為新分工（README 為人看的總覽；AGENTS 加 formulas、share-count、sector skills）。

### Routines_collectStk.md 58 → 58
- 保留 /goal 與輪替表（未動）；加「不可違反規則」一條（兩表同步→跑 Move2History→更新 index §4、§9，事實取自 Prompt/prompt.md）；步驟寫出原因。

### Routines_StockAnalysis.md 537 → 500
- 保留 /goal、Step 0～5 標題、「## 每日輪替表」與全部 32 筆條目（diff 相同）。
- 規則／參數／盤點／核心要求／錯誤處理由表格改條列；🚨 移除；7 條硬規則集中「不可違反規則」。
- 引用修正：術語寫英文 → SKILL.md §6.2；README「Skills」→ README「Skills 與自動化排程」（README 實際節名）。所有引用的 StockAnalysis §（1、3.1、3.3、3.4、3.5、4、4.1、5.1～5.4、6、6.2、8、8.3、8.3.3、9）已確認存在於最終版 SKILL.md。

### Routines_Move2History.md 130 → 127
- 安全準則改為開頭「不可違反規則」（7 條原樣保留）；集合表保留；Step 4 驗證、Step 5 回報改編號。
- 修正：合併註記原寫死 `merged-from: History/<FOLDER>/<FILE>`，但方向 A 異常情況是合併「到」History，來源是根目錄 → 改 `<來源路徑>` 並給例子；Step 3-5 「History/<FOLDER> 應為空」→「來源資料夾應為空」（同理）。
- EXCLUDE_DIRS 隱藏資料夾例子加 `.agents`；註明與 ArrangePublicOpinionMd、sector_md.py 排除清單一致（sector_md.py 註解原就這樣寫）。

### hourAnalysis.md 32 → 32
- 只改開頭兩行說明（目的、產出 AnalysisResult.md＋sector.md）；任務內容未動。

### Routines_hk_state.md／Routines_jp_state.md 6 → 6
- 未修改：內容已清楚、無矛盾、無過時引用。

## 規則語意變更
- 無增刪規則。衝突處理：index §5 Step 4「最新年報」→「最新兩年年報」，依 AGENTS 二、§4.1（主檔）與 README 原文。

## 範圍外修改
- 無（未動 AGENTS/CLAUDE/Routines_RewriteDocs/skills/Prompt）。無腳本修改。

## 待使用者確認
1. History/7736虎山 仍有 3 個未轉檔 PDF（AnnualReport 2024/2025、Quarter 2026Q2）；index §8 FAQ 說「只有少數轉檔失敗待換來源的檔保留 PDF」，算涵蓋，但建議跑 Convert2md 或確認是否刻意保留。
2. index §3 新增 `_EDINET`/`_EDGAR` 列：目前 repo 實際有 `*_AnnualReport_*_EDINET.md`，沒有 `_EDGAR` 檔；依 collectStk 規則保留描述，若要嚴格只列實際存在的可刪 `_EDGAR`。
3. Move2History 的「三份排除清單要一起改」是我補的維護提示（依 sector_md.py 註解）；若不想在 routine 寫此約束可刪該行。
4. README 已刪 sector-* 的「書籍觀點」說明，如要在 README 保留這個維護方針請告知。
