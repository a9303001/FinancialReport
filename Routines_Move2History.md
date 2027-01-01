# Routines — 公司資料夾雙向歸檔同步 (Two-Way Folder Sync with History)

> **目的**：讓根目錄的公司資料夾集合**完全等於** `Routines_collectStk.md`「每日輪替表」的資料夾集合；不在輪替表上的公司一律放在 `History/`。
> **做法**：每次執行都把實際狀態校正回這個目標狀態——雙向搬移（下架到 `History/`、從 `History/` 復役），只搬移與合併，不刪資料。
> **什麼時候用**：改過輪替表之後，或發現根目錄有不在輪替表上的公司資料夾時。
> **產出**：搬移後的資料夾、同步過的 `index.md` 公司清單，以及回報（Step 5）。

---

## 不可違反規則

1. **只搬移與合併，不刪除**：唯一允許的移除是 Step 3 第 2 點「位元級完全相同」的重複檔，以及合併完成後的空資料夾殼；其他情況都不可 `rm` 資料夾或檔案。
2. **不覆蓋**：同名一律走 Step 3 合併程序；不用 `mv -f`，也不自動改名（如加 `_1`）。
3. **輪替表是唯一依據**：搬移方向只由集合運算決定，不因「看起來很舊」「檔案很少」等主觀理由更動。
4. **只處理第一層**：不遞迴搬移 `History/` 內的巢狀資料夾，也不拆散公司資料夾內的子目錄結構。
5. **先 A 後 B**：先下架再復役，避免中途製造不必要的同名衝突。
6. **驗證未過不 commit**：Step 4 任一項失敗 → 保留現場並回報，交給人工判斷；使用者決定放棄搬移時，用 `git reset --hard HEAD` 還原，因為 `git mv` 已寫進暫存區，`git checkout .` 還原不了；Step 0 已確認工作區乾淨，所以不會丟掉其他修改。
7. **合併不改寫語意**：機械式串接，不摘要、不刪節、不翻譯、不重排原文。

---

## 全域參數 (Global Parameters)

- `ROTATION_FILE`：`Routines_collectStk.md`（輪替表，唯一真實依據 / Single Source of Truth）
- `HISTORY_DIR`：`History`
- `EXCLUDE_DIRS`（非公司資料夾，兩個方向都不搬）：
  - `History`、`Analysis`、`Invest`（個人持股活頁簿，見 `InvestFolder` Skill）、`IndexChart`（總經與估值長期圖表）、`Log`、`Prompt`、`discard`
  - 任何以 `ScreenerResult` 結尾的資料夾（選股與 REIT 篩選結果，例：`StkScreenerResult`、`HkReitScreenerResult`、`JpReitScreenerResult`）
  - 任何以 `_state` 結尾的資料夾（`collectState` Skill 的國家層級資料，如 `jp_state`、`hk_state`）
  - 任何以 `.` 開頭的隱藏資料夾（`.git`、`.claude`、`.agents`、`.github` …）
  - 這份清單和 `ArrangePublicOpinionMd`、`sector-router/scripts/sector_md.py` 的排除清單一致；改一處要三處一起改。
  - 根目錄新增非公司資料夾時，另外在 `README.md` 目錄結構與 `index.md` §4.3 補說明，因為 `docs_check.py check` 會檢查。
- `TODAY`：台北時間的當日日期（`TZ=Asia/Taipei date +%F`），格式 `YYYY-MM-DD`（用於合併註記）

---

## 集合定義 (Set Definitions)

| 符號 | 定義 |
| :--- | :--- |
| `T` | 輪替表資料夾集合：`ROTATION_FILE`「每日輪替表」第 4 欄 `本地資料夾名稱 (Folder)` 的所有值 |
| `R` | 根目錄公司資料夾集合：根目錄第一層資料夾，扣除 `EXCLUDE_DIRS` |
| `H` | 歸檔資料夾集合：`History/` 第一層資料夾 |

解析 `T` 時：

- 去掉反引號與前後空白；忽略表頭列、`|:---:|` 分隔列，以及值為 `—` 的 Skip 列。
- 同一資料夾出現在多列（例如雙重上市公司列出兩地代號）→ 去重後視為同一項；同一日期有多列（如 1 日、14 日）→ 每列都納入 `T`。

---

## 執行流程 (Execution Flow)

### Step 0 — 前置檢查

1. 執行 `git status`。如果有未提交變更 → 中止，回報「請先處理工作區」；否則先依 `github` Skill §1.1 併入最新 `master`，因為輪替表與公司資料夾可能剛被別的排程改過。
   工作區必須乾淨，是因為搬移後要靠 `git status` 驗證，混入其他變更會無法判斷。
2. 讀 `ROTATION_FILE` 建立 `T`；列出根目錄與 `History/` 建立 `R`、`H`。

### Step 1 — 計算兩個方向的工作清單

- **方向 A（下架 / Archive）**：`A = R − T` → 根目錄有、但不在輪替表的公司，搬到 `History/`。
- **方向 B（復役 / Restore）**：`B = H ∩ T` → 已歸檔、但輪替表又收錄的公司，搬回根目錄。
  - **B1（單純搬回）**：`B − R`，根目錄沒有同名資料夾 → 直接 `git mv` 搬回。
  - **B2（同名合併）**：`B ∩ R`，根目錄已有同名資料夾 → 走 Step 3 合併程序。
- 如果 `A`、`B` 都是空的 → 已達目標狀態，回報「無需搬移」後結束。

### Step 2 — 執行搬移

一律用 `git mv`（保留 git 歷史），先做方向 A，再做方向 B。

- **方向 A**：`git mv "<FOLDER>" "History/<FOLDER>"`
  - 如果 `History/<FOLDER>` 已存在（根目錄與 `History/` 同時有同名資料夾的異常狀態）→ 改走 Step 3，合併到 `History/<FOLDER>`，不覆蓋。
- **方向 B1**：`git mv "History/<FOLDER>" "<FOLDER>"`
- **方向 B2**：先做 Step 3 合併，合併完成並驗證後，才移除 `History/<FOLDER>` 的空殼。

### Step 3 — 同名資料夾合併程序 (Merge Procedure)

原則是**資訊不滅**：合併只會讓檔案變多或變長，任何一邊的內容都不能消失。對兩邊同名資料夾逐檔處理：

1. **只有一邊有的檔案** → 直接 `git mv` 搬入目標資料夾，內容不動。
2. **兩邊都有、內容完全相同**（`sha256` 或 `git hash-object` 一致）→ 保留目標資料夾那份，移除另一份（位元級重複，沒有資訊損失）。
3. **兩邊都有、內容不同** → 合併成同一個檔案：
   - **主體（Base）**：取內容較新的一份。判定順序：
     1. 檔內有明確報告日期／季度／`最後更新` 標記 → 取較新者；
     2. 否則取 `git log -1 --format=%cI -- <path>` 較新者；
     3. 仍相同 → 取檔案較大（資訊較多）者。
   - **附加（Append）**：另一份完整附加在主體末尾，用固定分隔區塊標示來源與時間（`<來源路徑>` 是被附加那份的原路徑，例：`History/<FOLDER>/<FILE>`）：

     ```markdown
     ---

     <!-- merged-from: <來源路徑> | merged-at: <TODAY> -->
     ## 【合併自歸檔版本】<FILE>

     <另一份的完整原文>
     ```
   - 非文字檔（PDF、xlsx 等）不能串接：兩份都留在原位，列進回報並依不可違反規則 6 停止，交給使用者決定。
   - 只做「主體＋分隔線＋附加」的機械式串接；內容去重交給之後的 `ArrangePublicOpinionMd` 等 Skill。
4. **依檔案類型決定主體**（只影響誰是主體，不影響資訊不滅）：

   | 檔案樣式 | 主體判定 |
   | :--- | :--- |
   | `*_AnnualReport_<YYYY>.md` | 年份較大者；同年份取檔案較大者 |
   | `*_Quarter_<YYYY>Q<N>.md` | 年份／季度較新者；相同取檔案較大者 |
   | `<YYYY>_PublicOpinion.md` | 年份較大者；同年份取檔案較大者（條目去重不在此處理） |
   | `AnalysisResult.md`／其他分析檔 | git commit 時間較新者 |

5. 合併完成後，來源資料夾應該是空的 → 移除空資料夾（git 不追蹤空目錄，`git mv` 完會自然消失）。

### Step 4 — 驗證 (Verification)

搬移與合併後逐項確認；任一項失敗 → 回報並停止（不 commit，見不可違反規則 6）：

1. 重新計算後，`R − T` 是空的；`T − R` 只剩兩邊都找不到的公司（`T − R − H`，由 Step 5 第 1 點回報，不算失敗）。
2. 每個搬移的資料夾，搬移前後檔案數一致；合併的資料夾，檔案數等於兩邊聯集。
   - 搬移後：`git ls-files "<新路徑>" | wc -l`；搬移前：`git ls-tree -r --name-only HEAD "<舊路徑>" | wc -l`（還沒 commit，所以 `HEAD` 就是搬移前）。
3. 每個合併檔的位元組數 ≥ 兩份原檔中較大者（確認附加區塊真的寫進去）。
4. 先 `git add` 合併過的檔，再看 `git status`：只出現 `R`（renamed）與 `M`（modified，合併檔）；沒有孤立的 `D`（deleted 但沒有對應 added）。例外：Step 3 第 2 點移除的位元級重複檔會顯示為 `D`，只要逐檔記在回報裡就算通過。
5. `git diff --cached -M --stat` 的刪除行數是 0；Step 3 第 2 點移除的重複檔，以及合併時換了主體的檔除外，要逐檔確認內容還在。必須加 `--cached`，因為 `git mv` 已把搬移寫進暫存區，不加會什麼都看不到。

### Step 5 — 反向檢查與回報 (Cross-check & Report)

1. **輪替表有、兩邊都找不到**（`T − R − H`）→ 只回報，不自動建立空資料夾。可能原因：剛加入輪替表還沒收集、資料夾名稱和輪替表拼寫不一致。
2. **孤兒歸檔**（`H − T`，留在 `History/` 且不在輪替表）→ 正常狀態，只列出數量，不動作。
3. **同步索引**（Step 4 通過後才改）：更新 `index.md` §4.1、§4.2、§9 的清單與網址，以及 `index.md`、`README.md`、`llms.txt` 裡的公司數，因為 AI 靠這些網址取檔，資料夾搬走後舊網址會 404。
   再跑 `python3 .claude/scripts/docs_check.py check`，預期 0 個 FAIL。
4. **清掉下架公司的站點資料**（方向 A 有搬移時才做）：跑 `python3 .claude/scripts/docs_check.py unused`，把只服務下架公司的條目刪掉，因為之後用不到。
   - `references/*.md`：直接刪該條。
   - `company_hints.json`：`edgar.py hint --code <代號> --forget`；`learned.json`：`mops.py learn --code <代號> --forget`。
   - 不碰公司資料夾本身；改完跑 `docs_check.py sync`。
5. Commit，訊息範例：`chore: sync company folders with rotation table (archive N, restore M)`；推送依 `github` Skill §1.3。
6. 回報內容：
   1. 方向 A 搬移清單（含檔案數）
   2. 方向 B1 搬回清單（含檔案數）
   3. 方向 B2 合併清單（每個檔案的處理方式：搬入／位元相同去重／合併）
   4. 反向檢查結果（`T − R − H`）
   5. Step 4 驗證是否全數通過
   6. 刪掉的站點資料條目
