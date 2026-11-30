# Routines — 香港（含中國房地產）國家層級 REIT 情報

> 依序執行下列兩步，前一步做完才做下一步；單步失敗記錄後繼續，不停下來問使用者。

1. 執行 `collectState` Skill，參數 `hk`（等同 `hk /collectState`；hk 會一併收集中國房地產資料）。
2. 執行 `stateAnalysis` Skill，參數 `hk`（等同 `hk /stateAnalysis`），整份重寫 `hk_state/AnalysisResult.md`。
