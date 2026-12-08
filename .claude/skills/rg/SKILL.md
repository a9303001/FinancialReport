---
name: rg
description: ripgrep（rg）執行檔選用規範：當 Gemini 或 Claude 需要使用 rg 搜尋檔案內容或檔名時使用。優先使用環境預設的 rg（PATH 或內建 Grep 工具）；找不到時改用 D:\Prog_install\ripgrep\rg.exe；兩者皆無時由 AI 自行判斷最佳搜尋方式並在回覆註明。
---

# rg — ripgrep 執行檔選用規範

- **目的**：AI（Claude、Gemini）要用 ripgrep（rg）搜尋檔案內容或檔名時，決定用哪一個執行檔。
- **做法**：依 §1 的三個順位逐一嘗試，找到可用的就停。
- **產出**：無檔案；只決定搜尋指令怎麼下。

## 1. 選用順位

1. **第 1 順位：環境預設的 rg**
   - 如果是 Claude Code，先用內建的 **Grep 工具**：它本身就是 ripgrep，不跳權限提示，輸出也已整理好。
   - 否則直接呼叫 PATH 中的 `rg`。適用 Claude Code 雲端（Linux container，已內建 `/usr/bin/rg`）、WSL、macOS，以及已把 rg 加進 PATH 的 Windows 本機。
   - 確認方式：
     ```bash
     which rg && rg --version                          # Linux / macOS / Git Bash
     ```
     ```powershell
     Get-Command rg -ErrorAction SilentlyContinue      # PowerShell
     ```
2. **第 2 順位：Windows 本機的絕對路徑** `D:\Prog_install\ripgrep\rg.exe`
   - 只在第 1 順位不可用、而且是 Windows 本機時才用。先判斷作業系統：Linux／雲端 container 沒有 D 槽，直接跳到第 3 順位。確認方式：`& "D:\Prog_install\ripgrep\rg.exe" --version`。
3. **第 3 順位：AI 自行選最合適的替代方式**，繼續完成搜尋，例如：
   - 內建檔案搜尋工具：Grep／Glob／`grep_search`
   - `grep -rn`、`git grep`（Linux、macOS、Git Bash）
   - `Select-String`、`findstr`（Windows PowerShell、CMD）
   - 用套件管理器安裝 rg：`apt install ripgrep`、`brew install ripgrep`、`winget install BurntSushi.ripgrep.MSVC`
   - 在回覆中註明實際採用的方式，例：「預設 rg 與 D 槽 rg.exe 皆不可用，改用 `git grep` 搜尋」。

## 2. 指令寫法

第 1 順位（PATH 中的 rg，bash 與 PowerShell 寫法相同）：

```bash
rg -n "pattern" "path"
```

第 2 順位（Windows 絕對路徑，參數與第 1 順位完全相同）：

```powershell
# PowerShell：用呼叫運算子 &
& "D:\Prog_install\ripgrep\rg.exe" "搜尋字串" "搜尋目錄"
```

```bash
# Git Bash
"D:/Prog_install/ripgrep/rg.exe" "pattern" "path"
```

常用範例（第 2 順位把 `rg` 換成 `& "D:\Prog_install\ripgrep\rg.exe"`）：

```bash
rg -n "EPS" /home/user/FinancialReport   # 搜尋關鍵字並顯示行號
rg -n --glob "*.md" "營收"                # 只搜尋特定副檔名
rg -in "revenue"                          # 不分大小寫
rg -l "ROE"                               # 只列出命中的檔案路徑
```

## 3. 注意事項

- 路徑含空白或中文時，用雙引號包住，因為 shell 會把空白當成參數分隔。
- repo 路徑依環境而定：雲端／Linux 是 `/home/user/FinancialReport`，Windows 本機是 `D:\FinancialReport`；同一條指令只用其中一種。
