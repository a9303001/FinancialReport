# RewriteDocs 執行報告 20270101

## 1. 總覽

- 範圍 97 個檔（含 2 個新檔）：改 63、沒改 34、未完成 0。
- 總行數：22,637 → 約 22,970。變多的主因是腳本補 selftest 案例、新增美國關稅速查檔。
- 上次報告（2026-12-29）已被刪除，從 git 取回；沒有「未完成」，所以先看上次沒改的檔與之後新增的房價圖腳本。
- B、C、D、E／F 組由四個子代理修改，主代理看過 diff 才 commit；A、G、H 由主代理修改。

## 2. 驗證

- `docs_check.py check`：`67 份文件、輪替表 31 間；0 個 FAIL`（含 `.agents/` 與 `.claude/` 相同）。
- `long`：2 → 0。`unused`：2 → 2，都是 `ullet.com`、`cdn.ullet.com`。
  - 保留原因：`AGENTS.md` 二 §4.3 指名 Ullet，EDINET 不能用時它是日股原檔 PDF 的最後備援。
- `.md` 上限：改前、改後都沒有超過的檔；`AGENTS.md` 15,077 → 15,129 bytes；`description` 總長 16,552 bytes 不變。
- `lost`：列出的都是月份標記更新、被取代的寫法或舊變更紀錄，沒有漏掉仍在用的規則。
- 四個下載 Skill 的線上 selftest 全部通過。
- MCP 四個伺服器用設定檔指令實際啟動：playwright 25 個工具（並成功開啟網頁）、yfinance 9、sec-edgar 21、pymupdf4llm 1。Gemini 端未實測。
- `claude doctor`：沒有 `Invalid settings`。
- 官方文件（Antigravity 的 skills、rules、mcp、permissions、hooks；Claude Code 的 skills、mcp、permissions、memory）核對過，讀取表與上限沒變。

## 3. 各檔改善

### A 組
- `AGENTS.md`：「六」的適用清單漏了 `IndexChart/IndexChartResult.md`，補上並拆成條列；規則不變。
- `github/SKILL.md`：開工步驟先補齊淺層 clone，否則查不到舊 commit；寫明單檔 800 行上限。
- `github/scripts/github_ops.py`：見第 6 節。

### B 組
- `sector-router/SKILL.md`：§4 關鍵字移到 `references/keywords.md`，本文從幾乎滿載降到約 21,900 bytes；IFRS 18 的起算年度寫清楚（3 月決算公司從 2028 年 3 月期起）。
- `sector-router/references/keywords.md`（新）：18 組判定關鍵字，原文搬移。
- `sector-router/references/us_tariffs.md`（新）：跨產業共用的美國關稅與判斷順序；原本只寫「查稅號」，沒有稅率可查。
- `sector-router/scripts/sector_md.py`：見第 6 節。
- `sector-autos`：加拿大整車與核心零件改 35%，符合 USMCA 也不再全免，舊寫法只剩墨西哥適用；補歐盟 CBAM 擴大案。
- `sector-banks`：美國未實現損益分 5 年計入，改掉會誤以為 2028 年就全額衝擊的寫法。
- `sector-business-services`：補 2026-12-24 白領外移備忘錄，標明還不是規定。
- `sector-consumer-goods`、`sector-consumer-services`：補日本食品消費稅 2027-04-01 起降為 1%；後者另補台灣 2027 年最低工資。
- `sector-hardware`：補中國電池出口退稅 2027-01-01 起取消；關稅改引用共用檔。
- `sector-healthcare`：補日本 2027 年度藥價改定門檻、GLOBE 影響規模、學名藥關稅的時程。
- `sector-industrials`、`sector-materials`：補金屬、機械與精煉銅關稅的指引。
- `sector-real-estate`：央行管制拆成條列；補日本繼承稅 5 年規則對包租建商的影響。
- `sector-reits`：補 J-REIT 買不動產的稅率優惠到 2027-03-31。
- `sector-software`：補軟體資本化新規（ASU 2025-06）的適用年度。
- `sector-telecom`：「三大電信合併後」會讀成三家合併，改清楚。
- `sector-utilities`：補中國風電增值稅退稅的終止時點。

### C 組
- `mops/SKILL.md`、`mops/scripts/mops.py`：1～5 月照舊流程只會拿到 1 份年報，已修（見第 6 節）。
- `mops/references/sources.md`：更新雲端被擋比例；補「查無所需資料」與永續專章的判別。
- `edinet/SKILL.md`、`edgar/SKILL.md`、`hkexnews/SKILL.md`：結束碼 2 也可能是參數打錯，原寫法會讓 AI 誤判成金鑰錯或被擋；hkexnews 另更正 01426 營運數據是每季發布。
- `edgar/references/lessons.md`：補 SEC 半年報 10-S 提案與偵測方法。

### D 組
- `InvestFolder/SKILL.md`、`scripts/invest_folder.py`：元旦起把「股利已領完」誤判成 2027 年，已修。
- `collectStk/SKILL.md`：寫明近三個月跨年的起日；1～3 月必讀前一年的輿情彙整檔。
- `collectStk/scripts/check_md.py`、`selfcheck.py`：見第 6 節。
- `collectStk/references/filing_rules.md`：補港股業績公告命名；範例換成現役公司。
- `collectStk/references/opinion_template.md`：資料範圍補「更早的收錄在哪個檔」。
- `collectStk/references/sites_tw.md`：兩個法說會網站可直接 `curl`，改成第一做法；CMoney 美股端點實測可用。
- `collectStk/references/sites_jp.md`、`sites_hk_cn.md`、`sites_us_global.md`：重測站點，相符者更新驗證月份。
- `Convert2md/scripts/verify_and_report.py`：報告時間改台北時間。

### E、F 組
- `StockAnalysis/SKILL.md`、`references/fcf.md`：補不滿 5 年或卡在邊界時的燈號判定；補 IFRS 18 造成的現金流斷點。
- `StockAnalysis/scripts/check_result.py`：見第 6 節。
- `collectState/SKILL.md`：拆長行；02191 順豐房託改為「12-29 已完成出售」；中國統計局發布日依 2027 年日程表更正。
- `stateAnalysis/SKILL.md`：交付檢查看不到新檔，改成先 `git add` 再檢查。
- `stateAnalysis/references/chapter_guide.md`：補走勢圖自算層的 CSV 格式，以及缺套件或字型時的做法。
- `stateAnalysis/references/maintenance.md`：拆長行，補漏列的同步點。
- `stateAnalysis/references/hk.md`：REIT 還沒納入滬深港通，改掉查不到的「南向持有」要求；補統計局 2 月不發布的例外。
- `stateAnalysis/references/jp.md`：補繼承稅 5 年規則與 J-REIT 稅率優惠；寫明「X/5 區」要先扣掉辦公室。
- `collectState/scripts/state_tools.py`、`stateAnalysis/scripts/*.py`：見第 6 節。

### G、H 組
- `.claude/scripts/docs_check.py`：見第 6 節。
- `README.md`、`index.md`、`llms.txt`：`IndexChart/` 完全沒有說明，AI 不會知道它存在，已補；`index.md` 另補兩種漏列的檔名樣式。
- `.gitignore`：補 `CLAUDE.local.md`，因為有它時 Claude Code 就不讀 `AGENTS.md`。
- `Routines_RewriteDocs.md`：淺層 clone 步驟移到最前；寫出從 git 取回舊報告的指令；`IndexChart/` 列入不可動；子代理新增的法規要抽查原文。
- `Routines_Move2History.md`：排除清單去重複；新增資料夾時要補說明。
- `Routines_collectStk.md`：寫明 2 月沒有的日子當月不執行。
- `Routines_StockAnalysis.md`：修一題編號格式與多餘空行。
- `Routines_jp_state.md`、`Routines_hk_state.md`：產出補房價走勢圖。

## 4. 沒有修改的檔

沒標記的檔，子代理與主代理各完整看過一遍；標 ※ 的只完整看過一遍（子代理或主代理其中之一）。

- `.mcp.json`、`.claude/mcp_config.json`（兩檔）：兩份相同，四個伺服器都啟動成功。※
- `.claude/settings.json`：規則有效、不重複。`mcp__github__*`、`mcp__Claude_Docs__*` 不在連接器清單，但無法確認是不是內建，先保留。※
- `.claude/scripts/playwright-mcp.mjs`：語法檢查、實際啟動與開網頁都通過。※
- `.gitattributes`：註解與實際行為相符；本次就遇到它寫的副作用。※
- `robots.txt`：用解析器測試，主要爬蟲都允許。※
- `hourAnalysis.md`：引用的步驟與章節都存在。※
- `ArrangePublicOpinionMd/SKILL.md`：2026-12-31 與 2027-01-01 兩個基準日的過期結果和文件規則一致。
- `ArrangePublicOpinionMd/scripts/arrange_public_opinion.py`：在 5 家公司的副本上正式執行，跨年合併正確、重跑不重複。※
- `Convert2md/SKILL.md`：用自製掃描 PDF 走過失敗路徑，和文件相符。
- `Convert2md/scripts/html2md.py`：6 份真實 10-K／10-Q 轉檔，數字遺失 0、亂碼 0。※
- `Convert2md/scripts/scan_pending.py`：讀過全檔，沒有發現錯誤。※
- `StockAnalysis/references/writing_rules.md`：各段行數總和、標題與條號和檢查器一致。
- `StockAnalysis/references/final_check.md`、`layout.md`、`reit_dpu.md`（三檔）：編號、範例算式重算都正確。※
- `stateAnalysis/references/output_template.md`：骨架、錨點與圖片行和腳本相符。※
- `collectStk/references/mcp_precheck.md`：沒有發現矛盾；沒有重做各 MCP 探測。
- `collectStk/references/report_template.md`：七個章節和 `SKILL.md` §11 一致。
- `collectStk/references/self_check.md`：E1～E9、W1～W3 和腳本相符。※
- `collectStk/scripts/inventory.py`：34 個案例通過，四家公司實跑的跨年日期正確。※
- `edgar/.env.example`、`edinet/.env.example`（兩檔）：變數名與說明和腳本相符。※
- `edgar/references/company_hints.json`：3 家都是現役公司。※
- `edgar/scripts/edgar.py`、`edinet/scripts/edinet.py`、`hkexnews/scripts/hkexnews.py`（三檔）：逐項對照文件，並用現役公司實測 2027-01-01 的選檔，都正確。※
- `mops/learned.json`：10 家都是現役公司，日期在 12 個月內。※
- `github/references/lessons.md`：沒有條目，五個標題都在。※
- `sector-energy`：油價區間已標為例子，沒有會過期的數字。
- `sector-insurance`：查過台灣、日本的清償制度，沒找到 2027-01-01 的變動。
- `sector-media`：沒有會過期的法規，指標前後一致。
- `sector-semiconductors`：出口管制、晶片與多晶矽關稅仍正確。
- `sector-router/references/skeleton.md`：和 18 個 Skill 的章節一致。※

## 5. 刪除項目、規則語意變更與設定檔修改

### 刪除
- `collectState` 02191 的舊條件與「逾期失效」（§2.3 A1、A4）。
- `sector-autos` 舊 USMCA 說法、`sector-hardware` 舊關稅句（A1、A2）。
- `collectStk` CMoney 美股「未逐一驗證」（A1）。
- `mops`、`InvestFolder`、`github` 較舊的變更紀錄（只留 2 筆）。

### 規則語意變更
- FCF 燈號：不滿 5 年改看達標比例；同時符合兩種燈號取較差的。5 年資料的判定不變。
- mops：民國「前年」的股東會清單頁 1～5 月改為必抓；永續專章不算年報。
- InvestFolder：`--year` 預設由今年改成活頁簿最後更新的年度。
- collectStk：1～3 月必讀前一年的輿情彙整檔；公司名比對變嚴。
- `hk.md`：房託通開通前不查南向持有。`jp.md`：P3 情境擴為「繼承稅改」。
- 美國跨產業關稅只維護在 `us_tariffs.md`；判定產業時多讀 `keywords.md`。

### 設定檔
- MCP 與權限設定都沒有改。只有 `.gitignore` 加 `CLAUDE.local.md`。

## 6. 腳本修改（selftest 全過）

- `docs_check.py`（32 → 35）：
  - 根目錄資料夾沒寫進 `README.md`、`index.md` 就 FAIL（當場抓到 `IndexChart/`）。
  - 出現 `CLAUDE.md`、`GEMINI.md` 就 FAIL。
  - 緊鄰兩條相同標籤的條列就 FAIL：本次併入 `master` 時，`index.md` 真的被疊出兩條，原本抓不到。
- `mops.py`：修 1～5 月漏抓年報；年報不足時提示可能漏了哪一頁；擋永續專章。
- `invest_folder.py`（60 → 64）：修跨年誤判，誤報由 12 條降到 3 條。
- `check_md.py`（5 → 8）：原本 `CF` 會因內文有 `CFO` 就通過；154 份現有財報比對，只有 2 份結果不同，都是舊版靠巧合通過。
- `selfcheck.py`（2 → 3）：多查其他 Skill 的 `references/`；下載腳本不見時改為報錯。
- `sector_md.py`（17 → 19）：合併後留下兩個相同欄位時會擋。
- `real_house_price_chart.py`（10 → 16）：殘缺資料會蓋掉舊圖、壞檔直接中斷、存檔失敗留暫存檔，都已修；正常情況的圖逐位元組相同。
- `state_analysis_tools.py`：月份格式寫錯時不再靜默略過後面資料；有圖缺摘要會擋。
- `state_tools.py`：發布日空白或格式錯會擋。
- `check_result.py`（139 → 141）：不存在的日期會擋；現有 32 份報告仍是 0 FAIL。
- `github_ops.py`：加單檔 800 行檢查；Windows 寫經驗庫不再變成 CRLF。

## 7. 待使用者確認

1. **2 月會漏掉兩間公司**：輪替表把 `00883中國海洋石油` 排在 29 日、`02633雅各臣科研製藥` 排在 30 日，2027 年 2 月都不會執行。建議把其中一間移到 13 日（目前空著）；沒有自行更動。
2. **FCF 不滿 5 年的燈號**：這條規則是新補的。建議採用；想更保守可改成「不滿 5 年最多給 ⚪」。
3. **美國關稅**：稅率變動很快，產能過剩 301 案 2027-01-25 開始聽證。已寫成每次 RewriteDocs 重查。
4. `collectStk/SKILL.md`、`collectState/SKILL.md` 本文離 24,000 bytes 只剩約 100 bytes，下次加內容前要先搬一段到 `references/`。
5. `Analysis/MyBuy_Analysis.md`、`IndexChart/IndexChart.md` 仍寫 Antigravity 舊工具名 `view_file`，不在本任務範圍，建議改 `read_file`。

Gemini 端這次不需要新增權限。

### 沒有驗證到的
- Windows 端、Gemini 端、Apify 路徑、真實的台股 PDF 下載。
- 檔內標 `[未驗證]`：美國銀行未實現損益 5 年比例、學名藥關稅報告期限、房託通目標時間、永續專章檔名代碼。
- 日本登錄免許稅優惠延長只在金融廳資料看到，財務省大綱裡沒找到對應條文。
- 主代理直接核對白宮公告原文的是：精煉銅、木製家具、加拿大汽車、擴產優惠；其他法規只由子代理查證。
