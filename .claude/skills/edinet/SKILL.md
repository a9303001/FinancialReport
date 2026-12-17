---
name: edinet
description: 用金融廳 EDINET API v2 下載日股（含 J-REIT 投資法人）的有価証券報告書（年報）、半期報告書／四半期報告書（季報）完整版 PDF，存進 repo 的公司資料夾（沿用 collectStk 命名、自動認得既有舊檔名），再用 Convert2md 轉 Markdown 並驗證。輸入證券代碼（如 3445、7203、2971）。API key 錯誤會寫 Log/edinet_error.md；每次執行完若發現 skill 文件或腳本有錯，必須依 §9 自動修正。
---
# edinet — 日股年報／季報下載 → Markdown

本 Skill 從金融廳 EDINET 下載日股的完整版有価証券報告書與半期報告書，轉成 Markdown 存進公司資料夾。collectStk 的日股財報（collectStk §7.4）一律先用本 Skill，因為 EDINET 是監理機關版本的詳細財報。

- **輸入**：證券代碼（4 碼，如 `7203`），也可用 EDINET コード或公司名。
- **產出**：公司資料夾內的 `.md`（命名見 §5）、執行報告 `Log/edinet_Summary_{YYYYMMDD}.md`、錯誤報告 `Log/edinet_error.md`（§4）。
- **流程**：證券代碼 → EDINET コード → 只掃法定申報窗口的每日提出書類清單 → 選最新 2 份年報 + 1 份半期報（J-REIT：3 份有報）→ 既有檔略過 → 下載 → `Convert2md` → `verify` → 回報 → §9。
- **腳本**：`.claude/skills/edinet/scripts/edinet.py`（只用 Python 標準函式庫，Windows／macOS／Linux／雲端都能跑）。`.agents/skills/edinet/` 是給 Gemini、Codex 的鏡像，內容必須與 `.claude` 版完全相同（`selftest` 會檢查）。下文 `E` = `python .claude/skills/edinet/scripts/edinet.py`（macOS／Linux 用 `python3`；Gemini、Codex 用 `.agents/...`）。

## 1. 執行流程（依序執行）

1. **自檢**：`E selftest --offline`（約 1 秒）。如果有 FAIL，就先依 §9 修好再繼續。
2. **檢查 key**：`E checkkey`。如果結束碼是 2（key 錯誤，腳本已寫 `Log/edinet_error.md`），就把修法（§3、§4）告訴使用者，本次改走 collectStk §7.3 日股的其他來源（株探、官網 IR、IR Bank `irbank.net/{代碼}/ir`、富途 `{代碼}-JP/announcement`；另可用 `AGENTS.md` 二 §4.3 列的 Ullet），繼續往下做。
3. **列清單**：`E list --code {代碼}`，核對公司、期別、預定檔名。如果對到多家，就改用 4 碼代碼或 EDINET コード。
4. **下載**：`E download --code {代碼}`。已涵蓋的期別自動略過（§5.2）；找不到公司資料夾會自動建 `{代碼}{社名}`；以代碼開頭的資料夾不只一個時，加 `--out "<資料夾>"` 指定。份數不足（新上市、變更決算期、延期提出）就加 `--full-scan` 重跑。
5. **轉檔**：如果步驟 4 印出 `CONVERT2MD_SCOPE=...`，就執行 `Convert2md` skill，`<SCOPE>` 填該公司資料夾的絕對路徑；否則（沒有新檔）跳過步驟 5、6。Convert2md 成功後會刪掉來源 PDF、只留 `.md`，所以下次 `download` 看到 `.md` 就略過該期別。
6. **驗證**：`E verify --code {代碼}`。如果有 ❌：CID 亂碼 → 改從 IR Bank 或官網 IR 取 PDF；`--format english` 下載的是 ZIP（§5 非 pdf 格式），要先解壓出 PDF 才能交給 Convert2md；公司名對不上 → 刪掉重抓。
7. **回報**：讀執行報告，寫明期別、docID、提出日、略過／下載／缺口與推測原因（未提出、延期、新上市等）。
8. **經驗回寫與自我修正**：每次都依 §9 做。
9. **提交**：`git add` 公司資料夾的新 `.md`、`Log/edinet_*`、（有修正時）skill 檔與 `.agents` 鏡像 → commit → push。被 collectStk 呼叫時，由 collectStk 統一 push。

### 1.1 不可違反規則

- API key 必須放在 repo 外或 `.env`（§3），因為 `.claude/settings.local.json` 有被 git 追蹤；錯誤報告與輸出也不可含 key。
- 決算短信、資産運用報告等摘要不能頂替有価証券報告書／半期報告書（§5.2）。
- 既有檔不覆蓋：已涵蓋的期別略過；目標檔名被別種文件佔用時，新檔加 `_EDINET` 並存（§5.2）。
- 修錯時必須修根因，不可刪掉或放寬 `selftest` 檢查來求綠燈；只編輯 `.claude/skills/edinet/`，改完同步到 `.agents/skills/edinet/`（§9.2 步驟 4）。

## 2. 指令參考

| 子指令 | 用途 | 範例 |
| :--- | :--- | :--- |
| `selftest` | 自我檢查：命名邏輯、申報窗口、既有檔判定、SKILL.md↔CLI 參數一致、`.claude`/`.agents` 鏡像、`.gitignore`；不加 `--offline` 時另測 API key 與コードリスト | `edinet.py selftest` |
| `checkkey` | 檢查 key 是否有效（不印 key，只印來源與格式檢查） | `edinet.py checkkey` |
| `lookup` | 用證券代碼／EDINET コード／公司名（日文、英文、ヨミ）找公司 | `edinet.py lookup トヨタ` |
| `list` | 列出 EDINET 上的年報／季報與預定檔名，不下載 | `edinet.py list --code 7203` |
| `download` | 下載 + 寫執行報告 | `edinet.py download --code 2971` |
| `verify` | Convert2md 後驗證 `.md`：存在、≥10KB、CID < 50、前 2 萬字有公司名／代碼；`--code` 預設上次 download 的公司 | `edinet.py verify --code 2971` |

`list`／`download` 參數：
- `--annual N`／`--periodic M`：年報、半期／季報份數。預設一般公司 2／1，J-REIT（投資法人）自動 3／0。
- `--days N`：最多往回幾天（預設 800）。
- `--full-scan`：不用申報窗口，逐個平日全掃（公司變更決算期、延期提出時用）。
- `--include-amendments`：一併下載訂正報告書（檔名加 `_Amend{docID}`；會自動全掃）。
- `--workers N`：平行數（預設 4；限流由全域節流控制，不必調）。
- 只有 `download`：`--format pdf,xbrl,csv,english,attach`（逗號分隔，預設 `pdf` = 完整版報告書；`csv` 是 XBRL→CSV 財務數據 zip，做數字分析最好用；`english` 是英文版，多數公司沒有）、`--ticker T`（檔名用的代碼，預設證券代碼前 4 碼）、`--force`（已存在也重抓）。
- 只有 `download`：`--out DIR`（預設：repo 根目錄下「代碼開頭、下一字不是數字」的唯一資料夾，如 `3445RS`；找不到就自動建 `{代碼}{社名}`）、`--no-create`（找不到資料夾時報錯）。

結束碼：`0` 成功、`1` 一般錯誤、`2` API key 錯誤、`3` 腳本 bug（`SCRIPT_BUG`）。

## 3. API key 放哪裡

腳本依序讀取，找到就停：

1. 環境變數 `EDINET_API_KEY`（推薦）。Windows（永久，設完重開終端機／Claude）：`setx EDINET_API_KEY "你的key"`；macOS／Linux：在 `~/.bashrc` 或 `~/.zshrc` 加 `export EDINET_API_KEY="你的key"`；或使用者層級 `~/.claude/settings.json`（不在 repo 內）：`{"env": {"EDINET_API_KEY": "你的key"}}`。
2. 環境變數 `EDINET_API_KEY_FILE` 指向的檔案。
3. `.claude/skills/edinet/.env` 或 `.agents/skills/edinet/.env`（`.gitignore` 已排除 `.env`）：複製 `.env.example` 為 `.env`，填 `EDINET_API_KEY=你的key`。
4. `~/.config/edinet/.env`（同格式，跨 repo 共用）。
5. 都沒有 → 送佔位值，由 Claude Code 雲端環境的網路密鑰（Network secret）注入（host `api.edinet-fsa.go.jp`、header `Ocp-Apim-Subscription-Key`）。雲端已設好，`checkkey` 會顯示「來源：雲端網路密鑰（代理注入）」。換 key：claude.ai 雲端環境設定 → Network secrets；或請 Claude 呼叫 `request_credential`。
   - Network secret 只綁在存它的那個環境（目前是 `FinancialReport` 環境 `env_01VgVNgx…`），所以排程任務跑在別的環境就會 401 `invalid subscription key`（2026-11-26 實例：`env_01QaMJgj…`）。修法：把排程任務的環境改成 `FinancialReport`，或在該環境也加這筆 Network secret。

申請 key：EDINET 首頁 →「API」→ API キー発行（免費；需帳號 + 手機簡訊認證；重新發行後舊 key 立即失效）。EDINET key 通常是 32 碼 0-9a-f，腳本會檢查格式（只報長度，不印內容）。

## 4. 錯誤報告 `Log/edinet_error.md`

腳本自動寫入所有錯誤（最新在最上面、保留 50 筆、不含 key）。依種類處理：

| 種類 | 意義 | 要做的事 |
| :--- | :--- | :--- |
| `AUTH_INVALID_KEY`（401）／`AUTH_FORBIDDEN`（403） | key 錯誤、失效或沒設 | 把報告的「可能原因／修正步驟」轉告使用者；本次改走其他來源（§1 步驟 2）。key 由使用者處理，AI 不自己改 key |
| `RATE_LIMIT` | EDINET 限流（JSON 內 `StatusCode 429`，HTTP 仍是 200） | 腳本已退避重試 6 次仍失敗 → 等 5～10 分鐘重跑（清單有快取） |
| `NETWORK`／`API_ERROR` | 連線或 EDINET 端異常 | 重跑一次；仍失敗 → 其他來源，並在回報寫明 |
| `NOT_FOUND`／`AMBIGUOUS` | 代碼找不到／對到多家 | 用 `lookup` 確認後改用正確代碼 |
| `SCRIPT_BUG`（結束碼 3，附 traceback）／`SELFTEST_FAIL` | 腳本本身有錯／selftest 失敗 | 依 §9 自我修正 |

## 5. 命名與既有檔判定

### 5.1 檔名（沿用 collectStk §7.1）

| 文件 | 檔名 | 例 |
| :--- | :--- | :--- |
| 有価証券報告書（一般） | `{代碼}_AnnualReport_{FY}` | `7203_AnnualReport_2026` |
| 有価証券報告書（J-REIT 6 個月期） | `{代碼}_AnnualReport_{YYYY}{Mon}` | `2971_AnnualReport_2026Jul` |
| 半期報告書 | `{代碼}_Quarter_{FY}H1` | `7203_Quarter_2027H1` |
| 四半期報告書（~2024） | `{代碼}_Quarter_{FY}Q{N}` | `7203_Quarter_2024Q3` |
| 訂正報告書 | 原檔名 + `_Amend{docID}` | `7203_AnnualReport_2026_AmendS100XXXX` |
| 非 pdf 格式 | 檔名 + `_{format}.zip` | `3445_AnnualReport_2025_csv.zip` |
| 目標檔名被別種文件佔用 | 檔名 + `_EDINET` | `2971_AnnualReport_2026Jul_EDINET.pdf` |

- `{FY}` = 會計年度的結束年（3 月決算公司 2026/4～9 的半期報 → `2027H1`）。
- EDINET 對半期報告書回傳的 `periodStart~periodEnd` 是整個會計年度（例：`2026-04-01~2027-03-31`），不是半期（2026-11 實測）。命名已依此處理，維持現狀，不要改成用半期末。

### 5.2 已涵蓋就略過（不重複下載）

同資料夾有下列任一檔（`.pdf` 或 `.md`），就視為該期別已存在：
- 新命名；舊命名 `{代碼}_annual_{FY}`、`{代碼}_quarter_…`、`{代碼}_QuarterlyReport_…`；半期報也認 `{代碼}_Quarter_{FY}Q2`、`{代碼}_interim_{FY}`。
- 日文原檔名：含「有価証券報告書／半期報告書／四半期報告書」、不含「訂正」、且數字裡有期末日 `YYYYMMDD`（如 `202606有価証券報告書－第39期(20250401－20260331).md`）。
- `.md` 還要看檔頭內容：檔頭最早出現的文件名稱必須是同一種（有価証券報告書／半期報告書／四半期報告書）才算已有。因為舊流程常把決算短信存成 `_Quarter_{FY}Q2`、把資産運用報告或英文決算資料存成 `_AnnualReport_`，它們是摘要，不能頂替詳細版。判定看「最早出現」而不是「有沒有出現」，因為決算短信封面固定有「半期報告書提出予定日」。
- 如果目標檔名已被別種文件佔用，就把新檔存成 `_EDINET` 版本（§5.1），兩份並存、不覆蓋。

## 6. 必知限制

- 2024/4 起四半期報告書廢止：上市公司每年只有 1 份半期報告書（160）。第 1、第 3 季只有 TDnet 決算短信，不在 EDINET，所以最新單季要另抓（collectStk §7.3：株探、IR Bank、公司 IR）；腳本會在報告提醒。
- J-REIT：每 6 個月一份有価証券報告書，沒有半期報，所以自動 `--annual 3 --periodic 0`。
- 取下（withdrawn）、非公開文件自動排除。
- EDINET PDF 由 XBRL 產生，`convert_pdf_to_markdown` 實測 CID 0（9435 半期報，2026-11）。

## 7. 速度、快取、限流

- 申報窗口掃描（預設）：有報 = 期末 +30～+105 天、半期／四半期報 = 期末 +15～+50 天（法定期限 3 個月／45 天），只掃平日（週末清單恆為 0 件）；份數不夠才自動補掃窗口外日期。冷快取約 30～40 秒（舊版逐日全掃 800 天會 429 當掉）。
- 每日清單快取在 `~/.cache/edinet/lists/`（`EDINET_CACHE_DIR` 可改），7 天前的不重抓；コードリスト 7 天更新一次。
- 全域節流約 5 req/s（`EDINET_MIN_INTERVAL` 秒／請求，預設 0.2）；遇 429／5xx 全部執行緒一起退避（5→10→20→40→60 秒）。
- 執行報告同日多次 append；上次 download 紀錄在 `~/.cache/edinet/last_run.json`（給 `verify` 用）。

## 8. docTypeCode 對照

| code | 文件 | 本 skill 分類 |
| :--- | :--- | :--- |
| 120 | 有価証券報告書 | 年報 |
| 130 | 訂正有価証券報告書 | 訂正（需 `--include-amendments`） |
| 140 | 四半期報告書（~2024） | 季報 |
| 150 | 訂正四半期報告書 | 訂正 |
| 160 | 半期報告書 | 季報（半期） |
| 170 | 訂正半期報告書 | 訂正 |

API 文件：EDINET API 仕様書 v2 `https://disclosure2dl.edinet-fsa.go.jp/guide/static/disclosure/WZEK0110.html`。

## 9. 執行後經驗回寫與自我修正（每次執行完都要做）

### 9.1 經驗回寫

把本次的新發現（API 欄位語意、限流方式、新的舊檔名型態）寫回本 Skill，讓下次不再重踩：
1. 能寫成規則的 → 改 `scripts/edinet.py`，並在 `selftest` 補案例鎖住。
2. 只能靠人判斷的 → 寫進本檔對應章節（§3～§7）。
3. 沒有新發現 → 在回報寫「本次無新經驗」。

### 9.2 自我修正

觸發條件（任一成立就要修）：`Log/edinet_error.md` 本次新增 `SCRIPT_BUG` 或 `SELFTEST_FAIL`；`selftest` 有 FAIL；實際行為與本文件不符（例：API 回傳欄位／限流方式變了、檔名或 FY 算錯、既有檔沒被認出而重複下載、文件寫的參數不存在、步驟順序不對、Convert2md 介面變了）；使用者指出錯誤。修正流程：

1. 找出根因，直接改 `scripts/edinet.py` 和／或 `SKILL.md`（必要時含 `.env.example`）；問題出在 `Convert2md` 時，改 `.claude/skills/Convert2md/`，步驟 4 一併同步到 `.agents/skills/Convert2md/`。
2. 在 `selftest` 補一個案例，鎖住新發現的行為。
3. 跑 `E selftest`（線上）→ 預期全部 PASS。
4. 同步鏡像：執行 collectStk 的 `selfcheck.py` 修正模式（指令見 collectStk §10.2 第 1 步；會把 `.claude/skills/edinet/` 整個複製到 `.agents/skills/edinet/`，`.env` 除外），再跑一次 `E selftest --offline` 確認鏡像一致。`.claude/skills/edinet/` 是唯一編輯來源。
5. 在 §10 變更紀錄加一行：日期、問題、修法。
6. 重跑剛才失敗的步驟確認修好；commit 訊息以 `fix(edinet):`（純經驗更新用 `docs(edinet):`）開頭並 push（被 collectStk 呼叫時由 collectStk 統一 push）。
7. 如果修不好（例：EDINET 端故障、需要使用者的 key），就停止修改，回報使用者，並在 `Log/edinet_error.md` 留紀錄。

## 10. 變更紀錄

- 2026-12-01：`Log/edinet_Summary_{yyyyMMdd}.md` 檔名與標題日期改用台北時間（雲端容器為 UTC，原本會比 collectStk 執行日少一天）；selftest --offline 全過。
- 2026-11-26 v2.0.1：修既有檔只看檔名 → `4979_Quarter_2026Q2.md`（決算短信）被當成半期報告書、`2971_AnnualReport_2026Jul.md`（資産運用報告）被當成有報，詳細版永遠不下載。改為檢查 `.md` 檔頭文件種類；同名別種文件另存 `_EDINET`；selftest 加 5 個案例鎖住。
- 2026-11-26 v2.0.0：
  - 修：EDINET 以 HTTP 200 + JSON `StatusCode 429` 限流時舊版直接當掉 → 全域節流 + 退避重試；逐日全掃 800 天太慢 → 只掃法定申報窗口與平日，不足才補掃（冷快取 7203：32 秒、142 次請求、0 次 429）。
  - 修：日文原檔名與舊命名沒被認出而重複下載；Windows 主控台（cp950）印日文 `UnicodeEncodeError` → stdout/stderr 改 UTF-8；下載檔權限 0600 → 依 umask，改原子寫入並驗證 PDF 檔頭／大小、ZIP 合法性。
  - 新：錯誤寫 `Log/edinet_error.md`（含原因與修法，不含 key；未預期例外記 `SCRIPT_BUG` + traceback）；`selftest`、`verify` 子指令；執行報告；J-REIT 自動 3/0；新公司自動建資料夾；`--full-scan`、`--no-create`；`.agents` 鏡像；§9 自我修正流程。
