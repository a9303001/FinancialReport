# ArrangePublicOpinionMd 執行報告 2026-12-07 02:11

> git 可用，刪除以 `git rm` 執行，可復原。

## Section 1 — 統計概覽

| 指標 | 數量 |
| :--- | :--- |
| 掃描公司資料夾數 | 32 |
| 掃描 `.md` 總數 | 309 |
| 判定為輿情檔 | 8 |
| 排除：年報／季報／公告 | 200 |
| 排除：分析報告／系統檔 | 68 |
| 產生／更新的彙整檔數 | 8 |
| 已刪除的原始檔數 | 8 |
| 待人工確認（灰色地帶） | 1 |


## Section 2 — 各公司明細

| 公司 | 年份 | 彙整檔 | 本次併入 | 已刪除 | 備註 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| 00941中國移動 | 2026 | 2026_PublicOpinion.md | 1 | 1 | — |
| 01426春泉Reit | 2026 | 2026_PublicOpinion.md | 1 | 1 | — |
| 02318中國平安 | 2026 | 2026_PublicOpinion.md | 1 | 1 | — |
| 2971ES-CON日本REIT | 2026 | 2026_PublicOpinion.md | 1 | 1 | — |
| 3445RS | 2026 | 2026_PublicOpinion.md | 1 | 1 | — |
| 7203Toyota | 2026 | 2026_PublicOpinion.md | 1 | 1 | — |
| 9435光通訊 | 2026 | 2026_PublicOpinion.md | 1 | 1 | — |
| UHS | 2026 | 2026_PublicOpinion.md | 1 | 1 | — |


## Section 3 — 排除清單

| 公司 | 檔名 | 排除原因 | 命中規則 |
| :--- | :--- | :--- | :--- |
| 00883中國海洋石油 | 00883_AnnualReport_2024.md | 年報／季報／公告／財報 | 黑名單關鍵字「annual」 |
| 00883中國海洋石油 | 00883_AnnualReport_2025.md | 年報／季報／公告／財報 | 黑名單關鍵字「annual」 |
| 00883中國海洋石油 | 00883_Quarter_2026Q1.md | 年報／季報／公告／財報 | 黑名單關鍵字「quarter」 |
| 00883中國海洋石油 | 00883_Quarter_2026Q2.md | 年報／季報／公告／財報 | 黑名單關鍵字「quarter」 |
| 00883中國海洋石油 | 2026_PublicOpinion.md | 本 Skill 的輸出檔（不併入、不刪除） | §3.1-D |
| 00883中國海洋石油 | AnalysisResult.md | 分析報告／系統檔 | 黑名單樣式 `(?i)analysis\|_summary_\|conversion_summary\|_reconciliation_` |
| 00883中國海洋石油 | Orange.md | 分析報告／系統檔 | 黑名單樣式 `(?i)^(readme\|index\|prompt\|agents\|claude\|orange\|sector)\.md$` |
| 00883中國海洋石油 | sector.md | 分析報告／系統檔 | 黑名單樣式 `(?i)^(readme\|index\|prompt\|agents\|claude\|orange\|sector)\.md$` |
| 00941中國移動 | 00941_AnnualReport_2024.md | 年報／季報／公告／財報 | 黑名單關鍵字「annual」 |
| 00941中國移動 | 00941_Quarter_2026H1.md | 年報／季報／公告／財報 | 黑名單關鍵字「quarter」 |
| 00941中國移動 | 00941_Quarter_2026Q3.md | 年報／季報／公告／財報 | 黑名單關鍵字「quarter」 |
| 00941中國移動 | 00941_analysis_report.md | 分析報告／系統檔 | 黑名單樣式 `(?i)analysis\|_summary_\|conversion_summary\|_reconciliation_` |
| 00941中國移動 | 00941_annual_2025.md | 年報／季報／公告／財報 | 黑名單關鍵字「annual」 |
| 00941中國移動 | 00941_interim_2025.md | 年報／季報／公告／財報 | 黑名單關鍵字「interim」 |
| 00941中國移動 | 00941_interim_2026.md | 年報／季報／公告／財報 | 黑名單關鍵字「interim」 |
| 00941中國移動 | 00941_quarter_2026Q1.md | 年報／季報／公告／財報 | 黑名單關鍵字「quarter」 |
| 00941中國移動 | 202610231417.md | 年報／季報／公告／財報 | 黑名單樣式 `^\d{8,}\.md$` |
| 00941中國移動 | 2026_PublicOpinion.md | 本 Skill 的輸出檔（不併入、不刪除） | §3.1-D |
| 00941中國移動 | AnalysisResult.md | 分析報告／系統檔 | 黑名單樣式 `(?i)analysis\|_summary_\|conversion_summary\|_reconciliation_` |
| 00941中國移動 | sector.md | 分析報告／系統檔 | 黑名單樣式 `(?i)^(readme\|index\|prompt\|agents\|claude\|orange\|sector)\.md$` |
| 01044恒安國際 | 01044_AnnualReport_2024.md | 年報／季報／公告／財報 | 黑名單關鍵字「annual」 |
| 01044恒安國際 | 01044_AnnualReport_2025.md | 年報／季報／公告／財報 | 黑名單關鍵字「annual」 |
| 01044恒安國際 | 01044_Quarter_2026Q2.md | 年報／季報／公告／財報 | 黑名單關鍵字「quarter」 |
| 01044恒安國際 | 2026_PublicOpinion.md | 本 Skill 的輸出檔（不併入、不刪除） | §3.1-D |
| 01044恒安國際 | AnalysisResult.md | 分析報告／系統檔 | 黑名單樣式 `(?i)analysis\|_summary_\|conversion_summary\|_reconciliation_` |
| 01044恒安國際 | sector.md | 分析報告／系統檔 | 黑名單樣式 `(?i)^(readme\|index\|prompt\|agents\|claude\|orange\|sector)\.md$` |
| 01426春泉Reit | 01426_InterimReport_2026.md | 年報／季報／公告／財報 | 黑名單關鍵字「interim」 |
| 01426春泉Reit | 01426_InterimResults_2026.md | 年報／季報／公告／財報 | 黑名單關鍵字「interim」 |
| 01426春泉Reit | 01426_Quarter_2026Q2_OpStats.md | 年報／季報／公告／財報 | 黑名單關鍵字「quarter」 |
| 01426春泉Reit | 01426_Quarter_2026Q3_OpStats.md | 年報／季報／公告／財報 | 黑名單關鍵字「quarter」 |
| 01426春泉Reit | 2025042201223.md | 年報／季報／公告／財報 | 黑名單樣式 `^\d{8,}\.md$` |
| 01426春泉Reit | 20260324以春泉產業信託的基金單位及現金形式向春泉資產管理有限公司支付基本費用及浮動費用.md | 年報／季報／公告／財報 | 黑名單樣式 `^\d{8}(?![_\-\d])` |
| 01426春泉Reit | 2026042200516.md | 年報／季報／公告／財報 | 黑名單樣式 `^\d{8,}\.md$` |
| 01426春泉Reit | 202606_InvestmentAnalysis.md | 分析報告／系統檔 | 黑名單樣式 `(?i)analysis\|_summary_\|conversion_summary\|_reconciliation_` |
| 01426春泉Reit | 2026_PublicOpinion.md | 本 Skill 的輸出檔（不併入、不刪除） | §3.1-D |
| 01426春泉Reit | AnalysisResult.md | 分析報告／系統檔 | 黑名單樣式 `(?i)analysis\|_summary_\|conversion_summary\|_reconciliation_` |
| 01426春泉Reit | ltn20131205481.md | 年報／季報／公告／財報 | 黑名單樣式 `^ltn\d+\.md$` |
| 01426春泉Reit | sector.md | 分析報告／系統檔 | 黑名單樣式 `(?i)^(readme\|index\|prompt\|agents\|claude\|orange\|sector)\.md$` |
| 01816中廣核電力 | 01816_AnnualReport_2024.md | 年報／季報／公告／財報 | 黑名單關鍵字「annual」 |
| 01816中廣核電力 | 01816_AnnualReport_2025.md | 年報／季報／公告／財報 | 黑名單關鍵字「annual」 |
| 01816中廣核電力 | 01816_Quarter_2026H1.md | 年報／季報／公告／財報 | 黑名單關鍵字「quarter」 |
| 01816中廣核電力 | 01816_Quarter_2026Q1.md | 年報／季報／公告／財報 | 黑名單關鍵字「quarter」 |
| 01816中廣核電力 | 01816_Quarter_2026Q3.md | 年報／季報／公告／財報 | 黑名單關鍵字「quarter」 |
| 01816中廣核電力 | 202610112257.md | 年報／季報／公告／財報 | 黑名單樣式 `^\d{8,}\.md$` |
| 01816中廣核電力 | 202610251757.md | 年報／季報／公告／財報 | 黑名單樣式 `^\d{8,}\.md$` |
| 01816中廣核電力 | 2026_PublicOpinion.md | 本 Skill 的輸出檔（不併入、不刪除） | §3.1-D |
| 01816中廣核電力 | AnalysisResult.md | 分析報告／系統檔 | 黑名單樣式 `(?i)analysis\|_summary_\|conversion_summary\|_reconciliation_` |
| 01816中廣核電力 | sector.md | 分析報告／系統檔 | 黑名單樣式 `(?i)^(readme\|index\|prompt\|agents\|claude\|orange\|sector)\.md$` |
| 02318中國平安 | 02318_AnnualReport_2024.md | 年報／季報／公告／財報 | 黑名單關鍵字「annual」 |
| 02318中國平安 | 02318_AnnualReport_2025.md | 年報／季報／公告／財報 | 黑名單關鍵字「annual」 |
| 02318中國平安 | 02318_Interim_2026.md | 年報／季報／公告／財報 | 黑名單關鍵字「interim」 |
| 02318中國平安 | 02318_Quarter_2026H1.md | 年報／季報／公告／財報 | 黑名單關鍵字「quarter」 |
| 02318中國平安 | 02318_Quarter_2026Q3.md | 年報／季報／公告／財報 | 黑名單關鍵字「quarter」 |
| 02318中國平安 | 02318_interim_2025.md | 年報／季報／公告／財報 | 黑名單關鍵字「interim」 |
| 02318中國平安 | 02318_quarter_2026Q1.md | 年報／季報／公告／財報 | 黑名單關鍵字「quarter」 |
| 02318中國平安 | 202610291241.md | 年報／季報／公告／財報 | 黑名單樣式 `^\d{8,}\.md$` |
| 02318中國平安 | 2026_PublicOpinion.md | 本 Skill 的輸出檔（不併入、不刪除） | §3.1-D |
| 02318中國平安 | AnalysisResult.md | 分析報告／系統檔 | 黑名單樣式 `(?i)analysis\|_summary_\|conversion_summary\|_reconciliation_` |
| 02318中國平安 | sector.md | 分析報告／系統檔 | 黑名單樣式 `(?i)^(readme\|index\|prompt\|agents\|claude\|orange\|sector)\.md$` |
| 02633雅各臣科研製藥 | 02633_AnnualReport_2025.md | 年報／季報／公告／財報 | 黑名單關鍵字「annual」 |
| 02633雅各臣科研製藥 | 02633_AnnualReport_2026.md | 年報／季報／公告／財報 | 黑名單關鍵字「annual」 |
| 02633雅各臣科研製藥 | 02633_Quarter_2026Q2.md | 年報／季報／公告／財報 | 黑名單關鍵字「quarter」 |
| 02633雅各臣科研製藥 | 02633_Quarter_2027H1_Results.md | 年報／季報／公告／財報 | 黑名單關鍵字「quarter」 |
| 02633雅各臣科研製藥 | 2026_PublicOpinion.md | 本 Skill 的輸出檔（不併入、不刪除） | §3.1-D |
| 02633雅各臣科研製藥 | AnalysisResult.md | 分析報告／系統檔 | 黑名單樣式 `(?i)analysis\|_summary_\|conversion_summary\|_reconciliation_` |
| 02633雅各臣科研製藥 | orange.md | 分析報告／系統檔 | 黑名單樣式 `(?i)^(readme\|index\|prompt\|agents\|claude\|orange\|sector)\.md$` |
| 02633雅各臣科研製藥 | sector.md | 分析報告／系統檔 | 黑名單樣式 `(?i)^(readme\|index\|prompt\|agents\|claude\|orange\|sector)\.md$` |
| 03606福耀玻璃 | 03606_AnnualReport_2024.md | 年報／季報／公告／財報 | 黑名單關鍵字「annual」 |
| 03606福耀玻璃 | 03606_AnnualReport_2025.md | 年報／季報／公告／財報 | 黑名單關鍵字「annual」 |
| 03606福耀玻璃 | 03606_Quarter_2026Q2.md | 年報／季報／公告／財報 | 黑名單關鍵字「quarter」 |
| 03606福耀玻璃 | 03606_Quarter_2026Q3.md | 年報／季報／公告／財報 | 黑名單關鍵字「quarter」 |
| 03606福耀玻璃 | 202610231416.md | 年報／季報／公告／財報 | 黑名單樣式 `^\d{8,}\.md$` |
| 03606福耀玻璃 | 2026_PublicOpinion.md | 本 Skill 的輸出檔（不併入、不刪除） | §3.1-D |
| 03606福耀玻璃 | AnalysisResult.md | 分析報告／系統檔 | 黑名單樣式 `(?i)analysis\|_summary_\|conversion_summary\|_reconciliation_` |
| 03606福耀玻璃 | Orange.md | 分析報告／系統檔 | 黑名單樣式 `(?i)^(readme\|index\|prompt\|agents\|claude\|orange\|sector)\.md$` |
| 03606福耀玻璃 | sector.md | 分析報告／系統檔 | 黑名單樣式 `(?i)^(readme\|index\|prompt\|agents\|claude\|orange\|sector)\.md$` |
| 1264德麥 | 1264_AnnualReport_2024.md | 年報／季報／公告／財報 | 黑名單關鍵字「annual」 |
| 1264德麥 | 1264_AnnualReport_2025.md | 年報／季報／公告／財報 | 黑名單關鍵字「annual」 |
| 1264德麥 | 1264_Quarter_2026Q2.md | 年報／季報／公告／財報 | 黑名單關鍵字「quarter」 |
| 1264德麥 | 1264_Quarter_2026Q3.md | 年報／季報／公告／財報 | 黑名單關鍵字「quarter」 |
| 1264德麥 | 2026_PublicOpinion.md | 本 Skill 的輸出檔（不併入、不刪除） | §3.1-D |
| 1264德麥 | AnalysisResult.md | 分析報告／系統檔 | 黑名單樣式 `(?i)analysis\|_summary_\|conversion_summary\|_reconciliation_` |
| 1264德麥 | sector.md | 分析報告／系統檔 | 黑名單樣式 `(?i)^(readme\|index\|prompt\|agents\|claude\|orange\|sector)\.md$` |
| 1521大億 | 1521_AnnualReport_2024.md | 年報／季報／公告／財報 | 黑名單關鍵字「annual」 |
| 1521大億 | 1521_AnnualReport_2025.md | 年報／季報／公告／財報 | 黑名單關鍵字「annual」 |
| 1521大億 | 1521_Quarter_2026Q3.md | 年報／季報／公告／財報 | 黑名單關鍵字「quarter」 |
| 1521大億 | 1521_QuarterlyReport_2026Q2.md | 年報／季報／公告／財報 | 黑名單關鍵字「quarter」 |
| 1521大億 | 2026_PublicOpinion.md | 本 Skill 的輸出檔（不併入、不刪除） | §3.1-D |
| 1521大億 | AnalysisResult.md | 分析報告／系統檔 | 黑名單樣式 `(?i)analysis\|_summary_\|conversion_summary\|_reconciliation_` |
| 1521大億 | sector.md | 分析報告／系統檔 | 黑名單樣式 `(?i)^(readme\|index\|prompt\|agents\|claude\|orange\|sector)\.md$` |
| 2245詠勝昌 | 2022年報2022_2245_20230613F04_20260420_120806.md | 年報／季報／公告／財報 | 黑名單關鍵字「年報」 |
| 2245詠勝昌 | 2023年報2023_2245_20240613F04_20260420_120744.md | 年報／季報／公告／財報 | 黑名單關鍵字「年報」 |
| 2245詠勝昌 | 2024_2245_20250611F04.md | 年報／季報／公告／財報 | 黑名單樣式 `(F04\|FE4\|FI4\|FE6)(_\|\.)` |
| 2245詠勝昌 | 2024年報2024_2245_20250611F04_20260420_120721.md | 年報／季報／公告／財報 | 黑名單關鍵字「年報」 |
| 2245詠勝昌 | 2025_2245_20260616F04.md | 年報／季報／公告／財報 | 黑名單樣式 `(F04\|FE4\|FI4\|FE6)(_\|\.)` |
| 2245詠勝昌 | 2026_PublicOpinion.md | 本 Skill 的輸出檔（不併入、不刪除） | §3.1-D |
| 2245詠勝昌 | 2245_Quarter_2026H1.md | 年報／季報／公告／財報 | 黑名單關鍵字「quarter」 |
| 2245詠勝昌 | AnalysisResult.md | 分析報告／系統檔 | 黑名單樣式 `(?i)analysis\|_summary_\|conversion_summary\|_reconciliation_` |
| 2245詠勝昌 | sector.md | 分析報告／系統檔 | 黑名單樣式 `(?i)^(readme\|index\|prompt\|agents\|claude\|orange\|sector)\.md$` |
| 2249湧盛 | 2025_2249_20260529F04_20260621_234744.md | 年報／季報／公告／財報 | 黑名單樣式 `(F04\|FE4\|FI4\|FE6)(_\|\.)` |
| 2249湧盛 | 202601_2249_AI1.md | 年報／季報／公告／財報 | 黑名單樣式 `_AI[0-9A-Z](_\|\.)` |
| 2249湧盛 | 2026_PublicOpinion.md | 本 Skill 的輸出檔（不併入、不刪除） | §3.1-D |
| 2249湧盛 | 2249_AnnualReport_2024.md | 年報／季報／公告／財報 | 黑名單關鍵字「annual」 |
| 2249湧盛 | 2249_Quarter_2026Q2.md | 年報／季報／公告／財報 | 黑名單關鍵字「quarter」 |
| 2249湧盛 | 2249_annual_2025.md | 年報／季報／公告／財報 | 黑名單關鍵字「annual」 |
| 2249湧盛 | 2249_quarter_2026Q1.md | 年報／季報／公告／財報 | 黑名單關鍵字「quarter」 |
| 2249湧盛 | AnalysisResult.md | 分析報告／系統檔 | 黑名單樣式 `(?i)analysis\|_summary_\|conversion_summary\|_reconciliation_` |
| 2249湧盛 | sector.md | 分析報告／系統檔 | 黑名單樣式 `(?i)^(readme\|index\|prompt\|agents\|claude\|orange\|sector)\.md$` |
| 2832台產 | 2026_PublicOpinion.md | 本 Skill 的輸出檔（不併入、不刪除） | §3.1-D |
| 2832台產 | 2832_AnnualReport_2024.md | 年報／季報／公告／財報 | 黑名單關鍵字「annual」 |
| 2832台產 | 2832_AnnualReport_2025.md | 年報／季報／公告／財報 | 黑名單關鍵字「annual」 |
| 2832台產 | 2832_Quarter_2026Q2.md | 年報／季報／公告／財報 | 黑名單關鍵字「quarter」 |
| 2832台產 | 2832_quarter_2026Q1.md | 年報／季報／公告／財報 | 黑名單關鍵字「quarter」 |
| 2832台產 | AnalysisResult.md | 分析報告／系統檔 | 黑名單樣式 `(?i)analysis\|_summary_\|conversion_summary\|_reconciliation_` |
| 2881富邦金 | 2024_2881_20250613F04.md | 年報／季報／公告／財報 | 黑名單樣式 `(F04\|FE4\|FI4\|FE6)(_\|\.)` |
| 2881富邦金 | 2025_2881_20260612F04.md | 年報／季報／公告／財報 | 黑名單樣式 `(F04\|FE4\|FI4\|FE6)(_\|\.)` |
| 2881富邦金 | 202601_2881_AI1.md | 年報／季報／公告／財報 | 黑名單樣式 `_AI[0-9A-Z](_\|\.)` |
| 2881富邦金 | 2026_PublicOpinion.md | 本 Skill 的輸出檔（不併入、不刪除） | §3.1-D |
| 2881富邦金 | 2881_Quarter_2026Q2.md | 年報／季報／公告／財報 | 黑名單關鍵字「quarter」 |
| 2881富邦金 | 2881_annual_2025.md | 年報／季報／公告／財報 | 黑名單關鍵字「annual」 |
| 2881富邦金 | AnalysisResult.md | 分析報告／系統檔 | 黑名單樣式 `(?i)analysis\|_summary_\|conversion_summary\|_reconciliation_` |
| 2881富邦金 | sector.md | 分析報告／系統檔 | 黑名單樣式 `(?i)^(readme\|index\|prompt\|agents\|claude\|orange\|sector)\.md$` |
| 2971ES-CON日本REIT | 2026_PublicOpinion.md | 本 Skill 的輸出檔（不併入、不刪除） | §3.1-D |
| 2971ES-CON日本REIT | 2971_AnnualReport_2025Jul.md | 年報／季報／公告／財報 | 黑名單關鍵字「annual」 |
| 2971ES-CON日本REIT | 2971_AnnualReport_2025Jul_EDINET.md | 年報／季報／公告／財報 | 黑名單關鍵字「annual」 |
| 2971ES-CON日本REIT | 2971_AnnualReport_2026Jan.md | 年報／季報／公告／財報 | 黑名單關鍵字「annual」 |
| 2971ES-CON日本REIT | 2971_AnnualReport_2026Jan_EDINET.md | 年報／季報／公告／財報 | 黑名單關鍵字「annual」 |
| 2971ES-CON日本REIT | 2971_AnnualReport_2026Jul.md | 年報／季報／公告／財報 | 黑名單關鍵字「annual」 |
| 2971ES-CON日本REIT | 2971_AnnualReport_2026Jul_EDINET.md | 年報／季報／公告／財報 | 黑名單關鍵字「annual」 |
| 2971ES-CON日本REIT | 2971_Presentation_2026Jul.md | 年報／季報／公告／財報 | 黑名單關鍵字「presentation」 |
| 2971ES-CON日本REIT | 2971_Quarter_2026Jul.md | 年報／季報／公告／財報 | 黑名單關鍵字「quarter」 |
| 2971ES-CON日本REIT | AnalysisResult.md | 分析報告／系統檔 | 黑名單樣式 `(?i)analysis\|_summary_\|conversion_summary\|_reconciliation_` |
| 2971ES-CON日本REIT | sector.md | 分析報告／系統檔 | 黑名單樣式 `(?i)^(readme\|index\|prompt\|agents\|claude\|orange\|sector)\.md$` |
| 2989東海道REIT | 2026_PublicOpinion.md | 本 Skill 的輸出檔（不併入、不刪除） | §3.1-D |
| 2989東海道REIT | 2989_AnnualReport_2025Jul.md | 年報／季報／公告／財報 | 黑名單關鍵字「annual」 |
| 2989東海道REIT | 2989_AnnualReport_2026Jan.md | 年報／季報／公告／財報 | 黑名單關鍵字「annual」 |
| 2989東海道REIT | 2989_AnnualReport_2026Jul.md | 年報／季報／公告／財報 | 黑名單關鍵字「annual」 |
| 2989東海道REIT | 2989_Presentation_2026Jul.md | 年報／季報／公告／財報 | 黑名單關鍵字「presentation」 |
| 2989東海道REIT | 2989_Quarter_2026Jul.md | 年報／季報／公告／財報 | 黑名單關鍵字「quarter」 |
| 2989東海道REIT | AnalysisResult.md | 分析報告／系統檔 | 黑名單樣式 `(?i)analysis\|_summary_\|conversion_summary\|_reconciliation_` |
| 2989東海道REIT | sector.md | 分析報告／系統檔 | 黑名單樣式 `(?i)^(readme\|index\|prompt\|agents\|claude\|orange\|sector)\.md$` |
| 3445RS | 2024有価証券報告書－第15期202401020241231.md | 年報／季報／公告／財報 | 黑名單關鍵字「有価証券報告書」 |
| 3445RS | 202611191231.md | 年報／季報／公告／財報 | 黑名單樣式 `^\d{8,}\.md$` |
| 3445RS | 202611261252.md | 年報／季報／公告／財報 | 黑名單樣式 `^\d{8,}\.md$` |
| 3445RS | 202611261254.md | 年報／季報／公告／財報 | 黑名單樣式 `^\d{8,}\.md$` |
| 3445RS | 2026_PublicOpinion.md | 本 Skill 的輸出檔（不併入、不刪除） | §3.1-D |
| 3445RS | 3445_AnnualReport_2025.md | 年報／季報／公告／財報 | 黑名單關鍵字「annual」 |
| 3445RS | 3445_Quarter_2026H1.md | 年報／季報／公告／財報 | 黑名單關鍵字「quarter」 |
| 3445RS | 3445_Quarter_2026Q2.md | 年報／季報／公告／財報 | 黑名單關鍵字「quarter」 |
| 3445RS | 3445_Quarter_2026Q3.md | 年報／季報／公告／財報 | 黑名單關鍵字「quarter」 |
| 3445RS | 3445_annual_2025.md | 年報／季報／公告／財報 | 黑名單關鍵字「annual」 |
| 3445RS | 3445_quarter_2026Q1.md | 年報／季報／公告／財報 | 黑名單關鍵字「quarter」 |
| 3445RS | 688432_AnnualReport_2024.md | 年報／季報／公告／財報 | 黑名單關鍵字「annual」 |
| 3445RS | 688432_AnnualReport_2025.md | 年報／季報／公告／財報 | 黑名單關鍵字「annual」 |
| 3445RS | 688432_Quarter_2026Q2.md | 年報／季報／公告／財報 | 黑名單關鍵字「quarter」 |
| 3445RS | 688432_Quarter_2026Q3.md | 年報／季報／公告／財報 | 黑名單關鍵字「quarter」 |
| 3445RS | AnalysisResult.md | 分析報告／系統檔 | 黑名單樣式 `(?i)analysis\|_summary_\|conversion_summary\|_reconciliation_` |
| 3445RS | sector.md | 分析報告／系統檔 | 黑名單樣式 `(?i)^(readme\|index\|prompt\|agents\|claude\|orange\|sector)\.md$` |
| 3451東誠REIT | 2026_PublicOpinion.md | 本 Skill 的輸出檔（不併入、不刪除） | §3.1-D |
| 3451東誠REIT | 3451_AnnualReport_2025Oct.md | 年報／季報／公告／財報 | 黑名單關鍵字「annual」 |
| 3451東誠REIT | 3451_AnnualReport_2026Apr.md | 年報／季報／公告／財報 | 黑名單關鍵字「annual」 |
| 3451東誠REIT | 3451_Presentation_2026Apr.md | 年報／季報／公告／財報 | 黑名單關鍵字「presentation」 |
| 3451東誠REIT | 3451_Quarter_2026Apr.md | 年報／季報／公告／財報 | 黑名單關鍵字「quarter」 |
| 3451東誠REIT | AnalysisResult.md | 分析報告／系統檔 | 黑名單樣式 `(?i)analysis\|_summary_\|conversion_summary\|_reconciliation_` |
| 3455醫療保健投資法人 | 2026_PublicOpinion.md | 本 Skill 的輸出檔（不併入、不刪除） | §3.1-D |
| 3455醫療保健投資法人 | 3455_AnnualReport_2025Jul.md | 年報／季報／公告／財報 | 黑名單關鍵字「annual」 |
| 3455醫療保健投資法人 | 3455_AnnualReport_2025Jul_EDINET.md | 年報／季報／公告／財報 | 黑名單關鍵字「annual」 |
| 3455醫療保健投資法人 | 3455_AnnualReport_2026Jan.md | 年報／季報／公告／財報 | 黑名單關鍵字「annual」 |
| 3455醫療保健投資法人 | 3455_AnnualReport_2026Jan_EDINET.md | 年報／季報／公告／財報 | 黑名單關鍵字「annual」 |
| 3455醫療保健投資法人 | 3455_AnnualReport_2026Jul.md | 年報／季報／公告／財報 | 黑名單關鍵字「annual」 |
| 3455醫療保健投資法人 | 3455_AnnualReport_2026Jul_EDINET.md | 年報／季報／公告／財報 | 黑名單關鍵字「annual」 |
| 3455醫療保健投資法人 | 3455_Presentation_2026Jul.md | 年報／季報／公告／財報 | 黑名單關鍵字「presentation」 |
| 3455醫療保健投資法人 | 3455_Quarter_2026Jul.md | 年報／季報／公告／財報 | 黑名單關鍵字「quarter」 |
| 3455醫療保健投資法人 | AnalysisResult.md | 分析報告／系統檔 | 黑名單樣式 `(?i)analysis\|_summary_\|conversion_summary\|_reconciliation_` |
| 3455醫療保健投資法人 | sector.md | 分析報告／系統檔 | 黑名單樣式 `(?i)^(readme\|index\|prompt\|agents\|claude\|orange\|sector)\.md$` |
| 3492MIRARTH | 2026_PublicOpinion.md | 本 Skill 的輸出檔（不併入、不刪除） | §3.1-D |
| 3492MIRARTH | 3492_AnnualReport_2026Aug.md | 年報／季報／公告／財報 | 黑名單關鍵字「annual」 |
| 3492MIRARTH | 3492_AnnualReport_2026Feb.md | 年報／季報／公告／財報 | 黑名單關鍵字「annual」 |
| 3492MIRARTH | 3492_Presentation_2026Aug.md | 年報／季報／公告／財報 | 黑名單關鍵字「presentation」 |
| 3492MIRARTH | 3492_Quarter_2025Aug.md | 年報／季報／公告／財報 | 黑名單關鍵字「quarter」 |
| 3492MIRARTH | 3492_Quarter_2026Aug.md | 年報／季報／公告／財報 | 黑名單關鍵字「quarter」 |
| 3492MIRARTH | AnalysisResult.md | 分析報告／系統檔 | 黑名單樣式 `(?i)analysis\|_summary_\|conversion_summary\|_reconciliation_` |
| 3492MIRARTH | sector.md | 分析報告／系統檔 | 黑名單樣式 `(?i)^(readme\|index\|prompt\|agents\|claude\|orange\|sector)\.md$` |
| 4417金洲 | 2026_PublicOpinion.md | 本 Skill 的輸出檔（不併入、不刪除） | §3.1-D |
| 4417金洲 | 4417_2024_annual_report.md | 年報／季報／公告／財報 | 黑名單關鍵字「annual」 |
| 4417金洲 | 4417_2025_annual_report.md | 年報／季報／公告／財報 | 黑名單關鍵字「annual」 |
| 4417金洲 | 4417_2026Q1_quarterly_report.md | 年報／季報／公告／財報 | 黑名單關鍵字「quarter」 |
| 4417金洲 | 4417_IRPresentation_20260915.md | 年報／季報／公告／財報 | 黑名單關鍵字「presentation」 |
| 4417金洲 | 4417_Quarter_2026Q2.md | 年報／季報／公告／財報 | 黑名單關鍵字「quarter」 |
| 4417金洲 | AnalysisResult.md | 分析報告／系統檔 | 黑名單樣式 `(?i)analysis\|_summary_\|conversion_summary\|_reconciliation_` |
| 4979OAT | 2026_PublicOpinion.md | 本 Skill 的輸出檔（不併入、不刪除） | §3.1-D |
| 4979OAT | 4979_AnnualReport_2024.md | 年報／季報／公告／財報 | 黑名單關鍵字「annual」 |
| 4979OAT | 4979_AnnualReport_2025.md | 年報／季報／公告／財報 | 黑名單關鍵字「annual」 |
| 4979OAT | 4979_Quarter_2026Q2.md | 年報／季報／公告／財報 | 黑名單關鍵字「quarter」 |
| 4979OAT | 4979_Quarter_2026Q3.md | 年報／季報／公告／財報 | 黑名單關鍵字「quarter」 |
| 4979OAT | AnalysisResult.md | 分析報告／系統檔 | 黑名單樣式 `(?i)analysis\|_summary_\|conversion_summary\|_reconciliation_` |
| 4979OAT | sector.md | 分析報告／系統檔 | 黑名單樣式 `(?i)^(readme\|index\|prompt\|agents\|claude\|orange\|sector)\.md$` |
| 6121新普 | 2024_6121_20250529FE4_20260623_014337.md | 年報／季報／公告／財報 | 黑名單樣式 `(F04\|FE4\|FI4\|FE6)(_\|\.)` |
| 6121新普 | 202504_6121_AIA_20260623_015317.md | 年報／季報／公告／財報 | 黑名單樣式 `_AI[0-9A-Z](_\|\.)` |
| 6121新普 | 202504_6121_AIC_20260623_015321.md | 年報／季報／公告／財報 | 黑名單樣式 `_AI[0-9A-Z](_\|\.)` |
| 6121新普 | 2025_6121_20260529FE4_20260623_014508.md | 年報／季報／公告／財報 | 黑名單樣式 `(F04\|FE4\|FI4\|FE6)(_\|\.)` |
| 6121新普 | 202601_6121_AI1_20260623_014115.md | 年報／季報／公告／財報 | 黑名單樣式 `_AI[0-9A-Z](_\|\.)` |
| 6121新普 | 2026_PublicOpinion.md | 本 Skill 的輸出檔（不併入、不刪除） | §3.1-D |
| 6121新普 | 6121_Quarter_2026Q2.md | 年報／季報／公告／財報 | 黑名單關鍵字「quarter」 |
| 6121新普 | AnalysisResult.md | 分析報告／系統檔 | 黑名單樣式 `(?i)analysis\|_summary_\|conversion_summary\|_reconciliation_` |
| 6279胡連 | 2026_PublicOpinion.md | 本 Skill 的輸出檔（不併入、不刪除） | §3.1-D |
| 6279胡連 | 6279_AnnualReport_2024.md | 年報／季報／公告／財報 | 黑名單關鍵字「annual」 |
| 6279胡連 | 6279_AnnualReport_2025.md | 年報／季報／公告／財報 | 黑名單關鍵字「annual」 |
| 6279胡連 | 6279_Quarter_2026Q2.md | 年報／季報／公告／財報 | 黑名單關鍵字「quarter」 |
| 6279胡連 | 6279_Quarter_2026Q3.md | 年報／季報／公告／財報 | 黑名單關鍵字「quarter」 |
| 6279胡連 | AnalysisResult.md | 分析報告／系統檔 | 黑名單樣式 `(?i)analysis\|_summary_\|conversion_summary\|_reconciliation_` |
| 6279胡連 | sector.md | 分析報告／系統檔 | 黑名單樣式 `(?i)^(readme\|index\|prompt\|agents\|claude\|orange\|sector)\.md$` |
| 7203Toyota | 2026_PublicOpinion.md | 本 Skill 的輸出檔（不併入、不刪除） | §3.1-D |
| 7203Toyota | 7203_AnnualReport_2025.md | 年報／季報／公告／財報 | 黑名單關鍵字「annual」 |
| 7203Toyota | 7203_AnnualReport_2026.md | 年報／季報／公告／財報 | 黑名單關鍵字「annual」 |
| 7203Toyota | 7203_FY2025_annual_results.md | 年報／季報／公告／財報 | 黑名單關鍵字「annual」 |
| 7203Toyota | 7203_FY2026_Q3_results.md | 年報／季報／公告／財報 | 黑名單樣式 `(?<![A-Za-z])[Qq][1-4](?![A-Za-z])` |
| 7203Toyota | 7203_FY2026_annual_results.md | 年報／季報／公告／財報 | 黑名單關鍵字「annual」 |
| 7203Toyota | 7203_Quarter_2027H1.md | 年報／季報／公告／財報 | 黑名單關鍵字「quarter」 |
| 7203Toyota | 7203_Quarter_2027Q1.md | 年報／季報／公告／財報 | 黑名單關鍵字「quarter」 |
| 7203Toyota | 7203_Quarter_2027Q2.md | 年報／季報／公告／財報 | 黑名單關鍵字「quarter」 |
| 7203Toyota | AnalysisResult.md | 分析報告／系統檔 | 黑名單樣式 `(?i)analysis\|_summary_\|conversion_summary\|_reconciliation_` |
| 7203Toyota | sector.md | 分析報告／系統檔 | 黑名單樣式 `(?i)^(readme\|index\|prompt\|agents\|claude\|orange\|sector)\.md$` |
| 8433弘帆 | 202504_8433_AI1_20260522_011705.md | 年報／季報／公告／財報 | 黑名單樣式 `_AI[0-9A-Z](_\|\.)` |
| 8433弘帆 | 202504_8433_AI3_20260522_011719.md | 年報／季報／公告／財報 | 黑名單樣式 `_AI[0-9A-Z](_\|\.)` |
| 8433弘帆 | 2025_8433_20260618F04.md | 年報／季報／公告／財報 | 黑名單樣式 `(F04\|FE4\|FI4\|FE6)(_\|\.)` |
| 8433弘帆 | 202601_8433_AI1_20260522_011635.md | 年報／季報／公告／財報 | 黑名單樣式 `_AI[0-9A-Z](_\|\.)` |
| 8433弘帆 | 2026_PublicOpinion.md | 本 Skill 的輸出檔（不併入、不刪除） | §3.1-D |
| 8433弘帆 | 8433_AnnualReport_2024.md | 年報／季報／公告／財報 | 黑名單關鍵字「annual」 |
| 8433弘帆 | 8433_Quarter_2026Q2.md | 年報／季報／公告／財報 | 黑名單關鍵字「quarter」 |
| 8433弘帆 | 8433_Quarter_2026Q3.md | 年報／季報／公告／財報 | 黑名單關鍵字「quarter」 |
| 8433弘帆 | 8433_annual_2024.md | 年報／季報／公告／財報 | 黑名單關鍵字「annual」 |
| 8433弘帆 | 8433_annual_2025.md | 年報／季報／公告／財報 | 黑名單關鍵字「annual」 |
| 8433弘帆 | 8433_quarter_2026Q1.md | 年報／季報／公告／財報 | 黑名單關鍵字「quarter」 |
| 8433弘帆 | AnalysisResult.md | 分析報告／系統檔 | 黑名單樣式 `(?i)analysis\|_summary_\|conversion_summary\|_reconciliation_` |
| 8433弘帆 | Orange.md | 分析報告／系統檔 | 黑名單樣式 `(?i)^(readme\|index\|prompt\|agents\|claude\|orange\|sector)\.md$` |
| 87001匯賢Reit | 20240415_2023年年報.md | 年報／季報／公告／財報 | 黑名單關鍵字「年報」 |
| 87001匯賢Reit | 20250424_2024年年報.md | 年報／季報／公告／財報 | 黑名單關鍵字「年報」 |
| 87001匯賢Reit | 20250828二零二五年中期報告.md | 年報／季報／公告／財報 | 黑名單關鍵字「中期報告」 |
| 87001匯賢Reit | 20260423_2025年年報.md | 年報／季報／公告／財報 | 黑名單關鍵字「年報」 |
| 87001匯賢Reit | 20260811_2026年中期業績公告.md | 年報／季報／公告／財報 | 黑名單關鍵字「公告」 |
| 87001匯賢Reit | 202610112250.md | 年報／季報／公告／財報 | 黑名單樣式 `^\d{8,}\.md$` |
| 87001匯賢Reit | 2026120412.md | 年報／季報／公告／財報 | 黑名單樣式 `^\d{8,}\.md$` |
| 87001匯賢Reit | 2026_PublicOpinion.md | 本 Skill 的輸出檔（不併入、不刪除） | §3.1-D |
| 87001匯賢Reit | 87001_Quarter_2026Q2.md | 年報／季報／公告／財報 | 黑名單關鍵字「quarter」 |
| 87001匯賢Reit | AnalysisResult.md | 分析報告／系統檔 | 黑名單樣式 `(?i)analysis\|_summary_\|conversion_summary\|_reconciliation_` |
| 87001匯賢Reit | Orange.md | 分析報告／系統檔 | 黑名單樣式 `(?i)^(readme\|index\|prompt\|agents\|claude\|orange\|sector)\.md$` |
| 9435光通訊 | 202406有価証券報告書－第37期(20230401－20240331).md | 年報／季報／公告／財報 | 黑名單關鍵字「有価証券報告書」 |
| 9435光通訊 | 202506有価証券報告書－第38期(20240401－20250331).md | 年報／季報／公告／財報 | 黑名單關鍵字「有価証券報告書」 |
| 9435光通訊 | 20260513_2026年3月期決算短信.md | 年報／季報／公告／財報 | 黑名單關鍵字「決算短信」 |
| 9435光通訊 | 20260513_2026年3月期決算説明資料.md | 年報／季報／公告／財報 | 黑名單關鍵字「決算説明」 |
| 9435光通訊 | 202606有価証券報告書－第39期(20250401－20260331).md | 年報／季報／公告／財報 | 黑名單關鍵字「有価証券報告書」 |
| 9435光通訊 | 20260813_2027年3月期第1四半期決算説明資料.md | 年報／季報／公告／財報 | 黑名單關鍵字「四半期」 |
| 9435光通訊 | 202611191236.md | 年報／季報／公告／財報 | 黑名單樣式 `^\d{8,}\.md$` |
| 9435光通訊 | 2026_PublicOpinion.md | 本 Skill 的輸出檔（不併入、不刪除） | §3.1-D |
| 9435光通訊 | 2026年3月期決算短信〔IFRS〕(連結)（1500）.md | 年報／季報／公告／財報 | 黑名單關鍵字「決算短信」 |
| 9435光通訊 | 2026年3月期第3四半期決算短信〔IFRS〕(連結)（1500）.md | 年報／季報／公告／財報 | 黑名單關鍵字「四半期」 |
| 9435光通訊 | 9435_Quarter_2027H1.md | 年報／季報／公告／財報 | 黑名單關鍵字「quarter」 |
| 9435光通訊 | 9435_Quarter_2027Q1.md | 年報／季報／公告／財報 | 黑名單關鍵字「quarter」 |
| 9435光通訊 | AnalysisResult.md | 分析報告／系統檔 | 黑名單樣式 `(?i)analysis\|_summary_\|conversion_summary\|_reconciliation_` |
| 9435光通訊 | sector.md | 分析報告／系統檔 | 黑名單樣式 `(?i)^(readme\|index\|prompt\|agents\|claude\|orange\|sector)\.md$` |
| AES-KY | 2024_6781_20250528FE6_20260819_231851.md | 年報／季報／公告／財報 | 黑名單樣式 `(F04\|FE4\|FI4\|FE6)(_\|\.)` |
| AES-KY | 2025_6781_20260528FE4_20260819_231952.md | 年報／季報／公告／財報 | 黑名單樣式 `(F04\|FE4\|FI4\|FE6)(_\|\.)` |
| AES-KY | 2026_PublicOpinion.md | 本 Skill 的輸出檔（不併入、不刪除） | §3.1-D |
| AES-KY | 6781_Quarter_2026Q1.md | 年報／季報／公告／財報 | 黑名單關鍵字「quarter」 |
| AES-KY | 6781_Quarter_2026Q2.md | 年報／季報／公告／財報 | 黑名單關鍵字「quarter」 |
| AES-KY | AnalysisResult.md | 分析報告／系統檔 | 黑名單樣式 `(?i)analysis\|_summary_\|conversion_summary\|_reconciliation_` |
| CF | 2026_PublicOpinion.md | 本 Skill 的輸出檔（不併入、不刪除） | §3.1-D |
| CF | AnalysisResult.md | 分析報告／系統檔 | 黑名單樣式 `(?i)analysis\|_summary_\|conversion_summary\|_reconciliation_` |
| CF | CF_AnnualReport_2024.md | 年報／季報／公告／財報 | 黑名單關鍵字「annual」 |
| CF | CF_AnnualReport_2025.md | 年報／季報／公告／財報 | 黑名單關鍵字「annual」 |
| CF | CF_Quarter_2026Q2.md | 年報／季報／公告／財報 | 黑名單關鍵字「quarter」 |
| CF | CF_Quarter_2026Q3.md | 年報／季報／公告／財報 | 黑名單關鍵字「quarter」 |
| CF | orange.md | 分析報告／系統檔 | 黑名單樣式 `(?i)^(readme\|index\|prompt\|agents\|claude\|orange\|sector)\.md$` |
| CF | sector.md | 分析報告／系統檔 | 黑名單樣式 `(?i)^(readme\|index\|prompt\|agents\|claude\|orange\|sector)\.md$` |
| EVTC | 20260627.md | 年報／季報／公告／財報 | 黑名單樣式 `^\d{8,}\.md$` |
| EVTC | 2026_PublicOpinion.md | 本 Skill 的輸出檔（不併入、不刪除） | §3.1-D |
| EVTC | AnalysisResult.md | 分析報告／系統檔 | 黑名單樣式 `(?i)analysis\|_summary_\|conversion_summary\|_reconciliation_` |
| EVTC | EVTC_Analysis.md | 分析報告／系統檔 | 黑名單樣式 `(?i)analysis\|_summary_\|conversion_summary\|_reconciliation_` |
| EVTC | EVTC_AnnualReport_2024.md | 年報／季報／公告／財報 | 黑名單關鍵字「annual」 |
| EVTC | EVTC_AnnualReport_2025.md | 年報／季報／公告／財報 | 黑名單關鍵字「annual」 |
| EVTC | EVTC_Quarter_2026Q2.md | 年報／季報／公告／財報 | 黑名單關鍵字「quarter」 |
| EVTC | EVTC_Quarter_2026Q3.md | 年報／季報／公告／財報 | 黑名單關鍵字「quarter」 |
| EVTC | EVTC_stock_drop_analysis20260622.md | 分析報告／系統檔 | 黑名單樣式 `(?i)analysis\|_summary_\|conversion_summary\|_reconciliation_` |
| EVTC | evtc-20241231.md | 年報／季報／公告／財報 | 黑名單樣式 `^[a-z]{2,6}-\d{8}\.md$` |
| EVTC | evtc-20251231.md | 年報／季報／公告／財報 | 黑名單樣式 `^[a-z]{2,6}-\d{8}\.md$` |
| EVTC | evtc-20260331.md | 年報／季報／公告／財報 | 黑名單樣式 `^[a-z]{2,6}-\d{8}\.md$` |
| EVTC | evtc-20260630.md | 年報／季報／公告／財報 | 黑名單樣式 `^[a-z]{2,6}-\d{8}\.md$` |
| EVTC | sector.md | 分析報告／系統檔 | 黑名單樣式 `(?i)^(readme\|index\|prompt\|agents\|claude\|orange\|sector)\.md$` |
| UHS | 202606_Official_IR.md | 年報／季報／公告／財報 | 黑名單關鍵字「official_ir」 |
| UHS | 202607_Official_IR.md | 年報／季報／公告／財報 | 黑名單關鍵字「official_ir」 |
| UHS | 2026_PublicOpinion.md | 本 Skill 的輸出檔（不併入、不刪除） | §3.1-D |
| UHS | AnalysisResult.md | 分析報告／系統檔 | 黑名單樣式 `(?i)analysis\|_summary_\|conversion_summary\|_reconciliation_` |
| UHS | Orange.md | 分析報告／系統檔 | 黑名單樣式 `(?i)^(readme\|index\|prompt\|agents\|claude\|orange\|sector)\.md$` |
| UHS | UHS_10K_2024-12-31.md | 年報／季報／公告／財報 | 黑名單關鍵字「10k」 |
| UHS | UHS_10K_2025-12-31.md | 年報／季報／公告／財報 | 黑名單關鍵字「10k」 |
| UHS | UHS_10Q_2026-03-31.md | 年報／季報／公告／財報 | 黑名單關鍵字「10q」 |
| UHS | UHS_10Q_2026-06-30.md | 年報／季報／公告／財報 | 黑名單關鍵字「10q」 |
| UHS | UHS_10Q_2026-09-30.md | 年報／季報／公告／財報 | 黑名單關鍵字「10q」 |
| UHS | sector.md | 分析報告／系統檔 | 黑名單樣式 `(?i)^(readme\|index\|prompt\|agents\|claude\|orange\|sector)\.md$` |


## Section 4 — 人工確認清單

| 公司 | 檔名 | 判定困難的原因 | 建議 |
| :--- | :--- | :--- | :--- |
| 87001匯賢Reit | 2026120312_1.md | 前 60 行與中段皆無明確特徵 | 請人工確認後手動歸檔或刪除 |


## Section 5 — 錯誤與跳過

（無）


## 附註

（無）


## 復原指引

```bash
git checkout HEAD -- "<公司資料夾>/<被刪檔名>"
```
