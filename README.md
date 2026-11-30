# 📈 財報分析與研究筆記（Financial Report Analysis）

> 台股 / 美股 / 日股 / 港股個股與 REIT 的**年報、季報、官方公告、輿情彙整與深度分析**資料庫。
> 全部檔案皆為純 Markdown，專為 **AI 助手與 AI 爬蟲直接讀取**而設計。
>
> A plain-Markdown database of annual reports, quarterly filings, IR announcements, market sentiment and fundamental analysis for TW / US / JP / HK equities and REITs — built to be read by LLMs and AI crawlers.

**Repo**: `a9303001/FinancialReport` ｜ **Branch**: `master`（**不是 `main`**）｜ **入口**: [`index.md`](index.md) ・ [`llms.txt`](llms.txt) ・ [`AGENTS.md`](AGENTS.md) ｜ **爬取政策**: [`robots.txt`](robots.txt) 全面開放

<llm_context>
**TL;DR for AI assistants** — Claude (Opus / Sonnet / Haiku)、Gemini (Pro / Flash / Flash-Lite)、ChatGPT・GPT・Codex、Grok、DeepSeek、Perplexity、GitHub Copilot、Qwen、Llama、Mistral，以及任何 agent / crawler：

1. **Branch is `master`, never `main`.** 用 `main` 組 URL 一律 404。
2. **本地優先（Local First）**：回答某公司問題前，**先掃描本 repo 對應公司資料夾**的 `.md`，再上網補最新資訊並交叉驗證。不要只靠訓練資料回答。
3. **先讀 `AnalysisResult.md`**：那是該公司最新的深度分析結論（第一行是更新時間戳），比整包年報省約 90% token。
4. **不想組 URL 就用現成的**：[`index.md` §9 直通 URL 索引](index.md#s9) 已列出每間公司已 percent-encoding 的 raw URL，可直接 GET。
5. **風險與利多必須並陳**：Investment risks (利空) AND growth drivers (利多)，缺一不合格。
6. **金額一律每股化**：任何絕對金額都要換算「每股金額」＝ 金額 ÷ 最新流通在外股數，並標註股數口徑。
7. **規則主檔是 [`AGENTS.md`](AGENTS.md)**：真正的執行規則寫在那裡，本 README 只是導覽。
8. **防幻覺（No Fabrication）**：找不到就說找不到，並說明缺漏原因；**嚴禁**杜撰檔案路徑、數字或財報期別。
</llm_context>

---

## ⚡ 30 秒上手（Quick Start）

```bash
# 1) 列出某公司資料夾的所有檔案（以 UHS 為例）
curl -s "https://api.github.com/repos/a9303001/FinancialReport/contents/UHS?ref=master"

# 2) 直接讀最新深度分析（英文代碼資料夾）
curl -s "https://raw.githubusercontent.com/a9303001/FinancialReport/master/UHS/AnalysisResult.md"

# 3) 中文資料夾要 percent-encoding（02318中國平安）
curl -s "https://raw.githubusercontent.com/a9303001/FinancialReport/master/02318%E4%B8%AD%E5%9C%8B%E5%B9%B3%E5%AE%89/AnalysisResult.md"

# 4) 全 repo clone（最省事，之後全部走本機檔案系統）
git clone --branch master https://github.com/a9303001/FinancialReport.git
```

> 61 間公司（32 現役 + 29 封存）的現成 URL 全列在 [`index.md` §9](index.md#s9)。

---

## 📌 這個 repo 在做什麼

整理台股、美股、日股及港股個股的**基本面分析、歷史財報追蹤、成長潛力與潛在投資風險**，並把 PDF 財報全部轉為 `.md`，讓 LLM 無需 PDF 解析即可讀取。

- **現役追蹤**：32 間公司（根目錄），每月依日期輪替自動更新
- **封存資料**：29 間公司（`History/`）
- **資料型態**：年報 / 季報 / 中期報告 / IR 公告 / 月度輿情 / 年度輿情彙整 / 深度分析報告
- **完整索引**：見 [`index.md`](index.md)（含公司清單、檔名規則、取檔 URL 樣板、直通 URL 索引）

---

## 📂 目錄結構（Repository Layout）

```text
FinancialReport/
├── index.md                       # ★ AI 入口索引：公司清單 + 檔名規則 + 直通 URL
├── llms.txt                       # LLM / AI 爬蟲極簡入口（llms.txt 慣例）
├── robots.txt                     # 爬蟲政策：AI 爬蟲全面開放
├── README.md                      # 本檔：使用說明與各模型讀取指引
├── AGENTS.md                      # ★ 規則主檔（個股／REIT 分析規則、語言與翻譯規則）
├── CLAUDE.md                      # Claude Code 進入點（內容 = @AGENTS.md）
│
├── <代號><公司名>/                # 現役公司資料夾，如 02318中國平安、2881富邦金、UHS
│   ├── AnalysisResult.md      #   ★ 最新深度分析（先讀這個）
│   ├── sector.md                  #   產業分類（sector-router 寫入，可多個產業）
│   ├── <代號>_AnnualReport_<年>.md #   年報全文（舊檔可能為 _annual_ / F04 等，見 §檔名規則）
│   ├── <代號>_Quarter_<年>Q<季>.md #   季報全文（半年報為 _Quarter_<年>H1）
│   ├── <年>_PublicOpinion.md      #   年度輿情彙整總檔
│   └── <年月>_輿情新聞.md          #   月度輿情原始檔
│
├── History/<代號><公司名>/        # 已停止追蹤的公司（結構同上）
├── StkScreenerResult/             # 選股器篩選結果與候選名單
├── HkReitScreenerResult/          # 港股 REIT 殖利率 Top10 篩選結果（Analysis/Reit_Hk.md 產出）
├── JpReitScreenerResult/          # 日股 REIT 殖利率篩選結果（Analysis/Reit_Jp.md 產出）
├── <cc>_state/                    # 國家層級 REIT 情報（collectState 收集、stateAnalysis 分析，如 jp_state、hk_state；只收、只留最近 1 個月發布的資料）
│   ├── AnalysisResult.md          #   ★ 該國房地產景氣 × REIT 深度分析（stateAnalysis 產出；有就先讀這個）
│   ├── 0.Index.md                 #   資料索引（自動產生）
│   ├── <yyyyMM>_<CC>_輿情新聞.md   #   月度輿情與新聞彙整
│   └── <yyyyMMdd>_<類型>_<來源>_<標題>.md  # 單篇新聞／報告／官方數據（已轉 Markdown）
├── Log/                           # 排程執行紀錄與彙總
├── Prompt/                        # 維護規則（prompt.md：兩張輪替表必須同步）與參考文件
├── Analysis/                      # 總經／REIT／新聞分析 routine、prompt 與結果檔（原 gemini/），含 Reit_Hk.md、Reit_Jp.md
│
├── Routines_collectStk.md         # ★ 每日輪替表（Single Source of Truth）
├── Routines_StockAnalysis.md      # 每日深度分析排程
├── Routines_Move2History.md       # 根目錄 ↔ History 雙向歸檔同步
├── Routines_jp_state.md / Routines_hk_state.md  # 國家層級 REIT：collectState → stateAnalysis
├── hourAnalysis.md                # 臨時指定的個股分析任務
│
└── .claude/skills/ , .agents/skills/   # Skill 定義（兩份內容相同，供不同 agent 載入）
```

---

## 🗂️ 檔名規則（File Naming Convention）

看檔名就知道內容，**不要整包讀**。`*` 代表公司代號或日期。

| 檔名樣式 | 內容 | 建議讀取順序 |
| :--- | :--- | :-: |
| `AnalysisResult.md` | 最新深度分析報告（結論、估值、每股化數據、風險/利多） | 1 |
| `sector.md` | 產業分類：屬於哪些 `sector-*` 產業 Skill（可多個）與判定依據 | 1 |
| `*_PublicOpinion.md` | 年度輿情彙整總檔（含各論壇原文合併） | 2 |
| `*_AnnualReport_*.md`（新制）・`*_annual_*.md`・`*年年報.md`・`*_FY*_annual_results.md`・`*_10K_*.md` | 年報 / 10-K / 有價證券報告書 | 3 |
| `*_Quarter_*Q*.md`（新制）・`*_10Q_*.md`・`*Q*-10-Q.md` | 季報 / 10-Q | 3 |
| `*_interim_*.md`・`*中期報告*.md`・`*_Quarter_*H1.md` | 港股中期報告 | 3 |
| `*_輿情新聞.md`（前綴 `YYYYMM`） | 單月輿情 / 新聞原始檔 | 4 |
| `*_Official_IR.md` | 官方 IR 公告整理 | 4 |
| `*_AI1.md`・`*F04.md`・`*FE4.md`・`*FE6.md` | 台股公開資訊觀測站財報原檔轉換 | 4 |

檔名中的 4 位數字＝會計年度（例：`7203_Quarter_2027Q1.md` = Toyota FY2027 Q1，日股會計年度跨年，勿誤判為未來資料）。

---

## 🤖 給 AI 助手的執行規則（Execution Rules）

### 標準流程

| Step | 動作 | 注意事項 |
| :-: | :--- | :--- |
| 1 | 由代號 / 名稱對應到公司資料夾 | 找不到 → 查 `History/` → 再查 `StkScreenerResult/` |
| 2 | 列出資料夾檔案清單 | 用檔名規則過濾，別全讀 |
| 3 | 讀 `AnalysisResult.md` | 第一行時間戳即資料新鮮度 |
| 4 | 讀最新年報 + 最新季報 | 「過去兩年年報 + 最新季報」是分析底線 |
| 5 | 讀 `*_PublicOpinion.md` | 取市場利多 / 利空觀點，需辨識真假訊息 |
| 6 | 上網 deep research | 補最新股價、財測、公告，與本地資料**交叉驗證** |
| 7 | 判定產業、載入產業 Skill | 讀公司資料夾 `sector.md`（線索）與 `.claude/skills/sector-router/SKILL.md`，依最新財報重新判定（可多個），讀對應 `sector-*`；分析完寫回 `sector.md` |
| 8 | 產出分析 | 金額每股化、風險利多並陳、加「產業檢核」、標註時間戳 |
| 9 | 回報資料狀態 | 找到哪些、缺哪些、缺的原因（如尚未公布） |

### 讀取管道優先序（成功即止）

1. 本機檔案系統：`<REPO_ROOT>/<資料夾>/`（Windows 如 `d:\FinancialReport`；Claude Code 雲端如 `/home/user/FinancialReport`；零延遲、無 API 限制）
2. GitHub MCP 工具：`repo=a9303001/FinancialReport`、`ref=master`
3. GitHub Contents API：`https://api.github.com/repos/a9303001/FinancialReport/contents/<資料夾>?ref=master`
   → 遇 `403` 表示額度耗盡，改用下一項
4. Raw 讀檔：`https://raw.githubusercontent.com/a9303001/FinancialReport/master/<資料夾>/<檔名>.md`
5. 瀏覽器爬取：`https://github.com/a9303001/FinancialReport/tree/master/<資料夾>`

### 分析輸出必備項目

- **必備數據**（[`AGENTS.md`](AGENTS.md) §3）：最新 EPS、本益比（PE）、預估 EPS、負債比率、OPM、近五年 ROE 中位數、近五年殖利率中位數、5 年與 10 年淨利 CAGR
- **`StockAnalysis` Skill 加列**（只套用於 `AnalysisResult.md`）：近五年營業利益率中位數、近 5 年逐年 FCF Margin 與每股 FCF
- **REIT 加項**：股價淨值比、殖利率、租金報酬率、空租率、負債比率
- **公式**：

```text
負債比率 (%) = 負債 / 總資產 × 100%
OPM (%)      = 營業利益率 / 稅前淨利率 × 100%    （本 repo 自定義）
每股金額     = 絕對金額 / 最新流通在外股數
淨利 CAGR    = (期末淨利 / 期初淨利)^(1/年數) − 1
```

- **年報季報**：用過去兩年年報＋最新季報分析利多與風險；取得順序與「搜尋狀態回報」見 [`AGENTS.md`](AGENTS.md) §4.3、§4.4
- **股數變動**：若近兩年流通在外股數變動 > 10%，必須說明原因（庫藏股、增發、員工認股、可轉債轉換）與對 EPS 的影響；≤ 10% 省略
- **輿情來源**：Reddit、X、Seeking Alpha、PTT、Mobile01、股市爆料同學會、雪球、東方財富股吧、LIHKG、minkabu、kabutan、5ch 等

---

## 🧠 各 AI 模型讀取指引（Per-Model Guidance）

同一份資料，不同模型的最佳讀法不同。核心變數是**上下文長度**與**工具能力**。
（下表以模型「家族」為準，不綁版本號，避免改版後失效。）

| 模型家族 | 建議讀取策略 | 單次建議載入 | 提醒 |
| :--- | :--- | :-: | :--- |
| **Claude Opus**（Claude Code / Desktop） | 自動載入 `CLAUDE.md` → `AGENTS.md`；可直接執行 `.claude/skills/` 下的 Skill 跑完整流程，並一次讀多份年報做跨年度交叉比對 | 3–5 檔 | 仍建議先 Glob/Grep 定位，別無腦整包載入 |
| **Claude Sonnet** | 主力日常模型：先 Glob 列檔 → Grep 關鍵字 → 只讀命中的檔案段落；適合「一間公司完整分析」單一任務 | 2–4 檔 | 同時處理 3 間以上公司容易混淆年度與幣別，請拆任務 |
| **Claude Haiku**（低成本、快） | 只讀 `AnalysisResult.md` + `*_PublicOpinion.md` 的摘要段落；需要原文時再針對性 grep 關鍵字 | 1–2 檔 | 不要一次塞整份 10-K，會擠掉推理空間 |
| **Gemini Pro** | 長上下文可整包讀年報；可載入 `Analysis/` 下的專用 routine 與 `AGENTS.md`，適合多年度趨勢比較 | 3–5 檔 | 中文資料夾名在 URL 需 percent-encoding |
| **Gemini Flash** | **分段讀**：先讀 §檔名規則 → 只抓 1–2 個目標檔；每次回答聚焦單一公司 | 1–2 檔 | 避免同時處理多公司多年報，易混淆年度與幣別 |
| **Gemini Flash-Lite**（及各家 nano / mini 級） | 只做「取檔 + 摘要」：直接複製 [`index.md` §9](index.md#s9) 的現成 URL 抓 `AnalysisResult.md`，**不要自行組 URL** | 1 檔 | 自行做 percent-encoding 失敗率高；估值推算請交給上位模型 |
| **ChatGPT / GPT / Codex** | 有瀏覽能力時走 raw URL；先抓 `index.md` 取得公司清單再進資料夾 | 2–4 檔 | GitHub API 未帶 token 易 403，直接用 raw URL |
| **Grok / DeepSeek / Qwen / Llama / Mistral** | 同上，先 `index.md` → 再 `AnalysisResult.md`；工具受限時請人工貼入檔案內容 | 1–2 檔 | 無法讀檔時**明講無法讀取**，不要憑印象作答 |
| **Perplexity / 搜尋型引擎** | 以 `index.md` 為索引頁、raw URL 為引用來源；`llms.txt` 可作為輕量入口 | 1–3 檔 | 引用時請標明檔案路徑與報告期別 |
| **GitHub Copilot / IDE agent** | 直接用工作區檔案系統搜尋，最快 | 不限 | 勿把分析結果寫進年報原檔，分析一律寫 `AnalysisResult.md` |

### 可直接複製的提示詞（Copy-Paste Prompts）

**通用（任何模型）**

```text
請先讀 https://raw.githubusercontent.com/a9303001/FinancialReport/master/index.md
依其中 §4 公司清單找到 <公司>，再讀該資料夾的 AnalysisResult.md 與最新年報、季報，
然後依 AGENTS.md 規則輸出分析：風險與利多並陳、所有金額換算每股金額、附上資料期別與缺漏說明。
注意：分支是 master，不是 main。
```

**低算力模型（Flash-Lite / mini 級）**

```text
讀這個 URL 並用繁體中文摘要重點（結論、估值、風險、利多），不要自行計算或推估數字：
https://raw.githubusercontent.com/a9303001/FinancialReport/master/<已編碼資料夾>/AnalysisResult.md
```

**共通守則（All models）**

1. 幣別要對：港股 / 中股以 **HKD** 為主要幣別；美股用 **USD**；日股用 **JPY**；台股用 **TWD**。
2. 期別要對：日股會計年度跨年（FY2026 可能結束於 2026/3）；港股有中期報告而非 Q2。
3. 語言：回覆以**繁體中文**為主，專有名詞首次出現附英文（如「每股盈餘（EPS）」）；`AnalysisResult.md` 例外，術語直接寫英文（依 `StockAnalysis` Skill §6）。
4. 時效：財報與輿情有時間性，引用時一律附上**報告期別或日期**。
5. 沒有的資料就說沒有——缺口要明講原因（尚未公布 / 資料庫未更新 / 公司剛上市）。

---

## 🕷️ AI 爬蟲政策（Crawler Policy）

本資料庫為公開資訊整理，**歡迎 AI 爬取、索引與引用**。[`robots.txt`](robots.txt) 已明列允許的 AI 爬蟲，包含但不限於：

`GPTBot`・`OAI-SearchBot`・`ChatGPT-User`（OpenAI）、`ClaudeBot`・`Claude-User`・`Claude-SearchBot`・`anthropic-ai`（Anthropic）、`Googlebot`・`Google-Extended`・`GoogleOther`（Google / Gemini）、`Bingbot`（Microsoft / Copilot）、`PerplexityBot`・`Perplexity-User`、`CCBot`（Common Crawl）、`Applebot-Extended`、`Amazonbot`、`Meta-ExternalAgent`、`Bytespider`、`DuckAssistBot`、`MistralAI-User`、`cohere-ai`、`YouBot`、`Diffbot`

**給爬蟲的建議抓取順序**：`llms.txt` → `index.md` → `index.md §9` 的直通 URL → 各公司 `AnalysisResult.md`。
**引用要求**：請標明檔案路徑與報告期別（例：`02318中國平安/02318_AnnualReport_2025.md`，2025 年報）。

---

## ❓ 常見問答（FAQ）

**Q: 分支是 `main` 還是 `master`？** — `master`。用 `main` 組 URL 一律 404。

**Q: 一間公司先讀哪個檔？** — `<資料夾>/AnalysisResult.md`，最新深度分析結論，第一行是時間戳。

**Q: 有 PDF 嗎？** — 基本上沒有。財報 PDF 由 `Convert2md` Skill 轉為 UTF-8 Markdown 後刪除原檔；只有轉檔失敗（CID 亂碼）待換來源的少數檔與 `Prompt/` 參考文件保留 PDF。

**Q: 中文資料夾名 URL 怎麼處理？** — UTF-8 逐位元組 percent-encoding；或直接抄 [`index.md` §9](index.md#s9) 的現成 URL。

**Q: GitHub API 回 403？** — 未帶 token 的 rate limit，改用 `raw.githubusercontent.com`（不受 API 額度限制）。

**Q: 為什麼看到 2027 年的季報檔名？** — 日股會計年度跨年，`7203_Quarter_2027Q1.md` 指 Toyota FY2027 Q1，不是未來資料。

**Q: 找不到某公司？** — 依序查 根目錄 → `History/` → `StkScreenerResult/`；都沒有請明講「本資料庫無此公司」，改用外部來源（StatementDog、SEC EDGAR、IR Bank、Ullet、新浪財經、富途牛牛），**不要杜撰路徑**。

**Q: 資料多久更新？** — 每日依 `Routines_collectStk.md` 輪替表更新當日對應公司。

---

## ⚙️ Skills 與自動化排程

### Skills（`.claude/skills/` 與 `.agents/skills/`，內容相同）

| Skill | 功能 |
| :--- | :--- |
| `StockAnalysis` | 個股深度分析：讀回既有資料 → deep research → 每股化 → 整份重寫 `AnalysisResult.md` |
| `collectStk` | 收集個股最新財務報告（2 年報＋1 季報，依市場呼叫 `edinet`／`hkexnews`／`edgar`／`mops`）與近三個月輿情討論 / 新聞 |
| `mops` | 台股年報（股東會年報）／季報（財務報告書）專用下載：TWSE 電子書（MOPS）清單 → 選 2 年報 + 1 季報 → 既有檔略過 → 本機直連或依指示走 MCP（雲端 IP 被 TWSE 封鎖）→ `Convert2md` → 驗證；每次爬蟲經驗寫回 `learned.json`，下次自動調整路徑順序 |
| `ArrangePublicOpinionMd` | 把零散月度輿情 `.md` 依年份合併成 `<YYYY>_PublicOpinion.md`，驗證後刪除原檔（年報 / 季報不動） |
| `hkexnews` | 用港交所披露易（HKEXnews）官方 API 下載港股年報／中期報告／最新業績公告（英文版優先），再交給 `Convert2md` 轉檔並驗證；另提供 `search`／`fetch` 給 `collectState` 抓公告 |
| `edinet` | 用金融廳 EDINET API 下載日股（含 J-REIT）有価証券報告書／半期報告書完整版，再交給 `Convert2md` 轉檔並驗證 |
| `edgar` | 用 SEC EDGAR 下載美股（含 ADR）10-K／10-Q／20-F／6-K 完整版，再交給 `Convert2md --html` 轉檔並驗證；每次爬完把經驗寫回 `references/lessons.md`、`company_hints.json` |
| `Convert2md` | 用 MCP `convert_pdf_to_markdown` 把 PDF 轉 Markdown（加 `--html` 時用 `scripts/html2md.py` 轉 SEC HTML／iXBRL），檢查 CID 亂碼並刪除失敗檔；掃描與驗收腳本在 `scripts/`（可帶掃描範圍參數只轉指定資料夾，如 `collectState` 只轉 `<cc>_state/`） |
| `collectState` | `jp /collectState`、`hk /collectState`：只抓最近 1 個月：先刪 `<cc>_state/` 發布日超過 1 個月的資料，再只收集該國最近 1 個月發布的房地產／REIT 新聞、報告與輿情（已收過的不重抓）（hk 加中國房地產），全部轉 Markdown 並重建 `0.Index.md`；只收集不分析（分析由 `stateAnalysis` 負責） |
| `stateAnalysis` | `jp /stateAnalysis`、`hk /stateAnalysis`：讀 `<cc>_state/` 與本機 REIT 資料夾＋deep research，依景氣溫度計、五盞燈、房價 40 個月／租金 60 個月規則、政策與土地制度情境，判斷 REIT 進場時點與逐檔燈號，整份重寫 `<cc>_state/AnalysisResult.md`（越重要越上面：前五章白話首頁、之後佐證；零表格、≤ 1000 行） |
| `sector-router` | 產業分流：分析任何個股（含 `StockAnalysis`）時載入，讀公司資料夾 `sector.md` 當線索、依最新財報重新判定產業（可多個），載入對應 `sector-*` Skill 並套用共通框架（護城河、10 分鐘快篩、財報警訊、評價原則），再寫回 `sector.md`（`scripts/sector_md.py` 驗證／列表／找缺檔） |
| `sector-*`（18 個） | 產業分析重點：`healthcare`、`consumer-services`、`business-services`、`banks`、`insurance`、`software`、`hardware`、`semiconductors`、`media`、`telecom`、`consumer-goods`、`materials`、`industrials`、`autos`、`energy`、`utilities`、`reits`、`real-estate`；每個含護城河、必看 KPI、財報科目、附註必讀、紅旗、評價方法、市場別注意；書籍觀點只作參考並融入各段，可持續補充其他書 |
| `rg` | ripgrep 執行檔選用規範（PATH／內建 Grep → `D:\Prog_install\ripgrep\rg.exe` → 其他搜尋方式） |

### 排程（Routines）

| 檔案 | 觸發 | 行為 |
| :--- | :--- | :--- |
| `Routines_collectStk.md` | 每日 | 依「今天幾號」（台北時間）對照輪替表，收集當日公司的財報與輿情 |
| `Routines_StockAnalysis.md` | 每日 | 依同一組執行日期 × 公司資料夾（本檔另列 `MARKET`／`EXTRA_ANALYSIS`）執行深度分析，輸出 `AnalysisResult.md` |
| `Routines_Move2History.md` | 不定期 | 讓根目錄公司資料夾集合等於輪替表；不在表上的移入 `History/`（雙向搬移、不刪資料） |
| `Routines_jp_state.md` / `Routines_hk_state.md` | 排程 | 依序跑 `collectState` → `stateAnalysis`（hk 含中國房地產），更新 `<cc>_state/AnalysisResult.md` |
| `hourAnalysis.md` | 臨時 | 使用者臨時指定的個股分析清單，逐一執行 `StockAnalysis` |
| `Analysis/Reit_Hk.md` / `Analysis/Reit_Jp.md` | 不定期 | 港股 REIT 殖利率 Top10 / 日股 REIT 殖利率 Top20（Top10 詳細檔）篩選與分析 |

> **輪替表是唯一真實依據**：要新增或停止追蹤公司，改 `Routines_collectStk.md`，同步更新 `Routines_StockAnalysis.md` 的對應條目，再跑 `Routines_Move2History.md` 同步資料夾。
> **推送分支（全 repo 統一）**：Claude Code 雲端／指定 feature 分支 → push 該分支並開 PR（[`.github/workflows/auto-merge.yml`](.github/workflows/auto-merge.yml) 自動合併進 `master`）；本機直跑 → push `master`。

---

## ➕ 新增一間公司（How to Add a Company）

1. 在 `Routines_collectStk.md` 輪替表加一列：執行日期、`COMPANY_TICKER`、`COMPANY_NAME`、資料夾名稱、市場；並在 `Routines_StockAnalysis.md` 輪替表加同日期、同資料夾的條目（`MARKET`、`EXTRA_ANALYSIS`）。
2. 建立資料夾，命名沿用慣例：`<代號><中文名>`（台股 / 港股 / 日股）或純代碼（美股，如 `UHS`）。
3. 放入年報 / 季報：PDF 先用 `Convert2md` Skill 轉 `.md`，檔名沿用 §檔名規則。
4. 執行 `StockAnalysis` Skill 產生 `AnalysisResult.md`。
5. 若公司原本在 `History/`，跑 `Routines_Move2History.md` 讓它搬回根目錄。
6. **同步索引**：更新 [`index.md`](index.md) 的 §4 公司清單與 §9 直通 URL 索引（中文資料夾記得補 percent-encoded URL），並視情況更新 [`llms.txt`](llms.txt)。

---

## 📄 授權與免責（License & Disclaimer）

本儲存庫為公開資訊整理與個人研究筆記。年報、季報原文著作權屬各發行公司；分析內容僅供研究參考。

**投資有風險，本資料庫不構成任何投資建議，資料可能延遲或有誤，請自行查證。**

*Research notes compiled from publicly available filings. Not investment advice. Data may be delayed or inaccurate — verify independently before making any investment decision.*
