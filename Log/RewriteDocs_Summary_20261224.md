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

---

# 第 4 輪（2026-12-24，排程觸發）

重點放在「實際跑指令、讀原始碼、上網核對事實」。B～F 組由四個子代理平行檢查，主代理看過 diff 後才 commit。

## 1. 總覽

- 範圍 88 個檔（含這輪新增 4 個）：改或新增 59 個、沒改 29 個、未完成 0 個。
- 執行中使用者更新了規格（每個 `.md` ≤ 800 行且 ≤ 46,080 bytes、Claude 與 Gemini 共用），已合併進來並補做。
- 文件（`.md`＋`llms.txt`）總行數 8,460 → 8,710：主要是 `StockAnalysis` 拆成 5 檔，每檔多了標題與指引。
- `.agents/` 由 `docs_check.py sync` 產生，與 `.claude/` 相同。

## 2. 驗證

- `docs_check.py check`：`58 份文件、輪替表 31 間；0 個 FAIL`（15 項自檢全過）。
- 四個下載 Skill 的線上 selftest：全部通過。
- `long`：10 → 10（都是 `llms.txt` 的網址與說明行）；`unused`：0 → 0。
- `lost`：55 項，逐項看過，都是合併、過時或 §5 列出的刪除。
- `.md` 上限：只有 `StockAnalysis/SKILL.md` 超過，939 行、77,763 bytes → 564 行、45,004 bytes。
  - 內容逐行比對，除了 5 行改寫的指引，其餘都在新檔找得到。
  - `references/fcf.md`：§3.3.1～§3.3.4。`references/reit_dpu.md`：§3.4.1～§3.4.4。
  - `references/layout.md`：§3.2 用語清單、§4～§6 欄位細節與範例。`references/final_check.md`：§7、§8.3.3、§8.3.4、§9。
- `AGENTS.md` 14,405 bytes（上限 24,000）；全部 `description` 16,429 → 16,290 bytes。
- §2.6 的讀取表與上限已對照 Antigravity 官方文件（skills、rules、mcp、permissions、hooks），相符。
- Claude／Gemini 相容：MCP 用兩邊共同的寫法，在 Claude 端都能啟動；**Gemini 端未實測**。
- `claude doctor`：沒有 `Invalid settings`。Playwright MCP 實際啟動，列得出 25 個工具；yfinance MCP 查得到資料。

## 3. 各檔改善

### A、G、H 組
- `github/SKILL.md`：補 `auto-merge.yml` 遇衝突時只留言、不合併，以及處理方法。
- `github/references/lessons.md`：10 條經驗都已寫進正文，全部移除。
- `github_ops.py`：Windows 輸出導向檔案時中文會中斷，已修；補空節寫入案例。
- `docs_check.py`：`check` 擋超過 800 行、46,080 bytes 的 `.md` 與超過 24,000 bytes 的 `AGENTS.md`；另加「公司數與 `index.md` §9 網址要和實際資料夾相同」；`unused` 加查 `last_ok`；`lost` 會列出整份刪掉的文件；加跑 3 個 selftest。
- `playwright-mcp.mjs`：Windows 不能直接啟動 `npx.cmd`（Node 官方文件），改成經由 shell。
- `Routines_RewriteDocs.md`：配合上面的工具刪掉手動查法；寫明子代理分工方式。
- `Routines_Move2History.md`：驗證用的 `git diff --stat` 看不到已暫存的搬移，等於沒檢查，改成加 `--cached -M`；`TODAY` 寫明台北時間。
- `Routines_StockAnalysis.md`、`Routines_collectStk.md`：「目前是 13、31 日」寫死在 3 處，換輪替表就會錯，改成只看表；重試規則只留一處。
- `README.md`、`index.md`：刪「原 gemini/」；`index.md` 的「FCF 序列」改成現名「FCF 整理表」。
- `.gitignore`：加 `*.part`、`*.tmp`，因為下載中斷會留在公司資料夾，可能被一起 commit。

### B 組
- `sector-router/SKILL.md`：產業關鍵字改成現行 GICS 名稱，補證交所 2023 年新類別；搜尋與社群改歸軟體，和 `sector-media` 一致；補區間門檻的判讀；經驗日期改為用到就更新。
- `sector_md.py`：不存在的日期（2026-13-45）會通過，已修；加 `selftest`。
- `sector-healthcare`：台灣健保砍價自 2027 年起暫停 3 年。
- `sector-insurance`：固定句句尾引用錯誤；銀行子公司門檻改引用 router。
- `sector-materials`：補 CBAM 2028 年擴大到鋼鋁下游製品（待正式通過）。
- `sector-media`：內容支出的現金流分類寫錯，改成依 US GAAP 與 IFRS 分開。
- `sector-reits`：日本導管要件是「超過 90%」（租特法第 67 條之 15 條文已核對）；增發稀釋條件寫清楚；S-REIT 利息保障倍數寫明 ≥ 1.5 倍。
- `sector-semiconductors`：補 Section 232 晶片關稅。
- `sector-software`：ARR／NRR「不在 10-K」說得太滿，已改。
- `sector-telecom`：售後回租對 EBITDA 的影響依會計準則分開；補中國電信增值稅 6% → 9%。
- `sector-utilities`：P/B 公式補適用條件；補中國核電增值稅退稅的改變。

### C 組
- `mops.py`：**自己直連時一直抓不到 PDF**，因為下載頁用相對連結，已修並在雲端實際下載 3 份成功。另修重跑會重抓、同名 `.md` 被蓋掉、錯誤分類。
- `mops/SKILL.md`、`references/sources.md`、`learned.json`：「雲端一律被封鎖」與實測不符，改成時擋時放、先直連重試一次。
- `edinet.py`：當天存的半份申報清單 8 天後被當成完整版而漏件，已修；另修 `verify --code` 與 `_EDINET` 重複下載。
- `edinet/SKILL.md`：`--full-scan` 與 `--days` 的使用時機寫反，已改正。
- `edgar.py`：修 `lesson` 留下舊子條列、`hint` 去重無效、6-K 舊判斷、EX-13 來源網址。
- `edgar/SKILL.md`、`edgar/references/lessons.md`：補 6-K 搜尋限制、錯誤種類、TM 半期報告書。
- `hkexnews.py`：斷線的半份 PDF 被當成功、`02318.HK` 查不到、除牌後仍回舊資料，已修。
- `hkexnews/SKILL.md`：CID 重抓要連 `.md` 一起刪；股票清單檔數改正。

### D 組
- `arrange_public_opinion.py`：**修 5 種會誤刪或漏併的情況**（只比對前 200 字、非 UTF-8、檔名含 `[ ]`、代號像年份 2 種）；`SKILL.md` 同步。
- `html2md.py`：**SEC 表格的 `<td/>` 被忽略，數字會錯欄**，已修；表格被截斷時不再整張消失。
- `scan_pending.py`：同名 `.htm` 與 `.pdf` 不再互相覆寫；`verify_and_report.py` 補案例；`Convert2md/SKILL.md` 同步。
- `selfcheck.py`：`--fix` 會連 `.agents/` 的 `.env` 一起刪，已修；加 selftest。
- `collectStk/references/self_check.md`：檢查代碼與腳本相符；指令統一寫 `python3`。
- `inventory.py`：認得 `_EN`、`_Results` 檔名；`check_md.py`、`invest_folder.py`：Windows 輸出編碼。
- `collectStk/SKILL.md`：補沒有子代理工具時的做法；驗證分工、LIHKG 工具、HiStock 用途、EDINET 參數的矛盾改正；`sites_tw.md`：鉅亨 API 空值處理。
- `InvestFolder/SKILL.md`：變更紀錄。

### E、F 組
- `StockAnalysis/SKILL.md`（947 → 564 行，細則拆到 4 個 `references/` 檔）：合併 7 處重複；修正順序與預算矛盾；「信心度」補定義。
- `check_result.py`：Windows 印 emoji 會當掉，已修；32 份報告改前改後結果相同。
- `collectState/SKILL.md`：經產省、JNTO、HIBOR 抓法依實測改正；順豐房託補現況。
- `state_tools.py`：清單壞一行不再丟掉整份；含括號的網址不再截斷；`window` 與 `purge` 判斷一致。
- `stateAnalysis/SKILL.md`、`jp.md`、`output_template.md`：推送規則引用 `github`；導管要件改正；小辭典不再叫一般讀者去看內部檔。
- `state_analysis_tools.py`：缺月不再算成連續達標；說明文字不再教人覆蓋長期記憶；認得 `401A` 型代號。

## 4. 沒有修改的檔

下列檔讀過兩次（子代理一次、主代理一次），或讀過並實際執行：

- `AGENTS.md`：核對引用章節與來源網址；新浪公告停在 2024-07 仍正確，沒有過時規則。
- `CLAUDE.md`：固定一行 `@AGENTS.md`，依規則不動。
- `Routines_hk_state.md`：步驟與兩個 Skill 相符，同步 `master` 由 Skill 第 1 步負責。
- `Routines_jp_state.md`：同上，參數與產出檔名正確。
- `hourAnalysis.md`：引用的 Step 編號存在，2249 資料夾正確。
- `llms.txt`：公司數、網址、範例檔都存在（`check` 會自動核對公司數）。
- `robots.txt`：規則一組，沒有重複的 User-agent。
- `.gitattributes`：`merge=union` 與註解符合實際。
- `.mcp.json`：4 個伺服器這次都連上並列出工具。
- `.claude/mcp_config.json`：與 `.mcp.json` 相同。
- `.claude/settings.json`：規則有效、不重複；FMP、Morningstar、Nimble 尚未連線完成但仍在帳號裡，依規則保留。
- `.claude/mcp-patch/sitecustomize.py`：實際查詢 yfinance 成功，修正仍有效。
- `collectStk/references/report_template.md`：七節與 `SKILL.md` §11 一致。
- `collectStk/references/sites_hk_cn.md`：實測 HKEX、東方財富、AAStocks、富途等，狀態相符。
- `collectStk/references/sites_jp.md`：實測株探、Yahoo、日経、5ch、官網等，狀態相符。
- `collectStk/references/sites_us_global.md`：實測 8 個網址相符。
- `edgar/.env.example`：欄位名稱與腳本相同。
- `edgar/references/company_hints.json`：CF、EVTC、UHS 都是現役，實跑 `list` 正確。
- `edinet/.env.example`：欄位名稱與腳本相同。
- `sector-autos`：3 條經驗與 `2249湧盛` 的查證紀錄相符。
- `sector-banks`：合理 P/B 公式與 FCF 固定句正確。
- `sector-business-services`：take rate 公式與跨檔引用正確。
- `sector-consumer-goods`：成長拆解與紅旗門檻一致，沒有會過期的法規。
- `sector-consumer-services`：RevPAR 與租賃本金門檻和 `StockAnalysis` §3.3.1 一致。
- `sector-energy`：儲量壽命、替代率公式正確。
- `sector-hardware`：CCC 公式與 232／301 說法正確。
- `sector-industrials`：book-to-bill、營運比率與跨檔引用正確。
- `sector-real-estate`：淨負債比率公式正確，信用管制沒有寫死數字。
- `stateAnalysis/references/hk.md`：門檻與腳本一致；第 3 盞燈的矛盾等使用者決定。

## 5. 刪除項目、規則語意變更與設定檔修改

**刪除**

- `github` 經驗庫 10 條（A3）；`StockAnalysis` 7 處重複（A3）。
- `mops` 的「一律封鎖」說法與舊失敗統計（A1）、6781 的 FE6 舊說法（A2）。
- `collectState` 的 HKAB 舊網頁與經產省、JNTO 舊說法（A1）；`README.md`、`index.md` 的「原 gemini/」（A7）。
- 各下載 Skill 與 `github` 最舊一筆變更紀錄（只留 2 筆）；`edinet`「舊版逐日全掃」（A2）；`hkexnews.py` 永久快取。

**語意變更**

- `StockAnalysis`：信心度看最重要的 3 個數字（高＝都來自 12 個月內財報、公告或市價；中＝1 個推估；低＝2 個以上或有查無）。第 3 段「高」不足 3 則時由「中」補。
- `sector-router`：紅旗門檻是區間時，進入區間算 ⚪，越過較嚴重一端才算 🔴。
- `sector-utilities`：實際 ROE 連 3 年低於准許 ROE 時，P/B 改用實際 ROE。
- `sector-reits`：增發紅旗由 P/NAV「大幅小於 1」改成「小於 1」。
- `mops`：雲端先直連重試一次，仍被擋才走 MCP；不換 header、不密集重試。
- `ArrangePublicOpinionMd`：刪原檔前改比對全文；非 UTF-8 或空白檔不併、不刪。
- `collectState`：順豐房託最後交易日後不計入市場平均，除牌生效才從名單刪除。

**設定檔**：無修改。

## 6. 腳本修改

- 共改 19 支，內容見 §3；§2 的自檢全部通過。子指令、檔名、結束碼不變；`sector_md.py` 與 `selfcheck.py` 新增 `selftest`。
- 兩個下載 Skill（`edinet`、`hkexnews`）新增錯誤種類 `BAD_ARGS`。

**沒有驗證到的**

- Windows 的修正只能模擬（cp950 編碼）或依官方文件，沒有在真的 Windows 上跑。
- Firecrawl、Bright Data、Apify 的付費抓法沒有測。
- 健保砍價與中國電信增值稅的依據是新聞報導，沒有讀到主管機關原文。
- 台灣基金型 REIT「尚未三讀」沒找到 12 月的直接證據，原文保留。

## 7. 待使用者確認

1. **§5 的語意變更是否同意**，特別是信心度定義與 `mops` 先直連重試。
2. **「便宜／合理／偏貴」要不要訂數字門檻**：建議 PE 比自己 5 年中位數與同業都低 10% 以上才寫便宜，都高 10% 以上才寫偏貴。
3. **Firecrawl 連接器**顯示需要重新連線，請到 claude.ai 連接器設定處理。
4. **順豐房託（02191）**：12-23 已通過清盤與除牌，今天最後交易，但除牌還沒生效，名單仍是 11 檔。
5. **`8433弘帆/sector.md`** 引用不存在的 `sector-consumer-goods` §3.2、§3.3，下次分析時改正。
6. **Gemini 權限**：repo 內設定管不到。要自動執行就在自己電腦的 Antigravity 加 `command(git)`、`command(python3)`，以及 `mcp(yfinance/*)`、`mcp(sec-edgar-mcp/*)`、`mcp(pymupdf4llm-mcp/*)`、`mcp(playwright/*)`。
7. 沿用未決定的：2245 詠勝昌要不要移到 `History/`、日本 5 個月規則、`check_result.py` F11 用語、`SEC_EDGAR_USER_AGENT` 的 email 是否公開、`sector-router` §5.7 預設門檻。
   - 已決定（2026-12-24）：香港第 3 盞燈改用 4 個月規則；「連 6 月 ≥ 0」只留給階段 ②（`hk.md`）。
   - 已決定（2026-12-24）：`collectStk` §7.3 日股加入 Ullet，排第 ⑥ 當最後備援；實測做法與限制見 `sites_jp.md` §4.4。

---

# 第 5 輪（2026-12-24，排程觸發）

第 4 輪結束約 10 分鐘後開始，所以重點是：第 4 輪沒改到的檔、剛拆出來的 `references/`、實際跑指令。B～F 組由四個子代理平行做，主代理看過 diff 後才 commit。

## 1. 總覽

- 範圍 96 個檔（含這輪新增 `sector-router/references/skeleton.md`）：改 66 個（含新增）、沒改 30 個、未完成 0 個。
- 文件（`.md`＋`llms.txt`）總行數 8,843 → 8,928：新增的多半是補缺的 KPI、檔名規則與失敗處理。
- `.agents/` 由 `docs_check.py sync` 產生，與 `.claude/` 相同。

## 2. 驗證

- `docs_check.py check`：`66 份文件、輪替表 31 間；0 個 FAIL`（15 項自檢全過）。
- 四個下載 Skill 的線上 selftest：全部通過。
- `long`：12 → 0（其中 `llms.txt` 有 4 行是因為網址不再算長度，其餘是真的縮短）。
- `unused`：5 → 0（5 個都是 `example.com` 誤報，已修工具）。
- `lost`：逐項看過，都是合併、搬移、過時或 §5 列出的刪除。
- `.md` 上限：沒有檔超過 800 行或 46,080 bytes；`AGENTS.md` 14,405 bytes；全部 `description` 16,290 bytes，沒有變大。
- 新發現的上限：Antigravity 預載 Skill 時，`SKILL.md` 本文超過 24,000 bytes 會從尾端截掉（官方 `docs/skills`）。
  - `sector-router` 超過：25,016 → 約 22,970 bytes，骨架說明搬到 `references/skeleton.md`。
  - `check` 已加這項檢查，其他 Skill 都在上限內。
- §2.6 的其他內容已對照 Antigravity 的 skills、rules、mcp、permissions、hooks 與 Claude 的 skills 文件，相符。
- MCP：Playwright 實際啟動，列出 25 個工具；四個伺服器都連上。**Gemini 端未實測**。
- `claude doctor`：沒有 `Invalid settings`。這個 session 沒有信任資料夾，所以它提示略過 allow 規則，屬環境狀態。

## 3. 各檔改善

### A、G、H 組

- `github/SKILL.md`：推送前加跑 `docs_check.py check`；補 `merge=union` 疊出兩份內容的處理。
- `github/references/lessons.md`：唯一一條經驗已移進正文，移除。
- `github_ops.py`：`.DS_Store` 不再造成鏡像檢查失敗。
- `docs_check.py`：加「引用的章節要存在」與「`SKILL.md` 本文上限」兩項檢查；修 `example.com` 誤報與網址算進行長。
- `playwright-mcp.mjs`：瀏覽器版本改用數字排序，原本會把 999 排在 1200 前面。
- `sitecustomize.py`：說明改成現況（Chrome 指紋這次能通過代理）與移除條件。
- `index.md`：§3 補日股、美股原檔名與簡報、帶時間戳的台股原檔，原本這些現役檔對不到任何規則；刪沒有檔案在用的樣式；更正 PDF 說明與一處失效引用。
- `README.md`：目錄補 `.mcp.json` 與 `.claude/scripts/`；新增公司的最後一步加驗證指令。
- `llms.txt`：長行拆開，閱讀順序改成編號。
- `.gitignore`：補 `.env.local` 這類變體，原本會被 commit。
- `Routines_RewriteDocs.md`：寫入 24,000 bytes 上限與新檢查。
- `Routines_StockAnalysis.md`：寫明「SKILL §N」拆檔後去哪裡找；補沒有 `Skill` 工具時的做法。
- `Routines_collectStk.md`、`Routines_jp_state.md`、`Routines_hk_state.md`：補沒有 `Skill` 工具（Gemini）時的做法。
- `Routines_Move2History.md`：補檔案數的驗證指令；補 PDF 等非文字檔衝突時的做法，原本的附加法不能用。

### B 組

- `sector-router/SKILL.md`、`references/skeleton.md`（新）：降到上限內；更正引用。
- `sector_md.py`：未來日期、省略外框的表格原本會通過；Skill 名稱打錯原本印 0 筆且算成功。都已修。
- `sector-autos`：說明寫涵蓋輪胎與自行車卻沒有指標，已補。
- `sector-banks`：補證券經紀指標；補美國資本新制（聯準會 2026-12-10 說明原文）與壓力資本緩衝改用兩年平均。
- `sector-business-services`：高通膨會計補美國 GAAP 的做法。
- `sector-consumer-services`：美國公司的營業租賃租金原本會被重複扣一次，已補說明；補日本租賃新準則。
- `sector-energy`：補煤炭指標。
- `sector-materials`：CBAM 一行塞太多事，拆成 3 條。
- `sector-real-estate`：補仲介與代銷指標；台灣信用管制更新到 2026-12-18 生效的規定。

### C 組

- `edinet.py`、`edgar.py`、`hkexnews.py`、`mops.py`：**上次留下、還沒轉檔的 PDF 原本被 `verify` 算成通過**，已修。
- `edgar.py`：`hint --set` 漏寫 `=` 會刪掉設定，key 或數字打錯也照存；已擋下。
- `hkexnews.py`：`--fye-month 13` 不報錯且期末日推錯，已擋下。
- `mops.py`：`learn` 用公司簡稱會存到讀不到的位置；單純斷線被記成 IP 封鎖。都已修。
- 四個 `SKILL.md`：驗證失敗的處理寫法一致，並配合腳本更新。
- `edgar/references/lessons.md`：更正 accession 打錯的回應與 6-K 大小門檻。
- `mops/references/sources.md`、`mops/learned.json`：法說會簡報改成先直連；刪重複的統計數字。
- `edgar/.env.example`、`edinet/.env.example`：補填寫範例與驗證指令。

### D 組

- `collectStk/SKILL.md`、`sites_tw.md`、`sites_jp.md`、`sites_hk_cn.md`：Firecrawl 的 `query` 格式已不能用，改成 `markdown`；補必填參數。
- `collectStk/references/mcp_precheck.md`：子代理人原本讀不到 MCP 停用後的替代路徑；補 yfinance 在雲端可用的範圍。
- `collectStk/references/filing_rules.md`、`opinion_template.md`：刪與 `SKILL.md` 重複的規則；前者補一種舊檔名。
- `collectStk/references/sites_us_global.md`：檔頭的閱讀時機與 `SKILL.md` 矛盾，已改。
- `collectStk/references/self_check.md`：檢查代碼與腳本相符；指令統一寫 `python3`。
- `inventory.py`：認得英文決算短信與 A 股簡體報告。
- `html2md.py`：**SEC 表格的 `rowspan` 被忽略，數字會往左錯欄**，已修；`iso-8859-1` 檔的引號不再變成控制字元。
- `verify_and_report.py`：補上面兩個 bug 的案例。
- `Convert2md/SKILL.md`：指令統一寫 `python3`，並註明 Windows 用 `python`。
- `InvestFolder/SKILL.md`：更正匯率來源，是 Excel 線上資料而不是手動輸入。

### E、F 組

- `StockAnalysis/SKILL.md`：補「章節 → 檔案」對照；修正指到不存在標題的引用。
- `StockAnalysis/references/`：`layout.md`、`final_check.md` 標題加「（細節）」；`writing_rules.md` 閱讀時機與主檔一致；`reit_dpu.md` 範例的差額原因更正。
- `check_result.py`：不在 repo 根目錄執行會找不到檔；`UNIVERSITY`、`200 MW 底載電力` 被誤判成技術用語。都已修。
- `stateAnalysis/SKILL.md`、`chapter_guide.md`、`output_template.md`、`maintenance.md`：補五階段都不符合時的預設；統一欄位名與 `python3`。
- `stateAnalysis/references/hk.md`：國房景氣指數停列的時間更正為 2026 年起（國家統計局新聞稿）。
- `state_analysis_tools.py`：欄位名寫成「市場燈號」時，兩章燈號不同卻不報錯，已修。
- `collectState/SKILL.md`：指令統一寫 `python3`。

## 4. 沒有修改的檔

全部完整讀過；下列是看到的結果：

- `AGENTS.md`：引用章節都存在，5 個來源網址測過；富途、IR Bank、新浪回 200，Ullet 回 403、財報狗回 202（擋 `curl`，不是失效）。
- `CLAUDE.md`：固定一行，依規則不動。
- `hourAnalysis.md`：Step 編號、資料夾與參數正確；唯一的任務（2249）已有 2026-12-24 的分析檔。
- `robots.txt`：規則只有一組，沒有重複；`*` 已涵蓋沒列名的爬蟲。
- `.gitattributes`：設定與註解符合實際，`check` 也會抓重複標題。
- `.mcp.json`、`.claude/mcp_config.json`：兩份相同，四個伺服器都連上。
- `.claude/settings.json`：規則有效、不重複；FMP、Morningstar、Nimble 仍在帳號裡，依規則保留。
- `ArrangePublicOpinionMd/SKILL.md`、`arrange_public_opinion.py`：只跑 `--dry-run`，32 間公司、333 個檔分類合理。
- `scan_pending.py`：參數與刪檔規則和文件相符。
- `invest_folder.py`：selftest 50/50，`check` DRIFT 0。
- `StockAnalysis/references/fcf.md`：樣板數字全部重算，相符。
- `state_tools.py`：讀完原始碼，沒有能重現的 bug。
- `collectStk/references/report_template.md`：七節與 `SKILL.md` §11 一致。
- `check_md.py`、`selfcheck.py`：讀過原始碼，selftest 通過。
- `edgar/references/company_hints.json`：3 間都是現役，實跑 `list` 正確。
- `sector-consumer-goods`：說明列的品類本文都有對應指標。
- `sector-hardware`：CCC 公式與關稅說法正確。
- `sector-industrials`：book-to-bill、營運比率與引用沒有矛盾。
- `sector-healthcare`、`sector-insurance`、`sector-media`、`sector-semiconductors`：優先 KPI 都在 §3 內，引用存在；法規日期第 4 輪剛查過，這次沒有重查。
- `sector-software`、`sector-telecom`、`sector-utilities`：同上。
- `sector-reits`：台灣基金型 REIT 修法重查，最新報導仍停在一讀後，與原文不衝突。
- `stateAnalysis/references/jp.md`：引用與腳本一致；便宜度的空檔見 §7。

## 5. 刪除項目、規則語意變更與設定檔修改

**刪除**

- `github` 經驗庫 1 條、`filing_rules.md` 與 `opinion_template.md` 各 1 條重複規則（A3）。
- Firecrawl `query` 格式的用法（A1）；`edgar` 的「回 200 不是 404」（A1）；`mops` 的「雲端同樣封鎖」（A1）。
- `mops` 的「25 次被擋 4 次」（A4，`sources.md` §S1 保留）；`InvestFolder` 已刪檔案的說明（A5）。
- `index.md` 的 `*Q*-10-Q.md` 樣式（A5）；各 Skill 最舊一筆變更紀錄（只留 2 筆）。

**語意變更**

- `stateAnalysis` §5.1：五階段都不符合時寫 🧊 並註明卡在哪個條件；原本沒有規定。
- 四支 `verify`：還沒轉檔的 PDF 由「通過」改成「失敗、結束碼 1」。
- `hkexnews --accept-zh`：英文版已知會亂碼的公司也可以用。
- `edgar hint --set`：只接受 3 個 key。
- `sector_md.py`：`updated` 填未來日期算錯誤；`list --skill` 名稱打錯回結束碼 2。
- `github` §1.3：推送前必須跑 `check`；只改公司資料夾、`*_state/` 或 `Log/`，且沒有併入新 commit 時可略過。

**設定檔**：`.gitignore` 加 `.env.*`，並保留 `.env.example`。其他設定檔無修改。

## 6. 腳本修改

- 改 14 支：`docs_check.py`、`playwright-mcp.mjs`、`sitecustomize.py`（只改說明）、`github_ops.py`、`sector_md.py`、`check_result.py`、`state_analysis_tools.py`、`inventory.py`、`html2md.py`、`verify_and_report.py` 與四支下載腳本。
- selftest 全部通過；沒有補案例的修正只有 `sector_md.py list`、`github_ops.py`、`playwright-mcp.mjs`，都是手動驗證。

**沒有驗證到的**

- Windows、Gemini、Firecrawl、Bright Data、Apify 都沒有實測；改用 `markdown` 的依據是工具目前的參數清單。
- 汽車零件 232 關稅 12 月有沒有新變動、台灣基金型 REIT 12 月是否三讀，都沒查到直接證據。
- `html2md.py` 修正後，TLK 20-F 的年度表頭仍有幾欄偏一格。

## 7. 待使用者確認

1. **日本便宜度有空檔（較急）**：利差低於 250 bps 但 P/NAV 小於 1.0 時沒有對應等級；目前利差 2.63 個百分點，再縮 0.13 就會碰到。建議判 ➖（維持 🟡）。
2. **`CF/` 的季報表格可能錯欄**：舊檔是修正前轉的，來源已刪。建議用 `edgar` 重抓 2026Q2、2026Q3；`UHS`、`EVTC` 的 10-Q 不受影響。
3. **香港第 5 盞燈與階段 ④ 矛盾**：一處寫兩個條件都要成立，另一處寫任一成立。建議任一成立只讓燈變 🟢，兩者都成立才算階段 ④。
4. **香港「分批建倉點」**分內地型與本地型，沒寫由哪一個決定整體燈號。
5. **`stateAnalysis` §5.4 的季節性條件永遠不會成立**：要求 5 個月全在旺季，但旺季只有 2～3 個月。建議改成「5 個月內含旺季月份」。
6. **§5 的語意變更是否同意**，特別是五階段都不符合時寫 🧊。
7. **yfinance 的 `get_stock_info` 在雲端回空值**（Yahoo 回 401）；股價、股利、財報正常。StockAnalysis 要自己算 PE。
8. 沿用未決定的：第 4 輪 §7 第 2、3、4、5、6、7 點。

---

# 待確認事項的決定（2026-12-24，使用者授權代為決定）

處理第 1 輪 §7 的第 3～6 點；其他待確認事項不變。

1. **`check_result.py` F11**：已補。跳空、成交量能、乖離率、「股價⋯距／較⋯高低點」「股價創新高／新低」列為 FAIL；單獨的「量能」「距高點」也可能在講產能或漿價，只提醒（W05）。30 份現役報告新增 0 個 FAIL，selftest 84/84。
2. **Ullet**：已加進 `collectStk` §7.3 日股第 ⑥ 順位。限制：`curl` 回 403，要用 Firecrawl；J-REIT 沒有頁面；內容是 EDINET 轉載。
3. **順豐房託（02191）**：名單維持 11 檔，因為 12-24 只是最後交易日，除牌要等清盤完成。12-23 股東大會已通過；出售條件 (d)(e)(f) 未達成，最後期限 2027-03-31，已寫進 `collectState` §4.2。
4. **`Routines_RewriteDocs.md` 分組表**：不用改，`github` 已在 A 組、`InvestFolder` 已在 D 組。
