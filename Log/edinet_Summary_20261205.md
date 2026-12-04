# EDINET 執行報告 2026-12-05

## 20:02:39 — 3445 株式会社ＲＳ　Ｔｅｃｈｎｏｌｏｇｉｅｓ（E31042）

- 指令：`edinet.py download --code 3445`
- 掃描：申報窗口優先；掃 120 個平日（最舊 2025-03-27）；API 請求 0 次、429 重試 0 次；0 秒
- 輸出資料夾：`3445RS`
- 年報 2/2 份；季/半期報 1/1 份
- 文件：
  - 2026-03-26 `S100XUA2` 有価証券報告書 2025-01-01~2025-12-31 → `3445_AnnualReport_2025.pdf`：skipped（已存在 3445_AnnualReport_2025.md）
  - 2025-03-31 `S100VINC` 有価証券報告書 2024-01-01~2024-12-31 → `3445_AnnualReport_2024.pdf`：skipped（已存在 2024有価証券報告書－第15期202401020241231.md）
  - 2026-08-13 `S100YWML` 半期報告書 2026-01-01~2026-12-31 → `3445_Quarter_2026H1.pdf`：downloaded（129 KB）
- 最新有報提出日：2026-03-26
- 缺口與原因：
  - 提醒：2024/4 起四半期報告書廢止，第 1／第 3 季只有 TDnet 決算短信（不在 EDINET）→ 最新單季請另抓 株探／IR Bank／公司 IR（collectStk §7.3）
- 下一步：Convert2md（`<SCOPE>` = `/home/user/FinancialReport/3445RS`）→ `edinet.py verify --code 3445`

## 20:02:55 — verify 3445（3445RS）

- ✅ `3445_AnnualReport_2025.md`：OK（424 KB，CID 0）（既有檔）
- ✅ `2024有価証券報告書－第15期202401020241231.md`：OK（373 KB，CID 0）（既有檔）
- ✅ `3445_Quarter_2026H1.md`：OK（53 KB，CID 0）

