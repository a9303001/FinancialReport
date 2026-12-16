---
name: mops
description: 台股（上市／上櫃／興櫃，含 KY）年報（股東會年報）與季報（財務報告書）專用下載 skill：從 TWSE 電子書（MOPS 財報檔的官方存放處）取清單 → 選最新 2 份年報 + 1 份季報 → 比對公司資料夾既有檔（自動認得舊檔名）→ 下載（本機直連／Apify）或依 script 指示走 MCP（雲端 IP 被封鎖時）→ 用 Convert2md 轉 Markdown → verify 驗證。輸入股票代號（如 6279、2881、6781）。每次爬蟲的成敗與新發現都要寫回經驗庫（learned.json、references/sources.md），下次自動套用；發現 skill 有錯依 §9 自我修正。collectStk 的台股財報一律呼叫本 skill。
---
# mops — 台股年報／季報下載 → Markdown

本 Skill 從 TWSE 電子書下載台股的股東會年報與財務報告書 PDF，轉成 Markdown 存進公司資料夾。collectStk 的台股財報（collectStk §7.7）一律呼叫本 Skill。

- **輸入**：股票代號（如 `6279`），也可用簡稱或英文簡稱。
- **產出**：公司資料夾內的 `.md`（命名見 §3）、執行報告 `Log/mops_Summary_{YYYYMMDD}.md`、錯誤報告 `Log/mops_error.md`（§6）。
- **流程**：代號 → OpenAPI 查公司 → TWSE 電子書清單（`t57sb01`）→ 選 2 份年報 + 1 份季報 → 既有檔略過 → 下載／MCP 落地 → `Convert2md` → `verify` → 回報 → §7 寫回經驗 → §9。
- **腳本**：`.claude/skills/mops/scripts/mops.py`（只用 Python 標準函式庫，Windows／macOS／Linux／雲端都能跑）；路徑成敗統計 `learned.json`；站點知識 `references/sources.md`。`.agents/skills/mops/` 是給 Gemini、Codex 的鏡像，內容必須與 `.claude` 版完全相同（`selftest` 會檢查）。下文 `M` = `python .claude/skills/mops/scripts/mops.py`（macOS／Linux 用 `python3`；Gemini、Codex 用 `.agents/...`）。

## 0. 背景：為什麼這樣設計

- MOPS 財報 PDF 實際放在 TWSE 電子書 `doc.twse.com.tw`；MOPS 網頁本身是 JS 表單，所以財報檔一律走 TWSE 電子書，不在 MOPS 網頁上耗時。
- TWSE／MOPS 依來源 IP 封鎖：雲端容器（海外 IP）一律拿到 947 bytes「FOR SECURITY REASONS」頁；台灣本機 IP 可直連。腳本會自己偵測環境（`blocked_ip`／`open_ip`），能做的自己做，做不到就印出 MCP 步驟並以結束碼 4 交還給 AI。
- 每條路徑的成敗都記在 `learned.json`，腳本依經驗自動排序路徑（連敗 ≥ 2 次的往後排）；你依 §7 補記腳本看不到的經驗，讓下次更快。

## 1. 執行流程（依序執行）

1. **自檢**：`M selftest --offline`（約 1 秒）。如果有 FAIL，就先依 §9 修好再繼續。
2. **讀經驗**：`M lessons --code {代號}`，看這家公司與各路徑的過往經驗；如果有公司專屬經驗（IR 網址、上架時差），就照著用。
3. **取清單**：`M plan --code {代號}`。如果結束碼 0，就到步驟 5；如果結束碼 4（`NEED_MCP=list`），就做步驟 4。
4. **MCP 取清單**：對腳本印出的網址跑 `firecrawl_scrape`（§4.1；標「選抓」的那頁只在年報不足 2 份時才抓），每頁存一個檔 → `M plan --code {代號} --html <檔1> <檔2> …`。如果解析失敗，就換 §4 下一條路徑，並加 `--route` 註明用哪條。
5. **看計畫**：plan 輸出每份是「已有」還是「待下載」。如果全部已有，就跳到步驟 9。缺口（年報不足、興櫃無 Q1/Q3、英文版未出）照抄進報告。
6. **下載**：`M download --code {代號}`。如果結束碼 0，就到步驟 8；如果結束碼 4（`NEED_MCP=pdf`），就做步驟 7。
7. **MCP 取 PDF**：照腳本印出的 ①②③ 逐份做（§4.2），最後 `M ingest …` 落地。如果某路徑失敗，就 `M learn --route … --fail --note "…"` → 換下一條（§4.3）。
8. **轉檔**：如果印出 `CONVERT2MD_SCOPE=...`（有新 PDF），就執行 `Convert2md` skill，`<SCOPE>` 填該公司資料夾的絕對路徑；否則（沒有新檔，或用 `pdf.apify_markdown_mcp` 直接拿到 `.md`）跳過本步驟。Convert2md 成功後會刪掉來源 PDF、只留 `.md`，所以下次 `plan` 看到 `.md` 就判定已有。
9. **驗證**：`M verify --code {代號}`。如果有 ❌：CID 亂碼 → 依 §4.3 改抓英文版（`M plan --code {代號} --lang en`）；公司名對不上 → 刪檔重抓。
10. **回報**：讀執行報告，寫明找到哪些期別、原始檔名、上傳日、略過／下載／缺口與推測原因（未上傳、興櫃無 Q1/Q3 等）。
11. **經驗回寫與自我修正**：每次都依 §7、§9 做。
12. **提交**：`git add` 公司資料夾的新 `.md`、`Log/mops_*`、`.claude/skills/mops/` 與 `.agents/skills/mops/`（`learned.json` 每次執行都會更新）→ commit → push。被 collectStk 呼叫時，由 collectStk 統一 push。

### 1.1 不可違反規則

- Apify token 必須放在環境變數、`.env` 或 network secret（§4 路徑表），不可寫進任何會 commit 的檔案；錯誤報告也不含 token。
- 被 IP 封鎖時改走 MCP 路徑，不可嘗試繞過封鎖（`references/sources.md` §S1）。財報檔只能是 TWSE 電子書或官網 IR 的原始 PDF；MoneyDJ 轉載或搜尋摘要不可存成財報檔（§4.3）。
- 既有檔不覆蓋：檔名對上但不合格時，新檔加 `_MOPS` 並存（§3.2）。
- 修錯時必須修根因，不可刪掉或放寬 `selftest` 檢查來求綠燈；只編輯 `.claude/skills/mops/`，改完同步到 `.agents/skills/mops/`（§9.2 步驟 4）。

## 2. 指令參考

| 子指令 | 用途 | 範例 |
| :--- | :--- | :--- |
| `selftest` | 自我檢查（解析、命名、既有檔判定、SKILL.md↔CLI、鏡像、learned.json）；不加 `--offline` 另測 OpenAPI 與直連 | `mops.py selftest` |
| `lookup` | 用代號／簡稱／英文簡稱找公司（上市、上櫃、興櫃），印出市場別、已發行股數（每股化用）、官網 | `mops.py lookup 胡連` |
| `plan` | 取清單、選檔、比對既有檔、存計畫（`~/.cache/mops/plan_{代號}.json`） | `mops.py plan --code 6279` |
| `download` | 依計畫下載；做不到就印 MCP 步驟，結束碼 4 | `mops.py download --code 6279` |
| `ingest` | 把 MCP 拿到的檔（Apify 結果 JSON 的 raw／markdown、PDF、MD）用正確檔名落地 | `mops.py ingest --code 6279 --file 202603_6279_AI1.pdf --from <檔>` |
| `verify` | Convert2md 後驗證 `.md`（≥10KB、CID < 50、前 3 萬字有公司名／代號、季報期別字樣）；本次 mops 落地的檔自動在檔頭補「來源」註解（原始 PDF 網址、清單大小、上傳日、路徑） | `mops.py verify --code 6279` |
| `learn` | 記錄路徑成敗或公司經驗 | `mops.py learn --route pdf.apify_raw_mcp --ok` |
| `lessons` | 顯示經驗庫與建議路徑順序 | `mops.py lessons --code 6279` |

參數：
- `plan`：`--code`（代號或簡稱）、`--html F…`（MCP 清單檔，可多個；接受 HTML、Firecrawl／Apify 回傳 JSON、文字）、`--route`（搭配 `--html`，預設 `list.firecrawl_stealth`）、`--annual N`（預設 2）、`--quarter M`（預設 1）、`--lang zh|en`（預設 zh；英文版當備援）、`--out DIR`、`--env blocked_ip|open_ip`（強制環境）、`--name`（OpenAPI 查不到時的簡稱）。
- `download`：`--code`（預設上次 plan 的公司）、`--force`（已有也重抓）、`--try-direct`（被判定封鎖時仍試直連一次）、`--no-create`（資料夾不存在時報錯；預設自動建 `{代號}{簡稱}`）。
- `ingest`：`--code`（預設上次 plan 的公司）、`--file`（清單原始檔名，會核對位元組數）或 `--target`（自訂檔名，如官網 IR 下載的 `6279_Quarter_2026Q3`）、`--from`（來源檔）、`--route`（預設依內容推定：Apify raw → `pdf.apify_raw_mcp`、markdown → `pdf.apify_markdown_mcp`、`--target` → `pdf.company_ir`）、`--link`（PDF 原始網址，同時記一筆 `--link-route` 成功，預設 `link.firecrawl_stealth`）、`--force`。
- `learn`：`--route <階段.做法> [--ok|--fail] [--note "…"] [--env]`（`--env` 預設 `blocked_ip`；只給 `--note` = 只更新做法說明、不計數。`plan --html`、`ingest`、`download` 已自動計數，成功時不要再用 `--ok` 重複計）；`--code {代號} --note "…" [--ir URL]`（名稱、市場自動從 OpenAPI 補上）。
- `verify`：`--code`（預設上次 plan 的公司）。`lessons`：`--code` 只顯示這家公司的經驗（不填 = 列出全部公司；路徑統計一律全部列出）。

結束碼：`0` 成功、`1` 一般錯誤（寫 `Log/mops_error.md`）、`3` 腳本 bug（`SCRIPT_BUG`）、`4` 需要 AI 走 MCP（看最後一行 `NEED_MCP=list|pdf`）。

## 3. 命名與既有檔判定

### 3.1 檔名（沿用 collectStk §7.1）

| 文件 | 檔名 | 例 |
| :--- | :--- | :--- |
| 股東會年報（F04／FE4／FE6） | `{代號}_AnnualReport_{FY}` | `6279_AnnualReport_2025` |
| 季報（AI1 等，`{yyyy}0{N}`） | `{代號}_Quarter_{FY}Q{N}`；年度財報 = `Q4` | `6279_Quarter_2026Q3` |
| 興櫃半年報（`{yyyy}02`） | `{代號}_Quarter_{FY}H1` | `2245_Quarter_2026H1` |
| 目標檔名被「不合格檔」佔用 | 加 `_MOPS`（兩份並存不覆蓋） | `1264_Quarter_2026Q3_MOPS.pdf` |

- `{FY}` = 西元資料年度（清單檔名前 4 碼），不是上傳日。KY 公司代號用數字代號（AES-KY = `6781`）。
- 年報選法：股東會清單裡最新 2 個資料年度；中文 F04 優先，英文 FE4／FE6 列為備援（`--lang en` 反過來）。季報選法：財報清單最新 1 個期別；合併（AI1）> 個體（AI3）> 個別（AI2）。

### 3.2 已涵蓋就略過（不重複下載）

同資料夾有下列任一檔（`.pdf` ≥ 10KB，或 `.md` ≥ 30KB 且檔頭像完整財報／年報）即視為已有：
- 新命名、`_MOPS`；舊命名 `{代號}_annual_{FY}`、`{代號}_{FY}_annual_report`、`{代號}_quarter_…`、`{代號}_QuarterlyReport_…`、`{代號}_{FY}Q{N}_quarterly_report`；Q2 也認 `H1`、`{代號}_interim_{FY}`。
- TWSE 原檔名（可帶下載時間戳與前綴）：`{FY}_{代號}_{日期}F04/FE4/FE6[_yyyyMMdd_HHmmss]`、`2022年報2022_2245_…F04_…`、`{yyyy}0{N}_{代號}_AI1/AI3/AIA…[_yyyyMMdd_HHmmss]`。
- 檔名對上但太小或檔頭不像財報（例如 MoneyDJ 損益表轉載、新聞摘要）→ 不算已有，新檔存 `_MOPS`。

## 4. 路徑（route）與 MCP 操作

路徑名 = `<階段>.<做法>`，階段：`list` 取清單、`link` 取 step=9 下載連結、`pdf` 取 PDF 本體。腳本能自己跑的只有 `direct` 與 `apify_rest`（需 `APIFY_TOKEN`）；其餘由 AI 用 MCP 執行。實際順序以 `M lessons` 的建議為準（經驗會調整）。

| 路徑 | 誰做 | 做法 |
| :--- | :--- | :--- |
| `list.direct` / `link.direct` / `pdf.direct` | 腳本 | 台灣 IP 直連（`open_ip`）；雲端一定被封鎖 |
| `list.apify_rest` / `link.apify_rest` / `pdf.apify_rest` | 腳本 | 有 Apify token 時腳本自己呼叫 `apify/web-fetch`（REST，raw／html）。token：環境變數 `APIFY_TOKEN`、`.claude/skills/mops/.env`（`APIFY_TOKEN=…`，已被 .gitignore 排除），或雲端 network secret（host `api.apify.com`）+ 環境變數 `MOPS_APIFY_PROXY_AUTH=1` [未驗證：2026-11 尚未設 token] |
| `list.firecrawl_stealth` | AI | §4.1 |
| `list.apify_webfetch_mcp` | AI | `apify--web-fetch`（GET `/`，query `url`、`formats: ["html"]`）；Big5 中文可能亂碼，但檔名／大小／日期可解析 → `plan --html … --route list.apify_webfetch_mcp` |
| `link.firecrawl_stealth` | AI | `firecrawl_scrape` step=9 網址（`proxy: "stealth"`、`formats: ["html"]`、`maxAge: 0`） |
| `link.apify_webfetch_mcp` | AI | `apify--web-fetch` step=9 網址，`formats: ["links"]` |
| `pdf.apify_raw_mcp` | AI | §4.2（雲端首選，2026-11 實測位元組數與清單完全相同） |
| `pdf.apify_markdown_mcp` | AI | 同 §4.2 但 `formats: ["markdown"]`、`get-dataset-items` 的 `fields: "markdown"`；得到的是全文 Markdown → `ingest` 直接存 `.md`（不經 Convert2md）。actor 抓檔上限約 120 秒，大檔易逾時 |
| `pdf.company_ir` | AI | 官網 IR（`references/sources.md` §S4、`M lessons` 的 IR 網址）；`curl` 下載後 `M ingest --code {代號} --target {目標檔名} --from <pdf>` |

### 4.1 MCP 取清單（`NEED_MCP=list`）

1. 對 plan 印出的網址（A 今年、A 去年、F 今年、F 去年；F 前年標「選抓」）呼叫 `firecrawl_scrape`：`formats: ["html"]`、`proxy: "stealth"`、`maxAge: 0`、`onlyMainContent: false`。同一則回應可平行送出。
2. 每頁存一個檔：工具結果被自動存成檔案時直接用那個路徑；否則把回傳的 `html` 用 Write 寫到 `<SCRATCH>/mops_{代號}_{A115|F114…}.html`。只有表頭沒資料列的頁（該年度沒申報）也照樣傳入，不影響。
3. `M plan --code {代號} --html <所有檔>`。

### 4.2 MCP 取 PDF（`NEED_MCP=pdf`，每份照做）

1. **連結**：`firecrawl_scrape` 腳本印出的 step=9 網址（stealth、html）→ 取 `https://doc.twse.com.tw/pdf/…_{yyyyMMdd_HHmmss}.pdf`。連結有時效，拿到就馬上做第 2 步。
2. **PDF**：Apify `call-actor`：`actor: "apify/web-fetch"`、`input: {"url": "<連結>", "formats": ["raw"]}`、`waitSecs: 45`、`callOptions: {"timeout": 300}`；未完成就 `get-actor-run`（`waitSecs: 45`）等到 `SUCCEEDED`（1.6 MB 約 80～95 秒）。actor 抓檔上限 120 秒、input 沒有逾時參數：`FAILED`「Timed out after 120s」→ `M learn --route pdf.apify_raw_mcp --fail --note "…"`，用同一個連結再跑一次（算第 2 次；1264 Q3 第 2 次 79 秒成功）。
3. **取回**：`get-dataset-items`（`datasetId`、`fields: "raw,fetch.contentLengthBytes"`、`limit: 1`）。
   - 結果是 base64，通常超過上限而被自動存成檔案（訊息會給路徑）→ 直接用那個路徑，不要讀進對話，因為整段 base64 會塞爆對話。
   - 如果你的環境不會自動存檔：先用 `curl` 下載 `call-actor`／`get-actor-run` 回傳的 `output.dataset` 簽名網址（4417 Q3 1.77 MB JSON 直接落地、`ingest` 位元組相符 [2026-12]）：
     ```bash
     curl -sS -m 60 -o <SCRATCH>/apify_{代號}.json "<簽名網址>&fields=raw,fetch.contentLengthBytes&limit=1"
     ```
   - 還是不行 → 改走 `pdf.apify_markdown_mcp` 或 `pdf.company_ir`。
4. **落地**：`M ingest --code {代號} --file {清單原始檔名} --from <第 3 步檔案路徑> --link <第 1 步連結>`。腳本會解 base64、核對位元組數＝清單大小、存成正確檔名、記錄路徑成功。全部落地後回到 §1 步驟 8（Convert2md）。

### 4.3 失敗處理（固定上限，避免卡死）

- 每條路徑最多 2 次（失敗重試 1 次），之後 `M learn --route {路徑} --fail --note "{錯誤原文}"`，換下一條。純網路錯誤（逾時、`Connection reset`）不重試，直接換下一條。
- 中文 PDF 轉檔 CID 亂碼（Convert2md 已刪 `.md`、保留 PDF）→ 刪該 PDF，`M plan --code {代號} --lang en` 改抓英文版；英文版還沒上傳 → 官網 IR。
- 所有路徑失敗：報告寫明檔名、清單大小、上傳日、已試路徑與錯誤，下次再補；MoneyDJ 轉載或搜尋摘要不可冒充財報檔（`references/sources.md` §S3）。

## 5. 台股申報制度須知

- 法定期限（證交法 §36）：年度財報 3 月底前；第 1／2／3 季財報各季結束後 45 天內（5/15、8/14、11/14 前後）。董事會通過到 TWSE 上傳可能隔 1 天～1 週以上；「是否已公告」用鉅亨重訊確認（`references/sources.md` §S3）。
- 股東會年報：股東常會前上傳，多數公司 5～6 月；所以 1～5 月時「最新 2 份年報」通常是前年與大前年度，最新年度財務數字看 `Q4`（年度財報）。
- 興櫃：只有半年報（H1）與年度財報，沒有 Q1／Q3；轉上櫃後才開始有季報（OpenAPI `DateOfListing` 可確認，如 2249 於 2026-10-22 轉上櫃）。
- 英文版：通常晚中文 1～1.5 個月；`plan` 會依經驗庫的 `en_lag_days` 提醒。TWSE PDF 多有加密（copy:no），`convert_pdf_to_markdown` 仍可正常轉檔（6279 Q3 實測 0 CID）。

## 6. 錯誤報告 `Log/mops_error.md` 與執行報告

腳本自動寫入所有錯誤（最新在最上面、保留 50 筆、不含 token）。被 IP 封鎖不是錯誤，只寫進執行報告 `Log/mops_Summary_{YYYYMMDD}.md`（plan／download／ingest／verify 的紀錄，同日 append）與經驗庫。依種類處理：

| 種類 | 意義 | 要做的事 |
| :--- | :--- | :--- |
| `NETWORK`／`APIFY_ERROR`／`APIFY_AUTH`／`SIZE_MISMATCH` | 連線失敗／Apify 回錯誤／Apify 拒絕 token／落地檔大小與清單不同 | 依 §4.3 重試或換下一條路徑，並 `M learn --route … --fail`；`APIFY_AUTH` 的 token 由使用者處理（§4 路徑表），本次改走 AI 執行的 MCP 路徑 |
| `NOT_FOUND`／`AMBIGUOUS`／`NO_PLAN`／`BAD_ARGS` | 公司或資料夾找不到／對到多家／沒先跑 `plan`／參數組合錯 | 照錯誤訊息處理：`lookup` 確認代號、`--out` 指定資料夾、先跑 `plan`、修正參數 |
| `PARSE_ERROR`／`LEARNED_CORRUPT`／`SCRIPT_BUG`（結束碼 3）／`SELFTEST_FAIL` | 清單解析不到檔案／`learned.json` 壞掉／腳本有錯／selftest 失敗 | 依 §9 自我修正 |

## 7. 寫回經驗（每次執行完都要做，讓下次直接用、不重踩坑）

### 7.1 自動記錄（腳本已做，不用手動）
- `plan`／`download`／`ingest` 自動記錄各路徑成敗到 `learned.json` 的 `routes.{環境}`；`plan` 自動更新公司的 `en_lag_days`（中英文全部期別）與 `en_lag_days_fin`（只算財報，季報「英文版尚未上傳」提醒只用這個）。

### 7.2 AI 手動記錄（腳本看不到的事）
1. **MCP 失敗**：每次 MCP 路徑失敗都要 `M learn --route {路徑} --fail --note "{錯誤原文／HTTP 狀態／秒數}"`（成功會由 `plan --html`、`ingest` 自動計數；想補充做法說明用 `M learn --route {路徑} --note "…"`，不加 `--ok`）。
2. **新路徑**：用了表上沒有的做法且成功（例如新 actor、新參數）→ `M learn --route pdf.{新名稱} --ok --note "{完整做法}"`，新路徑會自動加入排序；同時在 §4 路徑表補一列。
3. **公司專屬**：官網 IR 網址、上架時差、特殊檔名（只有個體財報、KY 英文年報）、轉上市櫃 → `M learn --code {代號} --note "…" [--ir URL]`。
4. **站點行為改變**（新封鎖、改版、參數失效）→ 改 `references/sources.md` 對應那一列並更新 `[yyyy-mm]`。
5. 跑 `M lessons --code {代號}` 確認記錄正確。

### 7.3 寫法規則
1. **放對位置**：統計 → `learned.json`（只用 `learn` 指令寫，不手改）；站點行為 → `references/sources.md` §S1～S3（一站一列）；官網 IR → §S4；流程與路徑 → 本檔 §1、§4；制度 → §5。
2. **合併不追加、刪除無用資料**：同一站點已有一列就改寫那一列，不新增「補充」列；失效做法、改版前網址、一次性除錯流水帳（某天幾秒幾 KB）→ 刪除，只留結論與一個代表性實例。
3. **有證據才寫**：推測不寫進 skill；無法驗證就標 `[未驗證]`。

## 8. 與其他 skill 的關係

- **collectStk**：台股財報（Phase 2）一律呼叫本 skill（collectStk §7.7）；輿情、重訊仍歸 collectStk（鉅亨、MoneyDJ 等在 collectStk 的 `references/sites_tw.md`）。
- **Convert2md**：只轉 PDF → `.md`；`<SCOPE>` 一定要填公司資料夾，`save_path` 填完整 `.md` 檔案路徑。

## 9. 執行後經驗回寫與自我修正（每次執行完都要做）

### 9.1 經驗回寫

依 §7 做（路徑成敗、公司專屬經驗、站點行為）。沒有新發現 → 在回報寫「本次無新經驗」。

### 9.2 自我修正

觸發條件（任一成立就要修）：`Log/mops_error.md` 本次新增 `SCRIPT_BUG`、`SELFTEST_FAIL`、`PARSE_ERROR` 或 `LEARNED_CORRUPT`；`selftest` 有 FAIL；實際行為與本文件不符（清單格式改了、檔名代碼新出現、既有檔沒認出而重複下載、期別或命名算錯、MCP 參數失效、Convert2md 介面變了）；使用者指出錯誤。修正流程：

1. 找出根因，直接改 `scripts/mops.py` 和／或 `SKILL.md`、`references/sources.md`；問題出在 `Convert2md` 時，改 `.claude/skills/Convert2md/`，步驟 4 一併同步到 `.agents/skills/Convert2md/`。
2. 在 `selftest` 補一個案例，鎖住新發現的行為（新檔名代碼、新舊檔名格式）。
3. 跑 `M selftest`（線上）→ 預期全部 PASS。
4. 同步鏡像：執行 collectStk 的 `selfcheck.py` 修正模式（`python .claude/skills/collectStk/scripts/selfcheck.py --fix`，見 collectStk §10.2 第 1 步；會把 `.claude/skills/mops/` 整個複製到 `.agents/skills/mops/`，`.env` 除外），再跑一次 `M selftest --offline` 確認鏡像一致。`.claude/skills/mops/` 是唯一編輯來源；`learned.json` 由腳本兩邊同時寫。
5. 在 §10 變更紀錄加一行：日期、問題、修法。
6. 重跑剛才失敗的步驟確認修好；commit 訊息以 `fix(mops):`（純經驗更新用 `docs(mops):`）開頭並 push（被 collectStk 呼叫時由 collectStk 統一 push）。
7. 如果修不好（例：TWSE 端故障、需要使用者的 token），就停止修改，回報使用者，並在 `Log/mops_error.md` 留紀錄。

## 10. 變更紀錄

- 2026-12-17：季報「英文版尚未上傳（通常晚約 N 天）」用的是年報＋財報混算的 `en_lag_days`，1521 年報 F04/FE4 同日上傳 → 誤報 0 天；實際財報英文版晚 65 天（2025Q4 AI1 03-16、AIA 05-20）→ `en_lag_days()` 加 `kind` 參數，`plan` 另記 `en_lag_days_fin`，提醒只用財報時差；selftest 補「英文版時差分財報／年報」。驗證：1521 plan 重跑顯示 65 天。
- 2026-12-14：雲端容器 UTC 使 `mops_Summary_{yyyyMMdd}`、verify 標頭、`learned.json` 日期比台北晚一天（6121／6781 台北 12-14 04:00 執行卻寫 20261213）→ `mops.py` 開頭設 `TZ=Asia/Taipei` + `time.tzset()`（Windows 無 tzset 則沿用本機時區，本機即台北）。
- 2026-12-11：金控（2881）的 `mtype=A` 清單頁只回子公司選單、0 個財報列 → `list_urls()` 的財報網址加 `check2858=Y`（表單隱藏欄位；6279 實測一般公司結果不變），`references/sources.md` §S1 清單列同步更新，selftest 補案例。
- 2026-12-10：§4.2 第 3 步補「curl 下載 Apify `output.dataset` 簽名網址」取回 PDF base64 的做法（4417 Q3 實測：get-dataset-items 單頁上限 262 KB，簽名網址 curl 直接得 1.77 MB JSON，`ingest` 1,328,920 bytes 與清單相同）。
- 2026-11-26 v1.0.0：新建。從 collectStk 搬入 MOPS／TWSE 電子書／法說簡報／台股官網 IR 知識（collectStk `sites_tw.md` §4.2 三列與 §7.3-TW）；經驗庫 `learned.json`：路徑成敗自動排序、公司專屬經驗、英文版時差。
  - 實測：雲端 IP 對 doc.twse、mops、mopsov、isin 一律 947 bytes 封鎖；TWSE／TPEx OpenAPI 可直連。新路徑 `pdf.apify_raw_mcp`：Apify raw → 結果自動存檔 → `ingest` 解 base64，6279 Q3 1,586,330 bytes 與清單相同、56 頁、Convert2md 0 CID（取代舊的「PDF 無法落地到容器」限制）。
  - 首次實跑 1264 德麥 Q3（雲端）：清單 4 頁 Firecrawl 全成功；Apify raw 第 1 次 120 秒逾時、同連結第 2 次 79 秒成功 → `ingest` 1,558,406 bytes 與清單相同 → Convert2md 0 CID → verify 3/3。依此修正：自動記錄改寫 `last_msg` 不再覆蓋人工 `note`；`learn` 可只寫說明不重複計數；F 前年清單改為選抓；verify 只替本次落地的檔補來源標頭（既有檔不可冒標來源）；MCP 指示的連結編號筆誤。
