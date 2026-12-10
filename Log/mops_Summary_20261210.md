# MOPS 執行報告 2026-12-10

## 20:03:02 — plan 2881 富邦金（上市）

- 指令：`mops.py plan --code 2881 --html /tmp/claude-0/-home-user-FinancialReport/a788db29-efed-5a10-bf3d-7242c7b00eeb/scratchpad/mops_2881_A115.txt /tmp/claude-0/-home-user-FinancialReport/a788db29-efed-5a10-bf3d-7242c7b00eeb/scratchpad/mops_2881_A114.txt /tmp/claude-0/-home-user-FinancialReport/a788db29-efed-5a10-bf3d-7242c7b00eeb/scratchpad/mops_2881_F115.txt /tmp/claude-0/-home-user-FinancialReport/a788db29-efed-5a10-bf3d-7242c7b00eeb/scratchpad/mops_2881_F114.txt`
- 清單來源：AI 提供的清單檔（list.firecrawl_stealth）；環境：blocked_ip；解析 23 個檔
- 年報 2/2、季報 1/1；語言偏好 zh
- 選定：
  - 2881_AnnualReport_2025       ← 2025_2881_20260612F04.pdf（5,528,773 bytes，上傳 2026-05-15，zh）：已有 2025_2881_20260612F04.md
  - 2881_AnnualReport_2024       ← 2024_2881_20250613F04.pdf（5,771,182 bytes，上傳 2025-05-16，zh）：已有 2024_2881_20250613F04.md
  - 2881_Quarter_2026Q3          ← 202603_2881_AI1.pdf（3,570,030 bytes，上傳 2026-11-30，zh／合併）：待下載
- 缺口：2881_Quarter_2026Q3 英文版尚未上傳（此公司英文版通常晚約 32 天）
- 下一步：download

## 20:03:03 — download 2881 富邦金

- （script 沒有下載到新檔）
- 需 MCP：`202603_2881_AI1.pdf` → `2881_Quarter_2026Q3`

## 20:03:35 — ingest 2881

- ✅ `2881_Quarter_2026Q3.pdf` ← `/tmp/claude-0/-home-user-FinancialReport/a788db29-efed-5a10-bf3d-7242c7b00eeb/scratchpad/dl/apify_2881.json`（3,570,030 bytes；pdf.apify_raw_mcp）

## 20:07:50 — verify 2881（2881富邦金）

- ✅ `2025_2881_20260612F04.md`：OK（878 KB，CID 0）（既有檔）
- ✅ `2024_2881_20250613F04.md`：OK（1219 KB，CID 0）（既有檔）
- ✅ `2881_Quarter_2026Q3.md`：OK（985 KB，CID 0）；已補來源標頭

