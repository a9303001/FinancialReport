# HKEXnews 執行報告 2026-12-30

## 04:06:32 — 02633 雅各臣科研製藥 / JACOBSON PHARMA

- 指令：`hkexnews.py download --code 02633`
- 掃描：近 1000 天；決算月 3 月（標題日期）；請求 2 次、重試 0 次；6 秒
- 輸出資料夾：`02633雅各臣科研製藥`
- 文件：
  - 2026-07-16 `2026071601207` 年報（英文）期末 2026-03-31 「2025/2026 Annual Report」 → `02633_AnnualReport_2026.pdf`：skipped（已存在 02633_AnnualReport_2026.md（英文））｜https://www1.hkexnews.hk/listedco/listconews/sehk/2026/0716/2026071601207.pdf
  - 2025-07-03 `2025070301800` 年報（英文）期末 2025-03-31 「2024/2025 Annual Report」 → `02633_AnnualReport_2025.pdf`：skipped（已存在 02633_AnnualReport_2025.md（英文））｜https://www1.hkexnews.hk/listedco/listconews/sehk/2025/0703/2025070301800.pdf
  - 2026-12-18 `2026121800496` 中期報告（英文）期末 2026-09-30 「2026/2027 Interim Report」 → `02633_Quarter_2027H1.pdf`：downloaded（3028 KB）｜https://www1.hkexnews.hk/listedco/listconews/sehk/2026/1218/2026121800496.pdf
- 缺口與原因：
  - 沒有比 02633_Quarter_2027H1（期末 2026-09-30）更新的業績公告
- 下一步：Convert2md（`<SCOPE>` = `/home/user/FinancialReport/02633雅各臣科研製藥`）→ `hkexnews.py verify --code 02633 --prune-zh`

## 04:08:43 — verify 02633（02633雅各臣科研製藥）

- ✅ `02633_AnnualReport_2026.md`：OK（375 KB，CID 0，英文）（既有檔）
- ✅ `02633_AnnualReport_2025.md`：OK（403 KB，CID 0，英文）（既有檔）
- ✅ `02633_Quarter_2027H1.md`：OK（106 KB，CID 0，英文）

