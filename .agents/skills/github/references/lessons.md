# github 實戰經驗庫（操作前先讀；遇新失敗依 SKILL.md §5 回寫）

> 用途：記錄本儲存庫在各環境（雲端代理、Claude Code、本機）操作 Git／GitHub 實際遇過的失敗、誤區與已驗證的修法，讓 AI 下次直接重用。
> 維護規則：
> 1. 一條一事實，格式 `- [yyyy-mm] **key**：現象 → 根因 → 修法（證據）`。
> 2. 用 `github_ops.py lesson --section {push|pull|auth|branch|workflow} --key … --text …` 寫入（同 key 覆寫不追加，並自動同步 `.agents`）。
> 3. `SKILL.md`＋本檔總行數 ≤ 1,000 行；過時或重複條目直接刪除或合併。
> 4. 修法寫進 `SKILL.md` 正文後就刪掉這裡的條目；某一節是空的，代表沒有正文以外的經驗。
> 5. 保留下方 A～E 標題原文，因為腳本靠它定位。

## A. Push 與網路／代理失敗

## B. Pull／Merge 與檔案保護

## C. 認證與權限

## D. 分支與 PR 合併

## E. GitHub Actions 自動化
- [2026-12] **開PR回422-head-invalid**：git push 工作分支後呼叫 gh api .../pulls 回 HTTP 422 Validation Failed (field: head, code: invalid) → auto-merge.yml 已在 push 事件約 15 秒內自動建 PR、合併進 master 並刪掉遠端分支 → 先跑 git fetch origin master --prune && git log -n 2 origin/master 確認已合併即可，不必重推（Antigravity 雲端，2026-12-27 PR #1143）
