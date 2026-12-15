# RewriteDocs 執行報告（2026-12-15，排程觸發）

## 1. 總覽

- 依 `Routines_RewriteDocs.md` 跑完 A～G 七組：範圍內 51 個 `.md`（根目錄 11 個＋`.claude/skills` 40 個）全部從頭讀完，逐檔寫規則清單與問題清單（暫存於 scratchpad `rules/`），再依 §2 修正、逐條打勾確認規則沒有遺漏。
- 上一輪完整重寫在 2026-12-10，多數檔案已符合 §2，所以本輪只修有具體問題的地方（重複、用詞不一、文件與腳本不符、失效描述、範圍外資料夾誤判）。
- 實際修改的檔：根目錄 4 個（`CLAUDE.md`、`index.md`、`README.md`、`Routines_Move2History.md`），Skill 文件 19 個，腳本 2 個（最小修正）。
- 總行數 7,655 → 7,662（+7）。行數有變的檔：
  - `CLAUDE.md` 0 → 1（還原）
  - `.claude/skills/mops/SKILL.md` 184 → 190（+6：§4.2 第 3 步長句拆成 3 個子條與 code block，內容不變）
  - `.claude/skills/collectState/SKILL.md` 171 → 177（+6：§4.1 E、§4.2 D 長行拆成子條，內容不變）
  - `.claude/skills/InvestFolder/SKILL.md` 306 → 304
  - `.claude/skills/collectStk/SKILL.md` 441 → 439
  - `.claude/skills/StockAnalysis/SKILL.md` 906 → 904
  - 其他檔行數不變。

## 2. 驗證結果（§5 步驟 4，最後一次）

- `selfcheck.py --fix`／`selfcheck.py`：`0 error, 0 warning`
- `state_analysis_tools.py selftest`：`✅ 0 個 FAIL｜WARN 0`（SKILL.md 13,861／25,000 字元）
- `sector_md.py check`：結束碼 0（31 個公司資料夾，失敗 0）
- `diff -rq .claude/skills .agents/skills`：沒有輸出
- 行數 > 1000 的檔：沒有（最長 `StockAnalysis/SKILL.md` 904 行；`collectStk/SKILL.md` 439 ≤ 450；`collectStk/references/*.md` 最長 77 ≤ 150）
- frontmatter：40 個 Skill 全部 OK（description 都沒改）
- `edinet`／`edgar`／`hkexnews`／`mops` 的 `selftest --offline`：全部通過
- `check_result.py` selftest 35/35；`arrange_public_opinion.py --selftest` OK；`invest_folder.py selftest` 48/48、`check` DRIFT 0
- 章節引用：§3 第 1 條列的高引用章節逐一用 `grep "^#"` 確認存在（collectStk §4.4、§5.1 本來就是 §4／§5 指引表的列，指向 `references/sites_*.md`，沒有變動）；`edgar/references/lessons.md` A～D 四節保留。

## 3. 各組／各檔修改重點

### A `AGENTS.md`、`CLAUDE.md`
- `AGENTS.md`：逐條列出 23 組規則核對，沒有強調符號、矛盾或失效引用；規則內容屬使用者偏好（§3 第 3 條），不修改。
- `CLAUDE.md`：還原為一行 `@AGENTS.md`（見 §7 第 1 項）。

### B `sector-router`＋18 個 `sector-*`
- `sector-router`：§7 範本句的巢狀反引號改雙反引號（原本 Markdown 會斷成多段 code）；§5.4「營業活動現金流」統一成「營業現金流（OCF）」；開頭版面限制補原因；§3.3 `updated` 補台北時間取日期指令與原因；§6.1 紅旗「需追蹤」標記 ⏸ 改 ⚪（見 §5）。
- `sector-banks`、`sector-insurance`：§8 FCF 條寫清楚「`StockAnalysis` §3.3.2 固定句一字不改（`check_result.py` 靠它辨識），ROA／OPAT 序列另起一行」，原本「照抄」後又接不同句尾，讀者不知道要不要改字。
- `sector-semiconductors`：§7 重抄的 SOTP 公式改為引用 `sector-router` §2.3（與 `sector-hardware` 一致）。
- `sector-real-estate`：「營業活動現金流」統一用詞。`sector-software`：GAAP、EV 首次出現補中文全稱。
- 其餘 13 個 sector 檔核對後無需修改（§1～§7 骨架、§8～§10 名稱、市場順序、對 router 的引用都一致）。

### C `edinet`、`edgar`、`hkexnews`、`mops`
- 4 檔 §9.2 第 4 步（鏡像同步）統一寫法，都指向 collectStk §10.2 的 `selfcheck.py` 修正模式。
- `edinet`、`edgar`、`hkexnews` §1 補 `--out` 用法（資料夾名稱不是預設樣式時）；`edinet` 另補 `--full-scan`。參數都已存在於腳本。
- `mops` §2：文件寫「`verify`、`lessons` 的 `--code` 預設上次 plan 的公司」，與腳本不符 → 改成實際行為（`download`、`ingest`、`verify` 用 `load_plan` 預設上次 plan；`lessons --code` 只是篩選，不填列全部）。
- `edgar/references/lessons.md`、`mops/references/sources.md`：核對後無需修改，所有經驗與 `[yyyy-mm]` 標記保留。

### D `collectStk`、`Convert2md`、`ArrangePublicOpinionMd`、`rg`、`InvestFolder`
- `collectStk/SKILL.md` §9 第 2 步：重抄的 Convert2md `save_path` 與 150 頁逾時規則改為引用 Convert2md 步驟 3b 與錯誤處理表。`references/*.md` 4 檔核對後無需修改。
- `Convert2md`：步驟 3b 與不可違反規則 6 重複 → 改引用；步驟 5 寫明被其他 Skill 呼叫時回報給呼叫方。
- `ArrangePublicOpinionMd`：§2 公司資料夾排除清單補 `Invest`（見 §6）。`rg`：無需修改。
- `InvestFolder`：§1 註明 `CalcRate.xlsb` 不在 repo；§3.3 註明 `Analysis/MyBuy.md` 不在 repo；§11 同步改用 `selfcheck.py --fix`；§12 整理變更紀錄。

### E `StockAnalysis`
- §8.1 第 8、9 步與 §1 Step 7、8 重複 → 合併成一步引用；§3.4 開頭兩行與 §3.3.2、§4.4 第 6.1 小節重複 → 合併到 6.1；§3.1「REIT 另加」混入通用的股數變化規則 → 拆成獨立一條；「本地」5 處統一成「本機」（與 `AGENTS.md` 一致）。被引用的章節號全部保留。

### F `collectState`、`stateAnalysis`
- `collectState` §4.1 E、§4.2 D 一行塞多條規則 → 拆成子條，內容不變。
- `stateAnalysis` §4.1 標題括號與 §8 維護第 2、3 條重複 → 改引用；§4.1 的 17 行預算（合計 523）與腳本 `BUDGET` 一致，未動。
- `references/jp.md`「不做」欄位移到和 `hk.md`、SKILL §6 相同的順序（逐行比對內容未變）。`hk.md`、`output_template.md` 無需修改。

### G 根目錄
- `index.md`：`last_updated`／`dateModified`／頁尾日期更新為 2026-12-15；§3「實測」重新實測（現役 32 家都有 `AnalysisResult.md`、封存 7 家沒有，與 §9.2 一致）；`Invest/` 列註明 `CalcRate.xlsb` 不在 repo。§4.1 與輪替表逐列一致。
- `README.md`：`Invest/` 列同上。其他內容與 B～F 結果一致，無需修改。
- `Routines_Move2History.md`：`EXCLUDE_DIRS` 補 `Invest`（見 §6）。
- `Routines_collectStk.md` 與 `Routines_StockAnalysis.md`：兩張輪替表用程式逐列比對，32 間公司的「執行日期 × 公司資料夾」完全相同、順序相同；`Routines_StockAnalysis.md` 引用的 SKILL 章節在 E 組改完後都還在。無需修改。
- `Routines_hk_state.md`、`Routines_jp_state.md`、`hourAnalysis.md`、`llms.txt`：核對後無需修改（`llms.txt` 公司數 32／29／61 正確）。

## 4. 刪除項目

- 沒有刪除任何規則。只合併重複寫法：`StockAnalysis` §8.1 第 9 步（併入第 8 步）、§3.4 開頭兩行（併入 §4.4 6.1 與 §3.3.2）；`collectStk` §9 重抄的 Convert2md 細節（改引用）；`Convert2md` 步驟 3b 重複句（改引用）；`sector-semiconductors` 重抄的 SOTP 公式（改引用 router §2.3）；`InvestFolder` §11 PowerShell 同步區塊（改用 `selfcheck.py --fix`）。

## 5. 規則語意變更

- `sector-router` §6.1：紅旗「需追蹤」標記由 ⏸ 改為 ⚪。原因：`StockAnalysis` §5.4 定義 ⏸ = 「沿用（已查核仍成立）」、⚪ = 注意／中性，兩檔矛盾；依 §4 第 1 條以產出 `AnalysisResult.md` 的 `StockAnalysis` 為準。
- `mops` §2：`lessons --code` 的說明改成腳本實際行為（文件原本寫錯，腳本行為沒變）。

## 6. 範圍外的修改

- **非公司資料夾排除清單補 `Invest`**（`Invest/` 於 2026-12-13 新增，五處清單都漏了）：
  - 影響：`Routines_Move2History.md` 方向 A 會把 `Invest/` 當成「不在輪替表的公司」搬進 `History/`；`sector_md.py missing` 把它列為缺 `sector.md` 的公司；`ArrangePublicOpinionMd` 會掃描它。
  - 修正：`Routines_Move2History.md`、`.claude/skills/sector-router/scripts/sector_md.py`、`.claude/skills/ArrangePublicOpinionMd/scripts/arrange_public_opinion.py` 與其 SKILL.md 各加 `Invest`。`py_compile` 通過；`sector_md.py missing` 不再列 `Invest`；`arrange_public_opinion.py --selftest` OK。
- C 組 selftest 第一次失敗時自動產生的 `Log/edinet_error.md`、`Log/edgar_error.md`、`Log/hkexnews_error.md`（未追蹤，只有本輪的 SELFTEST_FAIL）已刪除。

## 7. 待使用者確認

1. **`CLAUDE.md` 被刪除**：2026-12-12 的 `Last Sync (Mobile)` commit `ce493cc` 把它刪掉。本輪依 §3 第 2 條還原成 `@AGENTS.md`。如果是刻意刪除，請說明，下一輪會改寫 `AGENTS.md`、`README.md`、`index.md` 裡提到它的地方。手機同步可能會再刪一次，建議把它加進手機同步的資料夾。
2. **`Invest/CalcRate.xlsb` 被刪除**（commit `e394730`，訊息 `hgfhfg`）：資料檔不還原，文件只註明「不在 repo」。要保留請重新同步；確定不要了，`InvestFolder` §8.2 可以改成「已退場」。
3. **`edgar.py` 執行報告日期用 UTC**：`Log/edgar_Summary_{date.today()}`（約第 867 行）在雲端會比台北少一天；edinet、hkexnews、mops 都已改成台北時間。建議照 edinet 的寫法改一行。
4. **edinet／edgar／hkexnews 的 selftest 會誤抓其他工具的參數**：SKILL.md 裡寫到 `selfcheck.py --fix` 這類別的腳本參數，也會被當成自己 CLI 的參數檢查而 FAIL（mops 不會）。建議把前三個的比對規則改成和 mops 一樣。
5. **hk 第 3 盞燈定義有歧義**（`stateAnalysis/references/hk.md`）：③ 寫「一線二手環比連 6 月 ≥ 0」，「4 個月規則」又寫「≥ 3 城通過 → 燈 3 可 🟡→🟢」，樣板辭典寫「4 個月規則通過才亮第 3 盞燈」。請定案以哪個為準。
6. **`collectStk/references` 有籌碼／技術面資料的收集描述**（`sites_tw.md` 開頭「籌碼」、HiStock「三大法人、融資券、借券」、富聯網「籌碼參考」；`sites_jp.md` 株探「信用倍率、日線」），可能和 `AGENTS.md` 二 §8 衝突。collectStk §8.3 寫入時已過濾，所以沒刪。建議二選一：在這些列註明「只供參考，不寫進輿情／分析」，或直接刪掉這些用途。
7. **`sector-business-services` 與 `sector-telecom` 都涵蓋「保有顧客型代理與轉售」**：建議在 `sector-router` §2.3 或 §4 寫明電信轉售歸 telecom、其他代理轉售歸 business-services。
8. **`sector-router` §7 經驗格式是 `- yyyy-MM-dd｜…`**，與本 routine §2.1 對其他經驗庫的 `[yyyy-mm]` 不同。目前沒有任何條目，所以沒有實際衝突；要不要統一請決定。
9. **`Analysis/MyBuy.md` 已不在 repo**：`InvestFolder` 的 `check` 仍保留「如果它出現就比對」的邏輯；確定退場的話可以刪掉這段比對。
10. 兩個範圍外的輿情檔引用了舊的 StockAnalysis 章節號（`03606福耀玻璃/2026_PublicOpinion.md` 的 §6.3、`4979OAT/2026_PublicOpinion.md` 的 §7）。它們是歷史紀錄，依範圍規定不修改。
