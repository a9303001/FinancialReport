/goal

# Routines — RewriteDocs：重寫並最佳化根目錄 md 與所有 Skill

> **任務**：重寫並最佳化本 repo **根目錄的 `.md` 檔**和 **`.claude/skills/` 底下所有 Skill 的 `.md` 檔**，讓 AI（以 Claude Opus 為主，Gemini、Codex 也要看得懂）讀一次就能正確照做。
> **執行方式**：全自動。中途不停下來問使用者；遇到要使用者決定的事，先依 §4 的預設做法處理，寫進最後的報告，交給使用者確認。
> **成功的樣子**：規則一條都沒少、意思沒變；矛盾、重複、過時引用和模糊的地方都修好；所有自我檢查都 0 錯誤；`.agents/skills/` 和 `.claude/skills/` 內容完全相同。
> **你是誰**：你是這個 repo 的文件維護者，不是分析師。這次只整理「規則與流程文件」，不做任何個股分析，也不更新財報資料。

---

## 1. 範圍

### 1.1 要重寫（In scope）

1. **根目錄的 `.md`**（只算 repo 根目錄這一層，用 `ls *.md` 列出）。目前有：
   `AGENTS.md`、`CLAUDE.md`、`README.md`、`index.md`、`hourAnalysis.md`、`Routines_StockAnalysis.md`、`Routines_collectStk.md`、`Routines_Move2History.md`、`Routines_hk_state.md`、`Routines_jp_state.md`。
   以實際 `ls` 結果為準；如果有新檔就一起做。本檔 `Routines_RewriteDocs.md` 除外（見 §1.2）。
2. **所有 Skill 的 `.md`**：`.claude/skills/**/*.md`，包括每個 `SKILL.md` 和 `references/*.md`。用 `find .claude/skills -name "*.md"` 列出。
3. **`llms.txt`（只做同步）**：它不是 `.md`，但內容是 README／index 的摘要。改完 README、index 之後，把 `llms.txt` 裡過時的事實（檔案清單、Skill 清單、規則摘要）同步更新；文字風格不用重寫。

### 1.2 不可動（Out of scope）

- **公司資料夾裡的所有檔案**：根目錄的 `<代號><名稱>/`（例：`02318中國平安/`）、只有英文代號的美股資料夾（`UHS/`、`CF/`、`EVTC/`）、`AES-KY/`，以及 `History/` 底下所有資料夾。其中的 `AnalysisResult.md`、`sector.md`、財報、輿情檔都不碰。
- **其他非 Skill 資料夾**：`Analysis/`、`Prompt/`、`hk_state/`、`jp_state/`、`*ScreenerResult/`、`Log/`（本任務的報告除外，見 §6）、`.github/`。
  - 唯一例外：如果你改了範圍內的檔案，導致這些資料夾裡的引用失效，只能做「修引用」的最小修改，並寫進報告。最好的做法是一開始就別讓引用失效（見 §3）。
- **`.agents/skills/`**：不要手改。它是 `.claude/skills/` 的鏡像，最後用指令整個同步過去（§5 步驟 3）。
- **Skill 裡的程式和資料檔**（`scripts/*.py`、`*.json`、`.env.example`）：不重構、不改風格。只有在文件和程式對不上時才動（見 §4.4）。
- **`Routines_RewriteDocs.md`（本檔）**：執行時不要重寫本檔。如果發現 §3 的「不可破壞清單」已經過時，只更新那份清單，並寫進報告。

---

## 2. 寫法標準：讓 Opus 一讀就懂

每個檔案都依這些原則重寫。目標是讓讀者不用猜。

1. **第一段先講目的**：開頭 3～5 行說清楚「這份文件／這個 Skill 做什麼、什麼時候用、輸入是什麼、產出什麼檔」。細節放後面。
2. **步驟用編號、一步一個動作**：用「做 X → 檢查 Y → 成功就 Z，失敗就 W」的寫法。條件一律寫成「如果……就……；否則……」。
3. **寫出原因**：不明顯的規則補一句「因為……」。例：「取日期一律用台北時間，因為雲端容器預設 UTC，會差一天、跑錯公司。」Opus 知道原因，碰到規則沒寫到的情況才能判斷對。
4. **說要做什麼，少說不要做什麼**：「用 `master` 分支」比「不要用 `main`」好懂。真的要禁止時，禁止和替代做法寫在同一句。
5. **語氣平實，不要大聲喊**：拿掉一連串的「🚨／絕對／務必／!!!」和全形驚嘆號。Opus 會把每個指示都當真，過度強調反而讓它在不該的地方太死板。真正的硬性規則用「必須」，一份文件裡集中寫在一個「不可違反規則」小節。
6. **一個名詞只用一種叫法**：同一個東西整份文件都用同一個詞（例：固定用「公司資料夾」，不要和「個股目錄」「Company Folder」混用）。專有名詞第一次出現寫成「中文（English）」，之後可只寫英文。
7. **給精確路徑和指令**：寫完整相對路徑（`.claude/skills/edgar/scripts/edgar.py`），指令放在 code block，寫出預期結果（例：「結束碼 0、印出 `0 error`」）。
8. **用例子說明格式**：檔名、輸出格式、commit message 都給一個正確範例。範例要和規則一致，因為 Opus 會照著範例做。
9. **一件事只寫一次**：同一條規則在同一個檔案出現兩次，就合併成一處。跨檔案的共用規則寫在一個主檔，其他地方用「見 `檔名` §N」引用，不要複製整段。主檔的分配：
   - 分析規則（必備數據、公式、輿情平台、回報格式）→ `AGENTS.md`
   - 檔名與資料夾規則、公司清單、直通網址 → `index.md`
   - 給人看的總覽與快速上手 → `README.md`
   - 輪替表 → `Routines_collectStk.md`（唯一真實依據），`Routines_StockAnalysis.md` 必須與它一致
   - 產業共通框架 → `sector-router`；產業細節 → 各 `sector-*`
10. **表格只用在真正的表格資料**（輪替表、對照表）。規則和步驟一律用條列。
11. **篇幅只能更短或持平或微幅增加**：重寫後的行數原則上不超過原本。刪掉重複、過時、沒有執行價值的內容；如果你發現重要資訊，可以增加篇幅。
    - **上限**：每個範圍內的 `.md` 重寫後必須 ≤ 1000 行，因為檔案太長時 AI 容易只照前段做、漏掉後面的規則。如果快超過，先刪重複；還是太長，就把細節移到該 Skill 的 `references/*.md`，原章節保留編號並改成「見 `references/<檔名>.md`」（§3 第 1 條）。
    - **更嚴的上限優先**：§3 第 5 條的限制（`collectStk/SKILL.md` ≤ 450 行、`collectStk/references/*.md` 每檔 ≤ 150 行、`stateAnalysis/SKILL.md` ≤ 25,000 字元）比 1000 行嚴，照那邊的。
    - **報告**：行數比原本增加的檔案，在報告「各檔修改重點」寫一句原因，例：「+12 行：補 §5 錯誤處理」。
    - **檢查**：用 §5 步驟 4 的行數指令，預期沒有輸出。
12. **語言**：繁體中文（台灣用語），依 `AGENTS.md`「四、回應語言規則」。程式碼、指令、路徑、Skill 名稱保留原文。

### 2.1 Skill 檔專用規則

- **frontmatter 必須保留且有效**：
  - `name` 必須等於資料夾名稱，不可改名（其他檔案、排程、腳本都用這個名字呼叫它）。
  - `description` 是 AI 決定「要不要載入這個 Skill」的唯一依據。寫法：第一句講做什麼，接著寫什麼時候用、輸入、產出；保留現有的觸發關鍵字（市場、文件種類、指令範例）；長度 ≤ 1024 字元。
  - 原本有的其他欄位（例：`argument-hint`）照留。
- **建議的章節順序**（原本已有編號的章節不改號，見 §3；這只是新內容的排法）：目的與輸入輸出 → 執行流程 → 指令參考 → 規則細節 → 錯誤處理 → 自我檢查 → 變更紀錄。
- **同類 Skill 用同一套結構和用詞**，讀完一個就會讀其他的：
  - 18 個 `sector-*`：目前 §1～§7 已經是「產業本質 → 護城河 → 必看 KPI → 財報三表重點科目 → 附註必讀 → 紅旗 → 評價方法」，保持這個骨架；§8 之後（市場別注意、對接 StockAnalysis、檢核清單等）名稱和寫法盡量統一，但不改號。內容和 `sector-router` §5、§6 的共通框架對齊，不要重複抄寫 router 已經寫過的通用規則。結尾的「參考來源」「經驗補充」照經驗庫規則處理（下一條）。
  - 4 個官方下載 Skill（`edinet`、`edgar`、`hkexnews`、`mops`）：流程、命名、既有檔判定、錯誤報告、§9 自我修正的寫法一致。
- **經驗庫檔與經驗小節**（`edgar/references/lessons.md`、`mops/references/sources.md`、各 `sector-*` 的「經驗補充」等）：每一條經驗都要保留，可以合併重複、修正格式、改善分類；只有「已經被腳本處理掉、或被新經驗明確取代」的條目可以刪，並在報告列出。保留 `[yyyy-mm]` 驗證標記，不可改日期。
- **變更紀錄**：只留最近 5 筆；更早的刪掉即可（git log 有完整歷史）。

---

## 3. 不可破壞清單（改之前先讀）

這些東西被其他檔案、腳本或排程引用。改壞了，別的流程會默默出錯。

1. **章節編號不改號**：所有已經編號的章節（`§1`、`§3.3.2`、`### 5.1` 等）保留原編號和原本的意思。可以改標題文字、可以重寫內容、可以在最後加新編號；不可以重新編號、合併或刪除有編號的章節。
   - 原因：其他 Skill、`Analysis/` 的提示詞、甚至腳本印出的訊息都寫死了編號（例：`edgar.py` 印「依 SKILL.md §9 自我修正」，`state_tools.py` 寫「改這裡要同步改 SKILL.md §1」）。
   - `AGENTS.md`「二、個股分析規則」的 §1～§8（含 §3.1～§3.3、§4.1～§4.4）特別重要，被大量引用。
   - 目前被跨檔引用最多的編號（開工時用 §5 步驟 1 的指令重新產生一份）：`sector-router` §2、§3、§3.2、§3.4、§5、§5.5、§6；`collectStk` §3.0、§4.4、§5.1、§7.1～§7.7、§10、§10.4；`StockAnalysis` §3.3.1～§3.3.3、§3.4、§3.5、§6；`collectState` §3、§4.2；`edinet`／`edgar`／`hkexnews`／`mops` §5、§8、§9；`index.md` §3、§4、§9；`ArrangePublicOpinionMd` §7；`stateAnalysis` §4.1；`github` §3、§5（經驗庫與腳本引用）。
2. **`CLAUDE.md` 內容固定是一行 `@AGENTS.md`**，不改。它的作用是讓 Claude Code 自動載入 `AGENTS.md`。
3. **`AGENTS.md` 的規則內容**是使用者本人的偏好（翻譯規則、必備數據、自定義公式、輿情平台清單、搜尋順序），只能改寫得更清楚，不能增刪規則或改公式。`AGENTS.md` 開頭的優先順序說明也要保留。
4. **檔名、資料夾名、Skill 名、指令名、腳本參數**：一律不改。文件裡的子指令和參數必須與腳本的 `--help` 一致；`edgar.py`、`edinet.py`、`hkexnews.py`、`mops.py` 的 selftest 會檢查「SKILL.md 有寫到每個子指令、提到的參數都存在」。
5. **腳本會檢查的文件結構**：
   - `edgar/references/lessons.md` 必須保留 A～D 四節的標題。
   - `github/references/lessons.md` 必須保留 A～E 五節的標題；`github/SKILL.md`＋`lessons.md` 合計 ≤ 1000 行（`github_ops.py selftest` 檢查）。
   - `StockAnalysis/SKILL.md` §4 的段落標題、§8.3.1 的行數預算要和 `check_result.py` 一致。
   - `stateAnalysis/SKILL.md` §4.1 的行數預算、`references/output_template.md` 的章節骨架要和 `state_analysis_tools.py` 一致；`SKILL.md` ≤ 25,000 字元。
   - `collectStk/SKILL.md` ≤ 450 行、`collectStk/references/*.md` 每檔 ≤ 150 行（`selfcheck.py` W2）。
6. **兩張輪替表**：`Routines_collectStk.md` 和 `Routines_StockAnalysis.md` 的「執行日期 × 公司資料夾」必須完全相同、順序相同。這次只整理文字，不增刪公司。
7. **檔名與網址規則**：預設分支 `master`、raw／API 網址格式、中文資料夾 percent-encoding、`{YYYY}_PublicOpinion.md`、`AnalysisResult.md` 等檔名，全部照舊。
8. **不用記憶補事實**：網址、API 端點、日期、數字、公司資訊，只能從 repo 現有內容或你實際查到的來源取得。無法確認的就保留原文，並在報告標「待確認」。

---

## 4. 碰到這些情況怎麼辦

1. **同一件事兩處寫法矛盾**：以「腳本實際行為」為準；沒有腳本可依據時，以 `AGENTS.md` 為準；再不行，以 git log 中較新的修改為準（`git log -p --follow <檔案>`）。選定後兩處一起改，寫進報告。
2. **規則看起來過時或錯誤，但不確定**：不要刪。保留原意，改寫清楚，在報告「待使用者確認」列出你的疑問和建議。
3. **兩個 Skill 重複寫了同一段規則**：留在 §2 第 9 條指定的主檔，其他地方改成引用。引用寫法：「見 `.claude/skills/collectStk/SKILL.md` §7.1」。
4. **文件和腳本對不上**：先讀腳本原始碼和 `--help` 確認實際行為。
   - 文件寫錯 → 改文件。
   - 腳本明顯是 bug（例：說明文字錯、結束碼錯）→ 可以做最小修正，修完必須跑該腳本的 selftest 或 `python3 -m py_compile`，並寫進報告。
   - 不確定哪邊對 → 改文件去描述腳本的實際行為，並在報告列出。
5. **失效引用**（指到不存在的檔案或章節）：找出原本想指的地方並修正；真的找不到，就刪掉那個引用，並寫進報告。
6. **某個檔案改到一半出問題**：用 `git checkout -- <檔案>` 還原那個檔，記進報告，繼續下一個。不要讓整個任務停下來。

---

## 5. 執行流程

一步做完、確認通過，再做下一步。

### 步驟 0 — 同步與基準線

```bash
git fetch origin master && git merge --no-edit origin/master     # 先拿到最新規則
python3 .claude/skills/collectStk/scripts/selfcheck.py            # 預期：0 error
python3 .claude/skills/stateAnalysis/scripts/state_analysis_tools.py selftest   # 預期：0 個 FAIL
python3 .claude/skills/sector-router/scripts/sector_md.py check   # 預期：結束碼 0
wc -l *.md $(find .claude/skills -name "*.md") > "$SCRATCH/lines_before.txt"
```

- `$SCRATCH` 是你的暫存資料夾（session 有 scratchpad 就用它，沒有就用 `/tmp/arrangeskill`）。暫存檔不要 commit。
- 如果基準線就有錯，先記下來；這些錯不是你造成的，但最後要一起修好或在報告說明。

### 步驟 1 — 建立引用地圖

找出所有跨檔引用，存成 `$SCRATCH/refs_before.txt`。之後每改一個檔，都要確認它被引用的章節還在。

```bash
grep -rnoE "[A-Za-z_-]+(\.md)? ?§ ?[0-9]+(\.[0-9]+)*" \
  --include=*.md --include=*.py --include=*.txt \
  *.md llms.txt .claude/skills Analysis Prompt hk_state/AnalysisResult.md jp_state/AnalysisResult.md \
  > "$SCRATCH/refs_before.txt"
grep -rnoE "\.claude/skills/[A-Za-z0-9_./-]+" --include=*.md *.md .claude/skills Analysis Prompt \
  >> "$SCRATCH/refs_before.txt"
```

### 步驟 2 — 先讀完全部，再動手

1. 依這個順序**完整讀完**每個範圍內的檔案（不要只讀開頭）：`AGENTS.md` → `index.md` → `README.md` → 所有 `Routines_*.md`（本檔除外）與 `hourAnalysis.md` → `sector-router` → 18 個 `sector-*` → `collectStk` → 4 個下載 Skill → `Convert2md` → `ArrangePublicOpinionMd` → `StockAnalysis` → `collectState` → `stateAnalysis`
2. 每讀一個檔，在 `$SCRATCH/rules/<檔名>.md` 寫下：
   - **規則清單**：這個檔的每一條規則、步驟、門檻、數字、路徑，一行一條，編號。這是你等一下檢查「規則有沒有少」的依據。
   - **問題清單**：矛盾、重複、過時、失效引用、模糊、和其他檔案衝突的地方。
3. 全部讀完後，在 `$SCRATCH/plan.md` 整理：要合併到主檔的重複規則、要統一的名詞、要同步改的跨檔內容。

### 步驟 3 — 逐組重寫

依下面的順序一組一組做。共用規則的主檔先改，引用它的檔案後改。

| 組 | 檔案 | 這組的重點 |
| --- | --- | --- |
| A | `AGENTS.md`、`CLAUDE.md` | 規則內容不變，只改清楚；`CLAUDE.md` 不動 |
| B | `sector-router`、18 個 `sector-*` | 統一章節結構與用詞，對齊 router §5、§6 |
| C | `edinet`、`edgar`、`hkexnews`、`mops`（含 references） | 統一流程寫法；子指令與參數和腳本一致 |
| D | `collectStk`（含 references）、`Convert2md`、`ArrangePublicOpinionMd` | collectStk 守住 450／150 行上限 |
| E | `StockAnalysis` | 篇幅最長，優先刪重複；章節號不變 |
| F | `collectState`、`stateAnalysis`（含 references） | 守住 selftest 的預算與樣板骨架 |
| G | `index.md`、`README.md`、`Routines_*.md`（本檔除外）、`hourAnalysis.md`、`llms.txt` | 最後做，才能反映 A～F 改完的實況 |

每個檔案的做法：

1. 依 §2 的標準整份重寫（不是只改幾個字）。
2. 對照 `$SCRATCH/rules/<檔名>.md` 逐條打勾：每條規則都要能在新檔找到。找不到的，要嘛補回去，要嘛在報告的「刪除項目」寫明原因（重複／已過時／已移到主檔 X）。
3. 對照引用地圖：被別人引用的章節編號都還在，意思沒變。
4. 檢查 frontmatter（Skill 才有）：
   ```bash
   python3 - <<'EOF'
   import re, pathlib
   for p in sorted(pathlib.Path(".claude/skills").glob("*/SKILL.md")):
       m = re.match(r"---\n(.*?)\n---", p.read_text(encoding="utf-8"), re.S)
       name = re.search(r"^name:\s*(.+)$", m.group(1), re.M).group(1).strip() if m else None
       desc = re.search(r"^description:\s*(.+)$", m.group(1), re.M) if m else None
       ok = m and name == p.parent.name and desc and len(desc.group(1)) <= 1024
       print("OK  " if ok else "FAIL", p.parent.name)
   EOF
   ```
   預期：每一行都是 `OK`。

### 步驟 4 — 同步鏡像並驗證

每做完一組就跑一次；全部做完再跑一次。

```bash
python3 .claude/skills/collectStk/scripts/selfcheck.py --fix      # 把 .claude/skills 同步到 .agents/skills
python3 .claude/skills/collectStk/scripts/selfcheck.py            # 必須：0 error、0 warning
python3 .claude/skills/stateAnalysis/scripts/state_analysis_tools.py selftest   # 必須：0 個 FAIL
python3 .claude/skills/sector-router/scripts/sector_md.py check   # 必須：結束碼 0
diff -rq .claude/skills .agents/skills                            # 必須：沒有輸出
wc -l *.md $(find .claude/skills -name "*.md") | awk '$2 != "total" && $1 > 1000'   # 必須：沒有輸出（§2 第 11 條）
```

再重跑步驟 1 的兩個 grep，存成 `$SCRATCH/refs_after.txt`，確認 `refs_after` 裡每個「檔案 §編號」都對得到目標檔真的存在的章節（用 `grep -n "^#.*<編號>" <目標檔>` 確認）。

有任何一項沒過：修好再重跑，直到全部通過。

### 步驟 5 — Commit 與 Push

- 每完成一組 commit 一次，message 格式：`docs(RewriteDocs): <組別> <一句話摘要>`，例：`docs(RewriteDocs): B sector skills 統一章節結構與用詞`。
- Commit 內容只包含範圍內的檔案、`.agents/skills/` 鏡像、§1.2 允許的最小引用修正，以及 §6 的報告。不要 commit 暫存檔。
- 依執行環境的 git 規則 push（雲端 session 用指定的工作分支；本機直接在 `master` 執行時 push `master`）。push 失敗重試最多 4 次（間隔 2、4、8、16 秒）。不要 force push。

---

## 6. 交付

### 6.1 報告檔 `Log/RewriteDocs_Summary_<YYYYMMDD>.md`

日期用台北時間（`TZ=Asia/Taipei date +%Y%m%d`）。內容依序：

1. **總覽**：改了幾個檔、改前與改後總行數（各檔改前 → 改後）。
2. **驗證結果**：§5 步驟 4 每個指令的實際輸出摘要。
3. **各檔修改重點**：每個檔 1～3 行，寫修了什麼問題（矛盾、重複、失效引用、結構）。
4. **刪除項目**：每條被刪掉的規則或內容和原因。
5. **規則語意變更**：原則上應該是「無」；如果因為解決矛盾而選了其中一邊，逐條列出。
6. **範圍外的修改**：§1.2 例外中動到的檔案和原因；修過的腳本和 selftest 結果。
7. **待使用者確認**：你不確定、刻意沒改的地方，附上建議。

### 6.2 最後在對話中的回覆

依 `AGENTS.md` 的語言規則，用繁體中文簡短回報：是否全部完成、驗證是否全過、commit 數與分支、報告檔路徑，以及「待使用者確認」最重要的 3 項。
