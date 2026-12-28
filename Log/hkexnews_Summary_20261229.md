# HKEXnews 執行報告 2026-12-29

## 20:06:47 — 00883 中國海洋石油 / CNOOC

- 指令：`hkexnews.py download --code 00883`
- 掃描：近 1000 天；決算月 12 月（年報刊發月推估）；請求 2 次、重試 0 次；5 秒
- 輸出資料夾：`00883中國海洋石油`
- 文件：
  - 2026-04-09 `2026040900764` 年報（英文）期末 2025-12-31 「2025 Annual Report」 → `00883_AnnualReport_2025.pdf`：skipped（已存在 00883_AnnualReport_2025.md（英文））｜https://www1.hkexnews.hk/listedco/listconews/sehk/2026/0409/2026040900764.pdf
  - 2025-04-08 `2025040800613` 年報（英文）期末 2024-12-31 「2024 Annual Report」 → `00883_AnnualReport_2024.pdf`：skipped（已存在 00883_AnnualReport_2024.md（英文））｜https://www1.hkexnews.hk/listedco/listconews/sehk/2025/0408/2025040800613.pdf
  - 2026-09-08 `2026090800240` 中期報告（英文）期末 2026-06-30 「Interim Report 2026」 → `00883_Quarter_2026H1.pdf`：downloaded（2224 KB）｜https://www1.hkexnews.hk/listedco/listconews/sehk/2026/0908/2026090800240.pdf
  - 2026-10-30 `2026103000586` 季度業績公告（英文）期末 2026-09-30 「ANNOUNCEMENT Third Quarterly Report of 2026」 → `00883_Quarter_2026Q3.pdf`：downloaded（336 KB）｜https://www1.hkexnews.hk/listedco/listconews/sehk/2026/1030/2026103000586.pdf
- 下一步：Convert2md（`<SCOPE>` = `00883中國海洋石油`）→ `hkexnews.py verify --code 00883 --prune-zh`

## 20:09:35 — verify 00883（00883中國海洋石油）

- ✅ `00883_AnnualReport_2025.md`：OK（462 KB，CID 0，英文）（既有檔）
- ✅ `00883_AnnualReport_2024.md`：OK（480 KB，CID 0，英文）（既有檔）
- ✅ `00883_Quarter_2026H1.md`：OK（138 KB，CID 0，英文）
- ✅ `00883_Quarter_2026Q3.md`：OK（27 KB，CID 0，英文）

