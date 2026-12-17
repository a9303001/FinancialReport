# RewriteDocs 執行報告（2026-12-17，排程觸發）

## 1. 總覽

- 範圍內 50 個檔（根目錄 10 個 `.md`＋`llms.txt`、`.claude/skills` 39 個 `.md`）分 4 組全部讀完。每個檔都寫了規則清單與問題清單（暫存於 scratchpad `rules/`，共 50 份，不 commit）。只修有證據的具體問題。
- 上一輪完整重寫在 2026-12-15。之後動過的範圍內檔案：`mops/SKILL.md`（+1 行變更紀錄，核對無誤）、使用者刪除 `rg` Skill（`2feb799`），以及使用者修改 `README.md`、`index.md` 與本 routine（`13b704b`）。
- 修改的檔：
  - 根目錄 4 個：`index.md`、`README.md`、`Routines_Move2History.md`、`llms.txt`。
  - Skill 文件 10 個：`collectStk`、`edgar`、`edinet`、`sector-energy`、`StockAnalysis`、`InvestFolder`、`stateAnalysis` 的 SKILL.md 與 `references/output_template.md`。
  - 腳本 3 個，都是最小修正。
  - 刪除 1 個鏡像：`.agents/skills/rg/`。
- 總行數 7,594 → 7,598（+4）。行數有變的檔：
  - `index.md` 416 → 420（+4）：還原被誤併掉的 4 列對照表，`rg` 列不還原，再補一個 `s5` 錨點。
  - `README.md` 215 → 214（-1）：刪掉 Skill 表中間的空行。
  - `.claude/skills/edgar/SKILL.md` 165 → 166（+1）：§10 補一筆變更紀錄。
  - 其他檔只改寫既有行，行數不變。

## 2. 驗證結果（§5 步驟 4，最後一次）

- `selfcheck.py --fix`／`selfcheck.py`：`0 error, 0 warning`
- `state_analysis_tools.py selftest`：`✅ 0 個 FAIL｜WARN 0`
- `sector_md.py check`：結束碼 0
- `diff -rq .claude/skills .agents/skills`：只差 `Convert2md/scripts/__pycache__`。它被 `.gitignore` 排除，selfcheck 也略過；git 追蹤的內容完全一致。
- 行數 > 1000 的檔：沒有（`collectStk/SKILL.md` 439 ≤ 450）。
- frontmatter：30 個 Skill 全部 OK。
- 腳本 selftest：
  - `edinet`／`edgar`／`hkexnews`／`mops` 的 `selftest --offline` 全部通過。
  - `check_result.py selftest` 35/35；`invest_folder.py selftest` 48/48；`invest_folder.py check` DRIFT 0。
- 引用地圖：步驟 1 的兩個 grep，改前 267 筆、改後 269 筆。可對到「檔案或 Skill＋§編號」的引用逐一比對目標檔的標題，改前改後都全部解析成功，沒有新增斷鏈。
  - `collectStk §5.1` 是 §5 指引表裡的一列，不是標題。
  - 腳本內寫的 `SKILL.md §N` 對應它自己所在的 Skill，也都存在。
  - 路徑引用只有 `.env`（gitignore 的密鑰檔）和 `sector-` 前綴樣式不是實體檔，屬正常。
- 兩張輪替表：32 間公司的「執行日期 × 公司資料夾」完全相同、順序相同。32 個公司資料夾都存在，也都有 `AnalysisResult.md`。

## 2.1 規則逐條核對（§5 步驟 3 第 2 項）

- 規則清單：範圍內 50 個檔各一份。`rg` Skill 已在本輪前刪除，所以範圍是根目錄 10 個 `.md`＋`llms.txt`，加上 `.claude/skills` 39 個 `.md`。上一版報告寫 51 是誤算。`CLAUDE.md` 的清單本輪補上。
- 12 個有修改的檔：用程式比對舊版（`05e3f8b`）與新版的每一行。舊版行原封不動留在新版的共 3,226 行；改寫的非空行共 28 行，另有 1 行只移位置（利差行），共 29 項，逐項說明如下。
- 有修改的行：
  - **只改日期或事實**：`index.md` 日期 4 行（未改規則）。
  - **補資訊，原規則保留**：
    - `index.md` FAQ、對照表；`README.md` 2 行；`llms.txt` 1 行。
    - `collectStk` 5 行；`edinet` 2 行；`InvestFolder` 2 行。
    - `StockAnalysis` 第 10 條指令與說明 2 行、F11 描述 1 行。
    - `stateAnalysis` 1 行；`output_template.md` 四階段辭典 1 行（日本版定義保留為例子）。
  - **只移位置**：`output_template.md` 利差行（內容一字不改）。
  - **合併為引用**：`sector-energy` 1 行（60–65 改引 §7 的 60–75，見 §3 B）。
  - **規則語意變更**：`StockAnalysis` 口徑 1 行、`Routines_Move2History.md` 2 行，已列在 §5。
- 未修改的 38 個檔：內容沒動（`git diff 05e3f8b HEAD` 無變更），所以規則不會少；規則清單只用來找問題。修改的 12 個檔，「規則沒少」的依據是上面的逐行比對，不是錨點比對：沒改的行一字未動，有改的 31 項逐項判定。
- 規則清單錨點勾選：用程式比對 12 個修改檔的規則清單錨點（反引號內的名稱、帶單位的數字）在新檔是否都在。151 條中 150 條勾到；唯一沒勾到的是 `sector-energy` L71「Brent 60–65 美元」，那是刻意改成引用 §7（見 §3 B）。
- 29 項逐項判定（舊行 → 新寫法：判定）：
  1. `InvestFolder` 結束碼列 → 原 0／1／2／3 定義全留，3 補「selftest FAIL」：保留＋補充
  2. `InvestFolder` G 欄匯率 → 「手動輸入」規則留，數值改成活頁簿實際值：事實更新
  3. `StockAnalysis` 第 10 條說明 → 原句全留，補 `--extra` 用法：保留＋補充
  4. `StockAnalysis` 第 10 條指令 → 原指令加 `--extra <題數>`：保留＋補充
  5. `StockAnalysis` §3.2 F11 描述 → 「不寫的完整用語」清單不變，只改腳本擋多少的描述：描述更正
  6. `StockAnalysis` §5.1.1 口徑種類 → 三種口徑都還在，改成預設＋例外：規則語意變更（§5 第 1 條）
  7. `collectStk` §5 命名表並存列 → `_EDINET`、`_EDGAR` 留，補 `_HKEX`／`_EN`／`_MOPS`：保留＋補充
  8. `collectStk` §5 舊檔名辨識 → 全部舊檔名樣式留，補腳本名：保留＋補充
  9. `collectStk` §8.3 第 6 條 → 回查本機財報規則全留，只改搜尋工具寫法：保留
  10. `collectStk` §10 第 1 步 → E1～E9、W1～W3 全留，E4 補孤兒鏡像：保留＋補充
  11. `collectStk` §11 報告欄位 → 四市場欄位全留，台股補 `_MOPS`：保留＋補充
  12. `edinet` §1 第 2 步 → 其他來源清單全留，Ullet 改註出處：保留＋出處更正
  13. `edinet` §1 第 6 步 → CID 亂碼與公司名不符兩個處理都留，english 改寫實際行為：描述更正
  14. `sector-energy` §6 紅旗 → 紅旗條件留，油價區間改引用 §7：合併為引用
  15. `stateAnalysis` §8 第 7 條 → 名詞小辭典規則留，「其餘相同」改成「不同時以本檔為準」：描述更正
  16. `output_template.md` 利差行 → 一字不改，移到負債比率後：只移位置
  17. `output_template.md` 四階段辭典 → 日本版定義留作例子，補「見國家模組」：保留＋補充
  18. `README.md` 閱讀順序 → 四種檔都在，順序改成和 `index.md` §5 一致：描述更正
  19. `README.md` REIT 篩選列 → Top10／Top20 留，詳細檔數更正：事實更正
  20. `Routines_Move2History.md` 規則 6 → 「驗證未過不 commit、保留現場回報」留，還原指令換成有效的：規則語意變更（§5 第 3 條）
  21. `Routines_Move2History.md` Step 4 第 4 點 → 原條件留，補重複檔例外：規則語意變更（§5 第 2 條）
  22～24. `index.md` 3 處 `last_updated`／`dateModified` → 日期更新：事實更新
  25. `index.md` §3 實測句 → 結論不變，日期更新：事實更新
  26. `index.md` FAQ PDF → 原例外全留，補 `History/` 封存資料夾：保留＋補充
  27. `index.md` 對照表 `sector-router` 列 → 還原成 `9084a7f` 原文，並補回 3 列：修復損壞
  28. `index.md` 頁尾日期 → 日期更新：事實更新
  29. `llms.txt` 閱讀順序 → 五種檔都在，順序改成和 `index.md` §5 一致：描述更正
  30. `edgar` §10 → 新增一筆變更紀錄（純新增，沒改任何舊行）：新增
  31. `index.md` §5 前 → 新增 `<a id="s5"></a>` 錨點（純新增，供 README 連結）：新增
- 規則清單逐條勾選（12 個修改檔，共 151 條；每條都定位到舊版的來源行或章節範圍）：
  - 98 條：來源範圍在新版一字未動 ✅
  - 20 條：來源範圍內有修改，各自對應下方逐項判定的編號 ✅
    - `StockAnalysis` 3 條 → 第 5、6 項
    - `collectStk` 5 條 → 第 7～11 項
    - `edgar` 1 條 → 第 30 項；`edinet` 1 條 → 第 12、13 項；`sector-energy` 1 條 → 第 14 項
    - `README` 1 條 → 第 18 項
    - `index` 8 條 → 第 24～28、31 項
  - 33 條：只有摘要，沒有行號或章節，逐條人工對照 31 項修改 ✅
    - `InvestFolder` 6 條：修改只動結束碼與匯率，不涉及這 6 條。
    - `stateAnalysis` 3 條＋樣板 2 條：保留。第 15 項加強零 code block；利差移位後 selftest 通過。
    - `README` 11 條：保留。Routines 表那條含第 19 項的更正列。
    - `Move2History` 5 條：保留。規則 6 與 Step 4 的修改就是第 20、21 項，已列在 §5。
    - `index` 2 條：只改日期（第 22～24 項）。
    - `llms.txt` 4 條：閱讀順序那條就是第 29 項，刻意和 `index.md` §5 對齊；其餘未動。
- 行級規則清單（最嚴格版本，依 §5 步驟 2「一行一條」）：12 個修改檔的舊版共 2,535 個非空行，每一行當成一條規則項，逐條程式勾選。
  - 2,507 條：在新版一字未動 ✅
  - 28 條：對應逐項判定第 1～29 項 ✅（利差行一字未改，只移位置，算在一字未動）
  - 0 條：未對應
  - 上面 33 條摘要型規則所在的每一行都包含在這 2,535 條裡，所以也一併逐行勾到。逐行清單存在 scratchpad 的 `rule_tickoff_lines.txt`（暫存，不 commit）。
  - 33 條摘要型規則另外逐條在最終檔中找到承載行（例：`InvestFolder` L16「只讀不寫」、L19 `data_only=True`、L165 `first_buy`；`Routines_Move2History.md` L11「位元級完全相同」、L59 `A = R − T`、L60 `B = H ∩ T`；`README.md` L197「新增一間公司」；`llms.txt` L13 閱讀順序），33／33 都找到。
  - 結果：151 條全部勾到，沒有規則遺失。逐條清單存在 scratchpad 的 `rule_tickoff.txt`（暫存，不 commit）。
- 複核：用 `difflib` 對 12 個檔列出全部 32 個變更區塊，每塊都印出完整舊行與新行逐一對照。32 塊＝上表 31 項，其中利差行的移位算 2 塊（刪＋插）。每一項判定都和實際 diff 一致。

## 3. 各組／各檔修改重點

### A `AGENTS.md`、`CLAUDE.md`
- 讀完，沒有問題；`CLAUDE.md` 仍是一行 `@AGENTS.md`。無需修改。

### B `sector-router`＋18 個 `sector-*`
- §1～§7 骨架完整。§8 以後的例外（banks、insurance、reits）都和 router §7 列的例外一致，交叉引用全部存在。
- `sector-energy` §6 紅旗寫「Brent 60–65 美元」，同檔 §7 評價方法寫「60–75 美元」，同一個 mid-cycle 油價有兩個區間。§6 改成「區間見 §7」。

### C `edinet`、`edgar`、`hkexnews`、`mops`
- `edgar.py` `write_summary()`：執行報告的檔名與標頭日期改用台北時間，寫法和 edinet、hkexnews 相同（上輪待確認第 3 項）。§10 補變更紀錄。
- `edinet` §1 第 6 步：原寫「CID 亂碼 → 改抓英文版（`--format english`）」。但腳本的 english 格式下載的是 ZIP（`edinet.py` 第 90 行），Convert2md 不會轉。改成「先從 IR Bank 或官網 IR 取 PDF；english 是 ZIP，要先解壓」。
- `edinet` §1 第 2 步：Ullet 被寫成 collectStk §7.3 日股的來源之一，但 collectStk 那一列並沒有它。改寫為「另可用 `AGENTS.md` 二 §4.3 列的 Ullet」。
- 4 個下載 Skill 的子指令和參數全部對得上 `--help`。

### D `collectStk`、`Convert2md`、`ArrangePublicOpinionMd`
- `selfcheck.py` E4 原本只檢查 `.claude/skills` 有的資料夾，所以 `.agents/skills/rg` 殘留也沒被抓到。現在會檢查鏡像多出來的 skill，`--fix` 會刪除它；腳本說明和 SKILL §10 已同步更新。
- §5 命名表「同名但文件種類不同」原本只寫日股 `_EDINET`、美股 `_EDGAR`。補上港股 `_HKEX`（同名檔是中文版時用 `_EN`）與台股 `_MOPS`。
- 同一節的舊檔名辨識補上 `hkexnews.py`、`mops.py`；§11 報告的台股欄補「是否 `_MOPS` 並存」。
- §8.3「先 `rg` 公司資料夾」改成「先用內建 Grep 工具（沒有時用 `rg` 或 `grep -rn`）」，因為 `rg` Skill 已刪除。
- `Convert2md`、`ArrangePublicOpinionMd`、`references/*.md`：讀完，沒有問題。

### E `StockAnalysis`、`InvestFolder`
- `StockAnalysis` §5.1.1 股數口徑寫「三選一」，和 `AGENTS.md` 二 §2（用最新流通在外股數）及同檔 §3.3 的「預設期末流通在外」矛盾。改成「預設期末流通在外；其他口徑只用在就地標註」（見 §5）。
- 「不可違反規則」第 10 條的驗收指令補上 `--extra <題數>`，因為不加的話，F05 不會檢查「你問的問題」每題都有答案。
- §3.2 原寫「F11 依此擋用語」，但腳本只擋其中的常見用語，改成照實描述。
- `InvestFolder`：結束碼 3 補「selftest 有 FAIL」（`invest_folder.py` 第 653 行）；匯率範例更新為 2026-12-17 活頁簿實際值，並註明「以活頁簿為準」。

### F `collectState`、`stateAnalysis`
- `stateAnalysis` §8 原寫「其餘寫作規則與 StockAnalysis 相同」，但兩邊在術語寫法、code block、每單位化三處不同。改成「不同時以本檔為準」。
- `output_template.md`：
  - 十章「利差」行移到必備五項之後，和 SKILL §4.2 的順序一致。
  - 四階段辭典原本只寫日本版定義（港股定義不同），改成「各階段定義見國家模組」，日本版當例子。
- `state_analysis_tools.py` 兩處註解和程式不符，已更正：docstring 的「距 1000 行」改成 800（`MAX_LINES`），「3 行內」改成 `FORCED_TOP`（6）。邏輯沒動，selftest 通過。
- `collectState`、`jp.md`、`hk.md`：讀完，沒有問題。

### G 根目錄
- `index.md` 檔案對照表：commit `13b704b` 刪 `rg` 列時，誤把 `sector-router` 列截斷，`sector-*`、`InvestFolder`、`Routines_*.md` 三列也一起消失。已從 `9084a7f` 版還原這 4 列。
- `index.md` 其他修改：
  - 新增 `s5` 錨點。
  - FAQ 的 PDF 說明補上 `History/7736虎山/` 還留著已轉檔的 PDF。
  - 日期與 §3 實測日期更新為 2026-12-17。
- `README.md`：
  - Skill 表刪掉 `rg` 列後留下的空行（它會把表格切成兩段）。
  - 日股 REIT 篩選寫「Top10 詳細檔」，實際是 Top20 每檔一個（`JpReitScreenerResult/` 有 20 個詳細檔），已更正。
  - 閱讀順序改成和 `index.md` §5 一致。
- `llms.txt`：閱讀順序改成和 `index.md` §5 一致；其他事實核對無誤。
- `Routines_Move2History.md`：
  - 規則 6 的還原指令 `git checkout .` 還原不了已暫存的 `git mv`，改用 `git reset --hard HEAD`。Step 0 已確認工作區乾淨，所以安全。
  - Step 4 第 4 點原要求「沒有孤立的 D」，和 Step 3 第 2 點刪除重複檔互相矛盾，改成重複檔的 `D` 算例外。
- `Routines_collectStk.md`、`Routines_StockAnalysis.md`、`Routines_hk_state.md`、`Routines_jp_state.md`、`hourAnalysis.md`：讀完，沒有問題。

## 4. 刪除項目

- `.agents/skills/rg/SKILL.md`：鏡像殘留。使用者已刪除 `.claude/skills/rg`，也把它從本 routine 的範圍移除。
- 沒有刪除任何規則。

## 5. 規則語意變更

- `StockAnalysis` §5.1.1：股數口徑由「三選一」改為「預設期末流通在外，其他口徑只做就地標註」。原因是和 `AGENTS.md` 二 §2 矛盾，依 §4 第 1 條以 `AGENTS.md` 為準；同檔 §3.3 本來就這樣寫。
- `Routines_Move2History.md` Step 4 第 4 點：允許 Step 3 第 2 點刪除的位元級重複檔顯示為 `D`。原因是原規則和同檔 Step 3 衝突，每次刪重複檔都會驗證失敗。
- `Routines_Move2History.md` 規則 6：還原指令改成 `git reset --hard HEAD`。原指令實測無效（`git mv` 後跑 `git checkout .` 仍是 `R` 狀態）。

## 6. 範圍外的修改

- 沒有修改範圍外資料夾。
- 腳本最小修正 3 個，全部通過 `py_compile` 與各自的 selftest：
  - `edgar/scripts/edgar.py`：台北日期。
  - `collectStk/scripts/selfcheck.py`：E4 抓鏡像多出的 skill。
  - `stateAnalysis/scripts/state_analysis_tools.py`：只改註解。
- selftest 在鏡像同步前產生的 `Log/edgar_error.md` 已刪除。它未被追蹤，內容只有本輪的 SELFTEST_FAIL。
- 本輪前半段的 commit 已經由 `auto-merge.yml` 合進 `master`（PR #1037）。後半段的 commit 推到同一個工作分支。

## 7. 待使用者確認

1. **刪除 `rg` Skill 是否刻意**：本輪當作刻意處理。如果要保留，請還原 `.claude/skills/rg/`，`selfcheck.py --fix` 會自動補回鏡像。另外 `.claude/settings.local.json` 留有一個空行（`13b704b`，範圍外，未動）。
2. **用手機改表格容易弄壞**：這次 `index.md` 被誤併 4 列。改完建議跑一次 `python3 .claude/skills/collectStk/scripts/selfcheck.py`。
3. **`check_result.py` F11 漏擋部分技術面用語**：例如跳空缺口、量能、成交張數、距高點、單日／單週漲跌幅、主力進出、大戶持股。這次只改了文件描述；要不要把這些補進 `TECH_RE`，請決定。
4. **日股來源要不要正式加 Ullet**：`AGENTS.md` 二 §4.3 有列 Ullet，但 collectStk §7.3 日股列沒有。要不要加進 collectStk，請決定。
5. **上輪（2026-12-15）待確認第 4～10 項仍未處理**：selftest 參數比對規則、hk 第 3 盞燈定義、`collectStk/references` 的籌碼／技術面描述、電信轉售歸屬、`sector-router` §7 經驗日期格式、`Analysis/MyBuy.md` 比對邏輯、範圍外輿情檔的舊章節號。第 3 項（edgar UTC 日期）本輪已修。
