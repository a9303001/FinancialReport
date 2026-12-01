# HKEXnews 執行報告 2026-12-02

## 20:02:02 — 00941 中國移動 / CHINA MOBILE

- 指令：`hkexnews.py download --code 00941`
- 掃描：近 1000 天；決算月 12 月（年報刊發月推估）；請求 2 次、重試 0 次；4 秒
- 輸出資料夾：`00941中國移動`
- 文件：
  - 2026-04-23 `2026042300752` 年報（英文）期末 2025-12-31 「Annual Report 2025」 → `00941_AnnualReport_2025.pdf`：skipped（已存在 00941_annual_2025.md（英文））｜https://www1.hkexnews.hk/listedco/listconews/sehk/2026/0423/2026042300752.pdf
  - 2025-04-11 `2025041100488` 年報（英文）期末 2024-12-31 「Annual Report 2024」 → `00941_AnnualReport_2024.pdf`：downloaded（既有 00941_annual_2024.md 是中文版 → 補抓英文版；9706 KB）｜https://www1.hkexnews.hk/listedco/listconews/sehk/2025/0411/2025041100488.pdf
  - 2026-08-27 `2026082700252` 中期報告（英文）期末 2026-06-30 「Interim Report 2026」 → `00941_Quarter_2026H1.pdf`：downloaded（既有 00941_Quarter_2026Q2.md 是中文版 → 補抓英文版；18690 KB）｜https://www1.hkexnews.hk/listedco/listconews/sehk/2026/0827/2026082700252.pdf
  - 2026-10-20 `2026102000963` 季度業績公告（英文）期末 2026-09-30 「RESULTS FOR THE FIRST THREE QUARTERS OF 2026」 → `00941_Quarter_2026Q3_EN.pdf`：downloaded（既有 00941_Quarter_2026Q3.md 是中文版 → 補抓英文版；107 KB）｜https://www1.hkexnews.hk/listedco/listconews/sehk/2026/1020/2026102000963.pdf
- 英文優先：3 份既有中文版已補抓英文版；verify 通過後用 `--prune-zh` 刪中文重複檔
- 下一步：Convert2md（`<SCOPE>` = `/home/user/FinancialReport/00941中國移動`）→ `hkexnews.py verify --code 00941 --prune-zh`

## 20:06:28 — verify 00941（00941中國移動）

- ✅ `00941_annual_2025.md`：OK（398 KB，CID 0，英文）（既有檔）
- ✅ `00941_AnnualReport_2024.md`：OK（438 KB，CID 0，英文）；已刪被取代的中文檔 00941_annual_2024.md
- ✅ `00941_Quarter_2026H1.md`：OK（122 KB，CID 0，英文）；已刪被取代的中文檔 00941_Quarter_2026Q2.md
- ✅ `00941_Quarter_2026Q3_EN.md`：OK（16 KB，CID 0，英文）；已刪被取代的中文檔 00941_Quarter_2026Q3.md；00941_Quarter_2026Q3_EN.md 改名為 00941_Quarter_2026Q3.md

