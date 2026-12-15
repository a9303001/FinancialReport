# RewriteDocs 執行報告（2026-12-15，排程觸發）

## 1. 總覽

- 上一輪完整重寫在 2026-12-10（A～G 組，commit `efb41c7`），之後 12-13 只改 §2 第 11 條。本輪只處理那之後**新增或變動的範圍內檔案**：新的 `InvestFolder` Skill、`mops`／`collectStk` 經驗庫小改、`README.md`／`index.md` 新增的 Invest 列；另把被刪掉的 `CLAUDE.md` 還原。其餘 40 個 Skill `.md` 與根目錄 `.md` 已讀過差異，沒有需要重寫的問題。
- 改動檔案：5 個（`CLAUDE.md`、`README.md`、`index.md`、`.claude/skills/InvestFolder/SKILL.md`＋`.agents` 鏡像）。
- 行數：總計 7,655 → 7,655（`InvestFolder/SKILL.md` 306 → 304；`CLAUDE.md` 0 → 1；`README.md`、`index.md` 持平）。

## 2. 驗證結果（§5 步驟 4）

- `selfcheck.py --fix`／`selfcheck.py`：`0 error, 0 warning`
- `state_analysis_tools.py selftest`：`✅ 0 個 FAIL｜WARN 0`
- `sector_md.py check`：結束碼 0
- `diff -rq .claude/skills .agents/skills`：沒有輸出（刪掉 gitignore 的 `__pycache__` 之後）
- 行數 > 1000 的檔：沒有
- frontmatter 檢查：全部 OK（`InvestFolder` description 426 字元）
- `invest_folder.py selftest`：`selftest：OK（48/48）`；`check`：`DRIFT 0、WARN 7、INFO 8`
- 引用地圖：`refs_before` 265 條 → `refs_after` 266 條（多 1 條是 `InvestFolder` §11 新增的 `selfcheck.py` 路徑）；`InvestFolder` 被腳本引用的 §2、§4.1、§4.2、§4.4、§6、§9、§11 全部還在；所有 `.claude/skills/...` 路徑都存在（`.env` 為刻意不 commit 的金鑰檔）。

## 3. 各檔修改重點

- `.claude/skills/InvestFolder/SKILL.md`（−2 行）：§1 註明 `CalcRate.xlsb` 2026-12-14 起不在 repo（commit `e394730` 刪除），找不到時要明講、不可自行重建；§3.3 註明 `Analysis/MyBuy.md` 已不在 repo；§11 同步步驟改用 repo 共用的 `selfcheck.py --fix`（和 `ArrangePublicOpinionMd`、`Convert2md`、`collectStk` 一致），手動 `cp -r` 降為備援；§12 移除多餘空行並加本輪紀錄。章節號、腳本常數、子指令與參數都沒動（已對過 `--help`）。
- `README.md`、`index.md`：Invest 列的 `CalcRate.xlsb` 描述改成「2026-12-14 起不在 repo」，與實際一致。
- `CLAUDE.md`：還原為一行 `@AGENTS.md`（見 §7 第 1 項）。
- `llms.txt`：已核對公司數（現役 32、封存 29）與文件清單，沒有過時事實，不改。
- `mops`、`collectStk/references/sites_*.md`：12-13 之後的經驗條目格式正確、有 `[yyyy-mm]` 標記、行數在上限內，不改。

## 4. 刪除項目

- `InvestFolder` §11 的 PowerShell 同步指令區塊：改由 `selfcheck.py --fix`（Windows 用 `python`）取代，因為同一件事已有 repo 共用指令。

## 5. 規則語意變更

- 無。

## 6. 範圍外的修改

- 無。沒有修改腳本、`Analysis/`、`Prompt/`、公司資料夾。

## 7. 待使用者確認

1. **`CLAUDE.md` 在 2026-12-12 的 `Last Sync (Mobile)` commit `ce493cc` 被刪除**。`Routines_RewriteDocs.md` §3 第 2 條規定它固定是一行 `@AGENTS.md`，`AGENTS.md`、`README.md`、`index.md` 也都寫 Claude Code 透過它載入規則，所以本輪先還原。如果刪除是刻意的，請說明，下一輪改成刪除這些描述。另外手機同步可能會再刪一次，建議把 `CLAUDE.md` 加進手機同步的資料夾。
2. **`Invest/CalcRate.xlsb` 在 commit `e394730`（訊息 `hgfhfg`）被刪除**。這是資料檔，本任務不還原，文件只註明「不在 repo」。如果要保留，請重新同步上來；如果確定不要了，`InvestFolder` §8.2 可以整節改成「已退場」。
3. **`Analysis/MyBuy.md` 已不在 repo**：`InvestFolder` 的 `check` 仍保留「如果它出現就比對」的邏輯。如果確定退場，可以刪掉腳本裡這段比對與 §3.3 的說明。
