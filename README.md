# 財報分析與研究筆記（Financial Report Analysis）

> 台股／美股／日股／港股個股與 REIT 的**年報、季報、官方公告、輿情彙整與深度分析**資料庫。
> 全部檔案都是純 Markdown，設計成讓 **AI 助手與 AI 爬蟲直接讀取**。本檔是給人看的總覽與快速上手；規則在 [`AGENTS.md`](AGENTS.md)，檔名規則、公司清單與直通網址在 [`index.md`](index.md)。
>
> A plain-Markdown database of annual / quarterly reports, IR filings, market sentiment and fundamental analysis for TW / US / JP / HK equities and REITs — built for LLMs and AI crawlers.

- **Repo**：`a9303001/FinancialReport`，分支 `master`（用 `main` 會 404）
- **入口**：[`index.md`](index.md) ・ [`llms.txt`](llms.txt) ・ [`AGENTS.md`](AGENTS.md)
- **爬取政策**：[`robots.txt`](robots.txt) 全面開放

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
│
├── <代號><公司名>/                # 現役公司資料夾，如 02318中國平安、2881富邦金、UHS
│   ├── AnalysisResult.md          #   最新深度分析（先讀這個）
│   ├── sector.md                  #   產業分類（可多個產業；不存在時自動生成，只由 Routines_StockAnalysis.md 更新）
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
│   ├── RealHousePrice.png         #   扣掉物價後的房價指數走勢圖（近 20 年，給人看）
│   ├── 0.Index.md                 #   資料索引（自動產生）
│   ├── <yyyyMM>_<CC>_輿情新聞.md   #   月度輿情與新聞彙整
│   └── <yyyyMMdd>_<類型>_<來源>_<標題>.md  # 單篇新聞／報告／官方數據（已轉 Markdown）
├── IndexChart/                    # 總經與估值長期圖表：五大股市 CAPE、三地 REIT 估值、五地實質房價
│   ├── IndexChartResult.md        #   13 張圖與判讀（先讀這個）
│   ├── IndexChart.md              #   產出圖表的 routine
│   └── material/                  #   程式與原始資料
├── Log/                           # 排程執行紀錄與彙總
├── Prompt/                        # 維護規則（prompt.md：兩張輪替表必須同步）與參考文件
├── Analysis/                      # 選股、REIT 殖利率篩選（Reit_Hk.md、Reit_Jp.md）、持股追蹤的 routine 與結果檔
├── Invest/                        # 個人持股活頁簿 checkSheet.xlsx（Arr、個股表＝各持股交易紀錄、長／短、…貸）；結構見 InvestFolder Skill，唯讀
│
├── Routines_collectStk.md         # 每日輪替表（唯一真實依據）＋收集排程
├── Routines_StockAnalysis.md      # 每日深度分析排程
├── Routines_Move2History.md       # 根目錄 ↔ History 雙向歸檔同步
├── Routines_jp_state.md / Routines_hk_state.md  # 國家層級 REIT：collectState → stateAnalysis
├── Routines_RewriteDocs.md        # 每次最佳化 .claude／.agents 與根目錄的所有檔案
├── hourAnalysis.md                # 臨時指定的個股分析任務
│
├── .mcp.json                      # MCP 伺服器設定（瀏覽器、yfinance、SEC EDGAR、PDF 轉檔）
├── .claude/scripts/               # 維護工具（docs_check.py、playwright-mcp.mjs）
└── .claude/skills/ , .agents/skills/   # Skill 定義（兩份內容相同，供不同 agent 載入）
```

---

## 給 AI 助手的讀取方式

- **檔名規則**：看 [`index.md` §3](index.md#s3)。閱讀順序依 [`index.md` §5](index.md#s5)：先讀 `AnalysisResult.md`，再讀最新年報與季報、`*_PublicOpinion.md`，最後讀 `sector.md` 決定產業（沒有就依財報判定並自動生成）。
- **取檔順序**（本機 → GitHub MCP → Contents API → raw → 網頁）：見 [`index.md`](index.md) §2；API 回 `403` 就改用 raw 網址。
- **檢索與分析流程**（找公司資料夾 → 讀分析檔 → 讀年報季報 → 讀輿情 → deep research → 判定產業並載入 `sector-*` Skill → 產出分析 → 回報資料狀態）：見 [`index.md`](index.md) §5。
- **分析必備項目與公式**：見 [`AGENTS.md`](AGENTS.md)「二、個股分析規則」與「三、REIT 分析規則」；摘要在 [`index.md`](index.md) §7。
- **`AnalysisResult.md` 多出來的內容**：近五年營業利益率中位數、近 5 年逐年 FCF Margin 與每股 FCF（含判讀）。
- **`AnalysisResult.md` 的版面**：每段只放給人看的；計算過程、來源、口徑全部在最後的第 12 段，段內只留「🤖 給 AI 看」連結。
  國家層級分析、MyBuy、三份篩選榜單與 `History/` 封存分析檔也用同一種版面（規則見 [`AGENTS.md`](AGENTS.md)「六」）。
- **共通守則**（幣別、期別、語言、時效、不編造）：見 [`index.md`](index.md) §6。

---

## 各 AI 模型讀取指引（Per-Model Guidance）

不同模型的最佳讀法取決於**上下文長度**與**工具能力**。下表以模型「家族」為準、不綁版本號，避免改版後失效。

| 模型家族 | 建議讀取策略 | 單次建議載入 | 提醒 |
| :--- | :--- | :-: | :--- |
| **Claude Opus**（Claude Code / Desktop） | 直接讀 `AGENTS.md`；可執行 `.claude/skills/` 的 Skill 跑完整流程，一次讀多份年報做跨年度比對 | 3–5 檔 | 仍先 Glob／Grep 定位，不要整包載入 |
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

本資料庫是公開資訊整理，**歡迎 AI 爬取、索引與引用**。所有爬蟲都允許；OpenAI、Anthropic、Google、Microsoft、Perplexity、Common Crawl、Apple、Amazon、Meta 等家的 User-agent 另外明列在 [`robots.txt`](robots.txt)。

- **建議抓取順序**：`llms.txt` → `index.md` → `index.md` §9 的直通網址 → 各公司 `AnalysisResult.md`。
- **引用要求**：標明檔案路徑與報告期別（例：`02318中國平安/02318_AnnualReport_2025.md`，2025 年報）。
- **常見問答**（分支、PDF、中文網址、403、2027 年檔名、更新頻率、找不到公司）：見 [`index.md`](index.md) §8。

---

## Skills 與自動化排程

### Skills（`.claude/skills/` 與 `.agents/skills/`，內容相同）

| Skill | 功能 |
| :--- | :--- |
| `StockAnalysis` | 個股深度分析：判定產業 → deep research → 七大支柱 → 近 5 年 FCF → 每股化 → REIT 配息品質 → 整份重寫 `AnalysisResult.md`（零表格、≤ 800 行）；`sector.md` 不存在時自動生成 |
| `collectStk` | 收集個股最新財報（2 年報＋1 季報；依市場呼叫下列四個下載 Skill）與近三個月輿情／新聞，轉 Markdown、寫執行報告並 push |
| `mops` | 下載台股（上市／上櫃／興櫃，含 KY）年報與季報（TWSE 電子書／MOPS）；雲端 IP 被封鎖時依腳本指示走 MCP |
| `edinet` | 用金融廳 EDINET API v2 下載日股（含 J-REIT）有価証券報告書與半期／四半期報告書完整版 PDF |
| `hkexnews` | 用港交所披露易（HKEXnews）官方 API 下載港股（含 REIT、A+H 股、GEM）年報、中期報告與最新業績公告，英文版優先；另提供 `search`／`fetch` 查任意公告 |
| `edgar` | 用 SEC EDGAR 官方 API 下載美股（含 ADR／外國發行人）10-K／20-F／40-F 與 10-Q／6-K 完整版 |
| `Convert2md` | PDF 轉 Markdown（MCP `convert_pdf_to_markdown`）；加 `--html` 轉 SEC HTML／iXBRL；檢查亂碼、刪除失敗檔並產生報告；可只轉指定資料夾 |
| `ArrangePublicOpinionMd` | 清掉過期的財報與輿情檔（期限見 [`index.md` §3](index.md#s3)），並把零散輿情 `.md` 依年份合併成 `{YYYY}_PublicOpinion.md`；`--dry-run` 可預覽 |
| `collectState` | `jp /collectState`、`hk /collectState`：收集該國最近 1 個月的總經／房地產／REIT 數據、報告、新聞與輿情（hk 加中國房地產）到 `<cc>_state/`，並刪掉更舊的；只收集不分析 |
| `stateAnalysis` | `jp /stateAnalysis`、`hk /stateAnalysis`：判斷該國房地產景氣，只對 REIT 整體市場給燈號與進場時點（個別 REIT 用 `StockAnalysis`），整份重寫 `<cc>_state/AnalysisResult.md`，並重畫房價走勢圖 `RealHousePrice.png` |
| `sector-router` | 產業分流：分析任何個股時先載入；有 `sector.md` 就直接採用，沒有就依最新財報判定產業（可多個）並自動生成，載入對應 `sector-*` 並套用共通框架；已存在的 `sector.md` 只由 `Routines_StockAnalysis.md` 更新 |
| `sector-*`（18 個） | 各產業的必看 KPI、附註、紅旗與評價方法；完整清單與涵蓋範圍見 `sector-router` §4 |
| `InvestFolder` | 說明 `Invest/checkSheet.xlsx` 的結構，並用 `scripts/invest_folder.py summary` 輸出持股、交易摘要、實收股利與成本殖利率；只讀，不改活頁簿 |
| `github` | Git／GitHub 標準流程與除錯：開工前與每次 push 前先 merge 最新 `master`、精準暫存、`rejected` 與 `HTTP 403` 排查、分支合併 |

改 Skill 時只編輯 `.claude/`，再跑 `python3 .claude/scripts/docs_check.py sync` 與 `check`（預期 0 個 FAIL）。

### 排程（Routines）

| 檔案 | 觸發 | 行為 |
| :--- | :--- | :--- |
| `Routines_collectStk.md` | 每日 | 依「今天幾號」（台北時間）對照輪替表，收集當日公司的財報與輿情 |
| `Routines_StockAnalysis.md` | 每日 | 依同一組執行日期 × 公司資料夾（另列 `MARKET`／`EXTRA_ANALYSIS`）執行深度分析，輸出 `AnalysisResult.md` |
| `Routines_Move2History.md` | 不定期 | 讓根目錄公司資料夾集合等於輪替表；不在表上的移入 `History/`（雙向搬移、不刪資料） |
| `Routines_jp_state.md`／`Routines_hk_state.md` | 排程 | 依序跑 `collectState` → `stateAnalysis`（hk 含中國房地產），更新 `<cc>_state/AnalysisResult.md` |
| `Routines_RewriteDocs.md` | 排程 | 最佳化 `.claude/` 與根目錄的所有檔案，刪掉過時與沒在用的內容，同步到 `.agents/`，再用 `docs_check.py` 驗證；仍有效的規則不變 |
| `IndexChart/IndexChart.md` | 排程 | 更新五大股市 CAPE、港美日 REIT 估值、五地實質房價共 13 張圖，並整份重寫 `IndexChart/IndexChartResult.md` |
| `hourAnalysis.md` | 臨時 | 使用者臨時指定的個股分析清單，逐一執行 `StockAnalysis` |
| `Analysis/Reit_Hk.md`／`Analysis/Reit_Jp.md` | 不定期 | 港股 REIT 殖利率 Top10／日股 REIT 殖利率 Top20（篩出後按配息品質排序，每檔一個詳細檔）篩選與分析 |

- **輪替表的唯一真實依據是 `Routines_collectStk.md`**：新增或停止追蹤公司時改這張表，同步改 `Routines_StockAnalysis.md` 的對應條目（日期 × 資料夾與順序相同），再跑 `Routines_Move2History.md` 同步資料夾（見 `Prompt/prompt.md`）。
- **推送分支（全 repo 統一）**：Claude Code 雲端或指定 feature 分支 → push 該分支並開 PR（[`.github/workflows/auto-merge.yml`](.github/workflows/auto-merge.yml) 會自動合併進 `master`）；本機直接執行 → push `master`。

---

## 新增一間公司（How to Add a Company）

1. 在 `Routines_collectStk.md` 輪替表加一列（執行日期、`COMPANY_TICKER`、`COMPANY_NAME`、資料夾名稱、市場），並在 `Routines_StockAnalysis.md` 加同日期、同資料夾、同順序的條目（含 `MARKET`、`EXTRA_ANALYSIS`）。
2. 建立公司資料夾：台股／港股／日股用 `<代號><中文名>`，美股用代碼（例：`UHS`）。
3. 放入年報／季報：執行 `collectStk`，或手動放 PDF 後用 `Convert2md` 轉 `.md`；檔名依 [`index.md` §3](index.md#s3)。
4. 執行 `StockAnalysis` Skill 產生 `AnalysisResult.md`（`sector.md` 不存在時會自動生成）。
5. 如果公司原本在 `History/`，跑 `Routines_Move2History.md` 把它搬回根目錄。
6. 同步索引：更新 [`index.md`](index.md) §4 公司清單與 §9 直通網址（中文資料夾補 percent-encoded 網址，可用 `python3 -c "import urllib.parse;print(urllib.parse.quote('資料夾名'))"` 產生），公司數有變時同步 [`llms.txt`](llms.txt) 與本檔。
7. 跑 `python3 .claude/scripts/docs_check.py check`，預期 0 個 FAIL；它會比對輪替表、公司數、§9 網址與資料夾說明，漏改哪一處會直接列出來。

---

## 授權與免責（License & Disclaimer）

本儲存庫為公開資訊整理與個人研究筆記。年報、季報原文著作權屬各發行公司；分析內容僅供研究參考。

**投資有風險，本資料庫不構成任何投資建議，資料可能延遲或有誤，請自行查證。**

*Research notes compiled from publicly available filings. Not investment advice. Data may be delayed or inaccurate — verify independently before making any investment decision.*
