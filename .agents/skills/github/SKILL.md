---
name: github
description: FinancialReport 儲存庫專用 Git 與 GitHub 操作指南：規定每次開始執行前與每次 push 前都要先 pull 並 merge 最新 master，涵蓋推送目的地（雲端推工作分支＋PR、本機推 master）、精準暫存與提交（保護 Invest/checkSheet.xlsx 與 .env）、避免並發推送失敗（rejected／HTTP 403 curl 22）、全分支盤點與合併至 master、gh CLI 與 REST 常用指令，以及 auto-merge.yml 與 sync-gdrive.yml 協作規則。進行 pull、push、merge、PR、分支清理或排查 GitHub 失敗時先載入；輸入為要做的 Git 操作或錯誤訊息，產出為已同步的分支與（遇新失敗時）依 §5 寫回 references/lessons.md 的經驗；SKILL.md＋lessons.md 合計上限 1,000 行。
---
# github — Git 與 GitHub 安全操作與除錯

本 Skill 是 `a9303001/FinancialReport` 的 Git／GitHub 標準作業流程，目的是讓本地與最新 `master` 一致、避免 pull／push 失敗、不蓋掉別人或手機同步的檔案，失敗時能快速修好。

- **何時使用**：任務開工前同步、提交與推送、合併分支、處理拉取請求（Pull Request, PR）、查 GitHub Actions、排查推送或認證錯誤。
- **輸入／產出**：輸入為要做的 Git 操作或錯誤訊息；產出為已同步、已推送的分支，遇到新失敗時另把經驗寫回經驗庫（§5）。
- **檔案**：
  - `.claude/skills/github/SKILL.md`（本檔）與整個資料夾是唯一編輯來源；`.agents/skills/github/` 是鏡像，內容必須相同。
  - 經驗庫：`.claude/skills/github/references/lessons.md`。
  - 輔助腳本：`.claude/skills/github/scripts/github_ops.py`（只用 Python 標準函式庫，Windows／macOS／Linux／雲端都能跑）。下文 `GH_OPS` = `python3 .claude/skills/github/scripts/github_ops.py`（Windows 用 `python`）。

## 不可違反規則

1. **開始執行前先 pull 並 merge 最新 `master`**：任務第一步就做（§1.1），才會以最新檔案開工。
2. **每次 push 前再 pull 並 merge 一次最新 `master`**：開工時拉過也要再做（§1.3），因為執行期間常有別的排程或手機同步先推上去，會造成 `rejected (fetch first)`。
3. **預設分支是 `master`**：`fetch`、`merge`、PR base 都用 `master`；本 repo 沒有 `main`。
4. **推到正確的分支**：依 §1.3 的目的地規則；執行環境或使用者指定了分支時，只推那個分支。
5. **先讀經驗庫，遇新失敗要回寫**：操作前讀 `references/lessons.md`；學到新失敗與修法，收工前依 §5 寫回。
6. **暫存時寫出明確路徑**：用 `git add <路徑>`（資料夾也可以，例：`git add -A <公司資料夾>/`），不用沒帶路徑的 `git add -A` 或 `git add .`；commit 前跑 `git status --short` 核對。
   - `Invest/checkSheet.xlsx` 不修改也不暫存，因為那是使用者手動維護的帳本。
   - `.env`、憑證檔、`.playwright-mcp/`、`scratch/` 暫存檔不暫存。
7. **保護憑證**：不印出、不記錄 `GH_TOKEN`、`gh auth token` 或 `/opt/antigravity/tokens` 的內容。雲端代理環境（Antigravity 等）不執行 `gh auth login`、`gh auth setup-git`，也不自行下載覆蓋 `gh`，改照 §3 處理。
8. **行數上限**：`SKILL.md`＋`references/lessons.md` 合計必須 ≤ 1,000 行，且各自 ≤ 800 行（`GH_OPS selftest` 會檢查）；接近上限時先合併同類條目、刪掉過時內容。
9. **只改 `.claude/skills/github/`**：改完跑 `GH_OPS sync` 與 `GH_OPS selftest`，確認鏡像一致。

---

## 1. 標準作業流程

### 1.1 開始執行前：pull 並 merge 最新 `master`

本 repo 的 `master` 會被多條排程（`collectStk`、`StockAnalysis`、`collectState` 等）與手機端 `Last Sync (Mobile)` 頻繁更新，所以開工前先執行：

```bash
python3 .claude/skills/github/scripts/github_ops.py preflight   # 只讀檢查
[ "$(git rev-parse --is-shallow-repository)" = true ] && git fetch --unshallow origin master   # 雲端淺層 clone 才需要
git fetch origin master --prune
git merge origin/master --no-edit
```

- `preflight` 印出分支、`git status` 與警告。結束碼 1 代表有 `[WARN]`（受保護檔案有變更、`.env` 被追蹤），要先處理；在工作分支上執行不算警告。
- 如果目前就在 `master` 且工作區乾淨，也可以用 `git pull --no-rebase origin master`。
- 如果工作區有未提交修改：先確認是預期的檔案 → `git stash push -m "wip"` → 執行上面的 fetch 與 merge → `git stash pop`；有衝突依 §4 處理。
- 如果拉到新 commit：跑 `git log -n 5 --stat` 看剛併入哪些檔案，避免重做或蓋掉最新資料。

### 1.2 精準暫存與提交

```bash
git add <明確路徑1> <明確路徑2>
git status --short          # 確認只有預期檔案，沒有 Invest/checkSheet.xlsx 或 .env
git commit -m "<類型或任務>: <日期與精簡說明>"   # 例：docs(github): 補雲端 gh 只能用 REST 的經驗
```

- 如果改了任何 `.claude/skills/<name>/`，先同步到 `.agents/`（`python3 .claude/scripts/docs_check.py sync`），再把兩邊一起暫存。

### 1.3 推送前：再 pull 並 merge 一次，然後 push

1. 同步，並看清楚這段時間別人併了什麼（同一檔案有更新時，先整合再推）：
   ```bash
   git fetch origin master --prune
   git log HEAD..origin/master --stat -n 10
   git merge origin/master --no-edit && python3 .claude/scripts/docs_check.py check
   ```
   - `check` 必須 0 個 FAIL 才能推，因為 `.gitattributes` 的 `merge=union` 遇到兩邊同時重寫同一份 `.md` 時不報衝突，會把兩版都留下，而推上去的分支很快就會自動併進 `master`。
   - 只改了公司資料夾、`*_state/` 或 `Log/`，而且這次沒有併入新 commit 時，可以略過 `check`。
2. 依目的地推送（全 repo 統一，與 `README.md`「推送分支」相同）：
   - **Claude Code 雲端，或被指定工作分支** → `git push -u origin <工作分支>`，再開 PR；`auto-merge.yml` 會自動合併進 `master`。
     - 推上去後 `auto-merge.yml` 約 15 秒就可能先建好 PR、合併並刪掉分支，這時開 PR 會回 422（處理見 §4）。
   - **本機直接執行** → `git push origin master`。
3. 如果被拒（`fetch first`）：先併入被拒的那個分支，再回第 1 步重做後推；不直接重推，也不 force push。
   ```bash
   git fetch origin <推送的分支> && git merge --no-edit FETCH_HEAD
   ```
   因為只併 `master` 時，工作分支上別人先推的 commit 還是缺，會再被拒一次。
4. 如果直推 `master` 持續回 403：確認已 merge 最新 `origin/master`，改推短暫分支交給 `auto-merge.yml`：
   ```bash
   git checkout -b fix/<簡短主題>
   git push -u origin fix/<簡短主題>
   ```

### 1.4 盤點與合併全部分支

本機 `.git/config` 常只追蹤 `master`（`remote.origin.fetch = +refs/heads/master:refs/remotes/origin/master`），此時 `git branch -a` 看不到其他遠端分支，所以盤點一律查遠端：

```bash
git ls-remote --heads origin
gh api "repos/a9303001/FinancialReport/branches?per_page=100" --jq '.[].name'
gh api "repos/a9303001/FinancialReport/pulls?state=open&per_page=100" --jq '.[] | {number, title, head: .head.ref, base: .base.ref, draft}'
```

- 有未合併的 open PR：先看差異與能否合併；沒有衝突就合併（本機 `gh pr merge <PR#> --merge`；雲端 `gh api -X PUT repos/a9303001/FinancialReport/pulls/<PR#>/merge`），再用 API 刪分支，或交給每 15 分鐘跑一次的 `auto-merge.yml`。
- 遠端分支沒有 PR：先查 `gh api repos/a9303001/FinancialReport/compare/master...<branch> --jq '.ahead_by'`；`> 0` 才建 PR 合併，`0` 代表內容都在 `master`，可以清理。
- 合併、刪分支會立即生效，只在任務或使用者明確要求時做。

---

## 2. 本 repo 的 GitHub 自動化

- **`.github/workflows/auto-merge.yml`（Auto merge into master）**：
  - 推任何非 `master` 分支，或開／更新 PR 時，自動關閉重複 PR、建 PR、重試合併進 `master`，並用 REST API 刪除已合併分支。
  - 每 15 分鐘掃描所有 open PR 並清理已合併分支；只處理同 repo 且 base 為 `master` 的 PR，不處理 fork 的 PR。
  - 和 `master` 有衝突時不會合併，只在 PR 留一則「❌ auto-merge」留言（同一 PR 只留一次）→ 在工作分支重做 §1.3 第 1 步，解掉衝突再推。
  - 草稿 PR 會被自動轉成正式再合併，所以推上去的分支都要當作「會進 `master`」；還不能合併的內容先不要推。
- **`.github/workflows/sync-gdrive.yml`（Sync to Google Drive）**：
  - 直推 `master` 或 `auto-merge` 成功時觸發，另每天台灣 03:43 保底執行一次；用 `rclone` 把 `master` 單向同步到 Google Drive，同一個 commit 用 `gdrive-synced-<SHA>` 快取避免重傳。

---

## 3. `gh` CLI 與環境認證

- **查狀態**：
  ```bash
  gh auth status
  gh api repos/a9303001/FinancialReport --jq '{default_branch, permissions}'
  ```
- **Claude Code 雲端**：`gh` 只有 REST（`gh api repos/...`）能用，因為 `gh pr`、`gh issue` 走 GraphQL，會回 `HTTP 403: GitHub GraphQL is not available`。
  - `gh auth status` 可能把有效的憑證說成無效，以 `gh api` 能否讀到 repo 為準。
  - 開 PR 用（草稿加 `-F draft=true`）：
    ```bash
    gh api repos/a9303001/FinancialReport/pulls -f title='<標題>' -f head='<工作分支>' -f base=master -f body='<說明>'
    ```
- **Antigravity 等雲端代理**：`/opt/antigravity/bin/gh` 每次執行會自動設定 git credential helper 與 `user.name`／`user.email`；`git` 認證異常時先跑一次 `gh auth status` 再試。
- **`HTTP 401`／`Bad credentials`／`token expired`**：停止重試，請使用者重新連線 GitHub（Antigravity：Plugins → GitHub）後再繼續。
- **寫入操作**（建 PR、合併、刪分支、留言）會立即生效，任務沒有明確要求就不做；§1.3 的「推工作分支後開 PR」屬於已要求。
- **查詢上限**：`gh pr list`／`gh issue list` 預設只回 30 筆，加 `--limit 200`；`gh api` 加 `per_page=100`，超過 100 筆再加 `&page=2`，因為清單被截斷時不會有提示。

---

## 4. 常見失敗診斷與修復

| 錯誤現象 | 常見根因 | 修復步驟 |
| :--- | :--- | :--- |
| `rejected ... (fetch first)`／`non-fast-forward` | 遠端剛有併發提交（PR 自動合併或手機 `Last Sync`） | 照 §1.3 第 3 步：先併入被拒的分支，再重做第 1 步後推 |
| `RPC failed; HTTP 403 curl 22`＋`send-pack: unexpected disconnect` | 多為雲端憑證代理短暫 403 或限流 | ① 用 `gh api repos/a9303001/FinancialReport --jq .permissions` 確認有權限 → ② 重做 §1.3 → ③ 仍失敗就改推短暫分支（§1.3 第 4 步） |
| `HTTP 401`／`Bad credentials`／`not logged in` | 憑證過期或撤銷 | 雲端：依 §3 請使用者重新連線；本機：檢查 PAT 效期與 `repo` 權限 |
| `HTTP 403: GitHub GraphQL is not available` | Claude Code 雲端不支援 GraphQL | 改用 `gh api`（REST），寫法見 §3 |
| 開 PR 回 `HTTP 422 Validation Failed`（`field: head, code: invalid`） | `auto-merge.yml` 已合併並刪掉遠端分支 | `git fetch origin master --prune && git log -n 2 origin/master` 確認已合併就算完成，不必重推 |
| `git log` 看不到較舊的 commit | 雲端容器是淺層 clone（`git rev-parse --is-shallow-repository` 印 `true`） | `git fetch --unshallow origin master`；`master` 的歷史從 2026-12-25 的重建點開始，更早的內容查不到 |
| `git branch -a` 只看到 `master` | `.git/config` 只追蹤單一分支 | 用 §1.4 的指令查遠端 |
| `src refspec main does not match`／404 | 誤用 `main` | 改成 `master` |
| `CONFLICT`（merge 衝突） | 本地與遠端同時改同一檔 | `git status` 找衝突檔 → 保留雙方最新有效內容 → `git add <檔案> && git commit --no-edit`；衝突檔是 `Invest/checkSheet.xlsx`（不可覆蓋）或沒把握時，`git merge --abort` 並回報 |
| `.md` 出現兩份相同章節、行數突然變大 | `merge=union` 把兩個 session 的版本都留下 | 還沒推：刪掉重複的一份，再跑 `docs_check.py check`；已併進 `master`：`git revert -m 1 <merge commit>` 走 PR 還原，再以最新 `master` 重做 |
| `gh pr merge --delete-branch` 合併成功卻回非 0 | 不在 git 目錄，或分支已被刪（gh CLI 已知行為） | 改用 `gh pr merge <PR#> --merge`，再用 `gh api -X DELETE repos/a9303001/FinancialReport/git/refs/heads/<branch>` 刪分支 |

---

## 5. 經驗回寫與自我更新

遇到本 Skill 還沒寫到的 Git／GitHub 失敗、警告、環境差異或更好的修法時，收工前依序做：

1. **寫入經驗庫**（同一個 `--key` 會改寫舊條目，並自動同步 `.agents/skills/github/`）：
   ```bash
   python3 .claude/skills/github/scripts/github_ops.py lesson \
     --section <push|pull|auth|branch|workflow> \
     --key "<簡短主題鍵>" \
     --text "<錯誤訊息 → 根因 → 驗證有效的修法（附環境／日期證據）>"
   ```
2. **清掉沒在用的**：同時把已失效、已寫進本檔、或環境已不使用的條目刪掉。
3. **更新流程**：如果新經驗改變了標準流程，就同步改本檔對應章節，並在 §6 加一行。
4. **同步並檢查**：預期 `selftest: OK`；超過 1,000 行時先精簡再重跑。
   ```bash
   python3 .claude/skills/github/scripts/github_ops.py sync
   python3 .claude/skills/github/scripts/github_ops.py selftest
   ```
5. **提交**：把 `.claude/skills/github/` 與 `.agents/skills/github/` 一起暫存，commit 前綴用 `docs(github):` 或 `fix(github):`，再依 §1.3 推送。

## 6. 變更紀錄

- 2027-01-01（RewriteDocs）：§1.1 開工時先補齊淺層 clone 的歷史；單檔 800 行上限加進 selftest。
- 2026-12-29（RewriteDocs）：修正 §1.3 第 3 步（被拒時要先併入該分支）；§4 補 422 與淺層 clone，422 由經驗庫移入。
