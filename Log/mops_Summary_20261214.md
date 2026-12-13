# MOPS 執行報告 2026-12-13

## 20:02:24 — plan 6781 AES-KY（上市）

- 指令：`mops.py plan --code 6781 --out AES-KY`
- 清單來源：直連 doc.twse.com.tw；環境：open_ip；解析 42 個檔
- 年報 2/2、季報 1/1；語言偏好 zh
- 選定：
  - 6781_AnnualReport_2025       ← 2025_6781_20260528F04.pdf（4,483,092 bytes，上傳 2026-05-08，zh）：已有 2025_6781_20260528FE4_20260819_231952.md
  - 6781_AnnualReport_2024       ← 2024_6781_20250528F04.pdf（1,471,598 bytes，上傳 2025-05-09，zh）：已有 2024_6781_20250528FE6_20260819_231851.md
  - 6781_Quarter_2026Q3          ← 202603_6781_AI1.pdf（1,453,467 bytes，上傳 2026-11-16，zh／合併）：待下載
- 缺口：6781_Quarter_2026Q3 英文版尚未上傳（此公司英文版通常晚約 0 天）
- 下一步：download

## 20:02:28 — download 6781 AES-KY

- （script 沒有下載到新檔）
- 需 MCP：`202603_6781_AI1.pdf` → `6781_Quarter_2026Q3`

## 20:02:58 — ingest 6781

- ✅ `6781_Quarter_2026Q3.pdf` ← `/tmp/claude-0/-home-user-FinancialReport/1ed21c29-d5a6-51f3-9f69-91bff8b124da/scratchpad/dl_6781/apify_6781.json`（1,453,467 bytes；pdf.apify_raw_mcp）

## 20:03:13 — plan 6121 新普（上櫃）

- 指令：`mops.py plan --code 6121 --html /tmp/claude-0/-home-user-FinancialReport/1ed21c29-d5a6-51f3-9f69-91bff8b124da/scratchpad/mops6121/mops_6121_A115.html /tmp/claude-0/-home-user-FinancialReport/1ed21c29-d5a6-51f3-9f69-91bff8b124da/scratchpad/mops6121/mops_6121_A114.html /tmp/claude-0/-home-user-FinancialReport/1ed21c29-d5a6-51f3-9f69-91bff8b124da/scratchpad/mops6121/mops_6121_F115.html /tmp/claude-0/-home-user-FinancialReport/1ed21c29-d5a6-51f3-9f69-91bff8b124da/scratchpad/mops6121/mops_6121_F114.html`
- 清單來源：AI 提供的清單檔（list.firecrawl_stealth）；環境：blocked_ip；解析 35 個檔
- 年報 2/2、季報 1/1；語言偏好 zh
- 選定：
  - 6121_AnnualReport_2025       ← 2025_6121_20260529F04.pdf（1,064,393 bytes，上傳 2026-05-07，zh）：已有 2025_6121_20260529FE4_20260623_014508.md
  - 6121_AnnualReport_2024       ← 2024_6121_20250529F04.pdf（1,043,165 bytes，上傳 2025-05-09，zh）：已有 2024_6121_20250529FE4_20260623_014337.md
  - 6121_Quarter_2026Q3          ← 202603_6121_AI1.pdf（1,561,438 bytes，上傳 2026-11-13，zh／合併）：待下載
- 缺口：6121_Quarter_2026Q3 英文版尚未上傳（此公司英文版通常晚約 39 天）
- 下一步：download

## 20:03:16 — download 6121 新普

- （script 沒有下載到新檔）
- 需 MCP：`202603_6121_AI1.pdf` → `6121_Quarter_2026Q3`

## 20:03:34 — verify 6781（AES-KY）

- ✅ `2025_6781_20260528FE4_20260819_231952.md`：OK（283 KB，CID 0）（既有檔）
- ✅ `2024_6781_20250528FE6_20260819_231851.md`：OK（277 KB，CID 0）（既有檔）
- ✅ `6781_Quarter_2026Q3.md`：OK（113 KB，CID 0）；已補來源標頭

## 20:03:51 — ingest 6121

- ✅ `6121_Quarter_2026Q3.pdf` ← `/tmp/claude-0/-home-user-FinancialReport/1ed21c29-d5a6-51f3-9f69-91bff8b124da/scratchpad/dl6121/apify_6121.json`（1,561,438 bytes；pdf.apify_raw_mcp）

## 20:04:34 — verify 6121（6121新普）

- ✅ `2025_6121_20260529FE4_20260623_014508.md`：OK（281 KB，CID 0）（既有檔）
- ✅ `2024_6121_20250529FE4_20260623_014337.md`：OK（262 KB，CID 0）（既有檔）
- ✅ `6121_Quarter_2026Q3.md`：OK（144 KB，CID 0）；已補來源標頭

