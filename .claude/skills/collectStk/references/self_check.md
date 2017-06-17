# collectStk 參考：自我檢查與修正（§10.1、§10.2、§10.4）

> **何時讀**：Phase 5 收工前必讀；§10.1 的記錄格式在 Phase 0 開 issues 檔時先看。可改與不可改的範圍見 `../SKILL.md` §10.3。

## §10.1 執行中：隨手記錄

Phase 0 開 `<SCRATCH>/collectStk_issues.md`，每遇到下列狀況就立刻記一行 `- [Phase N] {檔案} §{章節}：寫的是…；實際是…（證據：錯誤訊息／HTTP 狀態／檔案大小）`：

- 指令、網址、API 參數照寫卻失敗，或站點行為與 `references/` 描述不同（新封鎖、新捷徑、改版）。
- 腳本（`scripts/*.py`、`edinet.py`、`hkexnews.py`、`edgar.py`、`mops.py`、`Convert2md/scripts/*.py`）報錯、結果不合理（抓錯公司、日期錯、漏件）。
- 命名規則、FY 推算、流程順序與實際檔案或財報制度不符。
- 章節引用對不上、指示互相矛盾、輕量模型會看不懂而走錯的段落。

## §10.2 收工前：修正流程

1. 跑 `python3 <SK>/scripts/selfcheck.py --fix`：自動同步 `.claude/skills` → `.agents/skills`、刪 `.playwright-mcp/`，並列出：
   - **ERROR**：E1 缺檔、E2 § 引用斷掉、E3 腳本語法錯、E4 鏡像不同或多出 `.claude/skills` 已刪除的 skill、E5 `.env` 被追蹤、E6～E9 `edinet.py`、`hkexnews.py`、`edgar.py`、`mops.py` 的 `selftest --offline` 失敗。
   - **WARN**：W1 超過 6 個月的 `[yyyy-mm]`、W2 SKILL.md > 450 行或 references 單檔 > 150 行、W3 留有 `.playwright-mcp/`。
   - 改到 edinet／hkexnews／edgar／mops 時，另照各自的 §9 做（補 selftest 案例、更新其 §10 變更紀錄）。
   - 經驗寫到各自的經驗庫：hkexnews 寫進它的 §8、美股寫進 `.claude/skills/edgar/references/lessons.md`、台股財報用 `mops.py learn` 與 `.claude/skills/mops/references/sources.md`，不寫在本 skill。
2. 逐條處理 issues 清單與 selfcheck 的 ERROR：
   - **找根因**：哪個檔哪一段錯？（站點知識 → `references/`；流程 → `SKILL.md`；程式 → 腳本）
   - **直接改**：用 `Edit` 改正確的位置（規則見 §10.4）。
   - **驗證**：用本輪的真實資料把受影響的步驟重跑一次（腳本：先跑該腳本的 `selftest`，再重跑原指令或 `--dry-run`；網址：`curl`／MCP 試 1 次）。通過才算修好；無法驗證（如需要使用者帳號）→ 該列寫 `[未驗證]` 並在報告說明。
3. 再跑一次 `selfcheck.py --fix`，直到 `0 error`。WARN 可留，但要列進報告。只寫有證據的修正，因為沒有證據的推測會誤導下一輪。

## §10.4 寫法規則

1. **放對位置**（抓取規則只寫在 §3，不另開段落重寫）：
   - 網站行為 → `references/` 對應市場的 §4.x（一站一條）；多步驟 API 用法 → §5.x；官網 IR 下載路徑 → 該檔的 §7.3-XX。
   - MCP 帳號級錯誤、預檢與連接器修法 → §3.0。
   - 財報流程 → 日股 §7.4、港股 §7.5、美股 §7.6、台股 §7.7；API、命名、站點經驗與公司特例 → 對應的 `edinet`、`hkexnews`、`edgar`、`mops` skill。
2. **合併不追加**：同一站點已有一條時，直接改寫那一條的「做法／限制／備援」並更新 `[yyyy-mm]`，不新增「補充」條；新站點先寫「做法」，每個子項只講一件事，超過 200 字就拆。用到某站且做法照舊時，只把月份改成當月。
3. **刪除過時與沒在用的資料**：只服務已移到 `History/` 的公司的條目、流程已不收的資料的抓法、沒有現役公司用過的網站（`python3 .claude/scripts/docs_check.py unused` 會列候選）、失效做法、被取代的舊寫法、已被腳本處理掉的觀察、一次性除錯流水帳 → 刪除，只留結論。
4. **章節編號固定**：§3（含 §3.0、§3.6）、§4.x、§5.x、§7.1～§7.7、§8.3、§8.5、§9、§10、§10.4 被 `collectState`、`stateAnalysis`、四個下載 skill 與腳本引用，不改號；新增站點放進既有章節，刪掉的號碼不重用。
5. **鏡像**：`.claude/skills/` 是唯一編輯來源，`selfcheck.py --fix` 會整份同步到 `.agents/skills/`。Gemini 如果直接改了 `.agents/skills/…`，先把同檔複製回 `.claude/skills/…` 再跑 `--fix`，否則會被蓋掉。
6. 在 §11 報告「Skill 自我檢查與修正」寫明本次新增、修改、刪除了什麼、怎麼驗證。
