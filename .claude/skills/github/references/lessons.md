# github 實戰經驗庫（操作前先讀；遇新失敗依 SKILL.md §5 回寫）

> 用途：記錄本儲存庫在各環境（雲端代理、Claude Code、本機）操作 Git／GitHub 實際遇過的失敗、誤區與已驗證的修法，讓 AI 下次直接重用。
> 維護規則：① 一條一事實，格式 `- [yyyy-mm] **key**：現象 → 根因 → 修法（證據）`；② 用 `github_ops.py lesson --section {push|pull|auth|branch|workflow} --key … --text …` 寫入（同 key 覆寫不追加，並自動同步 `.agents`）；③ 嚴守 `SKILL.md`＋本檔總行數 ≤ 1,000 行，過時或重複條目直接合併刪除；④ 保留下方 A～E 標題原文供腳本定位。

## A. Push 與網路／代理失敗

- [2026-12] **HTTP 403 curl 22 暫時性斷線**：`git push origin master` 回傳 `RPC failed; HTTP 403 curl 22` 與 `send-pack: unexpected disconnect`（`gh api` 確認 `push: true`、`protected: false`）→ 屬雲端憑證代理針對 `master` 的限制或短暫 403 → 先跑 `gh auth status`；若直推 `master` 仍 403，改切短分支 `git checkout -b feat/<主題> && git push -u origin feat/<主題>` 交由 `auto-merge.yml` 自動合併（2026-12-22 `503b0d5` 稍後推上；2026-12-24 `d942a3f` 直推 `master` 兩次 403，改推 `feat/jp-state-20261224` 一次成功並觸發 Auto merge run 51426750514）。
- [2026-12] **併發推送 fetch first**：執行長任務（如 `MyBuy_Analysis`）期間，遠端 `master` 同時有排程 PR（`#1073`、`#1074`）與手機 `Last Sync (Mobile)` 合併進來，直推報 `rejected (fetch first)` → 務必養成「開工前」與「每次 push 前」皆先 `git fetch origin master && git merge origin/master --no-edit` 的習慣，並用 `git log HEAD..origin/master --stat` 檢查遠端新檔（該次順手補進剛合併的 `01816/202612_輿情新聞.md`）再推送。

## B. Pull／Merge 與檔案保護

- [2026-12] **禁止 git add -A 誤動活頁簿**：`Invest/checkSheet.xlsx` 由使用者手機或電腦維護（`Last Sync`），AI 嚴禁修改與暫存；每次提交一律顯式 `git add <files>` 並跑 `git status --short` 確認清單乾淨。
- [2026-12] **雙資料夾 Skill 同步**：`.claude/skills/` 與 `.agents/skills/` 內容必須完全一致，否則 `collectStk/scripts/selfcheck.py` E4 會報錯；只改 `.claude/skills/<name>/`，提交前先鏡像同步到 `.agents/skills/<name>/` 並一起暫存。

## C. 認證與權限

- [2026-12] **雲端代理環境禁止 gh auth login**：Antigravity 遠端 VM 使用 `/opt/antigravity/bin/gh` 代理憑證，跑 `gh auth status` 會自動維護 git credential helper 與 `user.name`/`user.email`；不可跑 `gh auth login`、`gh auth setup-git` 或印出 token，遇 `401` 請使用者到 Plugins 頁重連。
- [2026-12] **Claude Code 雲端 gh 只能用 REST**：`gh pr list` 回 `HTTP 403: GitHub GraphQL is not available from Claude Code sessions` → `gh pr`／`gh issue` 走 GraphQL，被雲端代理擋下 → 改用 `gh api repos/a9303001/FinancialReport/...`（列 PR、列分支、開 PR 都可；2026-12-24 實測列分支成功）。

## D. 分支與 PR 合併

- [2026-12] **單分支 refspec 遮蔽遠端分支**：環境預設 `remote.origin.fetch = +refs/heads/master:refs/remotes/origin/master`，只看 `git branch -a` 會誤以為遠端沒有其他分支 → 盤點全部分支必用 `gh api --paginate repos/a9303001/FinancialReport/branches --jq '.[].name'` 與 `gh pr list --state open --limit 200`（2026-12-22 實測確認；Claude Code 雲端的 `gh pr` 不能用，改 REST，見 C 節）。
- [2026-12] **預設分支名稱為 master**：本 repo 無 `main` 分支，所有 git 指令與 raw URL 一律使用 `master`。

## E. GitHub Actions 自動化

- [2026-12] **auto-merge.yml 自動合併與去重**：推非 `master` 分支或開 PR 時，`.github/workflows/auto-merge.yml` 會自動建 PR、關閉重複 PR、重試合併進 `master` 並用 REST API 刪分支（避開 `gh pr merge --delete-branch` 在非 git 目錄誤報錯的坑）；每 15 分鐘排程掃描所有 open PR，只接管同 repo、base=`master` 的 PR。
- [2026-12] **sync-gdrive.yml 連動**：直推 `master` 或 `auto-merge` 成功後會觸發 `rclone` 同步至 Google Drive，同 commit SHA 有快取去重。
