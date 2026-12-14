# HKEXnews 執行報告 2026-12-15

## 20:01:58 — 87001 匯賢產業信託 / HUI XIAN REIT

- 指令：`hkexnews.py download --code 87001`
- 掃描：近 1000 天；決算月 12 月（標題日期）；請求 2 次、重試 0 次；5 秒
- 輸出資料夾：`87001匯賢Reit`
- 文件：
  - 2026-04-23 `2026042301399` 年報（英文）期末 2025-12-31 「ANNUAL REPORT 2025」 → `87001_AnnualReport_2025.pdf`：downloaded（既有 20260423_2025年年報.md 是中文版 → 補抓英文版；4866 KB）｜https://www1.hkexnews.hk/listedco/listconews/sehk/2026/0423/2026042301399.pdf
  - 2025-04-24 `2025042401271` 年報（英文）期末 2024-12-31 「ANNUAL REPORT 2024」 → `87001_AnnualReport_2024.pdf`：downloaded（既有 20250424_2024年年報.md 是中文版 → 補抓英文版；5686 KB）｜https://www1.hkexnews.hk/listedco/listconews/sehk/2025/0424/2025042401271.pdf
  - 2026-08-28 `2026082801043` 中期報告（英文）期末 2026-06-30 「2026 INTERIM REPORT」 → `87001_Quarter_2026H1.pdf`：skipped（已存在 87001_Quarter_2026Q2.md（英文））｜https://www1.hkexnews.hk/listedco/listconews/sehk/2026/0828/2026082801043.pdf
- 英文優先：2 份既有中文版已補抓英文版；verify 通過後用 `--prune-zh` 刪中文重複檔
- 缺口與原因：
  - 沒有比 87001_Quarter_2026H1（期末 2026-06-30）更新的業績公告
- 下一步：Convert2md（`<SCOPE>` = `/home/user/FinancialReport/87001匯賢Reit`）→ `hkexnews.py verify --code 87001 --prune-zh`

## 20:05:28 — verify 87001（87001匯賢Reit）

- ✅ `87001_AnnualReport_2025.md`：OK（549 KB，CID 0，英文）；已刪被取代的中文檔 20260423_2025年年報.md
- ✅ `87001_AnnualReport_2024.md`：OK（508 KB，CID 0，英文）；已刪被取代的中文檔 20250424_2024年年報.md
- ✅ `87001_Quarter_2026Q2.md`：OK（115 KB，CID 0，英文）（既有檔）

