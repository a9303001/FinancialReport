# MOPS 錯誤報告

> 由 `.claude/skills/mops/scripts/mops.py` 自動寫入，最新在最上面（最多 50 筆）。不含任何 token。
> 種類：`NETWORK`、`NOT_FOUND`、`AMBIGUOUS`、`PARSE_ERROR`（清單解析不到檔案）、`SIZE_MISMATCH`（落地檔大小與清單不同）、
> `APIFY_AUTH`／`APIFY_ERROR`、`NO_PLAN`、`LEARNED_CORRUPT`、`SCRIPT_BUG`／`SELFTEST_FAIL`（→ AI 依 SKILL.md §9 自我修正）。

<!-- entries -->
## 2026-12-10 20:09:48 — SELFTEST_FAIL

- 指令：`mops.py selftest --offline`（script v1.0.0，Python 3.13.18，linux）
- 錯誤：鏡像一致 SKILL.md：不同或缺檔 → 跑 collectStk selfcheck.py --fix 或手動複製 .claude 版；鏡像一致 references/sources.md：不同或缺檔 → 跑 collectStk selfcheck.py --fix 或手動複製 .claude 版；鏡像一致 scripts/mops.py：不同或缺檔 → 跑 collectStk selfcheck.py --fix 或手動複製 .claude 版
- 處理：**AI 必須依 SKILL.md §9 自我修正**（修 script／SKILL.md → selftest 全過 → 同步 .agents → §10 變更紀錄）
- 已解決（2026-12-10 20:12 UTC）：改 `.claude` 版後尚未同步鏡像所致；`collectStk selfcheck.py --fix` 同步後 `selftest --offline` 全部通過。

