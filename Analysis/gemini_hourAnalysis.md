/goal

# 輪替排程執行器 — StockAnalysis（跨模型通用／Gemini 版）

> **一句話任務**：按 `Routines_StockAnalysis.md` 的每日輪替表，對「下一個執行日期」的所有公司依序執行「深度分析 → 產業檢核 → 實測驗收 → 記錄進度 → git push」。
>
> **唯一輸出檔**：`<COMPANY_FOLDER>/AnalysisResult.md`（Claude、Gemini 或任何執行者共用同一份，不再依模型分檔；嚴禁加日期後綴）。
>
> **版面核心原則（人看在上、越重要越上面、AI 看在下）**：
> - **最上面（第 1–3 段，給投資人 3 分鐘決策）**：投資結論（30 秒）→ 本輪新事與你問的問題 → 利多與風險速覽；越會改變買賣決策的資訊放越上面。
> - **中間（第 4–10 段，給分析師與進階投資人查證）**：關鍵數字 → 多空詳細 → 深入分析 → 公式還原 → 財報搜尋狀態 → 流通股數變化（>10% 才列）→ 輿情彙整。
> - **最下面（第 11 段，給下一輪 AI 交接與稽核）**：變更摘要、資料缺口與待追蹤項目；輪替排程狀態則記在 `Log/gemini_hourAnalysis_Summary.md`。
>
> **執行模式**：`/goal` 全自動。**嚴禁中途停下向使用者提問（禁止呼叫 `ask_question`）**，必須自主走完 Step 0 → Step 5。

---

## 1. 不可違反規則（Invariants）

1. **單輪單日**：每次啟動只做**一個執行日期**（`target_date`）的所有公司，全部做完即收工，避免跨日造成輪替混亂。
2. **零阻塞**：遇任何錯誤（逾時、網站被擋、API 額度用盡）記錄後繼續下一項或下一間，不可停下等人。
3. **不編造（防幻覺）**：所有財務數據、日期與公告必須有來源佐證；查不到寫「查無＋原因」，嚴禁用訓練記憶補填。
4. **人看在上、越重要越上面、AI 看在下**：嚴格遵守 `.claude/skills/StockAnalysis/SKILL.md` §4 的 11 段固定順序（第 1–3 段決策區置頂、第 11 段 AI 變更摘要與資料缺口置底）。
5. **不做技術分析（`AGENTS.md` §8）**：只做基本面分析，嚴禁出現 K 線、均線、RSI／KD／MACD、布林通道、頭肩／W 底、支撐／壓力、52 週高低、單日或單週漲跌幅、量價、三大法人買賣超、融資融券與信用倍率；股價只當估值分母。
6. **產業檢核必做（`AGENTS.md` §7）**：必依 `.claude/skills/sector-router/SKILL.md` 重新判定主／副產業（上限 3 個），載入對應 `sector-*` Skill 檢核 KPI、紅旗與評價；更新 `<COMPANY_FOLDER>/sector.md` 並通過 `sector_md.py check`。
7. **本機優先**：財報與輿情直接讀 `<REPO_ROOT>/<COMPANY_FOLDER>/`，不重複從線上倉庫下載。
8. **整份重寫＋實測驗收**：交付前必須依 `StockAnalysis/SKILL.md` §8 整份重寫（第一行為真實系統台北時間戳），並實跑 `check_result.py` 取得 **`0 FAIL`**（含全檔 ≤ 1000 行、全檔零表格）。
9. **保護其他檔案**：git 提交時只暫存本輪修改的公司檔與進度檔，**嚴禁使用 `git add -A`**（避免誤把未追蹤或私密檔如 `Analysis/MyBuy.md` 送進提交）。

---

## 2. 跨環境工具與路徑對照

- **`REPO_ROOT`**：repo 根目錄（Windows 本機例：`d:\FinancialReport`；Linux／雲端例：`/home/antigravity/a9303001/FinancialReport`）。
- **執行指令**：Gemini Antigravity `run_command`｜Gemini CLI `run_shell_command`｜Claude Code `Bash`
- **讀／搜檔**：Gemini Antigravity `view_file`／`grep_search`／`list_dir`｜Gemini CLI `read_file`／`search_file_content`／`list_directory`｜Claude Code `Read`／`Grep`／`Glob`
- **整份寫入輸出檔**：Gemini Antigravity `write_to_file`（`Overwrite=true`）｜Gemini CLI `write_file`｜Claude Code `Write`
- **網路搜尋／讀網頁**：Gemini Antigravity `google_search`／`browse`｜Gemini CLI `google_web_search`／`web_fetch`｜Claude Code `WebSearch`／`WebFetch`
- **網站被擋備援**：`mcp__firecrawl-mcp__*` → `mcp__brightdata__*` → `mcp__Apify__*` → `mcp__playwright__*`
- **取真實台北時間（UTC+8）**：
  - Linux／macOS：`TZ=Asia/Taipei date "+%Y/%m/%d %H:%M:%S"`
  - Windows PowerShell：`[TimeZoneInfo]::ConvertTimeBySystemTimeZoneId([DateTime]::UtcNow,'Taipei Standard Time').ToString('yyyy/MM/dd HH:mm:ss')`
- **Python 執行檔**：Linux／macOS 用 `python3`；Windows 用 `python` 或 `py`。

---

## 3. 執行流程總覽（Step 0 → Step 5）

```text
Step 0  git pull origin master 同步
  ↓
Step 1  讀 Routines_StockAnalysis.md 輪替表 + Log/gemini_hourAnalysis_Summary.md → 鎖定 target_date 全部公司
  ↓
Step 2  前置盤點：資料夾、本地年／季報、輿情、sector.md、上一版 AnalysisResult.md
  ↓
Step 3  依序執行 StockAnalysis Skill + sector-router（深度分析 → 產業檢核 → 整份重寫）
  ↓
Step 4  實測驗收：check_result.py (0 FAIL) + sector_md.py check (exit 0) + 頭部／人上AI下核對
  ↓
Step 5  更新 Log/gemini_hourAnalysis_Summary.md → 精準 git add / commit / push master → 輸出精簡摘要
```

---

## Step 0：git pull 同步

```bash
git pull origin master
```

- 預設分支為 **`master`**（不是 `main`）。
- 若有衝突：`git stash && git pull origin master && git stash pop`。
- 若網路失敗：重試最多 3 次（間隔 2s／4s／8s）；仍失敗則記錄錯誤後**繼續**（零阻塞）。

---

## Step 1：讀取輪替表與決定本輪目標

> 輪替表只讀一次，解析結果留在上下文供 Step 3 使用，不重複讀檔。

1. **讀取輪替表**：讀 `<REPO_ROOT>/Routines_StockAnalysis.md` §7「每日輪替表」：
   - 有效執行日期：**1 ～ 30**（日期 31 為 Skip，無對應公司）。
   - 提取每個日期對應的 `COMPANY_NAME`、`MARKET`、`COMPANY_FOLDER`、`EXTRA_ANALYSIS`。
2. **讀取上次進度**：讀 `<REPO_ROOT>/Log/gemini_hourAnalysis_Summary.md`，提取 `last_executed_date`（整數）；若檔案不存在或無法解析，預設 `last_executed_date = 0`。
3. **計算本輪目標**：
   ```text
   target_date = last_executed_date + 1
   if target_date > 30:
       target_date = 1

   companies = 輪替表中所有 [執行日期 == target_date] 的公司
   ```
   - **多公司日期必全做**：同一執行日期若有多間公司（例：日期 1 有 2 間、日期 14 有 2 間），必須在本輪依序全部做完，不可只做第一間就收工。
   - 若 `target_date` 無對應公司：記錄 `⏭️ 無對應`，仍更新進度檔（`last_executed_date = target_date`）讓輪替前進後結束。

---

## Step 2：前置盤點（每間公司 30 秒內完成）

1. **公司資料夾存在？**：列出 `<COMPANY_FOLDER>/`；若不存在則建立空資料夾並記「本地無資料，改採線上深度檢索」。
2. **年報／季報齊全？**：檢查 `*_AnnualReport_*.md`、`*_Quarter_*.md`、`*_Interim_*.md`；若有缺口仍照常分析，並在 `AnalysisResult.md` 第 8 段（財報搜尋狀態）與第 11 段（資料缺口）誠實寫明。
3. **輿情檔與產業分類**：檢查 `{YYYY}_PublicOpinion.md`、`{yyyyMM}_輿情新聞.md` 與 `sector.md`；缺輿情檔改上網搜尋補足，缺 `sector.md` 視為首次判定。
4. **上一版報告**：檢查 `AnalysisResult.md`；不存在視為首輪全新產出。

---

## Step 3：執行 StockAnalysis Skill 與產業檢核

> **唯一權威規則**：`.claude/skills/StockAnalysis/SKILL.md`（與 `.agents/skills/StockAnalysis/SKILL.md` 內容相同）＋ `.claude/skills/sector-router/SKILL.md` ＋ `AGENTS.md`。

對本輪每間公司依序執行：

1. 傳入 Step 1 解析之 `COMPANY_NAME`、`MARKET`、`COMPANY_FOLDER`、`EXTRA_ANALYSIS`。
2. **產業分流與檢核（`AGENTS.md` §7）**：
   - 先讀 `sector.md` 當線索（若有），再依最新年／季報部門營收與獲利重新判定主、副產業（上限 3 個）。
   - 載入對應 `sector-*` Skill 檢核 KPI、同業比較、紅旗與評價；寫回 `<COMPANY_FOLDER>/sector.md`。
3. **完整分析與整份重寫**：
   - **人看在上、越重要越上面**：第 1 段（30 秒投資結論）→ 第 2 段（本輪新事與 `EXTRA_ANALYSIS` 逐題作答）→ 第 3 段（利多與風險速覽）；決策區採白話、每行 ≤ 120 字元、先結論後數字。
   - **基本面核心**：七大基本面支柱＋近 5 年 FCF Margin 逐年與 5 年每股 FCF 中位數＋`AGENTS.md` §3 必備 8 項最新數據（REIT 另加配息品質與 `AGENTS.md` 三）＋所有金額全面每股化＋幣別正確（港股／中股 HKD 在前）。
   - **零表格、零技術分析**：全檔禁止 Markdown 表格、HTML `<table>` 與技術分析用語。
   - **AI／稽核區置底**：第 11 段集中放置「本輪變更摘要與資料缺口」，供下一輪 AI 接手對帳與補查。
   - **真實系統時間戳**：第一行以系統指令實取台北時間 `yyyy/MM/dd HH:mm:ss (UTC+8)`，嚴禁沿用舊時間戳。
   - **全檔 ≤ 1000 行**：超標依 `StockAnalysis/SKILL.md` §8.3 優先刪除無投資價值內容，保留保護項目。

---

## Step 4：實測驗收（任一項不過 → 就地修正後重跑）

對本輪每間公司**必須實跑以下指令**（不可目測估算）：

```bash
# 1. StockAnalysis 機械驗收（必達 0 FAIL，含結構順序、零表格、行數 ≤ 1000、時間戳）
python3 .claude/skills/StockAnalysis/scripts/check_result.py <COMPANY_FOLDER>

# 2. sector.md 格式驗證（必回傳 exit code 0）
python3 .claude/skills/sector-router/scripts/sector_md.py check <COMPANY_FOLDER>
```

人工複核必查：
- [ ] **人看在上、越重要越上面**：只看第 1–3 段（3 分鐘內）就能回答「現在該怎麼做、貴不貴、最怕什麼、你問的問題答案是什麼」；AI 變更摘要與缺口完全收在第 11 段最底部。
- [ ] **零技術分析（`AGENTS.md` §8）**：全檔無 K 線、均線、RSI／KD／MACD、52 週高低、單日／單週漲跌幅、量價與籌碼分析。
- [ ] **`EXTRA_ANALYSIS` 全答**：輪替表列出的每個問題都有明確結論與每股量化數字（查不到寫明原因）。
- [ ] **多公司無遺漏**：本輪 `target_date` 的每一間公司皆已完成並通過驗收。

---

## Step 5：記錄進度、精準 Git Push 與摘要回覆

### 5.1 更新輪替進度檔（給下一輪 AI 看）

更新 `<REPO_ROOT>/Log/gemini_hourAnalysis_Summary.md`：

```markdown
# Rotation Progress — StockAnalysis (Gemini)

- **last_executed_date**：{target_date}
- **last_executed_companies**：{公司清單}
- **last_executed_time**：{YYYY-MM-DD HH:MM (UTC+8)}
- **next_date**：{下一輪日期，若 30 則為 1}
- **stock_analysis_status**：{✅ / ⏭️ / ❌}
- **notes**：{本輪異常、資料缺口或下輪提醒；無則寫「無」}
```

### 5.2 精準 Git Push（禁用 `git add -A`）

```bash
git add <COMPANY_FOLDER_1>/AnalysisResult.md <COMPANY_FOLDER_1>/sector.md Log/gemini_hourAnalysis_Summary.md
# 若同日有多間公司，逐一加上其 AnalysisResult.md 與 sector.md
git diff --cached --name-only
git commit -m "StockAnalysis(gemini): 執行日期 {target_date} - {公司清單}"
git push origin master
```

- 若 push 被拒（non-fast-forward）：`git pull --rebase origin master && git push origin master`。
- 若網路失敗：重試最多 4 次（間隔 2s／4s／8s／16s）；仍失敗則記錄錯誤於摘要。

### 5.3 錯誤處理（零阻塞 Playbook）

- **網路搜尋被擋／逾時**：換備援工具鏈（原生 → Firecrawl → Bright Data → Apify → Playwright）；全失敗則誠實寫「查無＋原因」。
- **MCP 額度用盡**：改用原生工具繼續。
- **本地缺年報／季報**：改依 `AGENTS.md` §4.3 線上補查，仍缺則記於第 8 段與第 11 段。
- **單間公司整段失敗**：標 ❌ 記錄原因，**繼續同日下一間公司**，不可中斷全輪。

### 5.4 最終對話摘要格式

Step 0 ～ Step 5 完成後，在對話中只輸出精簡摘要（並遵守 `AGENTS.md` 先翻譯問題規則）：

```text
✅ StockAnalysis(gemini) — YYYY-MM-DD HH:MM (UTC+8)
- 本輪：執行日期 {N}（{公司清單}）
- 驗收：check_result.py 0 FAIL ✅（實測 {NNN} 行 ≤ 1000）｜sector_md.py check ✅
- 進度：✅ 已更新 Log/gemini_hourAnalysis_Summary.md
- Git：✅ 已 push origin master
- 下一輪：執行日期 {Next}（{下輪公司}）
```
