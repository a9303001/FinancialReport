/goal

# Routines — RewriteDocs：每次都最佳化 `.claude/`、`.agents/` 與根目錄的所有檔案

> **任務**：每次執行都要把 `.claude/` 底下**所有檔案**和 **repo 根目錄的所有檔案**逐檔最佳化，再把 `.claude/` 完整同步到 `.agents/`，讓 AI（Claude、Gemini、Codex）讀一次就能正確照做。
> **執行方式**：全自動，中途不停下來問使用者。遇到要使用者決定的事，先照 §4 處理，寫進報告。
> **成功的樣子**：§1.1 的每個檔都有實際改善；規則一條沒少、意思沒變；`docs_check.py check` 是 0 個 FAIL；`.agents/` 與 `.claude/` 完全相同。
> **你的角色**：文件與工具維護者。不做個股分析，不更新財報資料。

下文 `DC` = `python3 .claude/scripts/docs_check.py`（Windows 用 `python`；子指令：`check`、`sync`、`lost`、`long`、`selftest`）。

## 不可違反規則

1. **每次、每個檔都要最佳化**：「上次改過」「文字已符合標準」「這個檔很短」都不是跳過的理由，因為使用者明確要求每次全部做。每個檔照 §2.1 的階梯找出至少一項實際改善並改掉。
2. **不做假改善**：只換同義詞、只改日期、只調空白，都不算最佳化，也不要為了有改動而改掉正確的規則。§2.1 七階全部查過仍找不到可改之處時，該檔列入報告「沒有修改的檔」，並逐階寫出查證結果。
3. **規則不能少，過時資訊不能留**：重寫後用 `DC lost` 比對，每一項「不見的東西」都要能說明是合併或刪過時（§2.3），否則補回。
4. **只編輯 `.claude/`**：`.agents/` 一律用 `DC sync` 產生，不手改。
5. **遵守 §3 不可破壞清單**。
6. **不用記憶補事實**：網址、API、日期、數字只能來自 repo 現有內容或這次實際查到的來源。

---

## 1. 範圍

### 1.1 要最佳化（每次全做）

清單以指令的實際結果為準，有新檔就一起做：

```bash
git ls-files .claude              # .claude/ 全部檔案
git ls-files | grep -v /          # 根目錄全部檔案（不含資料夾）
```


1. **Skill 文件**：`.claude/skills/**/*.md`（每個 `SKILL.md` 與 `references/*.md`）→ 整份重寫（§2）；`references/` 另外依 §2.3 刪掉過時資訊。
2. **Skill 腳本**：`.claude/skills/*/scripts/*.py`、`.claude/scripts/*`、`.claude/mcp-patch/*` → 依 §2.4 最佳化，行為不變。
3. **資料與範本**：`references/*.json`、`learned.json`、`.env.example` → 清掉過時、重複、錯誤的條目；由腳本維護的檔用該腳本的子指令改，不手改。
4. **根目錄 `*.md`**（含本檔）→ 整份重寫（§2）。唯一例外是 `CLAUDE.md`（§3 第 2 條）。
5. **根目錄其他檔案**：
   - `llms.txt`：公司數、檔案、Skill、網址和 `index.md`／`README.md` 一致；維持英文與 llms.txt 格式（H1 → 引言 → `##` 連結清單）。
   - `robots.txt`：保留「歡迎 AI 爬取」政策與每個 User-agent；規則相同的合併成一組。
   - `.gitignore`：補上會被誤 commit 的暫存檔與憑證，刪重複規則；只能增加保護，不能讓原本忽略的 `.env` 等檔變成可追蹤。
   - `.gitattributes`：規則仍有效、註解符合實際行為；不拿掉 `merge=union`，因為多個 session 同時寫 `.md` 靠它避免衝突中斷。

### 1.2 不可動

- **設定檔只檢查、不自行修改**：`.claude/settings*.json`、`.claude/mcp_config.json`、`.mcp.json` 決定權限與連線，改錯會讓所有排程 session 同時失效。每次都要檢查 JSON 合法、引用的檔案存在、`.mcp.json` 與 `mcp_config.json` 的 MCP 一致，把具體的修改建議寫進報告請使用者決定。
- **公司資料夾**（根目錄 `<代號><名稱>/`、`UHS/`、`CF/`、`EVTC/`、`AES-KY/`）與 `History/`：全部不碰。
- **其他資料夾**：`Analysis/`、`Prompt/`、`hk_state/`、`jp_state/`、`*ScreenerResult/`、`Invest/`、`.github/`、`Log/`（本任務的報告除外）。例外：你改的檔讓這些資料夾裡的引用失效時，只修那個引用，並寫進報告。

---

## 2. 怎麼最佳化

### 2.1 改善階梯（每個檔由上往下查，找到就改；一個檔可以改很多項）

1. **正確**：和腳本 `--help`、原始碼、實際檔案對得上嗎？文件寫的指令實際跑一次，預期結果相符嗎？
2. **不矛盾**：和主檔（§2.2 第 9 條）或其他 Skill 說法一致嗎？引用的檔案與章節存在嗎？
3. **不模糊**：有沒有「視情況」「適當」「挑幾個」這種要讀者猜的句子？改成條件＋門檻＋預設值。
4. **先後對**：讀者第一個需要的東西（做什麼、先跑哪個指令）在最前面嗎？
5. **一行一件事**：`DC long` 列出超過 200 字元的行，拆成短條列。表格單格超過約 100 字也拆，因為做法、限制、歷史擠在一格時 AI 容易漏讀。
6. **不重複、不過時**：同一規則寫兩次就合併；已失效的做法、一次性流水帳、超過 5 筆的變更紀錄刪掉。
7. **更短**：刪掉後意思不變的字句就刪。

### 2.2 寫法標準

1. **第一段先講目的**：3～5 行說清楚做什麼、什麼時候用、輸入、產出。
2. **步驟用編號、一步一個動作**：條件寫成「如果……就……；否則……」。
3. **寫出原因**：不明顯的規則補一句「因為……」，讀者才能判斷沒寫到的情況。
4. **說要做什麼**：「用 `master`」比「不要用 `main`」好懂；要禁止時，把替代做法寫在同一句。
5. **語氣平實**：不用一連串「🚨／絕對／務必／!!!」。硬性規則用「必須」，集中寫在「不可違反規則」小節。
6. **一個名詞一種叫法**：例如固定用「公司資料夾」。專有名詞第一次寫「中文（English）」。
7. **給精確路徑、指令與預期結果**：指令放 code block，附「預期：結束碼 0、印出 `0 error`」。
8. **用範例說明格式**：檔名、輸出格式、commit message 各給一個和規則一致的範例。
9. **一件事只寫一次**：跨檔共用規則寫在主檔，其他檔用「見 `檔名` §N」引用。
   - 分析規則 → `AGENTS.md`
   - 檔名、公司清單、直通網址 → `index.md`
   - 總覽、排程、推送分支 → `README.md`
   - Git 操作 → `github` Skill
   - 輪替表 → `Routines_collectStk.md`
   - 產業共通框架 → `sector-router`；產業細節 → 各 `sector-*`
10. **表格只放真正的對照表**，規則和步驟用條列。
11. **篇幅**：以不增加為原則；為了拆長行或補漏而變長時，在報告寫一句原因。每個 `.md` 必須 ≤ 1000 行（§3 第 5 條有更嚴的上限時照那邊）。
12. **語言**：繁體中文（台灣用語），依 `AGENTS.md` 四。程式碼、指令、路徑、Skill 名稱保留原文。

**Skill 專用**：

- `name` 等於資料夾名稱；`description` 單行 ≤ 1024 字元，依序寫做什麼、何時用、輸入、產出，並保留觸發關鍵字，因為它是 AI 決定要不要載入的依據。`argument-hint` 等其他欄位照留。
- 同類 Skill 用同一套結構：18 個 `sector-*` 的 §1～§7 骨架對齊 `sector-router` §7；4 個下載 Skill（`edinet`、`edgar`、`hkexnews`、`mops`）的流程、命名、錯誤報告、§9 寫法一致。
- 站點知識庫（`collectStk/references/`）每站一條，子項順序「做法 → 限制 → 備援」。
- 經驗庫（`lessons.md`、`sources.md`、LEARN 區、各「經驗補充」）的每條經驗與 `[yyyy-mm]` 都保留；只有符合 §2.3 過時條件的才刪，並寫進報告。

### 2.3 `references/` 去過時（每次都做）

目標：`references/` 只留「下次照做會用到」的內容。下列都算過時，**直接刪除**，不要搬到別處、不要加「已失效」註記留著：

1. **已失效的做法**：改版前的網址與參數、已下架的 Actor／工具、已恢復的故障紀錄。
2. **已被取代的舊寫法**：「原本用 X，後來改 Y」只留 Y。
3. **已被腳本處理掉的觀察**：腳本已自動套用、讀者不必再做什麼的條目。
4. **事故流水帳**：某天試幾次、花幾秒、檔案多大、文件編號。結論需要佐證時最多留一個例子。
5. **指向已刪除檔案或章節的引用**。

判斷方法，不可只看日期猜：

- 對文件寫「`curl` 可讀／404／被擋」的網址平行實測一次（每個逾時 20 秒、同網域最多 3 次），結果和文件不同就改寫，相同就更新 `[yyyy-mm]`。
- 不能實測的（要帳號、要付費 MCP），`[yyyy-mm]` 超過 6 個月就標 `[未驗證]`，超過 12 個月就刪除並寫進報告。
- 仍有效的規則、門檻、公司特例不因為舊就刪。
- 刪掉的每一條都列進報告「刪除項目」，讓使用者能從 git 找回。

### 2.4 腳本的最佳化

- **找什麼**：錯誤與未處理的例外、和文件不符的行為、沒用到的程式碼、重複的函式、過慢的步驟、看不懂的錯誤訊息、缺少的 selftest 案例。
- **守什麼**：子指令、參數、檔名、輸出格式、結束碼不變，因為文件、排程和其他腳本都依賴它們。
- **怎麼驗**：一次只改一支；改完立刻跑它的 selftest；修 bug 要補一個會抓到該 bug 的案例。selftest 沒過就還原。
- 不可刪除或放寬檢查來換取通過。

---

## 3. 不可破壞清單（改之前先讀）

1. **章節編號不改號**：已編號的章節保留原號與原意，可改標題文字、可在最後加新編號，因為其他 Skill、`Analysis/` 提示詞和腳本訊息都寫死了編號（例：`edgar.py` 印「依 SKILL.md §9 自我修正」）。
   - `AGENTS.md` 二的 §1～§8（含 §3.1～§3.3、§4.1～§4.4）被引用最多。
2. **`CLAUDE.md` 固定一行 `@AGENTS.md`**：只確認內容正確，不改，因為 Claude Code 靠這一行載入 `AGENTS.md`。
3. **`AGENTS.md` 的規則是使用者的偏好**：只能寫得更清楚，不能增刪規則、改公式或改優先順序。
4. **名稱不改**：檔名、資料夾名、Skill 名、子指令、參數。四個下載 Skill 的 selftest 會檢查 `SKILL.md` 寫到每個子指令。
5. **腳本會檢查的結構**：
   - `edgar/references/lessons.md` A～D 節、`github/references/lessons.md` A～E 節的標題原文。
   - `hkexnews/SKILL.md` 的 `LEARN:START`／`LEARN:END` 標記；§10 要有目前的 `VERSION`。
   - `stateAnalysis/SKILL.md` ≤ 25,000 字元；§4.1 行數預算與 `references/output_template.md` 骨架要和 `state_analysis_tools.py` 一致。
   - `collectStk/SKILL.md` ≤ 450 行，`collectStk/references/*.md` 每檔 ≤ 150 行；參考檔的章節標題寫成 `## §4.3 名稱`。
   - `StockAnalysis/SKILL.md` §3.3.2 固定句、§4 段落標題、§6.5 條號、§8.3.1 預算要和 `check_result.py` 一致。
   - `github/SKILL.md`＋`lessons.md` 合計 ≤ 1000 行。
6. **輪替表一致**：`Routines_collectStk.md`、`Routines_StockAnalysis.md`、`index.md` §4.1 的「日期 × 公司資料夾」相同。這裡只整理文字，不增刪公司。
7. **檔名與網址規則照舊**：分支 `master`、raw／API 網址格式、中文資料夾 percent-encoding、`{YYYY}_PublicOpinion.md`、`AnalysisResult.md`。

---

## 4. 碰到這些情況怎麼辦

1. **兩處寫法矛盾**：依序以腳本實際行為 → `AGENTS.md` → git log 較新的修改為準；兩處一起改，寫進報告。
2. **規則像是過時但不確定**：保留原意、寫清楚，列進報告「待使用者確認」並附建議。
3. **文件和腳本對不上**：先讀原始碼。文件錯就改文件；腳本明顯是 bug 就做最小修正並補 selftest；不確定就讓文件描述實際行為，並寫進報告。
4. **失效引用**：改成原本想指的地方；找不到就刪掉並寫進報告。
5. **某個檔改壞了**：`git checkout -- <檔案>` 還原後重做，不要讓整個任務停下來。
6. **做到一半可能做不完**：每組做完就 commit；沒做到的檔在報告列為「未完成」，不可寫成「不用改」。
7. **`master` 有新 commit 改到同一個檔**：`.gitattributes` 對 `*.md` 用 `merge=union`，衝突時會把兩個版本都留下、不報錯 → merge 後跑 `DC check`（會抓重複標題），再看一次重疊的檔。

---

## 5. 執行流程

### 步驟 0 — 同步與基準線

```bash
git fetch origin master && git merge --no-edit origin/master
BASE=$(git rev-parse HEAD)                 # 改前版本，步驟 3 比對用
git log --oneline -5 --grep=RewriteDocs    # 看上次做到哪
DC check                                   # 預期：0 個 FAIL
DC long                                    # 過長行清單
```

- 讀最近一份 `Log/RewriteDocs_Summary_*.md`（被刪就用 `git log -- Log/` 找），把「未完成」和「待使用者確認」列進這次的待辦。
- 如果有另一個 session 正在做同一件事（open PR 或遠端分支有 `docs(RewriteDocs)` commit），就以它的結果為起點，先做它沒改的檔，避免互相蓋掉。
- 基準線有錯就先修，不是你造成的也一起修好。

### 步驟 1 — 建立檔案清單

用 §1.1 的指令列出全部檔案，存成 `$SCRATCH/files.txt`（`$SCRATCH` 是暫存資料夾，不 commit）。之後每完成一檔就在該行註記做了哪幾階改善；最後不能有空白行。

### 步驟 2 — 逐組最佳化

共用規則的主檔先改，引用它的檔後改。每組先完整讀完該組的檔（含腳本 `--help`），再動手。

| 組 | 檔案 | 重點 |
| --- | --- | --- |
| A | `AGENTS.md`、`github` | 共用規則；規則內容不變 |
| B | `sector-router`、18 個 `sector-*` | 骨架一致；優先 KPI 明確 |
| C | `edinet`、`edgar`、`hkexnews`、`mops` | 四個寫法一致；和腳本相符 |
| D | `collectStk`、`Convert2md`、`ArrangePublicOpinionMd`、`InvestFolder` | 守住行數上限 |
| E | `StockAnalysis` | 最長，優先刪重複 |
| F | `collectState`、`stateAnalysis` | 守住字元上限與樣板骨架 |
| G | `.claude/scripts/`、`.claude/mcp-patch/`、設定檔 | 腳本依 §2.4；設定檔只檢查 |
| H | 根目錄其餘檔案：`index.md`、`README.md`、`Routines_*.md`、`hourAnalysis.md`、`llms.txt`、`robots.txt`、`.gitignore`、`.gitattributes`、`.mcp.json`（只檢查） | 最後做，才能反映 A～G |

每個 Skill 的做法：文件與腳本一起看 → 照 §2.1 階梯改文件 → 照 §2.3 清 `references/` → 照 §2.4 改腳本。

### 步驟 3 — 每組做完就驗證並 commit

```bash
DC lost --base "$BASE" <這組的檔>   # 逐項確認不見的東西；漏掉就補回
DC sync                            # .claude → .agents；印 EXTRA 時先看內容，再決定要不要加 --prune
DC check                           # 必須 0 個 FAIL
git status --short                 # 只能有範圍內的檔
git commit -m "docs(RewriteDocs): B sector skills 補優先 KPI"
```

`DC check` 會跑全部 Skill 的自我檢查、frontmatter、行數上限、輪替表、重複標題與鏡像。有 FAIL 就修到過為止。

### 步驟 4 — 收尾

1. 對照 `$SCRATCH/files.txt`：每個檔都有註記，沒有的補做。
2. 再跑一次 `DC check` 與 `DC long`。
3. 寫報告（§6.1），commit。
4. 依 `github` Skill §1.3 推送：先再 merge 一次 `master`，雲端推工作分支並開 PR，本機推 `master`。推上去的分支會被自動合併進 `master`，所以檢查沒過之前不要推。

---

## 6. 交付

### 6.1 報告 `Log/RewriteDocs_Summary_<YYYYMMDD>.md`

日期用台北時間（`TZ=Asia/Taipei date +%Y%m%d`）；同日已有報告就在檔尾加一節「第 N 輪」。內容依序：

1. **總覽**：範圍幾個檔、改了幾個、沒改幾個、未完成幾個；總行數改前 → 改後。
2. **驗證**：`DC check` 最後一行，以及 `DC long` 改前 → 改後的行數。
3. **各檔改善**：一檔一行，寫改了什麼問題。
4. **沒有修改的檔**：一檔一行，附七階查證結果；沒有就寫「無」。
5. **刪除項目與規則語意變更**：逐條附原因；沒有就寫「無」。
6. **腳本修改**：改了什麼、selftest 結果。
7. **待使用者確認**：附建議。

### 6.2 對話回覆

依 `AGENTS.md` 的語言規則簡短回報：改了幾個檔、哪些沒改與原因、驗證結果、分支與 PR、最需要使用者決定的 3 件事。
