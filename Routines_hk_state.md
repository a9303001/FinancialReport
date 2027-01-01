# Routines — 香港（含中國房地產）國家層級 REIT 情報

> **目的**：更新 `hk_state/` 最近 1 個月的原始資料，再整份重寫 `hk_state/AnalysisResult.md`，並重畫房價走勢圖 `hk_state/RealHousePrice.png`。
> **執行模式**：全自動，中途不停下來問使用者。依序執行，前一步做完才做下一步，因為分析要讀剛收好的資料。
> **執行 Skill**：有 `Skill` 工具就呼叫它；沒有（例：Gemini）就直接讀 `.claude/skills/<Skill 名稱>/SKILL.md` 照做。

1. **收集**：執行 `collectState` Skill，參數 `hk`（等同 `hk /collectState`；hk 會一併收集中國房地產資料）。
   - 如果失敗，就記錄原因，照樣做第 2 步，因為 `stateAnalysis` 會自己上網補資料。
2. **分析**：執行 `stateAnalysis` Skill，參數 `hk`（等同 `hk /stateAnalysis`），整份重寫 `hk_state/AnalysisResult.md`。
   - 預期：該 Skill 的 `check` 印出 `0 個 FAIL`，並產出 `Log/stateAnalysis_HK_{yyyyMMdd}.md`。
3. **確認已推送**：下面兩個指令都沒有輸出才算完成；有輸出就補 commit 與 push（目的地依 `github` Skill §1.3）。
   ```bash
   git status --short hk_state Log                              # 還沒 commit 的
   git fetch origin master && git log --oneline origin/master..HEAD   # 還沒進 master 的
   ```
   - 雲端推工作分支後要等 `auto-merge.yml` 合併（約 1 分鐘），第二個指令才會變成沒有輸出；PR 已開好、沒有衝突留言也算完成。
