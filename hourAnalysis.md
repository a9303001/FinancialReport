/goal

# 臨時個股分析任務（hourAnalysis）

> **怎麼做**：由上到下逐一執行下列每個「個股分析 N」任務（一個做完、commit + push 後再做下一個），規則與交付檢查同 `Routines_StockAnalysis.md` Step 3～5。
> **執行模式**：全自動，不中途停下問使用者；某個任務失敗就記錄原因，繼續下一個。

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
  4. 未來電動車時代對其EPS影響?
