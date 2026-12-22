# RewriteDocs 執行報告（2026-12-22，排程觸發）

## 1. 總覽

- 範圍內 50 個檔（根目錄 10 個 `.md`＋`llms.txt`、`.claude/skills` 39 個 `.md`）全部完整讀過一次。
- **這輪沒有整份重寫**：上一次完整重寫在 2026-12-15，2026-12-17 又逐檔審過，之後只有 3 個 `collectStk/references` 檔有更動。文字已符合 §2 寫法標準，所以只改有證據的錯誤與過時內容。
- 修改 8 個文件＋1 支腳本：
  - 根目錄：`index.md`
  - Skill：`hkexnews`、`collectStk`、`StockAnalysis`、`InvestFolder`、`collectState` 的 `SKILL.md`
  - 參考檔：`collectStk/references/sites_hk_cn.md`、`sites_jp.md`
  - 腳本：`InvestFolder/scripts/invest_folder.py`
- 總行數 7,598 → 7,599。行數有變的只有 `InvestFolder/SKILL.md`（304 → 305）：補一行變更紀錄、一行 `bak/`，刪一個空行。

## 2. 驗證結果（§5 步驟 4，最後一次）

- `selfcheck.py --fix` 後再跑 `selfcheck.py`：`0 error, 0 warning`
- `state_analysis_tools.py selftest`：`0 個 FAIL｜WARN 0`
- `sector_md.py check`：結束碼 0（檢查 32 個，失敗 0 個）
- `diff -rq .claude/skills .agents/skills`：沒有輸出
- 超過 1000 行的檔：沒有；`collectStk/SKILL.md` 439 行（上限 450），references 最長 77 行（上限 150）
- frontmatter：30 個 Skill 全部 OK
- 腳本：`edinet`／`edgar`／`hkexnews`／`mops` 的 `selftest --offline` 全過；`check_result.py selftest` 35/35；`invest_folder.py selftest` 50/50、`check` DRIFT 0
- 引用地圖：步驟 1 的 grep 改前、改後都是 269 筆；其中能對到「Skill 或 `index.md`＋§編號」的 222 個引用，目標章節全部存在
- 輪替表：`Routines_collectStk.md`、`Routines_StockAnalysis.md`、`index.md` §4.1 三處的 32 間公司，日期、資料夾、順序完全相同
- `index.md` §9：61 個網址解碼後都對得到實際檔案或資料夾；封存公司中沒有分析檔的 7 家也與標示相符

**和流程不同的地方**：§5 步驟 2 要求每個檔另寫「規則清單」，這輪沒有逐檔寫。規則沒少的依據是 git diff：沒改的檔一字未動，有改的地方全部列在 §3。

## 3. 各檔修改重點

### C 下載 Skill
- `hkexnews/SKILL.md` §4.1：引用「§3.4」不存在，改成「§3 第 4 點」。

### D `collectStk`
- `SKILL.md` §3.0.4：原寫 LIHKG 可改用 Playwright（已驗證），但 `sites_hk_cn.md` §4.3 記錄 2026-12 起 Playwright 回 403。改成一致。
- `sites_hk_cn.md` §5.6 雪球：第 1 步同時寫「先用 Bright Data 抓個股頁」和「個股頁直接跳第 2 步」，互相矛盾（2026-12-22 補記時造成）。改成單篇用 Bright Data、個股頁用 `firecrawl_scrape`；實測紀錄保留。§4.3 雪球列同步，並改正一個簡體字。
- `sites_jp.md` §4.4：東洋経済的關鍵字編碼規則原本寫在 5ch 那一列，移到東洋経済那一列。

### E `StockAnalysis`、`InvestFolder`
- `StockAnalysis/SKILL.md` §4.3 範例：OPM 寫 92.1%，但 12.4% ÷ 13.5% ＝ 91.9%。範例會被照著做，所以改正。
- `InvestFolder/SKILL.md`：依 2026-12-18 更新後的活頁簿補上
  - `.e` 後綴寫法（例 `hk.春泉Reits.e`）
  - 備份資料夾 `Invest/bak/`（不讀、不改）
  - 匯率與 §9 `湧盛` 加權日期的實測值

### F `collectState`
- §4.1 國交省不動產價格指數：「5 月分以後稱 12 月上旬補發」已過時，改成 2026-12-11 已補到 8 月分與第 2 季（依 `jp_state/` 收錄的官方 PDF）。
- §4.2 補兩個備援來源：港股 REIT 報價用 etnet、HIBOR 用香港銀行公會。12-22 的收集已用過，本輪用 `curl` 也都讀得到數字。

### G 根目錄
- `index.md`：日期與 §3 實測日更新為 2026-12-22（32 家現役都有分析檔，已重新核對）；§4.3 `Invest/` 補 `bak/` 說明。

### 讀完、沒有修改
- `AGENTS.md`、`CLAUDE.md`、`README.md`、`llms.txt`、`hourAnalysis.md`、5 個範圍內的 `Routines_*.md`
- `sector-router` 與 18 個 `sector-*`
- `edinet`、`edgar`、`mops`（含 references）、`Convert2md`、`ArrangePublicOpinionMd`、`stateAnalysis`（含 references）
- `collectStk/references/sites_tw.md`、`sites_us_global.md`

## 4. 刪除項目

- 沒有刪除任何規則。

## 5. 規則語意變更

- `sites_hk_cn.md` §5.6：雪球個股頁不再先試 Bright Data，直接用 `firecrawl_scrape`。依據是同一段已有的 2026-11 與 2026-12-22 實測。
- `collectStk/SKILL.md` §3.0.4：LIHKG 不再列為 Playwright 已驗證可用的站。

## 6. 範圍外的修改

- 沒有修改範圍外的資料夾。
- `invest_folder.py` `base_name()`：`hk.春泉Reits.e` 去掉後綴後會多留一個句點，已修正並補 2 個 selftest 案例。

## 7. 待使用者確認

1. **`check_result.py` F11 漏擋部分技術面用語**（12-17 提出）：例如跳空缺口、量能、距高點、單日漲跌幅。建議補進 `TECH_RE`，但可能誤擋正常句子，請決定。
2. **日股來源要不要加 Ullet**（12-17 提出）：`AGENTS.md` 二 §4.3 有列，`collectStk` §7.3 日股列沒有。建議加在 IR Bank 之後。
3. **香港第 3 盞燈的定義**（12-15 提出）：`hk.md` 五盞燈寫「一線二手環比連 6 月 ≥ 0」，同檔 4 個月規則卻寫「≥ 3 城聯合通過 → 燈 3 可轉綠」，兩個條件不同。建議擇一；這會影響燈號，所以沒有代為決定。
4. **順豐房託（02191）預計 2026-12-24 最後交易**：除牌後，`collectState` §4.2 的 11 檔名單要改成 10 檔，下次跑 hk 時會核對。
5. **12-15 提出、仍未處理的其他項目**：selftest 參數比對規則、`collectStk/references` 的籌碼與技術面描述、電信轉售的產業歸屬、`sector-router` §7 經驗日期格式、範圍外輿情檔的舊章節號。
