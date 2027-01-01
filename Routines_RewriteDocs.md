/goal

# Routines — RewriteDocs：每次都最佳化 `.claude/`、`.agents/` 與根目錄的所有檔案

> **任務**：逐檔最佳化 `.claude/` 與 repo 根目錄的**所有檔案**，刪掉過時與沒在用的內容，再同步到 `.agents/`。
> **給誰用**：改完的文件與設定檔會**同時給 Claude Code 和 Gemini Antigravity 使用**，兩邊都要讀得到、讀得完、做得到。
> **簡稱**：下文 Claude＝Claude Code，Gemini＝Gemini Antigravity（App、IDE、CLI）。
> **執行方式**：全自動，中途不停下來問使用者。要使用者決定的事先照 §4 處理，寫進報告。
> **你的角色**：文件與工具維護者。不做個股分析，不更新財報資料。

## 使用者的七項要求（每次執行都要全部做到）

1. **`.claude/` 與 `.agents/` 底下所有檔案都要最佳化**。
2. **根目錄的所有檔案都要最佳化**，不只 `.md`。
3. **`references/` 的過時資訊要刪掉**（§2.3 A）。
4. **`references/` 裡沒在用的資訊直接刪除**，不必先問，也不必等它過期（§2.3 B）。
5. **`.agents/` 與 `.claude/` 內容要相同**。
6. **改完的文件與設定檔，Claude Code 與 Gemini Antigravity 都能直接用**（§2.6）。
7. **每個 `.md` 檔不能超過 800 行**，本檔與報告也算；腳本與設定檔不受限（§2.6 第 2 點）。

**完成條件**（五項都要實際跑過，並把輸出留在對話裡）：

- 涵蓋檢查（§5 步驟 4）列出的每一個檔，都在報告裡有自己的一行說明。
- `docs_check.py check`：0 個 FAIL，其中包含「`.agents/` 與 `.claude/` 相同」。
- `.md` 上限檢查（§2.6 第 2 點的指令）：沒有輸出，且 `AGENTS.md` ≤ 24,000 bytes。
- `docs_check.py unused`：0 個候選，或剩下的每一個都在報告寫明為什麼留。
- `docs_check.py lost`：不見的東西全部說得出是合併、搬移、過時或沒在用。

## 不可違反規則

1. **每個檔都要動手找改善**：「上次改過」「已符合標準」「檔案很短」「selftest 有過」都不是跳過的理由。每個檔由上往下走完 §2.1 的階梯，找到就改。
2. **不做假改善**：只換同義詞、只改日期、只調空白都不算，也不可為了有改動而改掉正確的規則。階梯全部查過仍沒有可改之處，才列入「沒有修改的檔」，一檔一行寫出查了什麼、看到什麼。
3. **仍在用的規則一條都不能少**：要刪的只有 §2.3 的 A、B 兩類，重寫後用 `lost` 比對。
4. **只編輯 `.claude/`**：不論你是 Claude 或 Gemini，`.agents/` 一律用 `docs_check.py sync` 產生，因為 `sync` 會用 `.claude/` 蓋掉手改的 `.agents/`。
5. **遵守 §3 不可破壞清單**。
6. **不用記憶補事實**：網址、API、日期、數字只能來自 repo 現有內容，或這次實際查到的來源。

---

## 1. 範圍

### 1.1 要最佳化（每次全做）

以指令結果為準，有新檔就一起做：

```bash
git ls-files .claude ':(glob)*'      # .claude/ 全部檔案＋根目錄全部檔案（不含其他資料夾）
```

1. **Skill 文件** `.claude/skills/**/*.md` → §2.1、§2.2、§2.6；`references/` 另外依 §2.3 逐條清。
2. **腳本** `.claude/skills/*/scripts/*`、`.claude/scripts/*` → §2.4，行為不變。
3. **資料與範本** `references/*.json`、`mops/learned.json`、`.env.example` → 清掉過時、沒在用、重複、錯誤的條目。
   - 腳本維護的檔用它的子指令改。移除整家公司：`edgar.py hint --code <T> --forget`、`mops.py learn --code <T> --forget`。
4. **根目錄 `*.md`**（含本檔）→ §2.1、§2.2、§2.6。
5. **根目錄其他檔案**：
   - `llms.txt`：公司數、檔案、Skill、網址和 `index.md`、`README.md` 一致；維持英文與 llms.txt 格式（H1 → 引言 → `##` 連結清單）。
   - `robots.txt`：保留「歡迎 AI 爬取」政策與每個 User-agent；規則相同的合併成一組。
   - `.gitignore`：補上會被誤 commit 的暫存檔與憑證，刪重複規則；原本忽略的 `.env` 等檔必須維持忽略。
   - `.gitattributes`：註解符合實際行為；保留 `merge=union`，因為多個 session 同時寫 `.md` 靠它避免衝突中斷。
6. **設定檔** `.mcp.json`、`.claude/mcp_config.json`、`.claude/settings.json` → 有問題就直接改（§2.5）。

### 1.2 不可動

- **不建立 `CLAUDE.md`、`CLAUDE.local.md`**：使用者 2026-12-24 刻意刪除，共通規則只放 `AGENTS.md`；有其中一個時 Claude Code 預設就不讀 `AGENTS.md`（`check` 會擋）。
- **公司資料夾**（根目錄 `<代號><名稱>/`、`UHS/`、`CF/`、`EVTC/`、`AES-KY/`）與 `History/`。
- **其他資料夾**：`Analysis/`、`Prompt/`、`hk_state/`、`jp_state/`、`*ScreenerResult/`、`IndexChart/`、`Invest/`、`.github/`、`Log/`（本任務的報告除外）。
  - 例外：你的修改讓這些資料夾裡的引用失效時，只修那個引用，並寫進報告。

---

## 2. 怎麼最佳化

### 2.1 改善階梯（每個檔由上往下查完，一個檔可以改很多項）

1. **正確**：文件寫的指令實際跑一次，結果和預期相符嗎？和腳本 `--help`、原始碼、實際檔案對得上嗎？法規、費率、生效日現在還對嗎（上網查官方來源）？
2. **不矛盾**：和主檔（§2.2 第 9 條）及其他 Skill 說法一致嗎？引用的檔案與章節存在嗎？
3. **兩邊都能用**：Claude 和 Gemini 都讀得到、讀得完、有工具可做嗎（§2.6）？
4. **不模糊**：「視情況」「適當」「挑幾個」改成條件＋門檻＋預設值。
5. **先後對**：讀者第一個需要的東西（做什麼、先跑哪個指令）放最前面。
6. **一行一件事**：`docs_check.py long` 列出的行（網址不算，超過 200 字元）拆成短條列；表格單格超過約 100 字也拆，因為做法、限制、歷史擠在一格時 AI 容易漏讀。
7. **不重複、不過時、有在用**：同一規則寫兩次就合併；依 §2.3 刪除；變更紀錄只留最近 2 筆（舊的在 git log）。
8. **更短**：刪掉後意思不變的字句就刪。

### 2.2 寫法標準

1. **第一段先講目的**：3～5 行說清楚做什麼、什麼時候用、輸入、產出。
2. **步驟用編號、一步一個動作**：條件寫成「如果……就……；否則……」。
3. **寫出原因**：不明顯的規則補一句「因為……」，讀者才能判斷沒寫到的情況。
4. **說要做什麼**：「用 `master`」比「不要用 `main`」好懂；要禁止時，把替代做法寫在同一句。
5. **語氣平實**：硬性規則用「必須」，集中在「不可違反規則」小節；不用一連串「🚨／絕對／務必／!!!」。
6. **一個名詞一種叫法**：例如固定用「公司資料夾」。專有名詞第一次寫「中文（English）」。
7. **指令可直接貼上執行**：寫完整路徑、放 code block、附預期結果。每次 shell 呼叫都可能是新的 shell，所以步驟之間不靠變數或別名傳值。
8. **用範例說明格式**：檔名、輸出格式、commit message 各給一個和規則一致的範例。
9. **一件事只寫一次**：跨檔共用規則寫在主檔，其他檔用「見 `檔名` §N」引用。
   - 分析規則 → `AGENTS.md`
   - 檔名、公司清單、直通網址 → `index.md`
   - 總覽、排程、推送分支 → `README.md`
   - Git 操作 → `github` Skill
   - 輪替表 → `Routines_collectStk.md`
   - Claude／Gemini 工具對照表 → `collectStk/SKILL.md`
   - 產業共通框架 → `sector-router`；產業細節 → 各 `sector-*`
10. **表格只放真正的對照表**，規則和步驟用條列。
11. **篇幅**：每個 `.md` ≤ 800 行（§2.6 第 2 點；§3 第 4 條有更嚴的上限時照那邊）。以不增加為原則；為了拆長行或補漏而變長時，在報告寫一句原因。
12. **語言**：繁體中文（台灣用語），依 `AGENTS.md` 四。程式碼、指令、路徑、Skill 名稱保留原文。

**Skill 專用**：

- `name` 等於資料夾名稱。`description` 單行 ≤ 1024 字元，依序寫做什麼、何時用、輸入、產出，並保留觸發關鍵字，因為 AI 靠它決定要不要載入。
- 同類 Skill 用同一套結構：18 個 `sector-*` 的 §1～§7 骨架對齊 `sector-router` §7；4 個下載 Skill（`edinet`、`edgar`、`hkexnews`、`mops`）的流程、命名、錯誤報告、§9 寫法一致。
- 站點知識庫（`collectStk/references/`）每站一條，子項順序「做法 → 限制 → 備援」。
- 經驗條目的 `[yyyy-mm]` 是「最後一次用到或驗證的月份」，用到就更新。

### 2.3 刪除過時與沒在用的內容（每個檔、每次都做）

每個檔只留「下次照做會用到」的內容。符合 A 或 B 就**直接刪除**：不搬到別處，也不加「已失效」註記留著，因為 git 找得回來（`master` 的歷史從 2026-12-25 的重建點開始）。

**A. 過時**（適用任何檔案）

1. **已失效的做法**：改版前的網址與參數、已下架的 Actor／工具、已恢復的故障紀錄、已改掉的法規或費率。
2. **已被取代的舊寫法**：「原本用 X，後來改 Y」只留 Y。
3. **已被腳本處理掉、或正文已有的觀察**：讀者不必再做什麼。
4. **事故流水帳**：某天試幾次、花幾秒、檔案多大、文件編號。結論需要佐證時最多留一個例子。
5. **指向已刪除檔案或章節的引用**，以及已不在 repo 的檔案的說明。
6. **只服務舊格式的程式碼**：舊檔名遷移、停用檔處理等；先用 `git ls-files` 確認沒有檔案還在用，刪完跑該腳本的 selftest。
7. **改名與搬移的歷史**：「舊名 X」「某日由 X 改名」。

**B. 沒在用**（適用 `references/` 與經驗庫：`references/*.json`、`learned.json`、`lessons.md`、`sources.md`、`hkexnews` 的 LEARN 區、各 `SKILL.md` 的「經驗補充」）

1. **只服務已移到 `History/` 的公司**：該公司的官網、代碼特例、專屬公告。
2. **流程不收的資料**：例如 `AGENTS.md` 二 §8 不寫的技術面、融資券等的抓法。
3. **沒人用過的來源**：現役公司資料夾、`*_state/`、`Analysis/`、腳本裡都沒出現過的網站。
4. **沒有對象的市場或制度**：現役公司已沒有那個市場。
5. **超過 12 個月沒有用到或驗證**：`[yyyy-mm]` 或 `last_ok` 早於 12 個月前。

**怎麼找**（結果逐條判斷，不是全刪）：

```bash
# B 類：已封存公司、沒人用過的網站、[yyyy-mm] 或 last_ok 超過 12 個月。只掃 references/ 與 JSON
python3 .claude/scripts/docs_check.py unused
# A 類：可疑字眼
grep -rnE "舊名|舊版|改名|原本|不再|已(停用|失效|下架|移除|恢復)" .claude/skills --include=*.md --include=*.json
# 查一個網域或關鍵字有沒有人用；沒有輸出＝沒人用過（排除 Log/，因為報告會記下刪過的東西）
git grep -lF "<網域或關鍵字>" -- . ':!.claude' ':!.agents' ':!History' ':!Log'
```

指令只抓得到網域、公司名與日期。B2、B4 和各 `SKILL.md` 的「經驗補充」必須自己逐條讀。

**怎麼判斷**：

- **可以實測的就實測**：文件寫「`curl` 可讀／404／被擋」的網址平行測一次（逾時 20 秒、同網域最多 3 次）。結果不同就改寫，相同就更新 `[yyyy-mm]`。
- **不能實測的**（要帳號、要付費 MCP）：`[yyyy-mm]` 超過 6 個月標 `[未驗證]`，超過 12 個月刪除。
- **下列要留**：
  - 每次執行都會讀的門檻、公式、樣板、國家模組規則。
  - 主要來源失敗時才用的備援（來源仍有效，且有現役公司屬於那個市場）。
  - 還有檔案在用的舊格式（例：`inventory.py` 認得的舊檔名）。
  - 範例裡的日期與代號。
- **整份檔案都沒在用**：用 `git grep -lF "<檔名>"` 確認沒有文件或腳本引用，再刪檔並改掉索引。只限 §1.1 範圍內的檔。
- 刪掉的每一條列進報告「刪除項目」，寫明是 A 或 B 的第幾點，讓使用者能從 git 找回。

### 2.4 腳本的最佳化

- **找什麼**：錯誤與未處理的例外、和文件不符的行為、沒用到的程式碼、重複的函式、過慢的步驟、看不懂的錯誤訊息、缺少的 selftest 案例。
- **守什麼**：子指令、參數、檔名、輸出格式、結束碼不變，因為文件、排程和其他腳本都依賴它們。
- **怎麼驗**：一次只改一支，改完立刻跑它的 selftest；修 bug 要補一個會抓到該 bug 的案例；selftest 沒過就還原。
  - 四個下載 Skill 另跑不帶 `--offline` 的線上 selftest。
- 不可刪除或放寬檢查來換取通過。

### 2.5 設定檔的最佳化（有問題就直接改，不必先問使用者）

- **哪些算問題**：
  1. JSON 不合法、引用的檔案不存在、MCP 伺服器啟動不了。
  2. 寫了沒有作用的設定：Claude Code 會略過的規則（例：allow 裡的 `mcp__*`）、只在使用者層級才生效的鍵。對照官方文件 `https://code.claude.com/docs/en/permissions` 與 `settings-reference`。
  3. 同一條規則寫兩次（例：`Bash` 與 `Bash(*)`）、一次性的指令授權、已不存在的 MCP 或連接器的授權。
     - 連接器還在帳號裡（含尚未連線完成）就留著。
  4. 兩份 MCP 設定不同：以 `.mcp.json` 為準，複製成 `.claude/mcp_config.json`，再 `sync` 給 Gemini。
  5. 只有 Claude 或只有 Gemini 能用的 MCP 寫法（§2.6 第 4 點）。
  6. `settings.local.json` 被 git 追蹤：`git rm --cached` 取消追蹤，因為它是每台電腦自己的授權紀錄，而本 repo 是公開的。
- **修正後的權限可以相同、變少或增加，都不必問使用者**：修問題需要新增授權、MCP 伺服器或 hook 時直接加，並在報告寫明加了什麼、為了修哪個問題。
- **不改使用者身分資料**：例如 `SEC_EDGAR_USER_AGENT` 的 email；有疑問就寫進報告。
- **怎麼驗**（改錯會讓所有排程 session 同時失效，所以三項都要做）：
  1. `docs_check.py check`：0 個 FAIL（檢查 JSON、兩份 MCP 相同、引用檔存在、規則有效不重複、個人設定沒進 git）。
  2. 有 `claude` 指令時跑 `claude doctor </dev/null`：不能出現 `Invalid settings` 段。
  3. 改到 `.mcp.json` 時，在 repo 根目錄用設定裡的 `command`＋`args`＋`env` 實際啟動改到的伺服器一次，確認列得出工具。
     - 兩邊用同一組指令，所以啟動一次就能確認指令本身；沒有在 Antigravity 裡實際載入，就在報告寫「Gemini 端未實測」。
- 每一項修改都列進報告 §5，寫出改前 → 改後。

### 2.6 Claude Code 與 Gemini Antigravity 共用規格

**1. 兩邊各讀哪個檔**

| 用途 | Claude Code 讀 | Gemini Antigravity 讀 |
| :--- | :--- | :--- |
| 共通規則 | `AGENTS.md`（直接讀） | `AGENTS.md`（直接讀） |
| Skill | `.claude/skills/<name>/SKILL.md` | `.agents/skills/<name>/SKILL.md` |
| MCP | `.mcp.json` | `.agents/mcp_config.json` |
| 權限 | `.claude/settings.json` | 不讀 repo，由使用者在自己電腦設定 |
| Hook | `.claude/settings.json` 的 `hooks` | `.agents/hooks.json`（格式不同） |

- **權限**：`.agents/settings.json` 只是鏡像，Gemini 不讀它。流程需要新授權時，在報告「待使用者確認」附上可貼的規則。
  - 設定位置：CLI 是 `~/.gemini/antigravity-cli/settings.json`；App 是 Settings → Permissions。
  - CLI 的格式是 `動作(目標)`，和 Claude 不同，例：`command(git)`、`mcp(yfinance/*)`。
  - App 不貼這個格式：進 Terminal commands 或 MCP tools 子頁，只填目標（例：`git`、`yfinance/*`）。
- **MCP 與 hook**：使用者要先在 Antigravity 信任這個資料夾，否則 repo 裡的這兩種設定會被略過；規則與 Skill 不受影響。
- 不建立 `GEMINI.md`，因為 Antigravity 已經會讀 `AGENTS.md`，兩份都有時會全部載入，變成重複規則。
- 這張表與下面的上限來自官方文件，每次執行先核對一次，有變就改這一節：
  - `https://antigravity.google/docs/skills`、`/docs/rules`、`/docs/mcp`、`/docs/permissions`、`/docs/hooks`
  - `https://code.claude.com/docs/en/skills`、`/docs/en/mcp`

**2. `.md` 檔上限**（使用者要求 800 行；bytes 上限來自 Gemini）

- **每個 `.md` 必須 ≤ 800 行且 ≤ 46,080 bytes**：§1.1 範圍內的 `.md`、本任務新增的 `.md` 與報告都算。
  - 腳本、JSON 與設定檔不受這個上限限制，不必為了行數拆檔。
  - 原因：Gemini 載入 Skill 後，單次讀檔最多回傳這麼多，超過的部分容易漏讀。中文一字 3 bytes，常常行數沒超過、bytes 先超過。
- `SKILL.md` 目標 ≤ 500 行（兩家官方的共同建議）；本文（frontmatter 之後）必須 ≤ 24,000 bytes，因為 Gemini 預載 Skill 時會從尾端截掉超過的部分。
- `AGENTS.md` 必須 ≤ 24,000 bytes，因為規則檔超過時會從尾端截掉。
- 所有 `description` 的總長不可比改前大，因為全部 Skill 與 MCP 工具共用 20,000 tokens，超過時最長的會先被拿掉說明。

```bash
git ls-files -z '.claude/*.md' ':(glob)*.md' | xargs -0 wc -lc | awk '$3!="total" && ($1>800 || $2>46080)'   # 預期沒有輸出
wc -c AGENTS.md                                                 # 預期 ≤ 24000
grep -h '^description:' .claude/skills/*/SKILL.md | wc -c       # 和改前比，不可變大
```

指令只看 git 追蹤的檔，所以新檔要先 `git add` 再跑。

**超過時依序處理**：

1. 先依 §2.3 刪過時、沒在用與重複的內容。
2. 還是超過，就把整節細節（長範例、對照表、少用的分支流程）搬出去，只放一層：Skill 搬到自己的 `references/<主題>.md`；根目錄文件搬到負責該主題的主檔（§2.2 第 9 條）。
3. 原檔保留章節編號：整節搬走就留標題，小節可寫成 `- **§6.2** 一句摘要`（`check` 兩種都認得），並寫明「做到這一步時讀 `<新檔>`」；不可違反規則與步驟清單留在原檔。
4. 跑該 Skill 的 selftest，確認 §3 第 4 條的結構還在。

**不可以這樣湊行數**：刪掉仍在用的規則、把多行併成一條長行（`long` 會抓到）、刪掉段落之間必要的空行。

**3. 文件寫法**

- **同一份文字給兩邊讀**：不寫 Claude 版、Gemini 版兩套步驟。路徑一律寫 `.claude/...`（從 repo 根目錄算起），因為兩個資料夾都在 repo 裡，Gemini 也能執行。
- **重要的放前面**：硬性規則與流程放檔案前半，因為被截斷的都是尾端。
- **寫動作，不只寫工具名**：例如「上網搜尋（`WebSearch`）」。工具名對照表只維護 `collectStk/SKILL.md` 那一張；其他檔出現 Claude 專用工具名時補上動作。
- **每一步都要有兩邊都做得到的路**：某步只有一邊有工具時，寫出另一邊的替代做法（例：呼叫 `Skill` 工具 ↔ 直接讀該 Skill 的 `SKILL.md` 照做）。
- **規則直接寫在本文**：只有 Claude 會展開 `@檔名`，Gemini 只會看到路徑，所以一律寫成「先讀 `檔名`」。
- **frontmatter 只靠 `name` 與 `description`**：Claude 專用欄位（例：`argument-hint`）可以留，但它表達的規則在本文也要有。

**4. 設定檔寫法**

- **MCP 本機伺服器**只用兩邊都有的欄位：`command`、`args`、`env`。路徑從 repo 根目錄寫起，並用跨平台的指令（`node`、`uvx`），因為 Claude 多在 Linux 雲端跑，Gemini 多在 Windows／macOS 本機跑。
- **MCP 遠端伺服器**用 `"type": "http"` 加 `url`：Claude 需要 `type`，Gemini 把 `url` 當成 `serverUrl`。不用 SSE，因為 Gemini 不支援。
- **不在 MCP 設定寫 `${變數}`**：Claude 會展開，Gemini 的文件沒有寫支援。金鑰由程式自己讀環境變數或 `.env`，不寫進設定檔，因為 repo 是公開的。
- **Hook**：Claude 的 hook 如果是流程必需的，就在 `.claude/hooks.json` 寫 Gemini 版，再 `sync` 成 `.agents/hooks.json`；只是省去授權詢問的 hook 不必做 Gemini 版。

---

## 3. 不可破壞清單（改之前先讀）

1. **章節編號不改號**：已編號的章節保留原號與原意，可改標題文字、可在最後加新編號，因為其他 Skill、`Analysis/` 提示詞和腳本訊息都寫死了編號（例：`edgar.py` 印「依 SKILL.md §9 自我修正」）。
   - `AGENTS.md` 二的 §1～§8（含 §3.1～§3.3、§4.1～§4.4）被引用最多。
2. **`AGENTS.md` 的規則是使用者的偏好**：只能寫得更清楚，不能增刪規則、改公式或改優先順序。
3. **名稱不改**：檔名、資料夾名、Skill 名、子指令、參數。四個下載 Skill 的 selftest 會檢查 `SKILL.md` 寫到每個子指令。
4. **腳本會檢查的結構**：
   - `edgar/references/lessons.md` A～D 節、`github/references/lessons.md` A～E 節的標題原文。
   - `hkexnews/SKILL.md` 的 `LEARN:START`／`LEARN:END` 標記；§10 要有目前的 `VERSION`。
   - `stateAnalysis/SKILL.md` ≤ 25,000 字元；§4.1 行數預算與 `references/output_template.md` 骨架要和 `state_analysis_tools.py` 一致。
   - `collectStk/SKILL.md` ≤ 450 行，`collectStk/references/*.md` 每檔 ≤ 150 行；參考檔的章節標題寫成 `## §4.3 名稱`。
   - `StockAnalysis` 的 §3.3.2 固定句（`SKILL.md`、`references/fcf.md`）、§4 段落標題（`SKILL.md`）、§6.5 條號與 §8.3.1 預算（`references/writing_rules.md`）要和 `check_result.py` 一致。
   - `github/SKILL.md`＋`lessons.md` 合計 ≤ 1000 行（兩檔各自仍要 ≤ 800 行）。
   - 各公司的 `AnalysisResult.md` 也是 ≤ 800 行，由 `StockAnalysis/references/writing_rules.md` §8.3 與 `check_result.py` 的 `MAX_LINES` 把關；這兩處數字要一致。
5. **輪替表一致**：`Routines_collectStk.md`、`Routines_StockAnalysis.md`、`index.md` §4.1 的「日期 × 公司資料夾」相同。這裡只整理文字，不增刪公司。
6. **檔名與網址規則照舊**：分支 `master`、raw／API 網址格式、中文資料夾 percent-encoding、`{YYYY}_PublicOpinion.md`、`AnalysisResult.md`。
7. **`Routines_*.md` 第一行的 `/goal` 保留**：Claude Code 與 Antigravity 都用它持續執行到完成。

---

## 4. 碰到這些情況怎麼辦

1. **兩處寫法矛盾**：依序以腳本實際行為 → `AGENTS.md` → git log 較新的修改為準；兩處一起改，寫進報告。
2. **不確定還有沒有在用**：用 §2.3 的指令查證據。`references/` 與經驗庫查無使用證據就刪；`AGENTS.md` 與各 `SKILL.md` 的規則保留原意，列進「待使用者確認」並附建議。
3. **文件和腳本對不上**：先讀原始碼。文件錯就改文件；腳本明顯是 bug 就做最小修正並補 selftest；不確定就讓文件描述實際行為，並寫進報告。
4. **失效引用**：改成原本想指的地方；找不到就刪掉並寫進報告。
5. **開工時 `.agents/` 和 `.claude/` 就不同**：可能是 Gemini 只改了 `.agents/`，而 `sync` 會直接用 `.claude/` 蓋過去。
   - 先跑 `diff -r .claude .agents`，用 `git log -3 -- <兩邊路徑>` 看哪邊較新。
   - 把 `.agents/` 仍有效的內容併進 `.claude/`，再 `sync`。
   - `.agents/` 多出來的檔（`EXTRA`）：有用就搬進 `.claude/`，沒用才加 `--prune` 刪除。
6. **Claude 與 Gemini 的限制衝突**：取較嚴的一邊；做不到兩全時以「兩邊都能完成任務」為準，寫進報告。
7. **某個檔改壞了**：`git checkout -- <檔案>` 還原後重做，不要讓整個任務停下來。
8. **可能做不完**：每組做完就 commit；沒做到的檔在報告列為「未完成」，不可寫成「不用改」。下次執行先從「未完成」開始。
9. **`master` 有新 commit 改到同一個檔**：`merge=union` 會把兩個版本都留下、不報錯 → merge 後跑 `check`（會抓重複標題與緊鄰的重複條列），再看一次重疊的檔。

---

## 5. 執行流程

Windows 用 `python` 代替 `python3`；下列指令用 bash 執行（Windows 用 Git Bash）。

### 步驟 0 — 同步與基準線

```bash
[ "$(git rev-parse --is-shallow-repository)" = true ] && git fetch --unshallow origin master   # 雲端淺層 clone 要先補齊，否則找不到上次的 commit 與報告
git fetch origin master && git merge --no-edit origin/master
git update-ref refs/rewritedocs/base HEAD         # 記住改前版本；存在 git 裡，換 shell 也讀得到
git log --oneline -5 --grep=RewriteDocs          # 看上次做到哪
python3 .claude/scripts/docs_check.py check      # 預期：0 個 FAIL
python3 .claude/scripts/docs_check.py long       # 過長行清單
python3 .claude/scripts/docs_check.py unused     # 沒在用的條目清單
```

- 跑 §2.6 第 2 點的三個指令，記下改前的數字；超過 800 行或 46,080 bytes 的 `.md` 這次一定要處理完，列為該組的第一件事。
- 核對 §2.6 第 1 點列的官方文件，讀取表與上限有變就先改本檔。
- 讀最近一份 `Log/RewriteDocs_Summary_*.md`，把「未完成」「沒有修改的檔」「待使用者確認」列進這次的待辦；上次沒改到的檔這次優先看。
  - 檔案已被刪除時從 git 取回：先跑 `git log --diff-filter=A --format=%h --name-only -3 -- 'Log/RewriteDocs_Summary_*'` 找 commit，再跑 `git show <commit>:<檔名>`。
  - 找不到就當作沒有上次的待辦，在報告總覽寫明，照常全做。
- 如果有另一個 session 正在做同一件事（open PR 或遠端分支有 `docs(RewriteDocs)` commit），就以它的結果為起點，先做它沒改的檔。
- 基準線有錯就先修，不是你造成的也一起修好；鏡像不同時依 §4 第 5 條。

### 步驟 1 — 列出全部檔案

跑 §1.1 的指令，照步驟 2 的分組排好順序，確認每個檔都屬於某一組。

### 步驟 2 — 逐組最佳化

共用規則的主檔先改，引用它的檔後改。每組先完整讀完該組的檔（含腳本 `--help`），再動手。

可以把 B～F 組分給子代理平行做：每個只改自己那組的 `.claude/` 檔，不跑 `sync`、不 commit；主代理看過 `git diff` 後才依步驟 3 驗證並 commit，因為同時同步會互相蓋掉。

子代理新增的稅率、法規與日期，主代理要抽查官方原文；只看到搜尋摘要的在檔內標 `[未驗證]`，因為個股分析會直接引用。

| 組 | 檔案 | 重點 |
| --- | --- | --- |
| A | `AGENTS.md`、`github` | 共用規則；規則內容不變；守住 24,000 bytes |
| B | `sector-router`、18 個 `sector-*` | 骨架一致；優先 KPI 明確；法規與生效日現在還對；`sector-router/references/us_tariffs.md` 每次重查 |
| C | `edinet`、`edgar`、`hkexnews`、`mops` | 四個寫法一致；和腳本相符；經驗庫只留有在用的 |
| D | `collectStk`、`Convert2md`、`ArrangePublicOpinionMd`、`InvestFolder` | 守住行數上限；`collectStk/references/` 逐條查有沒有在用 |
| E | `StockAnalysis` | `SKILL.md` 只留規則與流程，新細節寫進 `references/`（`fcf`、`reit_dpu`、`writing_rules`、`layout`、`final_check`） |
| F | `collectState`、`stateAnalysis` | 守住字元上限與樣板骨架 |
| G | `.claude/scripts/`、設定檔 | 腳本依 §2.4；設定檔（含根目錄 `.mcp.json`）依 §2.5、§2.6 |
| H | 根目錄其餘檔案 | 最後做，才能反映 A～G |

每個 Skill 的做法：文件與腳本一起看 → 照 §2.1 改文件 → 照 §2.3 清 `references/` 與經驗庫 → 照 §2.4 改腳本 → 照 §2.6 確認兩邊能用。

### 步驟 3 — 每組做完就驗證並 commit

```bash
python3 .claude/scripts/docs_check.py lost --base refs/rewritedocs/base <這組的檔>   # 逐項確認；漏掉就補回
python3 .claude/scripts/docs_check.py sync       # .claude → .agents；預期剩餘差異 0
python3 .claude/scripts/docs_check.py check      # 必須 0 個 FAIL，有就修到過為止
git add .claude .agents <這組改到的根目錄檔>
git status --short                               # 只能有範圍內的檔
git commit -m "docs(RewriteDocs): B sector skills 補優先 KPI"
```

- 每組 `git add` 之後、commit 之前跑一次 §2.6 第 2 點的指令，這一組的 `.md` 不可出現在輸出裡。
- `check` 會跑全部 Skill 的自我檢查（下載 Skill 是離線版）、設定檔、frontmatter、行數上限、輪替表、公司數與 `index.md` §9 網址、根目錄資料夾說明、重複標題與鏡像。
- `check` 也會擋超過上限的 `.md`（800 行、46,080 bytes；`AGENTS.md` 與 `SKILL.md` 本文 24,000 bytes），以及「`檔名` §N」指到不存在章節的引用；`Log/` 的報告不在 `check` 範圍，要自己用 `wc -lc` 量。
- `lost` 一次只比一個檔，搬到別檔的內容也會列成不見；在新檔找得到就算沒漏。
- commit 訊息必須以 `docs(RewriteDocs)` 開頭，因為步驟 4 靠它找出這次改過的檔。

### 步驟 4 — 涵蓋檢查與收尾

1. **找出這次沒改到的檔**：
   ```bash
   comm -23 <(git ls-files .claude ':(glob)*' | sort) \
     <(git log --no-merges --grep='docs(RewriteDocs)' --name-only --format= refs/rewritedocs/base..HEAD | sort -u)
   ```
   預期清單是空的。剩下的每一個（含沒有問題的設定檔）都回步驟 2 重做一次 §2.1；重做後仍沒有可改之處，才依「不可違反規則」第 2 條寫進報告。
2. 再跑一次 `check`、`long`、`unused` 與 §2.6 第 2 點的三個指令。
3. 寫報告（§6.1），commit。
4. 依 `github` Skill §1.3 推送：先再 merge 一次 `master`，重跑 `sync` 與 `check`，再推（雲端推工作分支並開 PR，本機推 `master`）。推上去的分支會被自動合併進 `master`，所以檢查過了才推。

---

## 6. 交付

### 6.1 報告 `Log/RewriteDocs_Summary_<YYYYMMDD>.md`

日期用台北時間（`TZ=Asia/Taipei date +%Y%m%d`）；同日已有報告就在檔尾加一節「第 N 輪」；加了會超過 800 行就另存 `…_<YYYYMMDD>_2.md`。內容依序：

1. **總覽**：範圍幾個檔、改了幾個、沒改幾個、未完成幾個（三者相加等於範圍）；總行數改前 → 改後。
2. **驗證**：
   - `check` 最後一行，以及 `long`、`unused` 改前 → 改後的數量；`unused` 剩下的候選逐條寫為什麼留。
   - `.md` 上限：改前超過的每個檔列出改前 → 改後的行數與 bytes、內容搬到哪個檔。
   - Claude／Gemini 相容：MCP 啟動結果、哪些沒在 Gemini 端實測。
3. **各檔改善**：一檔一行，寫改了什麼問題。
4. **沒有修改的檔**：一檔一行，寫查了什麼、看到什麼；沒有就寫「無」。
5. **刪除項目、規則語意變更與設定檔修改**：逐條附原因（§2.3 A／B 第幾點、§2.5 第幾點）；沒有就寫「無」。
6. **腳本修改**：改了什麼、selftest 結果。
7. **待使用者確認**：附建議；含使用者要在自己電腦的 Gemini 設定加上的權限。

### 6.2 對話回覆

依 `AGENTS.md` 的語言規則簡短回報：改了幾個檔、哪些沒改與原因、驗證結果、分支與 PR、最需要使用者決定的 3 件事。
