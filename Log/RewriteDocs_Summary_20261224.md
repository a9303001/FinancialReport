# RewriteDocs 執行報告（2026-12-24，排程觸發）

## 1. 總覽

- 範圍內 52 個檔（根目錄 10 個 `.md`＋`llms.txt`、`.claude/skills` 41 個 `.md`）全部讀過一次。
- **只有 `github/SKILL.md` 整份重寫**，因為它是 2026-12-23 新增、從未審過的檔。其餘檔案在 12-15 完整重寫、12-17 與 12-22 逐檔審過，文字已符合 §2 標準，所以只改有證據的錯誤。
- 修改 10 個檔（另同步 `.agents/skills/` 鏡像）；`.md` 總行數 7,808 → 7,815。
- 行數有變的檔：
  - `github/SKILL.md` 157 → 159：補推送目的地、雲端 `gh` 限制
  - `github/references/lessons.md` 28 → 29：新增 1 條經驗
  - `index.md` 421 → 422：補 2245 的狀態列
  - `Routines_StockAnalysis.md` 531 → 532：補一個空行
  - `Routines_RewriteDocs.md` 221 → 223：更新 §3 不可破壞清單

## 2. 驗證結果（§5 步驟 4，最後一次）

- `selfcheck.py --fix` 後再跑 `selfcheck.py`：`0 error, 0 warning`
- `state_analysis_tools.py selftest`：`0 個 FAIL｜WARN 0`
- `sector_md.py check`：檢查 32 個，失敗 0 個
- `github_ops.py selftest`：OK（合計 188／1000 行）；`check_result.py selftest`：57/57
- 開工時另跑：4 個下載 Skill 的 `selftest --offline` 全過、`invest_folder.py selftest` 50/50、`check` DRIFT 0
- `diff -rq .claude/skills .agents/skills`：沒有輸出；超過 1000 行的檔：沒有
- frontmatter：全部 Skill 的 `name` 與資料夾一致、`description` ≤ 1024 字元
- 引用地圖：改前、改後都是 285 筆。對不到標題的只有 `collectStk` §4.4、§5.1，它們是索引表中的列，內容在 `references/`，屬正常
- 輪替表：`Routines_collectStk.md`、`Routines_StockAnalysis.md`、`index.md` §4.1 的 31 間公司，日期與資料夾相同
- `index.md` §9：61 個網址解碼後都對得到實際檔案或資料夾

**和流程不同的地方**：§5 步驟 2 要求每個檔另寫「規則清單」，這輪沒有寫。沒改的檔一字未動；`github/SKILL.md` 是對照舊版逐節改寫，差異列在 §3～§5。

## 3. 各檔修改重點

### `github`（整份重寫）
- 推送目的地：原本 §1.3、§4、§5 都只教直推 `master`，和 `README.md`「推送分支（全 repo 統一）」矛盾 → 改成雲端推工作分支＋PR、本機推 `master`。
- 補 Claude Code 雲端的 `gh` 限制：`gh pr list` 實測回 `HTTP 403: GitHub GraphQL is not available`，改用 `gh api`；同時寫進經驗庫。
- 補 `auto-merge.yml` 的實際行為：草稿 PR 也會自動轉正式並合併。
- `git add -A <公司資料夾>/` 註明可用，因為 `hkexnews` §1 第 8 步要靠它暫存刪除的中文檔。
- 拿掉重複的「絕不／嚴格／必先」語氣，規則集中在「不可違反規則」。

### 2245 詠勝昌移出輪替表後的同步
- `index.md` §4.1：Day 13 改成 Skip，2245 另列一行說明狀態；更新日期與實測日。
- `README.md`：32 間現役中，31 間在輪替表上。
- `Routines_StockAnalysis.md`、`Routines_collectStk.md`：不執行的日期原本只寫 31 日，補上 13 日。
- `hourAnalysis.md`：commit 訊息範例改成目前的任務（2249 湧盛）。

### 其他
- `StockAnalysis/SKILL.md` §8.3.1：各段預算加總是 970，不是 960；§3.5「FCF 序列」改成改版後的名稱「FCF 整理表或判讀」。
- `collectStk/references/sites_jp.md` Yahoo 掲示板列：合併兩個相連的括號。
- `Routines_RewriteDocs.md` §3：不可破壞清單補 `github` 與 `StockAnalysis` 的腳本檢查項。

## 4. 刪除項目

- `github` 變更紀錄的 v1.0.0 條目縮短；沒有刪除任何規則。

## 5. 規則語意變更

- `github`：雲端執行時不再直推 `master`，改推工作分支＋PR（依 `README.md`）。
- `github`：`Invest/checkSheet.xlsx` 發生合併衝突時，明確規定 `git merge --abort` 並回報（原本只寫不可覆蓋）。

## 6. 範圍外的修改

- 沒有。腳本也沒有修改。

## 7. 待使用者確認

1. **2245 詠勝昌的資料夾還在根目錄**：兩張輪替表都已移除它。建議執行 `Routines_Move2History.md` 移到 `History/`，之後把 `index.md`、`README.md`、`llms.txt` 的公司數改成 31＋30。它在 `Analysis/MyBuy_AnalysisResult.md` 仍是持股，如果還想自動更新，就把它加回輪替表。
2. **香港第 3 盞燈的定義**（12-15 提出）：`hk.md` 五盞燈寫「一線二手環比連 6 月 ≥ 0」，4 個月規則卻寫「≥ 3 城聯合通過 → 燈 3 可轉綠」。建議擇一；這會影響燈號，所以沒有代為決定。
3. **`check_result.py` F11 漏擋部分技術面用語**（12-17 提出）：例如跳空缺口、量能、距高點。補進去可能誤擋正常句子，請決定。
4. **日股來源要不要加 Ullet**（12-17 提出）：`AGENTS.md` 二 §4.3 有列，`collectStk` §7.3 沒有。
5. **順豐房託（02191）**：12-22 報告記錄預計今天（12-24）最後交易。下次跑 `hk /collectState` 要核對除牌，並把 `collectState` §4.2 的 11 檔名單改寫。
6. **`Routines_RewriteDocs.md` 的閱讀順序與分組表沒有列 `github`、`InvestFolder`**：這輪仍照範圍讀了。本檔規定不可重寫自己，所以只提出，建議補進 D 組。
