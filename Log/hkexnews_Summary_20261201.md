# HKEXnews 執行報告 2026-11-30

## 20:02:56 — 02318 中國平安 / PING AN

- 指令：`hkexnews.py download --code 02318`
- 掃描：近 1000 天；決算月 12 月（標題日期）；請求 2 次、重試 0 次；5 秒
- 輸出資料夾：`02318中國平安`
- 文件：
  - 2026-04-28 `2026042803045` 年報（英文）期末 2025-12-31 「Annual Report 2025」 → `02318_AnnualReport_2025.pdf`：downloaded（既有 02318_annual_2025.md 是中文版 → 補抓英文版；6414 KB）｜https://www1.hkexnews.hk/listedco/listconews/sehk/2026/0428/2026042803045.pdf
  - 2025-04-16 `2025041600852` 年報（英文）期末 2024-12-31 「Annual Report 2024」 → `02318_AnnualReport_2024.pdf`：downloaded（既有 02318_annual_2024.md 是中文版 → 補抓英文版；16765 KB）｜https://www1.hkexnews.hk/listedco/listconews/sehk/2025/0416/2025041600852.pdf
  - 2026-09-10 `2026091000011` 中期報告（英文）期末 2026-06-30 「Interim Report 2026」 → `02318_Quarter_2026H1.pdf`：skipped（已存在 02318_Quarter_2026H1.md（英文））｜https://www1.hkexnews.hk/listedco/listconews/sehk/2026/0910/2026091000011.pdf
  - 2026-10-28 `2026102800402` 季度業績公告（英文）期末 2026-09-30 「Announcement of Unaudited Results for the Nine Months Ended September 30, 2026」 → `02318_Quarter_2026Q3.pdf`：skipped（已存在 02318_Quarter_2026Q3.md（英文））｜https://www1.hkexnews.hk/listedco/listconews/sehk/2026/1028/2026102800402.pdf
- 英文優先：2 份既有中文版已補抓英文版；verify 通過後用 `--prune-zh` 刪中文重複檔
- 下一步：Convert2md（`<SCOPE>` = `/home/user/FinancialReport/02318中國平安`）→ `hkexnews.py verify --code 02318 --prune-zh`

## 20:14:32 — verify 02318（02318中國平安）

- ✅ `02318_AnnualReport_2025.md`：OK（1015 KB，CID 0，英文）；已刪被取代的中文檔 02318_annual_2025.md
- ✅ `02318_AnnualReport_2024.md`：OK（1007 KB，CID 0，英文）；已刪被取代的中文檔 02318_annual_2024.md
- ✅ `02318_Quarter_2026H1.md`：OK（494 KB，CID 0，英文）（既有檔）
- ✅ `02318_Quarter_2026Q3.md`：OK（76 KB，CID 0，英文）（既有檔）

