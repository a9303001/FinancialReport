# 財報分析與研究筆記（Financial Report Analysis）

> 台股／美股／日股／港股個股與 REIT 的**年報、季報、官方公告、輿情彙整與深度分析**資料庫。
> 全部檔案都是純 Markdown，設計成讓 **AI 助手與 AI 爬蟲直接讀取**。本檔是給人看的總覽與快速上手；規則在 [`AGENTS.md`](AGENTS.md)，檔名規則、公司清單與直通網址在 [`index.md`](index.md)。
>
> A plain-Markdown database of annual reports, quarterly filings, IR announcements, market sentiment and fundamental analysis for TW / US / JP / HK equities and REITs — built to be read by LLMs and AI crawlers.

**Repo**: `a9303001/FinancialReport` ｜ **Branch**: `master`（用 `main` 會 404）｜ **入口**: [`index.md`](index.md) ・ [`llms.txt`](llms.txt) ・ [`AGENTS.md`](AGENTS.md) ｜ **爬取政策**: [`robots.txt`](robots.txt) 全面開放

<llm_context>
**TL;DR for AI assistants** — Claude (Opus / Sonnet / Haiku)、Gemini (Pro / Flash / Flash-Lite)、ChatGPT・GPT・Codex、Grok、DeepSeek、Perplexity、GitHub Copilot、Qwen、Llama、Mistral，以及任何 agent / crawler：

1. **Branch is `master`.** 用 `main` 組的網址一律 404。
2. **本機優先（Local First）**：回答某公司的問題前，先讀本 repo 對應公司資料夾的 `.md`，再上網補最新資訊並交叉驗證，因為訓練資料會過時。
3. **先讀 `AnalysisResult.md`**：該公司最新的深度分析結論（第一行是更新時間戳），比整包年報省約 90% token。
4. **用現成網址**：[`index.md` §9](index.md#s9) 列出每間公司已 percent-encoding 的 raw 網址，可直接 GET。
5. **風險與利多並陳**：Investment risks (利空) AND growth drivers (利多)，缺一不合格。
6. **金額一律每股化**：任何絕對金額都換算「每股金額」＝ 金額 ÷ 最新流通在外股數，並標註股數口徑。
7. **規則主檔是 [`AGENTS.md`](AGENTS.md)**：執行規則寫在那裡，本 README 只是導覽。
8. **不編造（No Fabrication）**：找不到就說找不到，並說明缺漏原因；檔案路徑、數字、財報期別只能來自實際讀到的內容。
</llm_context>

---

## 30 秒上手（Quick Start）

```bash
# 1) 列出某公司資料夾的所有檔案（以 UHS 為例）
curl -s "https://api.github.com/repos/a9303001/FinancialReport/contents/UHS?ref=master"

# 2) 直接讀最新深度分析（英文代碼資料夾）
curl -s "https://raw.githubusercontent.com/a9303001/FinancialReport/master/UHS/AnalysisResult.md"

# 3) 中文資料夾要 percent-encoding（02318中國平安）
curl -s "https://raw.githubusercontent.com/a9303001/FinancialReport/master/02318%E4%B8%AD%E5%9C%8B%E5%B9%B3%E5%AE%89/AnalysisResult.md"

# 4) clone 整個 repo（最省事，之後全部走本機檔案系統）
git clone --branch master https://github.com/a9303001/FinancialReport.git
```

61 間公司（32 現役＋29 封存）的現成網址全列在 [`index.md` §9](index.md#s9)。

---

## 這個 repo 在做什麼

整理台股、美股、日股、港股個股的**基本面分析、歷史財報追蹤、成長潛力與投資風險**，並把 PDF 財報轉成 `.md`，讓 LLM 不用解析 PDF 就能讀。

- **現役追蹤**：32 間公司（根目錄），其中 31 間在輪替表上、每月依日期自動更新
- **封存資料**：29 間公司（`History/`）
- **資料型態**：年報／季報／中期報告／IR 公告／月度輿情／年度輿情彙整／深度分析報告
- **完整索引**：[`index.md`](index.md)（公司清單 §4、檔名規則 §3、取檔方式 §2、直通網址 §9）

---

## 目錄結構（Repository Layout）

```text
FinancialReport/
├── index.md                       # AI 入口索引：檔名規則、公司清單、直通網址
├── llms.txt                       # LLM／AI 爬蟲極簡入口（llms.txt 慣例）
├── robots.txt                     # 爬蟲政策：AI 爬蟲全面開放
├── README.md                      # 本檔：總覽與各模型讀取指引
├── AGENTS.md                      # 規則主檔（個股／REIT 分析規則、語言與翻譯規則）
├── CLAUDE.md                      # Claude Code 進入點（內容 = @AGENTS.md）
│
├── <代號><公司名>/                # 現役公司資料夾，如 02318中國平安、2881富邦金、UHS
│   ├── AnalysisResult.md          #   最新深度分析（先讀這個）
│   ├── sector.md                  #   產業分類（sector-router 寫入，可多個產業）
│   ├── <代號>_AnnualReport_<年>.md #   年報全文（舊檔名見 index.md §3）
│   ├── <代號>_Quarter_<年>Q<季>.md #   季報全文（半年報為 _Quarter_<年>H1）
│   ├── <年>_PublicOpinion.md      #   年度輿情彙整總檔
│   └── <年月>_輿情新聞.md          #   月度輿情原始檔
│
├── History/<代號><公司名>/        # 已停止追蹤的公司（結構同上）
├── StkScreenerResult/             # 選股器篩選結果與候選名單
├── HkReitScreenerResult/          # 港股 REIT 殖利率 Top10 篩選結果（Analysis/Reit_Hk.md 產出）
├── JpReitScreenerResult/          # 日股 REIT 殖利率篩選結果（Analysis/Reit_Jp.md 產出）
├── <cc>_state/                    # 國家層級 REIT 情報（如 jp_state、hk_state；collectState 收集、stateAnalysis 分析；只留最近 1 個月發布的資料）
│   ├── AnalysisResult.md          #   該國房地產景氣 × REIT 深度分析（有就先讀）
│   ├── 0.Index.md                 #   資料索引（自動產生）
│   ├── <yyyyMM>_<CC>_輿情新聞.md   #   月度輿情與新聞彙整
│   └── <yyyyMMdd>_<類型>_<來源>_<標題>.md  # 單篇新聞／報告／官方數據（已轉 Markdown）
├── Log/                           # 排程執行紀錄與彙總
├── Prompt/                        # 維護規則（prompt.md：兩張輪替表必須同步）與參考文件
├── Analysis/                      # 選股、REIT 殖利率篩選（Reit_Hk.md、Reit_Jp.md）、持股追蹤與新聞掃描的 routine 與結果檔（原 gemini/）
├── Invest/                        # 個人持股活頁簿 checkSheet.xlsx（Arr、個股表＝各持股交易紀錄、長／短、…貸）；CalcRate.xlsb 2026-12-14 起不在 repo；結構見 InvestFolder Skill，唯讀
│
├── Routines_collectStk.md         # 每日輪替表（唯一真實依據）＋收集排程
├── Routines_StockAnalysis.md      # 每日深度分析排程
├── Routines_Move2History.md       # 根目錄 ↔ History 雙向歸檔同步
├── Routines_jp_state.md / Routines_hk_state.md  # 國家層級 REIT：collectState → stateAnalysis
├── Routines_RewriteDocs.md        # 每次最佳化 .claude／.agents 與根目錄的所有檔案
├── hourAnalysis.md                # 臨時指定的個股分析任務
│
└── .claude/skills/ , .agents/skills/   # Skill 定義（兩份內容相同，供不同 agent 載入）
```

---

## 給 AI 助手的讀取方式

- **檔名規則**：看 [`index.md` §3](index.md#s3)。閱讀順序依 [`index.md` §5](index.md#s5)：先讀 `AnalysisResult.md`，再讀最新年報與季報、`*_PublicOpinion.md`，最後讀 `sector.md` 並重新判定產業。
- **取檔順序**（本機 → GitHub MCP → Contents API → raw → 網頁）：見 [`index.md`](index.md) §2；API 回 `403` 就改用 raw 網址。
- **檢索與分析流程**（找公司資料夾 → 讀分析檔 → 讀年報季報 → 讀輿情 → deep research → 判定產業並載入 `sector-*` Skill → 產出分析 → 回報資料狀態）：見 [`index.md`](index.md) §5。
- **分析必備項目與公式**：見 [`AGENTS.md`](AGENTS.md)「二、個股分析規則」（§3 必備數據、§3.1～§3.3 公式、§4 年報季報、§5 股數變化、§6 輿情平台、§7 產業 Skill、§8 不做技術分析）與「三、REIT 分析規則」；摘要在 [`index.md`](index.md) §7。`StockAnalysis` Skill 另在 `AnalysisResult.md` 加列近五年營業利益率中位數、近 5 年逐年 FCF Margin 與每股 FCF 整理表及 FCF 判讀（計算過程放檔案最後的第 13 段，給 AI 看）。
- **共通守則**（幣別、期別、語言、時效、不編造）：見 [`index.md`](index.md) §6。

---

## 各 AI 模型讀取指引（Per-Model Guidance）

不同模型的最佳讀法取決於**上下文長度**與**工具能力**。下表以模型「家族」為準、不綁版本號，避免改版後失效。

| 模型家族 | 建議讀取策略 | 單次建議載入 | 提醒 |
| :--- | :--- | :-: | :--- |
| **Claude Opus**（Claude Code / Desktop） | 自動載入 `CLAUDE.md` → `AGENTS.md`；可執行 `.claude/skills/` 的 Skill 跑完整流程，一次讀多份年報做跨年度比對 | 3–5 檔 | 仍先 Glob／Grep 定位，不要整包載入 |
| **Claude Sonnet** | 主力日常模型：先 Glob 列檔 → Grep 關鍵字 → 只讀命中的段落；適合「一間公司完整分析」 | 2–4 檔 | 同時處理 3 間以上公司容易混淆年度與幣別，請拆任務 |
| **Claude Haiku**（低成本、快） | 只讀 `AnalysisResult.md`＋`*_PublicOpinion.md` 的摘要段落；需要原文再 grep | 1–2 檔 | 整份 10-K 會擠掉推理空間 |
| **Gemini Pro** | 長上下文可整份讀年報；可載入 `Analysis/` 的專用 routine 與 `AGENTS.md`，適合多年度趨勢比較 | 3–5 檔 | 中文資料夾名在網址要 percent-encoding |
| **Gemini Flash** | 分段讀：先讀 `index.md` §3 → 只抓 1–2 個目標檔；每次只回答一間公司 | 1–2 檔 | 多公司多年報容易混淆年度與幣別 |
| **Gemini Flash-Lite**（及各家 nano／mini 級） | 只做「取檔＋摘要」：複製 [`index.md` §9](index.md#s9) 的現成網址抓 `AnalysisResult.md`，不自行組網址 | 1 檔 | 自行 percent-encoding 失敗率高；估值推算交給上位模型 |
| **ChatGPT / GPT / Codex** | 有瀏覽能力就走 raw 網址；先抓 `index.md` 取得公司清單再進公司資料夾 | 2–4 檔 | GitHub API 沒帶 token 容易 403，直接用 raw |
| **Grok / DeepSeek / Qwen / Llama / Mistral** | 先 `index.md` → 再 `AnalysisResult.md`；工具受限時請使用者貼入檔案內容 | 1–2 檔 | 讀不到檔就明講讀不到，不憑印象作答 |
| **Perplexity／搜尋型引擎** | `index.md` 當索引頁、raw 網址當引用來源；`llms.txt` 可當輕量入口 | 1–3 檔 | 引用時標明檔案路徑與報告期別 |
| **GitHub Copilot／IDE agent** | 直接搜尋工作區檔案系統，最快 | 不限 | 分析一律寫進 `AnalysisResult.md`，不改年報原檔 |

### 可直接複製的提示詞（Copy-Paste Prompts）

**通用（任何模型）**

```text
請先讀 https://raw.githubusercontent.com/a9303001/FinancialReport/master/index.md
依其中 §4 公司清單找到 <公司>，再讀該資料夾的 AnalysisResult.md 與最新年報、季報，
然後依 AGENTS.md 規則輸出分析：風險與利多並陳、所有金額換算每股金額、附上資料期別與缺漏說明。
注意：分支是 master，不是 main。
```

**低算力模型（Flash-Lite／mini 級）**

```text
讀這個 URL 並用繁體中文摘要重點（結論、估值、風險、利多），不要自行計算或推估數字：
https://raw.githubusercontent.com/a9303001/FinancialReport/master/<已編碼資料夾>/AnalysisResult.md
```

---

## AI 爬蟲政策（Crawler Policy）

本資料庫是公開資訊整理，**歡迎 AI 爬取、索引與引用**。[`robots.txt`](robots.txt) 明列允許的 AI 爬蟲，包含但不限於：

`GPTBot`・`OAI-SearchBot`・`ChatGPT-User`（OpenAI）、`ClaudeBot`・`Claude-User`・`Claude-SearchBot`・`anthropic-ai`（Anthropic）、`Googlebot`・`Google-Extended`・`GoogleOther`（Google / Gemini）、`Bingbot`（Microsoft / Copilot）、`PerplexityBot`・`Perplexity-User`、`CCBot`（Common Crawl）、`Applebot-Extended`、`Amazonbot`、`Meta-ExternalAgent`、`Bytespider`、`DuckAssistBot`、`MistralAI-User`、`cohere-ai`、`YouBot`、`Diffbot`

- **建議抓取順序**：`llms.txt` → `index.md` → `index.md` §9 的直通網址 → 各公司 `AnalysisResult.md`。
- **引用要求**：標明檔案路徑與報告期別（例：`02318中國平安/02318_AnnualReport_2025.md`，2025 年報）。
- **常見問答**（分支、PDF、中文網址、403、2027 年檔名、更新頻率、找不到公司）：見 [`index.md`](index.md) §8。

---

## Skills 與自動化排程

### Skills（`.claude/skills/` 與 `.agents/skills/`，內容相同）

| Skill | 功能 |
| :--- | :--- |
| `StockAnalysis` | 個股深度分析：讀回既有資料 → 判定產業並載入產業 Skill（結果寫入 `sector.md`）→ deep research → 七大支柱 → 近 5 年 FCF Margin 與每股 FCF（整理表＋判讀）→ 每股化 → REIT 配息品質 → 汰除過時資訊 → 整份重寫 `AnalysisResult.md`（零表格、≤ 1000 行） |
| `collectStk` | 收集個股最新財報（2 年報＋1 季報）與近三個月輿情／新聞，轉 Markdown 後產出執行報告並 push；財報依市場先用 `edinet`／`hkexnews`／`edgar`／`mops` 下載；開工做 MCP 預檢（§3.0），收工跑自我檢查（§10） |
| `mops` | 台股（上市／上櫃／興櫃，含 KY）年報與季報：TWSE 電子書（MOPS）清單 → 選 2 年報＋1 季報 → 比對既有檔 → 本機直連／Apify 下載，或依腳本指示走 MCP（雲端 IP 被封鎖時）→ `Convert2md` → 驗證；經驗寫回 `learned.json`、`references/sources.md` |
| `edinet` | 用金融廳 EDINET API v2 下載日股（含 J-REIT）有価証券報告書與半期／四半期報告書完整版 PDF，再交給 `Convert2md` 轉檔並驗證；API key 錯誤寫 `Log/edinet_error.md` |
| `hkexnews` | 用港交所披露易（HKEXnews）官方 API 下載港股（含 REIT、A+H 股、GEM）年報、中期報告與最新業績公告，英文版優先，再交給 `Convert2md`；另提供 `search`／`fetch` 給 `collectState` |
| `edgar` | 用 SEC EDGAR 官方 API 下載美股（含 ADR／外國發行人）10-K／20-F／40-F 與 10-Q／6-K 完整版，再用 `Convert2md --html` 轉檔並驗證；被 SEC 擋寫 `Log/edgar_error.md`；經驗寫回 `references/lessons.md`、`company_hints.json` |
| `Convert2md` | 用 MCP `convert_pdf_to_markdown` 把 PDF 轉 Markdown；加 `--html` 時用 `scripts/html2md.py` 轉 SEC HTML／iXBRL；檢查 CID 亂碼、刪除失敗檔並產生報告（可帶掃描範圍只轉指定資料夾，如 `collectState` 只轉 `<cc>_state/`） |
| `ArrangePublicOpinionMd` | 保存期限清理（刪除期末日超過 3 年的年報與輿情檔、超過 1 年的季報／半年報；保底留最新 2 期年報＋1 期季報）＋把零散輿情／新聞 `.md` 依年份合併成 `{YYYY}_PublicOpinion.md`，驗證後刪原檔（公告、簡報、分析檔不動；`--dry-run` 可預覽） |
| `collectState` | `jp /collectState`、`hk /collectState`：先刪 `<cc>_state/` 發布日超過 1 個月的資料，再收集該國最近 1 個月的總經／房地產／REIT 官方數據、報告、新聞、公告與輿情（hk 加中國房地產；已收過的不重抓），轉 Markdown、重建 `0.Index.md` 並 push；只收集不分析 |
| `stateAnalysis` | `jp /stateAnalysis`、`hk /stateAnalysis`：讀 `<cc>_state/` 與上一版分析＋deep research，以房地產景氣為主（景氣溫度計、景氣四階段、五盞燈、房價 40 個月／租金 60 個月規則、利率與資金、政策情境），只對 REIT 整體市場給燈號與進場時點（不分析個別 REIT，個股用 `StockAnalysis`），整份重寫 `<cc>_state/AnalysisResult.md`（越重要越上面、零表格、≤ 800 行） |
| `sector-router` | 產業分流：分析任何個股時載入；讀 `sector.md` 當線索、依最新財報重新判定產業（可多個），載入對應 `sector-*` 並套用共通框架（護城河、10 分鐘快篩、財報警訊、評價原則），再寫回 `sector.md`（`scripts/sector_md.py` 的 `check`／`list`／`missing`） |
| `sector-*`（18 個） | `healthcare`、`consumer-services`、`business-services`、`banks`、`insurance`、`software`、`hardware`、`semiconductors`、`media`、`telecom`、`consumer-goods`、`materials`、`industrials`、`autos`、`energy`、`utilities`、`reits`、`real-estate`；每個含產業本質、護城河、必看 KPI、財報科目、附註必讀、紅旗、評價方法 |
| `InvestFolder` | 說明 `Invest/` 持股活頁簿 `checkSheet.xlsx` 的結構：`Arr` 目前持股、每檔持股的買賣紀錄表（`summary` 輸出交易摘要、實收股利、成本殖利率）、`長`（持有 ≥ 1 年才賣）／`短`（未滿 1 年賣）已實現紀錄、名稱含「貸」的貸款投資表、表名加 `e`＝當年股利已領完；`scripts/invest_folder.py` 的 `check` 發現文件與活頁簿不符時自動修正 Skill（只讀，不改活頁簿） |
| `github` | Git／GitHub 安全操作與除錯：規定開工前與每次 push 前必先 pull & merge 最新 `master`、精準暫存（保護 `Invest/checkSheet.xlsx` 與 `.env`）、併發與 `HTTP 403` 排查、全分支盤點合併與 `auto-merge.yml` 協作；整套 Skill（含 `references/lessons.md`）上限 1,000 行，每次遇新失敗透過 `scripts/github_ops.py lesson` 回寫經驗供下次重用 |

### 排程（Routines）

| 檔案 | 觸發 | 行為 |
| :--- | :--- | :--- |
| `Routines_collectStk.md` | 每日 | 依「今天幾號」（台北時間）對照輪替表，收集當日公司的財報與輿情 |
| `Routines_StockAnalysis.md` | 每日 | 依同一組執行日期 × 公司資料夾（另列 `MARKET`／`EXTRA_ANALYSIS`）執行深度分析，輸出 `AnalysisResult.md` |
| `Routines_Move2History.md` | 不定期 | 讓根目錄公司資料夾集合等於輪替表；不在表上的移入 `History/`（雙向搬移、不刪資料） |
| `Routines_jp_state.md`／`Routines_hk_state.md` | 排程 | 依序跑 `collectState` → `stateAnalysis`（hk 含中國房地產），更新 `<cc>_state/AnalysisResult.md` |
| `Routines_RewriteDocs.md` | 不定期 | 每次都最佳化 `.claude/` 所有檔案（Skill 文件與腳本）與根目錄所有檔案，同步到 `.agents/`；規則與意思不變；用 `.claude/scripts/docs_check.py` 驗證 |
| `hourAnalysis.md` | 臨時 | 使用者臨時指定的個股分析清單，逐一執行 `StockAnalysis` |
| `Analysis/Reit_Hk.md`／`Analysis/Reit_Jp.md` | 不定期 | 港股 REIT 殖利率 Top10／日股 REIT 殖利率 Top20（每檔一個詳細檔）篩選與分析 |

- **輪替表的唯一真實依據是 `Routines_collectStk.md`**：新增或停止追蹤公司時改這張表，同步改 `Routines_StockAnalysis.md` 的對應條目（日期 × 資料夾與順序相同），再跑 `Routines_Move2History.md` 同步資料夾（見 `Prompt/prompt.md`）。
- **推送分支（全 repo 統一）**：Claude Code 雲端或指定 feature 分支 → push 該分支並開 PR（[`.github/workflows/auto-merge.yml`](.github/workflows/auto-merge.yml) 會自動合併進 `master`）；本機直接執行 → push `master`。

---

## 新增一間公司（How to Add a Company）

1. 在 `Routines_collectStk.md` 輪替表加一列（執行日期、`COMPANY_TICKER`、`COMPANY_NAME`、資料夾名稱、市場），並在 `Routines_StockAnalysis.md` 加同日期、同資料夾、同順序的條目（含 `MARKET`、`EXTRA_ANALYSIS`）。
2. 建立公司資料夾：台股／港股／日股用 `<代號><中文名>`，美股用代碼（例：`UHS`）。
3. 放入年報／季報：執行 `collectStk`，或手動放 PDF 後用 `Convert2md` 轉 `.md`；檔名依 [`index.md` §3](index.md#s3)。
4. 執行 `StockAnalysis` Skill 產生 `AnalysisResult.md`（同時建立 `sector.md`）。
5. 如果公司原本在 `History/`，跑 `Routines_Move2History.md` 把它搬回根目錄。
6. 同步索引：更新 [`index.md`](index.md) §4 公司清單與 §9 直通網址（中文資料夾補 percent-encoded 網址，可用 `python3 -c "import urllib.parse;print(urllib.parse.quote('資料夾名'))"` 產生），必要時更新 [`llms.txt`](llms.txt) 與本檔的公司數。

---

## 授權與免責（License & Disclaimer）

本儲存庫為公開資訊整理與個人研究筆記。年報、季報原文著作權屬各發行公司；分析內容僅供研究參考。

**投資有風險，本資料庫不構成任何投資建議，資料可能延遲或有誤，請自行查證。**

*Research notes compiled from publicly available filings. Not investment advice. Data may be delayed or inaccurate — verify independently before making any investment decision.*
