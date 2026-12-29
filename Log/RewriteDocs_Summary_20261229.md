# RewriteDocs 執行報告 20261229

## 1. 總覽

- 範圍 95 個檔：改 68、刪除 1、沒改 26、未完成 0。
- 總行數：21,995 → 22225。變多的主因是下載腳本補 selftest 案例，以及拆開過長的行。
- 找不到上一輪報告：`master` 的歷史在 2026-12-25 重建過，更早的 commit 查不到，所以沒有沿用的待辦，照常全做。
- B、C、D、E／F 組由子代理修改，主代理看過 diff 後才 commit；A、G、H 由主代理修改。

## 2. 驗證

- `docs_check.py check`：`65 份文件、輪替表 31 間；0 個 FAIL`（含 `.agents/` 與 `.claude/` 相同）。
- `long`：6 → 0。`unused`：3 → 2，剩 `ullet.com`、`cdn.ullet.com`。
  - 保留原因：`AGENTS.md` 二 §4.3 指名 Ullet，EDINET 不能用時它是日股原檔 PDF 的最後備援。
- `.md` 上限：改前、改後都沒有超過的檔；`AGENTS.md` 15,077 bytes；`description` 總長 16,552 bytes 不變。
- 四個下載 Skill 的線上 selftest 全部通過。
- MCP 四個伺服器都用設定檔的指令實際啟動並列出工具：playwright 25、yfinance 9、sec-edgar 21、pymupdf4llm 1。Gemini 端未實測。
- `claude doctor`：沒有 `Invalid settings`。
- 官方文件（Antigravity 的 skills、rules、mcp、permissions、hooks；Claude Code 的 skills、mcp）核對過，讀取表與上限都沒變；只有 App 的權限輸入方式不同，已改。

## 3. 各檔改善

### A 組
- `github/SKILL.md`：push 被拒時只併 `master` 會再被拒，改成先併入被拒的分支；補 422 與淺層 clone 的處理。
- `github/references/lessons.md`：422 條目移進正文後刪除。
- `github/scripts/github_ops.py`：中文路徑不再印成跳脫碼；`preflight` 也會抓 `.env.local` 這類變體。

### B 組
- `sector-router/SKILL.md`：補 IFRS 18 造成的營業利益口徑斷點；`check` 說明對齊腳本；刪 4 處重複。
- `sector-router/scripts/sector_md.py`：見第 6 節。
- `sector-autos`：232 零件關稅寫成可執行的條件（台灣合計上限 15%、USMCA 免課）；補輪胎 KPI；拿掉個股代號。
- `sector-banks`：補證券經紀的優先 KPI。
- `sector-consumer-services`：補郵輪、教育的優先 KPI。
- `sector-healthcare`：補學名藥、醫材、CRO、通路 KPI；OBBBA 上限與時程、藥品關稅、GLOBE 最惠國藥價寫出數字與日期。
- `sector-industrials`：補工業製品、航太國防、航空、貨運承攬 KPI。
- `sector-insurance`：清償制度一地一條，補香港 RBC、日本 ESR 門檻、C-ROSS 過渡期結束。
- `sector-materials`：補農化植保 KPI。
- `sector-media`：補廣告代理 KPI。
- `sector-real-estate`：「非受限現金」統一叫法，避免和 FCF 混淆；補物業管理 KPI 與央行新制門檻。
- `sector-reits`：補香港 REIT 私有化草案的現況。
- `sector-semiconductors`：補出口許可新規、晶片與多晶矽關稅、設備材料 KPI。
- `sector-utilities`：補 45Y／48E 期限與太陽能設備關稅。

### C 組
- `edinet`、`edgar`、`hkexnews`、`mops` 的 `SKILL.md`：`--force` 後要先刪舊 `.md`、結束碼 1 的涵蓋範圍寫清楚；變更紀錄只留 2 筆。
- 四支下載腳本：見第 6 節。
- `edgar/references/lessons.md`：html2md 體積比例依實測改為 5～11%；刪 1 條。
- `mops/references/sources.md`：財報狗補「`curl` 回 202 空頁」。

### D 組
- `collectStk/SKILL.md`：拆過長儲存格；Gemini 工具名依官方文件更正（`run_command`、`read_file`）。
- `collectStk/references/sites_jp.md`：拆 Ullet 長行；株探 PDF 網址可直接組出，補 403 備援。
- `collectStk/references/sites_tw.md`：更正 MoneyDJ 可翻頁；鉅亨備援 API 會依關鍵字失敗。
- `collectStk/references/sites_hk_cn.md`：新浪 `/roll/` 改列為可讀；刪 `gmteight.com`。
- `collectStk/references/sites_us_global.md`：`adanos.com` 要加 `-L`；yfinance 美股新聞可用。
- `collectStk/references/mcp_precheck.md`：yfinance 兩個工具改為「時好時壞，各試 1 次」。
- `collectStk/scripts/inventory.py`：見第 6 節。
- `Convert2md/SKILL.md`：路徑統一 `.claude/`；註明只看同名、不比新舊。
- `ArrangePublicOpinionMd/SKILL.md` 與腳本：刪無檔可用的檔名樣式；補結束碼 2。
- `InvestFolder/SKILL.md` 與腳本：逐表核對後刪過時的 9 欄舊版型；指令不再跨 shell 靠變數。

### E、F 組
- `StockAnalysis/SKILL.md`：缺口要放第 11 段 AI 區，兩處說法統一。
- `StockAnalysis/references/layout.md`：保費範例補每股金額，並改掉和總營收相同的數字。
- `StockAnalysis/references/writing_rules.md`：第 9、10 段拆成兩條。
- `StockAnalysis/references/final_check.md`：六欄檢查補「依據可省」的例外。
- `StockAnalysis/references/reit_dpu.md`：樣板補「配息 ÷ 可分派收入」。
- `collectState/SKILL.md`：補 JPX REIT 月報、恒生 REIT factsheet；重測 14 個來源。
- `collectState/scripts/state_tools.py`、`stateAnalysis/scripts/state_analysis_tools.py`：見第 6 節。
- `stateAnalysis/SKILL.md`：`check` 實際比對〇、二、十章，文件補上二。
- `stateAnalysis/references/output_template.md`：5 個月規則的分母改成實際區數。
- `stateAnalysis/references/chapter_guide.md`：拆長行；補腳本會擋的誇大詞。
- `stateAnalysis/references/maintenance.md`：改成先鏡像再 selftest，原順序必定 FAIL。
- `stateAnalysis/references/hk.md`：補負債比率上限 50%；浮動利率典型值改用實測；補土地續期與房地產稅授權的現況。
- `stateAnalysis/references/jp.md`：JPX REIT 買賣改為每月第 8 營業日；重要土地法修正改寫為已公布的條文；補 2027 年預扣稅組成。

### G、H 組
- `.claude/scripts/docs_check.py`：見第 6 節。
- `.mcp.json`、`.claude/mcp_config.json`：見第 5 節。
- `.gitignore`：補 `.claude/worktrees/`，因為 `git add .claude` 會把子代理的整份副本加進去。
- `.gitattributes`：刪沒有對應檔案的 `*.MD`。
- `README.md`：拆長行；刪已不存在的新聞掃描說明。
- `index.md`：§10 的 Skill 清單和 README 重複，改成一行引用；刪不存在的 `LatestNews*`。
- `llms.txt`：`sector.md` 寫「只是提示、要重新判定」和現行規則相反，改為直接採用。
- `Routines_RewriteDocs.md`：補淺層 clone 與找不到舊報告的處理；App 權限格式更正；刪 `mcp-patch`。
- `Routines_StockAnalysis.md`：同步與被拒的做法改引用 `github` Skill；缺口位置對齊。
- `Routines_collectStk.md`、`Routines_Move2History.md`：補開工前併入 `master`。
- `Routines_jp_state.md`、`Routines_hk_state.md`：原本只看未 commit 的變更，補查未推送的 commit。
- `hourAnalysis.md`：補回覆格式。

## 4. 沒有修改的檔

文件類看過兩遍（子代理一遍、主代理一遍，標 ※ 的除外）；腳本與 JSON 除非另註，只看過一遍。

- `AGENTS.md`：§4.3 的外部網址實測與描述相符；引用章節都存在；沒有可在不改規則下寫得更清楚之處。※只由主代理看
- `robots.txt`：政策與 User-agent 分組正確；OpenAI、Anthropic 的爬蟲名稱對照過官方頁。※只由主代理看
- `.claude/settings.json`：規則有效、不重複；連接器仍在帳號裡，含未完成連線者。`mcp__github__*`、`mcp__Claude_Docs__*` 不在連接器清單，但無法確認是不是內建，先保留。
- `.claude/scripts/playwright-mcp.mjs`：語法檢查與實際啟動通過。
- `Convert2md/scripts/html2md.py`：表格、rowspan、編碼案例通過；沒有另轉真實 SEC 檔。
- `Convert2md/scripts/scan_pending.py`、`verify_and_report.py`（兩檔）：用真實 PDF 跑完全流程，和文件相符。
- `StockAnalysis/references/fcf.md`：重算樣板全部數字，正確。※
- `StockAnalysis/scripts/check_result.py`：標題、條號、預算和文件一致；現有 32 份報告 0 FAIL。
- `collectStk/references/filing_rules.md`：命名對照腳本規則與現有檔名，相符。
- `collectStk/references/opinion_template.md`：欄位和 `inventory.py` 讀的標記一致。
- `collectStk/references/report_template.md`：七個章節和 `SKILL.md` §11 一致。
- `collectStk/references/self_check.md`：E1～E9、W1～W3 和 `selfcheck.py` 相符。
- `collectStk/scripts/check_md.py`：用真實決算短信跑過，正確。
- `collectStk/scripts/selfcheck.py`：檢查與 selftest 通過，沒有發現錯誤。
- `edgar/.env.example`：變數名與說明和腳本相符。
- `edinet/.env.example`：變數名、key 格式與說明和腳本相符。
- `edgar/references/company_hints.json`：3 家都是現役公司，日期在 12 個月內。
- `mops/learned.json`：10 家都是現役公司，日期在 12 個月內。
- `sector-business-services`：三型的優先 KPI 齊全，門檻都有數字，沒有會過期的法規。
- `sector-consumer-goods`：品牌、代工、代理的 KPI 齊全，沒有會過期的費率。
- `sector-energy`：五段的 KPI 齊全，油價區間已標為例子。
- `sector-hardware`：關稅寫成「查稅號」，不會過期。
- `sector-software`：SBC 與股數規則和 `AGENTS.md` 一致。
- `sector-telecom`：中國增值稅 9% 核對無誤。
- `sector-router/references/skeleton.md`：和 18 個 Skill 的標題比對，相符。

## 5. 刪除項目、規則語意變更與設定檔修改

### 刪除
- `.claude/mcp-patch/sitecustomize.py`（§2.3 A1、A3）：檔內自訂的刪除條件是「之後的 session 再確認 Chrome 指紋可通」。
  - 這次 Chrome 指紋 12/12 次請求成功，不帶補丁的 yfinance 4 個工具都正常。
- `github` 422 條目（A3）；`edgar` 6-K 期末日條目（A3）。
- 四個下載 Skill 與 InvestFolder 的舊變更紀錄（只留 2 筆）。
- `collectStk`：MoneyDJ 無法翻頁與 302 陷阱、新浪 `/roll/` 被擋（A1）；JAPAN-REIT 故障紀錄（A3）；`gmteight.com`（B3）。
- InvestFolder 9 欄舊版型、`_SubAgentC_feed` 樣式（A6）；`#REF!` 流水帳（A4）。
- `collectState` 美聯研究 [未驗證]（B3）；`hk.md`、`jp.md` 兩條不符事實的來源說明（A1）。
- `index.md` `LatestNews*`（A5）；`.gitattributes` `*.MD`（沒有對應檔案）。

### 規則語意變更
- `hk.md`：查不到浮動利率比時的預設值由 6 成改約 4 成，依據是 `hk_state/AnalysisResult.md` 的實測。
- `jp.md`：重要土地法修正不分國籍，寫明不算「外資限購」，所以不觸發 P0。這是依條文的判讀。

### 設定檔
- `.mcp.json`、`.claude/mcp_config.json`：yfinance 的 `env.PYTHONPATH=.claude/mcp-patch` → 移除（§2.5 第 1 點，補丁已刪）。
- 沒有新增任何權限、伺服器或 hook。

## 6. 腳本修改（selftest 全過）

- `docs_check.py`（30 → 32 案例）：連續列出的章節與 `AGENTS.md` 的中文章都會查，多涵蓋 45 個引用；`.agents/` 整個不見時也會 FAIL。
- `sector_md.py`（13 → 17）：檔尾沒換行會誤報、非 UTF-8 終端機跑 `--help` 會中斷；補查空行與多餘欄位。
- 四支下載腳本：`--force` 重抓後 `verify` 會拿舊 `.md` 算通過，已修；日期與時間統一用台北時間（Windows 仍用電腦本機時間）。
  - `edinet.py`：非上場公司代碼被截成 4 碼而撞名。
  - `edgar.py`：6-K 附件認不出表單；沒下載到文件也更新 `last_ok`。
  - `mops.py`：HTTP 錯誤被說成 IP 封鎖；公司清單連不上時不提示；`lessons --code` 不認簡稱。
- `inventory.py`（31 → 34）：手機存檔的貼文改列為輿情。
- `arrange_public_opinion.py`：`--today` 打錯會中斷；日期改用台北時間。
- `invest_folder.py`（58 → 60）：刪舊版型支援；`summary --json` 改前改後相同。
- `state_tools.py`：Big5、GB2312 網頁會解成亂碼，改為先照宣告解碼。
- `state_analysis_tools.py`：補上說明寫了但沒做的禁用詞比對。
- `github_ops.py`：見第 3 節 A 組。

## 7. 待使用者確認

1. **浮動利率預設值**：`hk.md` 由 6 成改約 4 成，會讓估出的利率敏感度變小。建議維持；想保守就改回 6 成。
2. **日本重要土地法不算外資限購**：請確認這個判讀。`jp_state/AnalysisResult.md` 還沒提到這部法律，下次跑日本排程時更新。
3. **三個子產業沒有專屬 KPI**：保險經紀、網路平台、電塔與資料中心。沒有來源依據，沒有自行編造；建議提供參考書或同意上網找來源。
4. **IFRS 18**：港股、日股 IFRS 公司 2027 年起、台股 2028 年起，營業利益組成會變，影響 OPM 與 5 年中位數。已在 `sector-router` 加註；公式不變。
5. `Analysis/MyBuy_Analysis.md` 仍寫已退役的 Antigravity 工具名 `view_file`，不在本任務範圍，建議改 `read_file`。
6. `sector-router/SKILL.md` 本文只剩約 90 bytes 空間，下次加內容前要先把 §4 關鍵字搬到 `references/`。

Gemini 端這次不需要新增權限。

**沒有驗證到的**
- Apify 路徑、真實的台股 PDF 下載、Windows 端。
- 只看到搜尋摘要、沒讀到原文：USMCA 改為每年審查、上海 234 號文的續期價、日本附加稅拆分、中國房地產稅試點授權期限。
