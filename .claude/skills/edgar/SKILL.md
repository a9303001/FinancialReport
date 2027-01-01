---
name: edgar
description: 用 SEC EDGAR 官方 API 下載美股（含 ADR／外國發行人）年報 10-K／20-F／40-F 與季報 10-Q／6-K 完整版，存進 repo 的公司資料夾（沿用 collectStk 命名、自動認得既有舊檔名與檔頭內容），再用 Convert2md（--html）轉 Markdown 並驗證。輸入 ticker 或 CIK（如 UHS、CF、EVTC、TLK）。被 SEC 擋會寫 Log/edgar_error.md；每次爬完必須依 §9 把學到的經驗寫回 references/lessons.md、company_hints.json 或腳本，下次直接用。
---
# edgar — 美股年報／季報下載 → Markdown

本 Skill 從 SEC EDGAR 下載美股（含 ADR／外國發行人）的完整版年報與季報 HTML，轉成 Markdown 存進公司資料夾。collectStk 的美股財報（collectStk §7.6）一律先用本 Skill。

- **輸入**：ticker（如 `UHS`），也可用 CIK 或公司名。
- **產出**：公司資料夾內的 `.md`（命名見 §5）、執行報告 `Log/edgar_Summary_{YYYYMMDD}.md`、錯誤報告 `Log/edgar_error.md`（§4）。
- **流程**：ticker → CIK → submissions 申報清單 → 選最新 2 份年報 + 1 份季報（外國發行人：從大型 6-K 的附件找最新一期財報）→ 既有檔略過 → 下載 HTML → `Convert2md --html` → `verify`（補來源標頭）→ 回報 → §9。
- **腳本**：`.claude/skills/edgar/scripts/edgar.py`，只用 Python 標準函式庫，Windows／macOS／Linux／雲端都能跑。
- **指令縮寫**：下文 `G` = `python .claude/skills/edgar/scripts/edgar.py`（macOS／Linux 用 `python3`；Gemini、Codex 用 `.agents/...`）。
- **鏡像**：`.agents/skills/edgar/` 給 Gemini、Codex 用，內容必須與 `.claude` 版完全相同（`selftest` 會檢查）。
- **相關檔**：HTML→MD 轉換器 `.claude/skills/Convert2md/scripts/html2md.py`；經驗庫 `references/lessons.md`；公司特例 `references/company_hints.json`。

## 1. 執行流程（依序執行）

1. **讀經驗庫**：先讀 `references/lessons.md`（約 1 分鐘）；如果本公司在「B. 公司特例」有寫，就照做。
2. **自檢**：`G selftest --offline`（約 1 秒）。如果有 FAIL，就先依 §9 修好再繼續。
3. **檢查連線**：`G checkua`。如果結束碼是 2（被 SEC 擋 `BLOCKED`，已寫 `Log/edgar_error.md`），就把修法（§3）告訴使用者，本次改走 collectStk §7.3 美股的其他來源。
4. **列清單**：`G list --code {TICKER}`，核對公司、期別、預定檔名、`[本機已有 …]`。如果對到多家，就改用 CIK；查無就 `G lookup 公司名`。
5. **下載**：`G download --code {TICKER}`。
   - 已有的期別自動略過（§5.3）；找不到公司資料夾會自動建 `{TICKER}/`。
   - 公司資料夾不叫 `{TICKER}` 時，加 `--out "<資料夾>"` 指定，或用 `G hint --code {TICKER} --set folder=<資料夾>` 記下來，之後自動套用。
6. **轉檔**：如果步驟 5 印出 `CONVERT2MD_SCOPE=...`，就執行 `Convert2md` skill；否則（沒有新檔，也沒有上次留下、還沒轉檔的檔）跳過步驟 6、7。
   - `<SCOPE>` 填該公司資料夾的絕對路徑；有印 `CONVERT2MD_HTML=1` 時，`scan_pending.py` 必加 `--html`。
   - Convert2md 成功後會刪掉來源 `.htm`、只留 `.md`，所以下次 `download` 看到 `.md` 就略過該期別。
7. **驗證**：`G verify --code {TICKER}`。如果有 ❌：
   - 尚未轉成 `.md` → 重做步驟 6；仍失敗就在回報寫明。
   - 殘留標籤 → 修 html2md（§9）。
   - 表單／期末日不符 → 刪掉後加 `--force` 重抓。
8. **回報**：讀執行報告，寫明期別、accession、提交日、略過／下載／缺口與推測原因（未申報、未在 SEC 註冊等）、最新流通股數。
9. **經驗回寫與自我修正**：每次都依 §9 做，依據是報告的「本次觀察」與印出的 `LEARN:` 行。
10. **提交**：`git add` 公司資料夾的新 `.md`、`Log/edgar_*`、（有修正或經驗回寫時）skill 檔與 `.agents` 鏡像 → commit → push。被 collectStk 呼叫時，由 collectStk 統一 push。

### 1.1 不可違反規則

- 含個人 email 的 User-Agent 必須放在環境變數或 `.env`（§3），不可寫進會 commit 的檔案。
- 被 SEC 擋（`BLOCKED`）時不連續重試，本次改走其他來源（§4），因為封鎖約 10 分鐘，期間重試都會失敗。
- 既有檔不覆蓋：已有的期別略過；同名檔其實是別種文件時，新檔加 `_EDGAR` 並存（§5.3）。
- 修錯時必須修根因，不可刪掉或放寬 `selftest` 檢查來求綠燈；只編輯 `.claude/skills/edgar/`，改完同步到 `.agents/skills/edgar/`（§9.2 步驟 4）。

## 2. 指令參考

| 子指令 | 用途 | 範例 |
| :--- | :--- | :--- |
| `selftest` | 自我檢查：FY／季別命名、6-K 期別判斷、既有檔判定、html2md、SKILL.md↔CLI 一致、`.claude`/`.agents` 鏡像、`.gitignore`；不加 `--offline` 時另測 SEC 連線 | `edgar.py selftest` |
| `checkua` | 檢查 User-Agent 與 SEC 連線 | `edgar.py checkua` |
| `lookup` | 用 ticker／CIK／公司名找公司 | `edgar.py lookup "universal health"` |
| `list` | 列出要抓的年報／季報、預定檔名、本機是否已有，不下載 | `edgar.py list --code UHS` |
| `download` | 下載 + 寫執行報告 | `edgar.py download --code EVTC` |
| `verify` | Convert2md 後驗證 `.md`＋補來源標頭＋全部通過才把公司資訊寫進 `company_hints.json`（檢查項見下）；`--code` 預設上次 download 的公司 | `edgar.py verify --code EVTC` |
| `lesson` | 寫一條經驗到 `references/lessons.md`（同 key 改寫、自動同步 `.agents`） | `edgar.py lesson --section company --key "TM 6-K" --text "…"` |
| `hint` | 設定公司特例（`company_hints.json`，`download` 自動套用）；公司不再追蹤時用 `--forget` 整家移除 | `edgar.py hint --code TM --set folder=7203Toyota` |

`verify` 檢查項：存在、≥10KB、CID < 50、殘留 HTML/XBRL 標籤 < 50、前 2 萬字有公司名／CIK、檔頭 FORM 與期末日相符。

`list`／`download` 參數：
- `--annual N`／`--periodic M`：年報、季報份數（預設 2／1）；`--days N`：年報／10-Q 往回幾天（預設 800），6-K 固定看最近 400 天。
- `--out DIR`：輸出資料夾。不填時依序找 `company_hints.json` 的 `folder` → repo 根目錄名稱 = ticker（或 ticker 後接中文）的唯一資料夾；都沒有就自動建 `{TICKER}`。
- `--ticker T`：檔名用的代碼（預設 SEC ticker；`BRK-B` 這類照 SEC 寫法）。
- `--include-amendments`：一併下載 10-K/A、10-Q/A、20-F/A（檔名加 `_Amend{accession}`）。
- 只有 `download`：`--no-create`（找不到資料夾時報錯，不自動建）、`--force`（已存在也重抓；轉檔前要先刪同名舊 `.md`，腳本會印出是哪個，因為 Convert2md 看到 `.md` 就略過）。

`hint` 參數：

- `--set` 可用的 key：`folder`（資料夾名）、`sixk_min_size`（6-K 候選最小 bytes，預設 400000）、`sixk_doc_type`（偏好的 6-K 附件類型，如 `EX-99.2`）；value 留空（`folder=`）= 刪除。
- `--note`：寫一句備註。

`lesson --section` 可用 `sec`、`company`、`naming`、`convert`（對應 lessons.md 的 A～D 節）。

結束碼：`0` 成功、`1` 一般錯誤（含 `verify` 有 ❌、`selftest` 有 FAIL）、`2` 被 SEC 擋（`BLOCKED`）、`3` 腳本 bug（`SCRIPT_BUG`）。參數打錯時也是 `2`，但只印 `usage:`、不寫錯誤報告 → 改參數重跑，不是被擋。

## 3. User-Agent（SEC 規定）

SEC 要求自動程式宣告 `名稱 email`，全站 ≤ 10 req/s（腳本預設 0.15 秒／請求，約 6.7 req/s；`EDGAR_MIN_INTERVAL` 可調）。不需要 API key。腳本依序讀取：

1. 環境變數 `SEC_EDGAR_USER_AGENT`（與 `sec-edgar-mcp` 共用同一個變數）。
2. `.claude/skills/edgar/.env`、`.agents/skills/edgar/.env`、`~/.config/edgar/.env`（複製 `.env.example` 填寫；`.env` 已被 `.gitignore` 排除）。
3. 預設通用值（2026-12 實測可用；如果開始被擋，就改用 1. 或 2.）。

## 4. 錯誤報告 `Log/edgar_error.md`

腳本自動寫入所有錯誤（最新在最上面、保留 50 筆）。依種類處理：

| 種類 | 意義 | 要做的事 |
| :--- | :--- | :--- |
| `BLOCKED`（HTTP 403 或 SEC 封鎖頁） | UA 沒宣告／被判定超速（封鎖約 10 分鐘） | 把報告的修正步驟轉告使用者；本次改走其他來源（§1 步驟 3），不連續重試 |
| `RATE_LIMIT`／`NETWORK`／`API_ERROR` | 限流、連線、SEC 端異常 | 重跑一次（清單有快取）；仍失敗 → 其他來源，並在回報寫明 |
| `NOT_FOUND`／`AMBIGUOUS` | 代碼找不到（未在 SEC 註冊的 ADR，如 HEGIY）／對到多家 | 用 `lookup` 確認，或改用 CIK |
| `BAD_ARGS` | 參數寫錯（例：`hint` 沒給 `--set`／`--note`／`--forget`，或 `--set` 沒寫 `=`、key 打錯、數字填錯） | 照錯誤訊息改參數（§2） |
| `SCRIPT_BUG`（結束碼 3，附 traceback）／`SELFTEST_FAIL` | 腳本本身有錯／selftest 失敗 | 依 §9 自我修正 |

## 5. 選件、命名與既有檔判定

### 5.1 選哪幾份

| 申報人 | 年報 | 季報 |
| :--- | :--- | :--- |
| 美國公司（有 10-K/10-Q） | 最新 2 份 10-K（含 10-KT） | 最新 1 份 10-Q（依期末日，不是提交日） |
| 外國發行人（20-F/40-F） | 最新 2 份 20-F／40-F | 1 份 6-K 財報（挑法見下） |

- **6-K 挑法**：
  1. 最近 400 天、整份提交 ≥ 400KB 的 6-K，從最新一份往回 200 天內最多看 12 份；每份讀各 HTML 附件的前 1.5MB。
  2. 財報關鍵字 ≥ 3 個且找得到期末日者為候選。
  3. 挑期末日最新的那份；同一期重送時取分數高、較新者。
- 10-K 的財報放在 EX-13（給股東的年報）時，自動一併下載成 `{檔名}_EX13`。
- 6-K 附件是 PDF 時本版不會自動挑（只看 HTML），報告會出現觀察 → 請人工下載並用 `hint` 記下。

### 5.2 檔名（沿用 collectStk §7.1）

| 文件 | 檔名 | 例 |
| :--- | :--- | :--- |
| 10-K／20-F／40-F | `{TICKER}_AnnualReport_{FY}` | `UHS_AnnualReport_2025` |
| 10-Q | `{TICKER}_Quarter_{FY}Q{N}` | `UHS_Quarter_2026Q3` |
| 6-K 季報 | `{TICKER}_Quarter_{FY}Q{N}`；只有半年資料 → `H1`；期末 = 年度結束 → `Q4` | `TM_Quarter_2027Q1`、`TM_Quarter_2027H1` |
| 10-K 的 EX-13 | `{年報檔名}_EX13` | `XYZ_AnnualReport_2025_EX13` |
| 修正申報 | 原檔名 + `_Amend{accession 去 -}` | `UHS_AnnualReport_2025_Amend000095017026000009` |
| 同名檔其實是別種文件（新聞稿、別期） | 加 `_EDGAR` 並存，不覆蓋 | `ZZ_Quarter_2026Q3_EDGAR` |

- `{FY}`／`Q{N}` 優先用 XBRL DEI（companyfacts 的 `fy`／`fp`，= DocumentFiscalYearFocus／PeriodFocus）；沒有 XBRL 才用期末日 + `fiscalYearEnd` 推算。
  - 原因：Target 這類 1 月底結帳的公司，期末 2026-01-31 公司自稱 FY2025，日期推算會錯（2026-11 實測）。
- 52/53 週會計年度：期末落在月初 1～7 日視為上個月底（2026-01-03 → FY2025）。

### 5.3 已涵蓋就略過（不重複下載）

同資料夾有下列任一檔，就視為已有，`list` 會標 `[本機已有 …]`：
- 新命名、`_EDGAR` 版本；Q2 與 H1 互認。
- 舊命名：`{T}_annual_{FY}`、`{T}_quarter_…`、`{T}_QuarterlyReport_…`、`{T}_10K_{期末日}`、`{T}_10Q_{期末日}`、`{T}_20F_{期末日}`、SEC 原檔名（`uhs-20260930`、`evtc-20251231`）。
- 任意檔名的 `.md`（10-K／10-Q／20-F／40-F）：檔頭前 5000 字有 `FORM 10-K` 等字樣，且之後 4000 字內的「fiscal year／quarterly period ended {日期}」與期末日差 ≤ 7 天。
  - `AnalysisResult`、`PublicOpinion`、輿情、`_Presentation_` 等分析檔不參與判定。
- `.md` 第一行有 `verify` 補的來源標頭時，直接用標頭寫的表單與期末日，因為 6-K 的財報附件內文沒有「FORM 6-K」。
- 如果檔名對上但檔頭是別的表單或別期，就不算已有；新檔另存 `_EDGAR`。
- `.htm` 已下載但還沒轉檔 → 狀態 `pending-convert`，照樣印 `CONVERT2MD_SCOPE`。

## 6. 必知限制

- 只抓 SEC 有的文件：未在 SEC 註冊的 ADR（unsponsored、OTC，如 HEGIY）查不到 → 改走 collectStk §7.3 美股的其他來源。
- 2001 年前的純文字申報（`.txt` 主文件）不處理。
- 新聞稿（8-K EX-99.1 財報速報）不是季報，本 skill 不抓；最新一季 10-Q 還沒出來時，速報由 collectStk 收在輿情／新聞。
- 外國發行人每季不一定都發 6-K 財報（只發半年報的公司 → `H1`）。

## 7. 速度、快取

- 快取在 `~/.cache/edgar/`（`EDGAR_CACHE_DIR` 可改）：`company_tickers.json` 7 天、submissions 6 小時、companyfacts 1 天、filing index 與 6-K 判斷結果永久（以 accession 為 key，內容不會變）。
- 一般美股約 5～10 次請求、10 秒內；外國發行人第一次要讀 6-K 附件，約 20～40 次請求。執行報告同日 append；上次 download 紀錄在 `~/.cache/edgar/last_run.json`（給 `verify` 用）。

## 8. SEC 端點

| 用途 | 端點 |
| :--- | :--- |
| ticker → CIK | `https://www.sec.gov/files/company_tickers.json` |
| 申報清單 | `https://data.sec.gov/submissions/CIK{10碼}.json`（`filings.recent` + `filings.files` 舊分頁） |
| XBRL 事實（FY／季別、流通股數） | `https://data.sec.gov/api/xbrl/companyfacts/CIK{10碼}.json` |
| 單一申報的文件表（附件類型） | `https://www.sec.gov/Archives/edgar/data/{CIK}/{accession 去 -}/{accession}-index.htm` |
| 文件本體 | `https://www.sec.gov/Archives/edgar/data/{CIK}/{accession 去 -}/{檔名}` |

`sec-edgar-mcp`（本機 MCP）適合查 XBRL 財務數字、內部人交易、8-K；下載年報／季報全文用本 skill。

## 9. 執行後經驗回寫與自我修正（每次執行完都要做）

### 9.1 經驗回寫

把學到的事寫回本 Skill，下次直接用、不再重踩。`download`／`list` 會把異常印成 `LEARN: …` 行，並寫在執行報告的「本次觀察」。逐條判斷寫到哪：

| 觀察種類 | 寫到哪 | 指令 |
| :--- | :--- | :--- |
| 只跟某家公司有關（例：資料夾不同名、財報放在特定附件、多類股沒有 dei 股數） | `company_hints.json`（機器用）＋ lessons「B. 公司特例」（人看） | `G hint --code T --set k=v --note "…"`；`G lesson --section company --key "{T} …" --text "…"` |
| SEC 通用行為（新封鎖方式、端點欄位變了、分頁、Range） | lessons「A. SEC／EDGAR 行為」 | `G lesson --section sec --key … --text …` |
| FY／季別命名、DEI 與日期推算不一致的新型態 | lessons「C. 命名與會計年度」；規則錯 → 改腳本 + selftest 案例 | `G lesson --section naming …` |
| html2md 轉壞（殘留標籤、表格亂、標題錯） | 修 `Convert2md/scripts/html2md.py` + selftest 案例；lessons「D.」 | `G lesson --section convert …` |
| 腳本或本文件寫錯 | 直接修（§9.2） | — |

寫法：

- 一條一事實、附證據（accession、檔名、HTTP 狀態）；同一件事用同一個 `--key` 改寫舊條目（合併不追加）。
  - 改寫會換掉整條，含底下的子條列，所以 `--text` 要寫入仍有效的舊內容。
- 沒在用的條目直接刪：公司已移到 `History/` → 刪 lessons 的條目，並跑 `G hint --code T --forget`。
- 已被腳本處理掉的觀察（例如 DEI 修正 FY 已自動採用）只在第一次遇到新型態時記一次。
- 沒有新發現就不寫，並在回報寫「本次無新經驗」。

### 9.2 自我修正

觸發條件（任一成立就要修）：

- `Log/edgar_error.md` 本次新增 `SCRIPT_BUG` 或 `SELFTEST_FAIL`；或 `selftest` 有 FAIL。
- 實際行為與本文件不符：欄位變了、命名算錯、既有檔沒被認出而重複下載、文件寫的參數不存在、Convert2md 介面變了。
- 使用者指出錯誤。

修正流程：

1. 找出根因，直接改 `scripts/edgar.py` 和／或 `SKILL.md`；問題出在 `Convert2md`（含 `scripts/html2md.py`）時，改 `.claude/skills/Convert2md/`，步驟 4 一併同步到 `.agents/skills/Convert2md/`。
2. 在 `selftest` 補一個案例，鎖住新發現的行為。
3. 跑 `G selftest`（線上）→ 預期全部 PASS。
4. 同步鏡像：跑 `python .claude/scripts/docs_check.py sync`（預期 `剩餘差異 0`；`.env` 不會被複製），再跑一次 `G selftest --offline` 確認鏡像一致。
   - `.claude/skills/edgar/` 是唯一編輯來源；`lesson`／`hint`／`verify` 寫的檔案會自動兩邊同步。
5. 在 §10 變更紀錄加一行：日期、問題、修法。
6. 重跑剛才失敗的步驟確認修好；commit 訊息以 `fix(edgar):`（純經驗更新用 `docs(edgar):`）開頭並 push（被 collectStk 呼叫時由 collectStk 統一 push）。
7. 如果修不好（例：SEC 端故障、需要使用者設定 UA），就停止修改，回報使用者，並在 `Log/edgar_error.md` 留紀錄。

## 10. 變更紀錄

- 2026-12-29（RewriteDocs）：修 `--force` 重抓後同名舊 `.md` 還在時 `verify` 拿舊檔當通過；6-K 附件轉檔後仍被當成「認不出表單」；上次沒下載到文件時 `verify` 仍更新 `last_ok`；日期與時間統一用台北時間；selftest 補案例。
- 2026-12-24（RewriteDocs 第 5 輪）：修 `hint --set folder`（漏寫 `=`）誤刪設定、key 或數字打錯照存（`list` 之後報 `SCRIPT_BUG`）、`hint --code BRK.B` 存了讀不到；selftest 補案例。
