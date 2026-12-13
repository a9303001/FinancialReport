/goal

# 臨時個股分析任務（hourAnalysis）

> **目的**：由上到下逐一執行下列每個「個股分析 N」任務，每個任務產出 `<COMPANY_FOLDER>/AnalysisResult.md` 並更新 `sector.md`；一個做完、commit + push 後再做下一個。前置盤點、執行規則、驗收與交付同 `Routines_StockAnalysis.md` Step 2～5（Step 4 的 `--extra N` 要用 Step 2 數到的題數）；本檔沒有執行日期，commit 訊息改寫成 `StockAnalysis: hourAnalysis 個股分析 N - {COMPANY_NAME}`（例：`StockAnalysis: hourAnalysis 個股分析 1 - 2245 詠勝昌`）。
> **執行模式**：全自動，中途不停下來問使用者；某個任務失敗就記錄原因，接著做下一個。

---
## 個股分析 1

> **載入並執行 `StockAnalysis` Skill**（`.claude/skills/StockAnalysis/SKILL.md`，內容同 `.agents/skills/StockAnalysis/SKILL.md`），傳入以下參數：

- `COMPANY_NAME`：2245 詠勝昌
- `MARKET`：台股
- `COMPANY_FOLDER`：2245詠勝昌
- `EXTRA_ANALYSIS`：
  1. 上市櫃進度
  2. 未來電動車時代對其 EPS 影響？

---
## 個股分析 2

> **載入並執行 `StockAnalysis` Skill**（`.claude/skills/StockAnalysis/SKILL.md`，內容同 `.agents/skills/StockAnalysis/SKILL.md`），傳入以下參數：

- `COMPANY_NAME`：2249 湧盛
- `MARKET`：台股
- `COMPANY_FOLDER`：2249湧盛
- `EXTRA_ANALYSIS`：
  1. 湧盛前 5 大客戶是誰？
  2. 出口比重多少？
  3. 未來三年 EPS 預估
  4. 未來電動車時代對其 EPS 影響？
