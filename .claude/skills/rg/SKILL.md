---
name: rg
description: ripgrep（rg）執行檔選用規範：Claude、Gemini 等 AI 要用 rg 搜尋檔案內容或檔名時使用。一律內建優先：先用 Claude Code 的 Grep 工具／Gemini 的 grep_search，再用 PATH 中的 rg；只有內建的都找不到時，才改用 Windows 本機指定路徑 D:\Prog_install\ripgrep\rg.exe；三者皆無時改用 git grep 等替代方式並在回覆註明。附一行自動選執行檔的 bash／PowerShell 指令、Grep 工具與 rg 參數對照、本 repo 搜尋注意事項。無產出檔案。
---

# rg — ripgrep 執行檔選用規範

- **目的**：AI 要用 ripgrep（rg）搜尋檔案內容或檔名時，決定用哪一個執行檔、指令怎麼下。
- **鐵則：內建優先**。只要第 1 或第 2 順位可用，就不可呼叫 `D:\Prog_install\ripgrep\rg.exe`，也不可把這個路徑寫死進腳本或其他 Skill；因為它只存在於使用者的 Windows 本機。
- **產出**：無檔案。

## 1. 選用順位（依序判斷，第一個可用的就用，後面不再試）

1. **內建搜尋工具**：Claude Code 用 **Grep 工具**、Gemini CLI 用 `grep_search`。工具清單裡有就直接用，不必先檢查 rg。
   - 理由：Grep 工具本身就是 ripgrep，不跳權限提示，輸出已整理好，而且會搜隱藏資料夾（`.claude/`、`.agents/`）。
   - 要列檔名（不搜內容）就用 **Glob 工具**。
   - 如果需要內建工具沒有的 rg 參數（例：`--files`、`--count-matches`、`-r` 取代預覽、`--json`、`-E` 指定編碼），就改用第 2 順位。
2. **PATH 中的 rg**（內建 rg 的 shell 版）：`command -v rg`（bash）或 `Get-Command rg`（PowerShell）找得到就用。
   - 適用：Claude Code 雲端 container（`/usr/bin/rg`）、WSL、macOS、已把 rg 加進 PATH 的 Windows。
3. **使用者指定路徑** `D:\Prog_install\ripgrep\rg.exe`：只有第 1、2 順位都找不到、而且這個檔案存在時才用。
   - 各 shell 寫法：PowerShell `& "D:\Prog_install\ripgrep\rg.exe"`；Git Bash `/d/Prog_install/ripgrep/rg.exe`；WSL `/mnt/d/Prog_install/ripgrep/rg.exe`。
   - Linux／雲端 container 沒有 D 槽，直接跳到第 4 順位。
4. **替代方式**：依序用 `git grep -n`（repo 內最快）→ `grep -rn` → `Select-String`／`findstr`（Windows）。
   - 不要自行安裝 rg；只有使用者同意時才裝（`apt install ripgrep`、`brew install ripgrep`、`winget install BurntSushi.ripgrep.MSVC`）。

**回報**：用了第 3 或第 4 順位時，在回覆寫一句實際用法，例：「內建 rg 找不到，改用 `D:\Prog_install\ripgrep\rg.exe`」、「rg 皆不可用，改用 `git grep`」。第 1、2 順位不用註明。

## 2. 自動選執行檔（第 2 → 第 3 順位，一次判斷）

shell 的變數不會留到下一次指令（Claude Code 的 Bash 工具每次都是新 shell），所以「選執行檔」和「搜尋」要寫在同一次指令裡。

bash（Linux、macOS、Git Bash、WSL）：

```bash
RG=$(command -v rg || for p in /d/Prog_install/ripgrep/rg.exe /mnt/d/Prog_install/ripgrep/rg.exe; do [ -x "$p" ] && echo "$p" && break; done)
if [ -n "$RG" ]; then "$RG" -n "pattern" "path"; else echo "NO_RG"; fi   # NO_RG → 第 4 順位
```

PowerShell（Windows）：

```powershell
$rg = (Get-Command rg -CommandType Application -ErrorAction SilentlyContinue | Select-Object -First 1).Source
if (-not $rg -and (Test-Path 'D:\Prog_install\ripgrep\rg.exe')) { $rg = 'D:\Prog_install\ripgrep\rg.exe' }
if ($rg) { & $rg -n "pattern" "path" } else { 'NO_RG' }                  # NO_RG → 第 4 順位
```

## 3. 指令對照（Grep 工具 ↔ rg）

- 搜關鍵字＋行號：Grep `pattern="EPS"`、`output_mode="content"` ↔ `rg -n "EPS" .`
- 只搜 md：Grep `glob="*.md"` ↔ `rg -n -g "*.md" "營收" .`
- 不分大小寫：Grep `-i=true` ↔ `rg -in "revenue" .`
- 只列命中檔案：Grep `output_mode="files_with_matches"`（預設）↔ `rg -l "ROE" .`
- 每檔命中數：Grep `output_mode="count"` ↔ `rg -c "ROE" .`
- 前後文 3 行：Grep `-C=3` ↔ `rg -n -C 3 "減損" .`
- 跨行比對：Grep `multiline=true` ↔ `rg -U "營業利益.*\n.*稅前" .`
- 字面字串（含 `( ) . $ { }`）：Grep 要自行跳脫 ↔ `rg -F "15億(港元)" .`
- 只列檔名不搜內容：Glob `pattern="**/*2025*"` ↔ `rg --files -g "*2025*" .`

## 4. 本 repo 搜尋注意事項

- **一定要給路徑**：shell 版 rg 沒給路徑、而且 stdin 不是終端機時（Claude Code 的 Bash 工具、排程、管線），會改讀 stdin 並一直卡住到逾時。指令結尾一律寫路徑，搜目前目錄就寫 `.`。
- **隱藏資料夾**：shell 版 rg 預設跳過 `.claude/`、`.agents/` 與 `.gitignore` 內的檔案。搜 Skill 時直接指定路徑（`rg -n "x" .claude/skills`），或加 `--hidden -g '!.git'`；Grep 工具不受影響。
- **PDF 搜不到**：rg 把 PDF 當二進位檔跳過，搜財報內容要搜 Convert2md 轉出的同名 `.md`。
- **編碼**：本 repo 的 `.md` 是 UTF-8，中日文可直接搜。原始檔是 Shift_JIS／Big5 時加 `-E shift_jis`／`-E big5`（只有 shell 版 rg 能用）。
- **正規表示式**是 Rust regex：字面的 `{ } ( ) . $ |` 要用 `\` 跳脫，或改用 `-F`。
- **輸出量**：Grep 工具 `content` 模式預設只回 250 行；命中多時先用 `files_with_matches` 找檔，再縮小 `glob` 或 `path`。
- **路徑**：含空白或中文時用雙引號包住。repo 根目錄在雲端／Linux 是 `/home/user/FinancialReport`、Windows 本機是 `D:\FinancialReport`；同一條指令只用其中一種。
