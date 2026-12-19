# EDINET 執行報告 2026-12-20

## 20:07:20 — 4979 ＯＡＴアグリオ株式会社（E30697）

- 指令：`edinet.py download --code 4979`
- 掃描：申報窗口優先；掃 140 個平日（最舊 2025-02-27）；API 請求 0 次、429 重試 0 次；0 秒
- 輸出資料夾：`4979OAT`
- 年報 2/2 份；季/半期報 1/1 份
- 文件：
  - 2026-03-24 `S100XSHI` 有価証券報告書 2025-01-01~2025-12-31 → `4979_AnnualReport_2025.pdf`：skipped（已存在 4979_AnnualReport_2025.md）
  - 2025-03-25 `S100VG9P` 有価証券報告書 2024-01-01~2024-12-31 → `4979_AnnualReport_2024.pdf`：skipped（已存在 4979_AnnualReport_2024.md）
  - 2026-08-10 `S100YVNY` 半期報告書 2026-01-01~2026-12-31 → `4979_Quarter_2026H1.pdf`：downloaded（98 KB）
- 最新有報提出日：2026-03-24
- 缺口與原因：
  - 提醒：2024/4 起四半期報告書廢止，第 1／第 3 季只有 TDnet 決算短信（不在 EDINET）→ 最新單季請另抓 株探／IR Bank／公司 IR（collectStk §7.3）
- 下一步：Convert2md（`<SCOPE>` = `/home/user/FinancialReport/4979OAT`）→ `edinet.py verify --code 4979`

## 20:07:43 — verify 4979（4979OAT）

- ✅ `4979_AnnualReport_2025.md`：OK（401 KB，CID 0）（既有檔）
- ✅ `4979_AnnualReport_2024.md`：OK（390 KB，CID 0）（既有檔）
- ✅ `4979_Quarter_2026H1.md`：OK（45 KB，CID 0）

