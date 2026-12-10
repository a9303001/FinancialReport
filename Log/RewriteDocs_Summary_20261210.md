# RewriteDocs 執行報告（2026-12-10，台北時間）

> 依 `Routines_RewriteDocs.md` 完整執行 A～G 七組：每個範圍內檔案都完整讀過，在暫存區寫出規則清單與問題清單後逐檔重寫，再逐條核對規則沒有遺漏。
> 上次完整重寫是 2026-12-08，這次大部分檔案只有小幅修改；有些檔案讀完、核對完沒發現問題，就保持原樣。
> 執行中途，使用者指示刪除 `Analysis/JpStateResult.md`、`Analysis/HkStateResult.md`，已一併處理（見 §5、§6）。

## 1. 總覽

- 範圍：根目錄 `.md` 10 個（不含本 routine 檔）、`.claude/skills/**/*.md` 43 個，以及 `llms.txt`。
- 總行數（根目錄 `.md`＋Skill `.md`）：7,379 → 7,371。每個檔都沒有變長。
- Commit（分支 `ccr-442d578f-vkqkp5`）：
  - `81945c4`：開工時的增量修正，包括 gemini 框架檔的失效引用、hkexnews 範例、mops 空行。
  - `d9b01c1`：依使用者指示刪除 Gemini 版結果檔。
  - `52f7f8e`：A 組（AGENTS.md）。
  - `6b27e19`：E 組（StockAnalysis）。
  - `23c8077`：D 組（collectStk、Convert2md、ArrangePublicOpinionMd、rg）。
  - `0fac536`：B 組（sector-router 與 18 個 sector-*）。
  - `7308e59`：F 組（collectState、stateAnalysis）。
  - `74abb66`：C 組（edinet、edgar、hkexnews、mops）與 `.agents` 鏡像。
  - G 組（index、README、Routines、hourAnalysis、llms.txt）和本報告是最後一個 commit。
- 各檔行數（改前 → 改後；只列有變的檔）：
  - `StockAnalysis/SKILL.md`：911 → 906
  - `edinet/SKILL.md`：162 → 160
  - `mops/SKILL.md`：183 → 182
  - 其餘檔案行數不變（例：AGENTS 201、index 415、README 213、Routines_StockAnalysis 537、collectStk SKILL 441、sector-router 236、stateAnalysis SKILL 197）。

## 2. 驗證結果（G 組完成後全部重跑）

- `selfcheck.py --fix`、`selfcheck.py`：`0 error, 0 warning`。
- `state_analysis_tools.py selftest`：`✅ 0 個 FAIL｜WARN 0`，SKILL.md 13,298／25,000 字元，預算合計 680 行。
- `sector_md.py check`：結束碼 0。
- `diff -rq .claude/skills .agents/skills`：只有 `Convert2md/scripts/__pycache__`，它是本機產生的快取、沒進版控，所以沒有實際差異。
- `edgar`／`edinet`／`hkexnews`／`mops` `selftest --offline`：4 個都是「全部通過」。
- `StockAnalysis/scripts/check_result.py selftest`：35/35 PASS。
- frontmatter：所有 SKILL.md 都 OK（`name` 等於資料夾名，`description` ≤ 1024 字元）。`CLAUDE.md` 仍是一行 `@AGENTS.md`。
- 兩張輪替表：`Routines_collectStk.md`、`Routines_StockAnalysis.md`、`index.md` §4.1 都是 32 組「執行日期 × 公司資料夾」，內容和順序完全相同。
- 引用地圖：重跑步驟 1 的 grep，存成 `refs_after.txt`（226 筆，改前 223 筆）。所有「Skill／index／README／Routines §N」引用都對得到實際存在的章節。只有 `mops/references/sources.md` 的 `collectStk §5.1` 例外：它經由 collectStk §5 的對照表指到 `references/sites_tw.md`，屬刻意設計。
- `.claude/skills/...` 路徑引用：全部存在。例外是 `.env`（機密檔，不進版控）和 `sector-`（範本寫法）。

## 3. 各檔修改重點

- **A `AGENTS.md`**：
  - 開頭「章節編號固定」從 §1～§7 改成 §1～§8，因為 StockAnalysis 引用了二 §8。
  - 二 §2 補上每股化的原因。
  - 二 §6 讀 GitHub 輿情時改成引用 §4.3 第 2 步的網址格式。
  - 三 §1 改成正面寫法。
- **B sector**：
  - sector-router §7：補齊各產業 Skill 既有的例外編號，寫明標準骨架是 §8 市場別注意、§9 對接 StockAnalysis、§10 檢核清單；同時刪掉 §1 的重複說明。
  - semiconductors、software、telecom、utilities：description 改成和其他 14 個相同的句型。
  - banks、insurance：FCF 不適用的寫法統一成 StockAnalysis §3.3.2 的固定句。
  - consumer-services、telecom：同一檔內重複的「租賃本金」規則合併成一處。
  - semiconductors、materials、autos、hardware、consumer-goods、utilities：重複 router 的內容改成引用 router §5.5、§5.6、§2.3。
  - 審閱後沒改：business-services、energy、healthcare、industrials、media、real-estate。
- **C 下載 Skill**：
  - 4 檔統一開頭、§1 轉檔與提交步驟、§4 錯誤報告句型、§9 自我修正步驟與 commit 前綴。
  - mops §6 改成和其他三檔相同的「種類｜意義｜要做的事」表。
  - edgar 依腳本補上錯誤報告「保留 50 筆」。
  - edinet 的替代來源改成引用 collectStk §7.3。
  - `sources.md`、`lessons.md` 修正開頭的格式說明。
- **D collectStk 等**：
  - collectStk §10.2 的錯誤與警告代碼改成和 `selfcheck.py` 一致（原本漏寫 E4、W3）。
  - collectStk §1 寫清楚缺少 `COMPANY_TICKER` 時怎麼處理。
  - `sites_tw.md` 鉅亨那一列的流水帳合併成兩個結論。
  - `sites_hk_cn.md` §5.5 修正自相矛盾的括號。
  - Convert2md：寫明 `save_path` 欄位是資料夾、MCP 參數要填 `md` 欄位，避免轉錯位置。
  - ArrangePublicOpinionMd §2：照腳本實際行為改寫中止條件。
- **E StockAnalysis**：
  - `check_result.py` 的指令原本寫 3 次，合併成一處；「全檔寫完才蓋時間戳」原本散在 4 處，主規則留在 §4.1。
  - §3.2 和 AGENTS 二 §8 重複的部分改成引用 AGENTS。
  - §3.5 重抄的 sector-router §6.1 欄位清單改成引用 router。
- **F collectState、stateAnalysis**：
  - stateAnalysis §3.1 改成「沒有 Gemini 版」，長期記憶以 `<OUT>` 為準。`hk.md` 的已刪檔註記和 `jp.md` 一致。
  - output_template 第十三章的「只作交叉驗證」行改成「(種子) 數字」行。
  - collectState 開頭補上使用時機，並寫明 `TODAY` 用台北時間的原因。
- **G 根目錄**：
  - index.md §4.3 和 README 目錄樹中 `Analysis/` 的說明改成資料夾實際內容。
  - index §7、§10、README、llms.txt 的規則摘要補上 AGENTS 二 §8「只做基本面、不做技術分析」；index 實測日期改成 2026-12-10。
  - Routines_StockAnalysis：原本只寫 §x、沒說是哪個檔的引用，一律標明是「SKILL §x」還是「本檔 §x」。
  - Routines_collectStk：補上產出位置。
  - Routines_hk_state、Routines_jp_state：補上目的與依序執行的原因。
  - hourAnalysis：補上 commit 訊息格式。
  - 審閱後沒改：Routines_Move2History.md。

## 4. 刪除項目

- index.md §1 表格的「Repository」列：和 §0、front matter 重複。
- semiconductors §6 的「高峰盈餘最高、PE 最低」說明：和 sector-router §5.6 重複，原處已改成引用。
- StockAnalysis：
  - §3.2 的「股價只當評價分母」「照寫的股數變化」「輿情技術面取捨」：主檔是 AGENTS 二 §8。
  - §3.5 的 7 欄清單與多產業 SOTP 寫法：主檔是 sector-router §6.1。
  - §1 Step 8 的檢查項目列舉、§10 的 check 指令區塊：改成引用本檔其他章節。
- 沒有刪除任何經驗條目或 `[yyyy-mm]` 標記。各檔變更紀錄都在 5 筆以內。

## 5. 規則語意變更

1. **依使用者指示**：Gemini 版結果檔退場。stateAnalysis 不再以它為交叉驗證與種子來源，也不可再匯入新的種子資料。`<OUT>` 裡既有的 `(種子)` 數字保留標記，用一手來源核對後才拿掉。
2. **insurance §8**：FCF 不適用的範圍擴大到「5 年每股 FCF 中位數」，和 StockAnalysis §3.3.2 及 `check_result.py` 一致（依 Routines §4.1，以腳本為準）。
3. **StockAnalysis §3.3.3**：每股 FCF CAGR 補上「只有 N 年時指數用 1/(N−1)」，配合 §3.3.2「用實際年數計算」。
4. **StockAnalysis §4.4 與 §8.3.1**：兩處的上限寫法看似衝突，統一成「≤ 5 條子條列（連欄位行 ≤ 6 行）」。

## 6. 範圍外的修改

- 刪除 `Analysis/JpStateResult.md`、`Analysis/HkStateResult.md`（使用者指示）。
- 沒有修改 `Analysis/LatestNewsResult.md`、`hk_state/`、`jp_state/` 裡的舊引用：它們是過去產出的紀錄，stateAnalysis 下次執行時會整份重寫。
- `Routines_RewriteDocs.md` §3 第 1 條：AGENTS「§1～§7」更新為「§1～§8」，只改不可破壞清單。
- 沒有修改任何腳本。

## 7. 待使用者確認

1. **`/goal` 行**：`collectStk`、`collectState`、`stateAnalysis` 的 SKILL.md 在 frontmatter 後面有一行 `/goal`，是在 merge f544889 加進去的。這次保留沒動，請確認是刻意加的。
2. **hourAnalysis commit 格式**：新增的格式 `StockAnalysis: hourAnalysis 個股分析 N - {COMPANY_NAME}` 是從 git log 的實際寫法推出來的。
3. **CAGR 寫法**：StockAnalysis §3.3.3 的 CAGR 補充（3～4 年時指數用 1/(N−1)），請確認同意。
4. **新浪財經**：AGENTS 二 §4.3 寫新浪財經「實測已停更」，這次無法查證。如果確定已停更，可以考慮從取得順序中拿掉。
5. **`$` 符號**：`sites_us_global.md` 查詢範例 `site:x.com ${代號}` 裡的 `$`，可能是 X 的 cashtag，也可能是打錯字，這次保留原文。
6. **經驗補充日期格式**：sector-router §7 規定 `- yyyy-MM-dd｜…`，Routines §2.1 則寫 `[yyyy-mm]`。目前沒有任何經驗條目，所以還沒衝突，建議日後統一成一種。
7. **下載 Skill 的步驟順序**：edgar、hkexnews 先讀經驗庫再跑 selftest，mops 則相反。因為 collectStk §7.5～§7.7 寫死了各自的順序，這次沒統一。
8. **報告保存**：上次的報告 `Log/RewriteDocs_Summary_20261208.md` 被 commit `8065aa3`（Last Sync, Mobile）刪掉了，本報告也可能被下一次同步刪除。
