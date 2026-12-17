# RewriteDocs 執行報告（2026-12-17，排程觸發）

## 1. 總覽

- 上一輪完整重寫在 2026-12-15（`Log/RewriteDocs_Summary_20261215.md`），當時 51 個範圍內 `.md` 已逐檔讀完並對照規則清單。本輪先用 `git diff 9084a7f HEAD` 找出之後動過的範圍內檔案，只改有具體問題的地方：
  - 2026-12-16～17 的變動：`mops/SKILL.md`（+1 行變更紀錄，已核對無問題）、使用者刪除 `rg` Skill（commit `2feb799`）並修改 `README.md`、`index.md`、本 routine（commit `13b704b`）。
  - 全部範圍內檔案另做自動掃描：frontmatter、強調符號、行數上限、§ 引用（`selfcheck.py` E2）、兩張輪替表逐列比對、四個下載 Skill 的 selftest。
- 修改的檔：根目錄 2 個（`index.md`、`README.md`），Skill 文件 2 個（`collectStk/SKILL.md`、`edgar/SKILL.md`），腳本 2 個（最小修正），鏡像刪除 1 個（`.agents/skills/rg/`）。
- 總行數 7,594 → 7,597（+3）。行數有變的檔：
  - `index.md` 416 → 419（+3：還原被誤併掉的 4 列對照表，扣掉使用者刪除的 `rg` 列）
  - `README.md` 215 → 214（-1：刪掉 Skill 表中間的空行）
  - `.claude/skills/edgar/SKILL.md` 165 → 166（+1：§10 變更紀錄）

## 2. 驗證結果（§5 步驟 4，最後一次）

- `selfcheck.py --fix`／`selfcheck.py`：`0 error, 0 warning`
- `state_analysis_tools.py selftest`：`✅ 0 個 FAIL｜WARN 0`（SKILL.md 13,861／25,000 字元）
- `sector_md.py check`：結束碼 0
- `diff -rq .claude/skills .agents/skills`：只有 `Convert2md/scripts/__pycache__`（`.gitignore` 已排除、不進 git；`selfcheck.py` 的 IGNORE 也略過它）。git 追蹤的內容完全一致。
- 行數 > 1000 的檔：沒有（`collectStk/SKILL.md` 439 ≤ 450）
- frontmatter：30 個 Skill 全部 OK
- `edinet`／`edgar`／`hkexnews`／`mops` 的 `selftest --offline`：全部通過
- 兩張輪替表：`Routines_collectStk.md` 與 `Routines_StockAnalysis.md` 32 間公司的「執行日期 × 公司資料夾」完全相同、順序相同；32 個公司資料夾都存在且都有 `AnalysisResult.md`；`History/` 29 家、7 家沒有分析檔（與 `index.md` §9.2 一致）。

## 3. 各組／各檔修改重點

### A `AGENTS.md`、`CLAUDE.md`
- 上一輪後沒有變動；`CLAUDE.md` 仍是一行 `@AGENTS.md`。無需修改。

### B `sector-router`＋18 個 `sector-*`
- 上一輪後沒有變動，自動檢查通過。無需修改。

### C `edinet`、`edgar`、`hkexnews`、`mops`
- `edgar/scripts/edgar.py` `write_summary()`：`Log/edgar_Summary_{yyyyMMdd}.md` 的檔名與標頭日期改用台北時間（上輪待確認第 3 項；寫法和 edinet、hkexnews 相同）。`edgar/SKILL.md` §10 補變更紀錄。
- `mops/SKILL.md`：12-17 新增的 `en_lag_days_fin` 說明與變更紀錄核對過，和 `learned.json`、腳本一致。

### D `collectStk`、`Convert2md`、`ArrangePublicOpinionMd`
- `collectStk/scripts/selfcheck.py` E4：原本只檢查 `.claude/skills` 有的資料夾，所以使用者刪掉 `.claude/skills/rg` 後，`.agents/skills/rg` 殘留且 selfcheck 顯示 0 error（`diff -rq` 卻有輸出）。新增「鏡像多出的 skill」檢查，`--fix` 會刪除它。已用它刪除 `.agents/skills/rg/`。腳本開頭說明與 `collectStk/SKILL.md` §10 第 1 步同步寫上這一點。
- `collectStk/SKILL.md` §8.3（輿情的「具體財務事件要回查本機財報」）：原寫「先 `rg` 公司資料夾」，`rg` Skill 刪除後就沒有地方說明要用哪個工具 → 改成「先用內建 Grep 工具（沒有時用 `rg` 或 `grep -rn`）」。

### E `StockAnalysis`、F `collectState`、`stateAnalysis`
- 上一輪後沒有變動，selftest 通過。無需修改。

### G 根目錄
- `index.md`（檔案對照表）：commit `13b704b` 刪除 `rg` 列時，誤把 `sector-router` 列截斷並和 `Routines_*.md` 列黏成一行，`sector-*`、`InvestFolder`、`Routines_*.md` 三列一起消失。已從 `9084a7f` 版還原這 4 列（`rg` 列依使用者意圖不還原）。`last_updated`、`dateModified`、頁尾日期與 §3 實測日期更新為 2026-12-17。
- `README.md` Skill 表：刪掉 `rg` 列後留下空行，Markdown 會把表格切成兩段，`InvestFolder` 後面的內容不再屬於表格 → 刪除空行。
- `Routines_collectStk.md`、`Routines_StockAnalysis.md`、`Routines_Move2History.md`、`Routines_hk_state.md`、`Routines_jp_state.md`、`hourAnalysis.md`、`llms.txt`：核對後無需修改（`llms.txt` 沒有提到 `rg`，公司數 32／29 正確）。

## 4. 刪除項目

- `.agents/skills/rg/SKILL.md`：鏡像殘留。使用者已在 `.claude/skills` 刪除 `rg` Skill，並把它從本 routine 的範圍移除。
- 沒有刪除任何規則。

## 5. 規則語意變更

- 無。

## 6. 範圍外的修改

- 沒有修改範圍外資料夾。
- 腳本最小修正 2 個：`edgar/scripts/edgar.py`（台北日期）、`collectStk/scripts/selfcheck.py`（E4 孤兒鏡像）。兩者 `py_compile` 通過；`edgar.py selftest --offline` 全過；`selfcheck.py` 0 error。
- selftest 第一次跑（鏡像尚未同步時）產生的 `Log/edgar_error.md`（未追蹤，只有本輪的 SELFTEST_FAIL）已刪除。

## 7. 待使用者確認

1. **`rg` Skill 刪除是否刻意**：本輪當作刻意刪除處理（同時改了本 routine 的範圍）。如果要保留，請還原 `.claude/skills/rg/`，`.agents` 鏡像會由 `selfcheck.py --fix` 自動補回。另外 `.claude/settings.local.json` 有一處被刪成空行（`13b704b`，範圍外，未動），JSON 陣列裡的空行不影響解析，但可以順手清掉。
2. **手機同步編輯容易弄壞表格**：這次 `index.md` 被誤併 4 列。建議手機端只改單一列，或改完後跑 `python3 .claude/skills/collectStk/scripts/selfcheck.py`。
3. 上輪（2026-12-15）待確認第 4～10 項仍未處理，需要你決定：selftest 參數比對規則、hk 第 3 盞燈定義、`collectStk/references` 籌碼／技術面描述、電信轉售歸屬、`sector-router` §7 經驗日期格式、`Analysis/MyBuy.md` 比對邏輯、範圍外輿情檔舊章節號。第 3 項（edgar UTC 日期）本輪已修。
