---
name: github
description: FinancialReport 儲存庫專用 Git 與 GitHub 操作指南：強制規範「每次開始執行前」與「每次 push 前」皆須先 pull 並 merge 最新 master，涵蓋精準暫存與提交（保護 Invest/checkSheet.xlsx 與 .env）、避免並發推送失敗（rejected／HTTP 403 curl 22）、全分支盤點與合併至 master、`gh` CLI 常用指令，以及 `.github/workflows/auto-merge.yml` 與 `sync-gdrive.yml` 協作規則。凡進行 pull、push、merge、PR、分支清理或排查 GitHub 失敗時一律先載入；整套 Skill（SKILL.md＋references/lessons.md）嚴格上限 1,000 行；每次遇新失敗經驗必須依 §5 把根因與修法寫回本 Skill 供下次重用。
---
# github — Git 與 GitHub 安全操作與除錯 Skill

本 Skill 定義 `a9303001/FinancialReport`（及類似多 AI 協作儲存庫）的 Git／GitHub 標準作業流程，核心目標是**預防 pull／push 失敗、確保本地與最新 `master` 一致、避免覆蓋他人與手機同步檔案，並在失敗時快速診斷修復**。

- **何時使用**：任何任務開工前同步、提交與推送前同步、`git pull`／`merge`／`push`、合併分支、開關拉取請求（Pull Request, PR）、查詢 GitHub Actions 或排查推送／認證錯誤時。
- **核心檔案**：
  - 本文件：`.claude/skills/github/SKILL.md`（唯一編輯來源；`.agents/skills/github/` 為鏡像，內容須完全相同）。
  - 經驗庫：`.claude/skills/github/references/lessons.md`（操作前先讀，遇新失敗必依 §5 回寫）。
  - 輔助腳本：`.claude/skills/github/scripts/github_ops.py`（純 Python 標準函式庫，Windows／macOS／Linux／雲端通用）。下文 `GH_OPS` = `python3 .claude/skills/github/scripts/github_ops.py`（Windows 改 `python`）。

## 不可違反規則（核心紅線）

1. **每次開始執行前，必先 pull 並 merge 最新的 `master`**：任務啟動第一步必須拉取並合併 `origin/master`，確保以最新檔案開工。
2. **每次 push 前，必先 pull 並 merge 最新的 `master`**：就算開工時拉過，推送前仍必須再拉取並合併 `origin/master`，避免併發提交導致 `rejected (fetch first)`。
3. **預設分支是 `master`，沒有 `main`**：所有 `fetch`、`pull`、`merge`、`push` 與 PR base 一律用 `master`。
4. **先讀經驗庫，遇新失敗必回寫**：操作前先看 `references/lessons.md`；每次學到新失敗與修法，收工前必依 §5 回寫。
5. **禁止盲目 `git add -A`／`git add .`**：一律明確指定檔案路徑，commit 前必跑 `git status --short` 核對：
   - **絕不修改也絕不暫存 `Invest/checkSheet.xlsx`**（使用者手動帳本，唯讀）。
   - **絕不暫存 `.env`、憑證檔、`.playwright-mcp/` 或 `scratch/` 暫存檔**。
6. **憑證與金鑰安全**：絕不印出、回顯或記錄 `GH_TOKEN`、`gh auth token` 或 `/opt/antigravity/tokens` 內容；在雲端代理環境（Antigravity 等）絕不執行 `gh auth login`、`gh auth setup-git` 或自行下載覆蓋 `gh` 二進位檔。
7. **整套 Skill 嚴格 ≤ 1,000 行**：`SKILL.md` 單檔以及 `SKILL.md`＋`references/lessons.md` 總行數**皆不得超過 1,000 行**（`GH_OPS selftest` 硬性檢查）；接近上限時先合併同類條目、刪除已過時內容，不可無限追加。
8. **單一編輯來源＋同步鏡像**：只改 `.claude/skills/github/`，改完必執行 `GH_OPS sync` 與 `GH_OPS selftest` 確認 `.agents/skills/github/` 一致且不超行。

---

## 1. 標準作業流程（避免 pull／push 失敗）

### 1.1 開始執行前必做：Pull & Merge 最新 `master`

本 repo 有多條自動化排程（Claude Code、`collectStk`、`StockAnalysis`、`collectState`）與手機端 `Last Sync (Mobile)` 頻繁更新 `master`。**任何任務開工前**，先執行：

```bash
python3 .claude/skills/github/scripts/github_ops.py preflight
git fetch origin master --prune
git merge origin/master --no-edit
```

（若目前在 `master` 分支且工作區乾淨，也可直接使用 `git pull --no-rebase origin master`；若目前在功能分支，`git fetch origin master && git merge origin/master --no-edit` 可直接把最新 `master` 併入當前分支。）

- **工作區已有未提交修改時**：先確認是否為預期檔案 → `git stash push -m "wip"` → `git fetch origin master && git merge origin/master --no-edit` → `git stash pop`（遇衝突依 §4 處理）。
- **拉下遠端新 commit 時**：跑 `git log -n 5 --stat` 確認剛併入的檔案（例如最新輿情檔或分析檔），避免重做或覆蓋最新資料。

### 1.2 精準暫存與提交（Safe Stage & Commit）

```bash
git add <明確路徑1> <明確路徑2>
git status --short
# 確認清單裡只有預期檔案，絕無 Invest/checkSheet.xlsx 或 .env
git commit -m "<類型或任務>: <日期與精簡說明>"
```

- 若本輪改動任何 `.claude/skills/<name>/`，**必須先同步 `.agents/skills/<name>/`** 再一起 `git add` 兩邊。

### 1.3 推送前必做：再次 Pull & Merge 最新 `master`，再 Push

長任務執行期間，遠端 `master` 常已有新 commit 併入；**每次 `git push` 前**務必先同步合併再推送：

```bash
git fetch origin master --prune
git log HEAD..origin/master --stat -n 10
git merge origin/master --no-edit
git push origin master
```

- **為什麼 push 前一定要先 `fetch`＋`merge`**：
  1. 確認這段時間內有沒有新合併的相關檔案（例如同時有 `collectStk` 更新同檔個股輿情），必要時先整合。
  2. 避免直推被 `rejected (fetch first)` 打退，同時不改寫既有 commit 歷史，降低多人／多 AI 併發推送出錯率。
- **若仍遇併發拒絕（`fetch first`）**：再做一次 `git fetch origin master && git merge origin/master --no-edit && git push origin master`（不要不拉就直接重推）。
- **備援通道（走分支＋自動合併）**：若環境限制直推 `master` 或持續遭 403，先確保已 merge 最新 `origin/master`，再推短暫工作分支交由 `.github/workflows/auto-merge.yml` 自動合進 `master`：
  ```bash
  git checkout -b fix/<簡短主題>
  git push -u origin fix/<簡短主題>
  ```

### 1.4 盤點與合併全部分支（Merge All Branches into master）

**重要陷阱**：本機 `.git/config` 常設單分支追蹤（`remote.origin.fetch = +refs/heads/master:refs/remotes/origin/master`），此時 `git branch -a` **只看得到 `master`**，會漏看遠端其他分支！

盤點真實遠端狀態一律用：

```bash
gh api --paginate repos/a9303001/FinancialReport/branches --jq '.[].name'
gh pr list --state open --limit 200 --json number,title,headRefName,baseRefName,mergeable,isDraft
git ls-remote --heads origin
```

- 有未合併的 open PR：先確認 `mergeable` 與差異，無衝突即 `gh pr merge <PR#> --merge`，再用 API 刪分支（或交由每 15 分鐘跑一次的 `auto-merge.yml`）。
- 遠端分支沒有對應 PR：先查與 `master` 差異（`gh api repos/a9303001/FinancialReport/compare/master...<branch> --jq '.ahead_by'`），`ahead_by > 0` 才建 PR 合併；`ahead_by == 0` 可直接清理過時分支。

---

## 2. 本 Repo 的 GitHub 自動化機制

- **`.github/workflows/auto-merge.yml`（Auto merge into master）**：
  - 推任何**非 `master`** 分支或開／更新 PR 時，自動收斂重複 PR、建 PR、以指數退避重試合併進 `master`，並用 REST API 刪除已合併分支。
  - 每 15 分鐘排程掃描所有 open PR 並清理已合併分支；只處理**同 repo** 且 base 為 `master` 的 PR（不處理來自 fork 的 PR）。
- **`.github/workflows/sync-gdrive.yml`（Sync to Google Drive）**：
  - 直推 `master` 或 `auto-merge` 成功時觸發（另每天台灣 03:43 保底執行），以 `rclone` 單向同步 `master` 至 Google Drive，並以 `gdrive-synced-<SHA>` 快取去重。

---

## 3. `gh` CLI 與環境認證規則

- **查詢狀態與刷新設定**：
  ```bash
  gh auth status
  gh api repos/a9303001/FinancialReport --jq '{default_branch, permissions}'
  ```
- **雲端遠端代理（Antigravity 等）**：
  - `/opt/antigravity/bin/gh` 每次執行會自動設定 git credential helper 與 `user.name`/`user.email`；若 `git` 認證異常，先跑一次 `gh auth status` 再試，**切勿**跑 `gh auth setup-git` 或 `gh auth login`。
  - 若出現 `HTTP 401`／`Bad credentials`／`token expired`，停止重試，請使用者到 **Plugins → GitHub** 重新連線後再繼續。
  - 寫入操作（建 PR、合併、刪分支、留言）會即時生效，未經任務明確要求勿擅自執行。
- **查詢上限**：`gh pr list`／`gh issue list` 預設只回 30 筆，一律加 `--limit 200` 避免被靜默截斷。

---

## 4. 常見失敗診斷與修復速查

| 錯誤現象 | 常見根因 | 標準修復步驟 |
| :--- | :--- | :--- |
| `rejected ... (fetch first)` / `non-fast-forward` | 遠端 `master` 剛有併發提交（PR 自動合併或手機 `Last Sync`） | `git fetch origin master` → `git log HEAD..origin/master --stat` 檢視差異 → `git merge origin/master --no-edit` → 重新 `git push origin master` |
| `RPC failed; HTTP 403 curl 22` ＋ `send-pack: unexpected disconnect` | 權限正常且非大檔時，多為雲端憑證代理短暫 403 或 GitHub 短期限流 | 1) 先跑 `gh auth status`＋`gh api .../branches/master` 排除權限與保護規則；2) **不要每秒盲重試**，稍候再 `git fetch origin master --prune && git merge origin/master --no-edit && git push origin master`；3) 仍失敗則改推功能分支觸發 `auto-merge.yml`，或留乾淨本地分支請使用者本機推送 |
| `HTTP 401` / `Bad credentials` / `not logged in` | 憑證過期或撤銷 | 雲端環境不跑 `gh auth login`，請使用者於 Plugins 頁重連 GitHub；本機檢查 PAT 效期與 `repo` 權限 |
| `git branch -a` 只看到 `master` | `.git/config` 採單分支 refspec | 用 `gh api --paginate repos/<o>/<r>/branches --jq '.[].name'` 或 `git ls-remote --heads origin` 查全部遠端分支 |
| `src refspec main does not match` / 404 | 誤用 `main` 分支名 | 全部改為 `master` |
| `CONFLICT`（merge 衝突） | 本地與遠端同時改同一檔 | `git status` 找衝突檔 → 保留雙方最新有效內容（嚴禁覆蓋 `Invest/checkSheet.xlsx`）→ `git add <file> && git commit --no-edit`；若無把握則 `git merge --abort` 並回報 |
| `gh pr merge --delete-branch` 合併成功卻回非 0 | 非 git 工作目錄或分支已被刪（gh CLI 已知行為） | 改用 `gh pr merge <#> --merge`，再用 `gh api -X DELETE repos/<o>/<r>/git/refs/heads/<branch>` 刪分支 |

---

## 5. 經驗回寫與自我更新（每次遇新失敗必做）

只要在任何任務中遇到**本 Skill 尚未涵蓋的 Git／GitHub 失敗、警告、環境差異或更佳修法**，收工前**必須**更新本 Skill，讓下次 AI 直接重用：

1. **寫入經驗庫**（同 `--key` 自動覆寫合併，避免膨脹，並自動同步 `.agents/skills/github/`）：
   ```bash
   python3 .claude/skills/github/scripts/github_ops.py lesson \
     --section <push|pull|auth|branch|workflow> \
     --key "<簡短主題鍵>" \
     --text "<錯誤訊息 → 根因 → 驗證有效的修法（附環境／日期證據）>"
   ```
2. **更新規則與速查表**：若新經驗改變標準流程，同步更新 `.claude/skills/github/SKILL.md` 對應章節，並在 §6 變更紀錄加一行。
3. **嚴守 1,000 行硬上限**：執行 `GH_OPS selftest`；若 `SKILL.md`＋`references/lessons.md` 合計接近或超過 1,000 行，先合併重複條目、精簡冗字或淘汰已過時經驗，直到 `selftest` 通過。
4. **同步鏡像與提交**（提交前照樣遵守 §1.3 先 pull & merge 最新 `master`）：
   ```bash
   python3 .claude/skills/github/scripts/github_ops.py sync
   python3 .claude/skills/github/scripts/github_ops.py selftest
   ```
   確認 0 錯誤後，將 `.claude/skills/github/` 與 `.agents/skills/github/` 一併暫存、提交（建議前綴 `docs(github):` 或 `fix(github):`），先 `git fetch origin master && git merge origin/master --no-edit` 再 `git push origin master`。

## 6. 變更紀錄

- 2026-12-23 v1.0.0：新建 `github` Skill（含 `references/lessons.md`、`scripts/github_ops.py` 與 `.agents/skills/github/` 鏡像）；確立「每次開始執行前」與「每次 push 前」皆必先 pull & merge 最新 `master`，整理 `2026-12-22` `fetch first` 併發與 `HTTP 403 curl 22`（`send-pack: unexpected disconnect`）排查及修復實證、單分支 refspec 盤點陷阱、`auto-merge.yml`／`sync-gdrive.yml` 協作規則，並內建 1,000 行硬上限與經驗回寫機制。
