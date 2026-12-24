# github 實戰經驗庫（操作前先讀；遇新失敗依 SKILL.md §5 回寫）

> 用途：記錄本儲存庫在各環境（雲端代理、Claude Code、本機）操作 Git／GitHub 實際遇過的失敗、誤區與已驗證的修法，讓 AI 下次直接重用。
> 維護規則：
> 1. 一條一事實，格式 `- [yyyy-mm] **key**：現象 → 根因 → 修法（證據）`。
> 2. 用 `github_ops.py lesson --section {push|pull|auth|branch|workflow} --key … --text …` 寫入（同 key 覆寫不追加，並自動同步 `.agents`）。
> 3. `SKILL.md`＋本檔總行數 ≤ 1,000 行；過時或重複條目直接刪除或合併。
> 4. 保留下方 A～E 標題原文，因為腳本靠它定位。

## A. Push 與網路／代理失敗

- [2026-12] **HTTP 403 curl 22 暫時性斷線**：直推 `master` 回 `RPC failed; HTTP 403 curl 22` 與 `send-pack: unexpected disconnect`，但權限正常 → 雲端憑證代理限制 → 改推短分支 `git push -u origin feat/<主題>`，由 `auto-merge.yml` 合併（實測直推兩次 403、改推分支一次成功）。
- [2026-12] **併發推送 fetch first**：長任務期間遠端 `master` 有排程 PR 或手機 `Last Sync (Mobile)` 併入，push 報 `rejected (fetch first)` → 開工前與每次 push 前都先 `git fetch origin master && git merge origin/master --no-edit`。

## B. Pull／Merge 與檔案保護

- [2026-12] **禁止 git add -A 誤動活頁簿**：`Invest/checkSheet.xlsx` 由使用者手機或電腦維護，AI 不修改也不暫存 → 用 `git add <路徑>`，再跑 `git status --short` 確認清單。
- [2026-12] **雙資料夾 Skill 同步**：`.claude/` 與 `.agents/` 不一致時 `selfcheck.py` E4 會報錯 → 只改 `.claude/`，提交前跑 `python3 .claude/scripts/docs_check.py sync`，兩邊一起暫存。

## C. 認證與權限

- [2026-12] **雲端代理環境禁止 gh auth login**：Antigravity 用 `/opt/antigravity/bin/gh` 代理憑證，`gh auth status` 會自動維護 credential helper → 不跑 `gh auth login`、`gh auth setup-git`，不印 token；遇 `401` 請使用者到 Plugins 頁重連。
- [2026-12] **Claude Code 雲端 gh 只能用 REST**：`gh pr list` 回 `HTTP 403: GitHub GraphQL is not available` → `gh pr`／`gh issue` 走 GraphQL，被代理擋下 → 改用 `gh api repos/a9303001/FinancialReport/...`（列 PR、列分支、開 PR、合併都可）。

## D. 分支與 PR 合併

- [2026-12] **單分支 refspec 遮蔽遠端分支**：環境只追蹤 `master`，`git branch -a` 會漏看其他遠端分支 → 盤點用 `git ls-remote --heads origin`，open PR 用 `gh api "repos/a9303001/FinancialReport/pulls?state=open&per_page=100"`。
- [2026-12] **預設分支名稱為 master**：本 repo 無 `main` 分支，所有 git 指令與 raw URL 一律使用 `master`。

## E. GitHub Actions 自動化

- [2026-12] **auto-merge.yml 自動合併與去重**：推非 `master` 分支或開 PR 都會自動建 PR、關閉重複 PR、合併進 `master` 並刪分支；草稿 PR 也會被合併 → 還不能合併的內容先不要推。
- [2026-12] **sync-gdrive.yml 連動**：直推 `master` 或 `auto-merge` 成功後會觸發 `rclone` 同步至 Google Drive，同 commit SHA 有快取去重。
