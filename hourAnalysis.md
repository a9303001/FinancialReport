/goal

# 臨時個股分析任務（hourAnalysis）

> **目的**：由上到下逐一執行下列每個「個股分析 N」任務，一個做完、commit + push 後再做下一個。
> **產出**：每個任務整份重寫 `<COMPANY_FOLDER>/AnalysisResult.md`；`sector.md` 不存在時自動生成，已存在時只讀。
> **做法**：先照 `Routines_StockAnalysis.md` Step 0 同步 `master`，再對每個任務做它的 Step 2～5（盤點、執行、驗收、交付）；Step 4 的 `--extra N` 用 Step 2 數到的題數。
> **例外**：有 `sector.md` 就直接採用它的產業，不依財報重新判定，並跳過 Step 3 的「寫 `sector.md`」與 Step 4 的 `sector_md.py check`，因為只有每日輪替可以更新已存在的檔；沒有就照 Step 3 自動生成，並照 Step 4 驗證。
> **commit 訊息**：`StockAnalysis: hourAnalysis 個股分析 N - {COMPANY_NAME}`，例 `StockAnalysis: hourAnalysis 個股分析 1 - 2249 湧盛`。
> **回覆**：全部做完後，照 `Routines_StockAnalysis.md` §6 的格式回覆；「執行日期 {日}」改寫成「hourAnalysis 個股分析 N」，省略「下一輪」。
> **執行模式**：全自動，中途不停下來問使用者；某個任務失敗就記錄原因，接著做下一個。

---
## 個股分析 1

> **載入並執行 `StockAnalysis` Skill**（`.claude/skills/StockAnalysis/SKILL.md`，內容同 `.agents/skills/StockAnalysis/SKILL.md`），傳入以下參數：

- `COMPANY_NAME`：2249 湧盛
- `MARKET`：台股
- `COMPANY_FOLDER`：2249湧盛
- `EXTRA_ANALYSIS`：
  1. 湧盛前 5 大客戶是誰？
  2. 出口比重多少？
  3. 未來三年 EPS 預估
  4. 未來電動車時代對其 EPS 影響？
