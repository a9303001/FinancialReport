# stateAnalysis 參考：國家模組與維護（§6、§8 維護）

> **何時讀**：要新增國家，或要改本 Skill 的門檻、版面、腳本時。`<REF>`、`<TPL>`、`<TOOLS>`、`<OUT>` 的意思見 `../SKILL.md` §1。

## §6 國家模組

現有 `jp.md`、`hk.md`（含中國）。

- **每份必備欄位**：核心心法、溫度計卡與門檻、借錢成本與便宜度、週期錨點、四階段（含分批建倉點與全面進場點）、五盞燈、長序列地區與口徑、5 個月規則連動、REIT 市場口徑與用途類別、市場燈號國家條件、政策錨點與情境、預扣稅率、一般人區加碼禁用詞、不做清單、發布行事曆。
- **新國家依序做**：
  1. 照上列欄位寫 `references/{cc}.md`。
  2. 把加碼禁用詞寫進 `<TOOLS>` 的 `COUNTRY_JARGON`。
  3. 依 §8 第 3 條鏡像並跑 `selftest` 到 0 FAIL。
  4. 在 `collectState` §4 加該國站點，再開始分析。
  5. 跑一次 `real_house_price_chart.py --cc {cc}`：BIS 沒有該國時，把名目房價指數與 CPI 的來源寫進 `references/{cc}.md`；官方中途換口徑的，補進腳本的 `BREAKS`。

## §8 維護

1. 國家門檻、市場口徑、錨點改 `references/{cc}.md`。禁用詞：各國加碼同步 `COUNTRY_JARGON`，SKILL.md §5.8 共通詞同步 `COMMON_JARGON`。
2. 版面改 `<TPL>`、行數改 §4.1，同步 `<TOOLS>` 的 `TITLES`／`ZERO_FIELDS`／`FORCED`／`MARKET_FIELDS`／`AI_BLOCKS`／`AI_ONLY`／`BUDGET`。
3. 只改 `.claude/`，改完先跑 `python3 .claude/scripts/docs_check.py sync` 鏡像到 `.agents/`（Gemini 讀的那份），再跑 `python3 <TOOLS> selftest`，必須 0 FAIL；改到走勢圖腳本時加跑 `real_house_price_chart.py --selftest`。
   - 順序不可對調，因為 selftest 會比對兩份 Skill，還沒鏡像就一定 FAIL；它也比對 §4.1 預算、樣板骨架、禁用詞與國家模組。
4. 站點細節寫回 `collectState` §4／§5 或 `collectStk` §4（`collectStk/references/` 對應市場檔），本 Skill 不記。
5. 改輸出檔名或位置時，同步下列各處：
   - `<OUT>` 或 `RealHousePrice.png`：collectState `state_tools.py` 的 `PROTECTED`，因為沒列進去的檔滿 1 個月會被 `purge` 刪掉；以及 `collectState/SKILL.md` §0 第 4、6 條與 §1。
   - 圖檔名再加：`real_house_price_chart.py` 的 `OUT_NAME`、`<TOOLS>` 的 `CHART_FILE`、`<TPL>`、SKILL.md §0 第 10 條。
   - 待辦位置（第十五章「第十四章：待辦與本次清償」）：`collectState` §2 第 3 步（盤點）。
6. 本 Skill 讀者是一般人，所以必須有名詞小辭典。本 Skill 的寫作規則（白話（英文）術語寫法、零 code block、總體金額免每單位化）和 StockAnalysis 不同時，以本 Skill 為準。
