# RewriteDocs 執行報告（2026-12-24，排程觸發）

## 1. 總覽

- 範圍內 52 個檔（根目錄 10 個 `.md`＋`llms.txt`、`.claude/skills` 41 個 `.md`）全部讀過一次。
- **只有 `github/SKILL.md` 整份重寫**，因為它是 2026-12-23 新增、從未審過的檔。其餘檔案在 12-15 完整重寫、12-17 與 12-22 逐檔審過，文字已符合 §2 標準，所以只改有證據的錯誤。
- 修改 10 個檔（另同步 `.agents/skills/` 鏡像）；`.md` 總行數 7,808 → 7,815。
- 行數有變的檔：
  - `github/SKILL.md` 157 → 159：補推送目的地、雲端 `gh` 限制
  - `github/references/lessons.md` 28 → 29：新增 1 條經驗
  - `index.md` 421 → 422：補 2245 的狀態列
  - `Routines_StockAnalysis.md` 531 → 532：補一個空行
  - `Routines_RewriteDocs.md` 221 → 223：更新 §3 不可破壞清單

## 2. 驗證結果（§5 步驟 4，最後一次）

- `selfcheck.py --fix` 後再跑 `selfcheck.py`：`0 error, 0 warning`
- `state_analysis_tools.py selftest`：`0 個 FAIL｜WARN 0`
- `sector_md.py check`：檢查 32 個，失敗 0 個
- `github_ops.py selftest`：OK（合計 188／1000 行）；`check_result.py selftest`：57/57
- 開工時另跑：4 個下載 Skill 的 `selftest --offline` 全過、`invest_folder.py selftest` 50/50、`check` DRIFT 0
- `diff -rq .claude/skills .agents/skills`：沒有輸出；超過 1000 行的檔：沒有
- frontmatter：全部 Skill 的 `name` 與資料夾一致、`description` ≤ 1024 字元
- 引用地圖：改前、改後都是 285 筆。對不到標題的只有 `collectStk` §4.4、§5.1，它們是索引表中的列，內容在 `references/`，屬正常
- 輪替表：`Routines_collectStk.md`、`Routines_StockAnalysis.md`、`index.md` §4.1 的 31 間公司，日期與資料夾相同
- `index.md` §9：61 個網址解碼後都對得到實際檔案或資料夾

**和流程不同的地方**：§5 步驟 2 要求每個檔另寫「規則清單」，這輪沒有寫。沒改的檔一字未動；`github/SKILL.md` 是對照舊版逐節改寫，差異列在 §3～§5。

## 3. 各檔修改重點

### `github`（整份重寫）
- 推送目的地：原本 §1.3、§4、§5 都只教直推 `master`，和 `README.md`「推送分支（全 repo 統一）」矛盾 → 改成雲端推工作分支＋PR、本機推 `master`。
- 補 Claude Code 雲端的 `gh` 限制：`gh pr list` 實測回 `HTTP 403: GitHub GraphQL is not available`，改用 `gh api`；同時寫進經驗庫。
- 補 `auto-merge.yml` 的實際行為：草稿 PR 也會自動轉正式並合併。
- `git add -A <公司資料夾>/` 註明可用，因為 `hkexnews` §1 第 8 步要靠它暫存刪除的中文檔。
- 拿掉重複的「絕不／嚴格／必先」語氣，規則集中在「不可違反規則」。

### 2245 詠勝昌移出輪替表後的同步
- `index.md` §4.1：Day 13 改成 Skip，2245 另列一行說明狀態；更新日期與實測日。
- `README.md`：32 間現役中，31 間在輪替表上。
- `Routines_StockAnalysis.md`、`Routines_collectStk.md`：不執行的日期原本只寫 31 日，補上 13 日。
- `hourAnalysis.md`：commit 訊息範例改成目前的任務（2249 湧盛）。

### 其他
- `StockAnalysis/SKILL.md` §8.3.1：各段預算加總是 970，不是 960；§3.5「FCF 序列」改成改版後的名稱「FCF 整理表或判讀」。
- `collectStk/references/sites_jp.md` Yahoo 掲示板列：合併兩個相連的括號。
- `Routines_RewriteDocs.md` §3：不可破壞清單補 `github` 與 `StockAnalysis` 的腳本檢查項。

## 4. 刪除項目

- `github` 變更紀錄的 v1.0.0 條目縮短；沒有刪除任何規則。

## 5. 規則語意變更

- `github`：雲端執行時不再直推 `master`，改推工作分支＋PR（依 `README.md`）。
- `github`：`Invest/checkSheet.xlsx` 發生合併衝突時，明確規定 `git merge --abort` 並回報（原本只寫不可覆蓋）。

## 6. 範圍外的修改

- 沒有。腳本也沒有修改。

## 7. 待使用者確認

1. **2245 詠勝昌的資料夾還在根目錄**：兩張輪替表都已移除它。建議執行 `Routines_Move2History.md` 移到 `History/`，之後把 `index.md`、`README.md`、`llms.txt` 的公司數改成 31＋30。它在 `Analysis/MyBuy_AnalysisResult.md` 仍是持股，如果還想自動更新，就把它加回輪替表。
2. **香港第 3 盞燈的定義**（12-15 提出）：`hk.md` 五盞燈寫「一線二手環比連 6 月 ≥ 0」，4 個月規則卻寫「≥ 3 城聯合通過 → 燈 3 可轉綠」。建議擇一；這會影響燈號，所以沒有代為決定。
3. **`check_result.py` F11 漏擋部分技術面用語**（12-17 提出）：例如跳空缺口、量能、距高點。補進去可能誤擋正常句子，請決定。
4. **日股來源要不要加 Ullet**（12-17 提出）：`AGENTS.md` 二 §4.3 有列，`collectStk` §7.3 沒有。
5. **順豐房託（02191）**：12-22 報告記錄預計今天（12-24）最後交易。下次跑 `hk /collectState` 要核對除牌，並把 `collectState` §4.2 的 11 檔名單改寫。
6. **`Routines_RewriteDocs.md` 的閱讀順序與分組表沒有列 `github`、`InvestFolder`**：這輪仍照範圍讀了。本檔規定不可重寫自己，所以只提出，建議補進 D 組。

---

# 第 2 輪（2026-12-24）

依使用者要求重做：`.claude/`、`.agents/` 與根目錄**每個檔**都最佳化，`references/` 與任何檔案的過時內容直接刪除。

## 1. 總覽

- 範圍 85 個檔：改 74 個、沒改 11 個（理由見 §4）、未完成 0 個；另刪 1 個 0 bytes 空檔 `.claude/Untitled.md`。
- 文件總行數 7,952 → 8,432：內容變少，但長行拆成條列後行數增加。
- `.agents/` 由 `docs_check.py sync` 產生，與 `.claude/` 完全相同。

## 2. 驗證

- `docs_check.py check`：54 份文件、輪替表 31 間、12 項自檢全過，0 個 FAIL。
- `edgar`、`edinet`、`hkexnews`、`mops` 的線上 selftest 全過。
- `check_result.py` 修改前後，對全部公司的 `AnalysisResult.md` 結果相同。
- `docs_check.py long`：剩 37 行超過 200 字元，多為 `llms.txt` 的網址列與表格列。

## 3. 各檔改善

- `Routines_RewriteDocs.md`：整份重寫。寫明每次都要做完所有檔案；§2.3 改成「任何檔案的過時內容直接刪除」，附找法與不可誤刪的例子。
- 新工具 `.claude/scripts/docs_check.py`：一次檢查文件、鏡像、輪替表與全部自檢。
- `collectStk`：報告範本移到 `references/report_template.md`；四個 `sites_*` 實測約 50 個網址後改寫。
- `edgar`、`edinet`、`hkexnews`、`mops`、`Convert2md`、`github`：拆長行；同步指令統一；變更紀錄只留最近 2 筆。
- `collectState`：實測後改寫來源網址（經產省、金管局 API、5ch、etnet、智庫官網）。
- `stateAnalysis`：國家模組拆成條列，行事曆重排。
- 18 個 `sector-*`：加「優先 KPI」一行；`sector-router` 同步說明。**每檔只改 1～6 行**，因為骨架與門檻已檢查過，沒有其他問題。
- `StockAnalysis`：驗收清單改成對照 F01～F14；拆長標題；KPI 選法連到「優先 KPI」。
- `InvestFolder`、`ArrangePublicOpinionMd`：只留現況。
- `AGENTS.md`：只拆兩處長行，規則不變。
- `README.md`、`index.md`、`llms.txt`、`robots.txt`：縮短長行、合併重複規則；補維護工具與日港國家層級分析連結。
- `Routines_*.md`、`hourAnalysis.md`：補預期結果、推送步驟；`Move2History` 補「同步索引」步驟。
- `.gitignore`、`.gitattributes`：分組；補 `scratch/`、`*.pyc`、`.DS_Store`。

## 4. 沒有修改的檔

- `CLAUDE.md`：固定一行 `@AGENTS.md`，內容正確。
- `.mcp.json`、`.claude/mcp_config.json`、`.claude/settings.json`、`.claude/settings.local.json`：依規則只檢查。JSON 合法，兩份 MCP 設定相同；建議見 §7。
- `.claude/mcp-patch/sitecustomize.py`：雲端 yfinance 連線修正，讀完沒有錯誤或多餘程式碼。
- `stateAnalysis/scripts/state_analysis_tools.py`、`references/output_template.md`：全文讀完，兩者與 `SKILL.md` 一致，selftest 0 FAIL。
- `edgar/references/company_hints.json`：由腳本維護，4 筆都有效。
- `edgar/.env.example`、`edinet/.env.example`：欄位與腳本相符。

## 5. 刪除項目與規則語意變更

**刪除**（要找回看 git log）：

- 已不在 repo 的檔案說明：`Invest/CalcRate.xlsb`、`Analysis/MyBuy.md`，以及 `stateAnalysis` 退役檔的沿革。
- 只服務舊格式的程式碼（已確認沒有檔案在用）：`{YYYY}_輿情彙整.md` 改名遷移、`StateAnalysis.md` 清除、`MyBuy.md` 對照。
- 舊名稱：`scrape_as_markdown`、`CollectsentimentAndReports`、`check sheet.xlsx` 改名紀錄。
- `references/`：鉅亨 API 舊故障與失效端點、`toyokeizai` 舊路徑、LIHKG 與雪球舊備援、已下架 Actor 的歷史、`mops` 檔案大小與秒數、`edgar` 4 條、`github` commit hash 與 run 編號。
- `mops/learned.json`：胡連、湧盛、富邦金的一次性紀錄。

**語意變更**：

- `stateAnalysis/references/jp.md` 5 個月規則：原本兩句互相矛盾，改成「住宅 < 3 區 → 🔴；住宅 ≥ 3 區但辦公室沒過 → 🟡；再加辦公室與改定率 → 🟢」。目前結果（🔴）不變。
- `Routines_Move2History.md` 完成條件：允許「兩邊都找不到的公司」只回報、不算失敗，與它的 Step 5 一致。
- 變更紀錄保留筆數：5 → 2。

## 6. 腳本修改

- `Convert2md/verify_and_report.py`：**修會丟資料的錯誤**。轉檔結果少於 200 字時不再當成功，也不刪來源 PDF。
- `github_ops.py`：`lesson` 覆寫多行條目時整條換掉，原本會留下舊子條列；`preflight` 在工作分支不再回結束碼 1。
- `check_result.py`：「你問的問題」只數該小節的答案，原本會把後面小節也算進去而漏抓漏答。
- `check_md.py`、`inventory.py`、`state_tools.py`、`verify_and_report.py`：補 selftest。
- `sector_md.py`：資料夾打錯時明講「資料夾不存在」。
- `selfcheck.py` 平行執行；`playwright-mcp.mjs` 支援新的瀏覽器資料夾名。

## 7. 待使用者確認

1. **2245 詠勝昌**資料夾還在根目錄，但不在輪替表。建議跑 `Routines_Move2History.md` 移到 `History/`。
2. **香港第 3 盞燈**：`hk.md` 一處寫「連 6 月 ≥ 0」，4 個月規則寫「≥ 3 城聯合通過」。建議統一用 4 個月規則。
3. **日本 5 個月規則**的澄清（§5）是否同意。
4. **`.claude/settings.local.json`** 有不少一次性的 Windows 指令授權，看起來已用不到。因為影響權限，沒有自行刪除；建議清掉。
5. **`.mcp.json` 的 `SEC_EDGAR_USER_AGENT`** 是一個 email，請確認是要公開給 SEC 的那一個。
6. **順豐房託（02191）** 2026-12-24 最後交易；除牌後 `collectState` 的名單要從 11 檔改成 10 檔。
7. `check_result.py` F11 仍漏擋部分技術面用語；`collectStk` §7.3 要不要加 Ullet（第 1 輪提出，未決定）。

---

# 第 3 輪（2026-12-24）

新要求：`references/` 裡**已經沒在用**的資訊直接刪除，不必等它過期。

## 1. 總覽

- 範圍：`.claude/` 69 檔與根目錄 16 檔；`.agents/` 由 `docs_check.py sync` 產生。
- 逐檔結果見 §3、§4。這輪多查兩個之前沒查的角度：條目有沒有人用、法規與生效日現在還對不對。

## 2. 驗證

- `docs_check.py check`：0 個 FAIL；四個下載 Skill 的線上 selftest 全過。
- `docs_check.py unused`：18 → 0 個候選；`long`：37 → 10 行（剩下都是 `llms.txt` 的網址與說明行）。
- `lost`：逐項看過，全部是下列刪除或合併。

## 3. 各檔改善

- `Routines_RewriteDocs.md`：§2.3 重寫成「A 過時／B 沒在用」兩類，附找候選的指令、判斷方法、哪些不算沒在用；流程與報告加 `unused`；階梯第 1 階加「法規與生效日上網查」。
- `docs_check.py`：新增 `unused`，列出只服務已封存公司、沒人用過的網站、超過 12 個月的條目。
- `edgar.py hint --forget`、`mops.py learn --forget`：以前沒有指令能移除一家公司。`Routines_Move2History.md` Step 5 加一步，公司下架時一起清。
- `sector-materials`：**修錯**。歐盟碳邊境稅（CBAM）原寫 2026 年起付費，實際是 2026 年的進口開始計費、憑證 2027-02-01 開賣、2027-09-30 首次繳交。
- `sector-hardware`：對等關稅已於 2026-02 被美國最高法院推翻，改成查 Section 232 與 301。
- `sector-autos`：美國電動車購車抵免已於 2025-09-30 結束，改看抵免取消後的銷量。
- `sector-insurance`：台灣一行拆 4 條，補 2026 年起海外債券匯率逐年攤銷的新制。
- `sector-reits`：港股 REIT 的 90% 配發是證監會守則要求，不是免稅條件；補台灣基金型 REIT 尚未三讀。
- `sector-real-estate`：修好寫錯的淨負債比率公式。
- `sector-banks`：只有旗下有保險子公司的金控才加載保險 Skill。
- `sector-energy`：日本燃料補貼 2026-03 已重啟，「退場節奏」改成「啟停與單價」。
- `sector-router`：新增 §5.7，定義「長期／連續／過高」沒寫數字時的門檻；同步指令統一。
- 其餘 `sector-*`（business-services、consumer-goods、consumer-services、healthcare、industrials、media、semiconductors、software、telecom、utilities）：把模糊的紅旗改成可判斷的條件，每檔 1～2 行。
- `collectStk`、`hkexnews`、`mops`、`edgar`、`edinet`、`github`、`collectState`：維護規則加「沒在用就刪」、「用到就更新月份」；拆長行；鏡像同步統一用 `docs_check.py sync`。
- `StockAnalysis`、`InvestFolder`、`edinet`、`README.md`、`Routines_Move2History.md`：「必要時／盡量」改成條件或目標值。
- `Convert2md`、`ArrangePublicOpinionMd`、`Routines_StockAnalysis.md`：去掉多餘的實測日期；推送規則改引用 `github` Skill；重試次數統一為 4 次。
- `README.md`、`index.md`：描述同步；18 個產業清單改指向 `sector-router` §4。
- `inventory.py`：刪沒用到的 import。

## 4. 沒有修改的檔

下列都讀過或跑過檢查，沒有找到真正的問題，所以沒有為了改而改：

- `AGENTS.md`（使用者規則）、`CLAUDE.md`（固定一行）、`Routines_collectStk.md`、`Routines_hk_state.md`、`Routines_jp_state.md`、`hourAnalysis.md`：步驟、引用與輪替表都一致。
- `llms.txt`、`robots.txt`、`.gitignore`、`.gitattributes`：公司數與連結一致、規則有效。
- `stateAnalysis/SKILL.md`、`output_template.md`、`collectStk/references/report_template.md`：和腳本一致。
- 腳本（`edinet.py`、`github_ops.py`、`html2md.py`、`scan_pending.py`、`verify_and_report.py`、`check_md.py`、`selfcheck.py`、`check_result.py`、`state_tools.py`、`state_analysis_tools.py`、`invest_folder.py`、`sector_md.py`、`arrange_public_opinion.py`、`playwright-mcp.mjs`、`sitecustomize.py`）：selftest 全過；Python 檔另用 pyflakes 與 vulture 查過，沒有沒用到的程式碼。
- 設定檔與 `.env.example`：依規則只檢查，建議見 §7。

## 5. 刪除項目與規則語意變更

**B 類（沒在用）**

- 印尼整節 `collectStk` §4.5、`edgar` 的 TLK 特例與經驗：唯一的公司已封存（B1、B4）。
- 小糸官網下載路徑（E-IR）：公司已封存（B1）。
- 興櫃頁、TPEx 申請清單、券商承銷公告頁：現役沒有興櫃公司（B4）。
- 三大法人、融資券、信用倍率、沽空等抓法：分析規則不寫技術面與籌碼（B2）。
- `chartexchange.com`、證交所代號查詢 `codeQuery`／`isin`：沒人用過（B3）。
- `stateAnalysis/references` 的 2016-01、2020-08、2021-09、2022、2023 錨點：現行報告都沒引用（B3）。

**A 類（過時）**

- `hkexnews` 經驗庫 8 條：正文已寫或腳本已自動處理（A3）。
- 新浪停更提醒、舊轉址頁、`tfmi.com.tw` 不帶 www 的網址（A1；2832 官網改 `www.tfmi.com.tw`）。

**語意變更**

- `[yyyy-mm]` 的意思統一為「最後一次用到或驗證的月份」。
- `sector-router` §5.7 與各紅旗的期數（連 3 年、連 3 季等）是這次訂的預設值，原文沒有數字。

## 6. 腳本修改

- `edgar.py`：`hint` 沒給內容時改為報 `BAD_ARGS`，以前會存進一筆空白公司；加 `--forget` 與 2 個 selftest 案例。
- `mops.py`：加 `learn --forget` 與 1 個 selftest 案例；鏡像不同時的提示改指向 `docs_check.py sync`（`hkexnews.py` 同）。
- `docs_check.py`：加 `unused`，selftest 13/13。

## 7. 待使用者確認

1. 上面第 2 輪 §7 的 7 項都還沒決定，全部沿用。
2. `sector-router` §5.7 的預設門檻是否同意。
