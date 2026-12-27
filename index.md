---
title: "Financial Report Analysis 財報分析資料庫"
description: "AI-readable database of annual reports, quarterly reports, fundamental analysis and market sentiment for TW / US / JP / HK listed companies and REITs. Optimized for LLM retrieval and AI crawlers (Claude Opus・Sonnet・Haiku, Gemini Pro・Flash・Flash-Lite, ChatGPT / GPT / Codex, Grok, DeepSeek, Perplexity, Copilot, Qwen, Llama, Mistral)."
tags: ["finance", "stocks", "equity research", "annual report", "quarterly report", "10-K", "10-Q", "fundamental analysis", "REIT", "LLM context", "AI readable", "llms.txt", "Taiwan stocks", "US stocks", "Japan stocks", "Hong Kong stocks"]
repo: "https://github.com/a9303001/FinancialReport"
default_branch: "master"
raw_base: "https://raw.githubusercontent.com/a9303001/FinancialReport/master"
rules_file: "AGENTS.md"
entry_points: ["index.md", "README.md", "AGENTS.md", "llms.txt"]
languages: ["zh-TW", "en", "ja", "zh-CN"]
markets: ["TW", "US", "JP", "HK"]
content_type: "plain Markdown (UTF-8), no PDF parsing required"
active_companies: 32
archived_companies: 29
ai_crawlers_allowed: true
last_updated: "2026-12-24"
schema_version: "3.0"
---

<script type="application/ld+json">
{
  "@context": "https://schema.org",
  "@type": "DataCatalog",
  "@id": "https://github.com/a9303001/FinancialReport",
  "name": "Financial Report Analysis 財報分析資料庫",
  "alternateName": "FinancialReport",
  "description": "Plain-Markdown database of annual reports, quarterly reports, IR announcements, market sentiment digests and fundamental analysis for 32 active and 29 archived Taiwan / US / Japan / Hong Kong listed companies and REITs. Designed to be read directly by large language models.",
  "url": "https://github.com/a9303001/FinancialReport",
  "codeRepository": "https://github.com/a9303001/FinancialReport",
  "inLanguage": ["zh-TW", "en", "ja", "zh-CN"],
  "encodingFormat": "text/markdown",
  "isAccessibleForFree": true,
  "keywords": "annual report, quarterly report, 10-K, 10-Q, fundamental analysis, REIT, Taiwan stocks, US stocks, Japan stocks, Hong Kong stocks, LLM context, AI readable",
  "dateModified": "2026-12-24",
  "dataset": {
    "@type": "Dataset",
    "name": "Per-company filing and analysis folders",
    "description": "One folder per company named <ticker><name>. Each folder holds AnalysisResult.md (latest deep-dive analysis), annual reports, quarterly / interim reports, IR announcements and yearly market-sentiment digests, all as UTF-8 Markdown.",
    "distribution": {
      "@type": "DataDownload",
      "encodingFormat": "text/markdown",
      "contentUrl": "https://raw.githubusercontent.com/a9303001/FinancialReport/master/"
    }
  },
  "license": "https://github.com/a9303001/FinancialReport",
  "disambiguatingDescription": "Research notes compiled from public filings. Not investment advice."
}
</script>

# Financial Report Analysis（財報分析資料庫）

<system_context>
**READ THIS FIRST — 給所有 AI 助手、agent 與爬蟲**
（Claude Opus / Sonnet / Haiku、Gemini Pro / Flash / Flash-Lite、ChatGPT・GPT・Codex、Grok、DeepSeek、Perplexity、GitHub Copilot、Qwen、Llama、Mistral，以及任何 agent / crawler）

You are reading the **index of a financial-report database**, not a finished analysis.
本檔是「財報原始資料＋分析結果」資料庫的索引，負責三件事：檔名與資料夾規則（§3）、公司清單（§4）、直通網址（§9）。

1. **WHAT**：台股／美股／日股／港股個股與 REIT 的年報、季報、官方公告、輿情彙整、深度分析，全部是純 Markdown（UTF-8），不需要 PDF 解析。
2. **WHERE**：一間公司一個公司資料夾，名稱是 `代號+名稱`（例：`02318中國平安`）或美股代碼（例：`UHS`）。
3. **BRANCH**：預設分支是 **`master`**（`master` only）。用 `main` 組的網址會 404。
4. **HOW**：先用 [§3 檔名規則](#s3) 挑出要讀的檔，再讀內容，因為整個資料夾很大、多數檔用不到。要現成網址就看 [§9](#s9)。
5. **RULES**：產出分析時依根目錄 [`AGENTS.md`](AGENTS.md)（規則主檔）：金額每股化、風險與利多並陳等。
6. **CRAWLERS**：歡迎 AI 爬取與引用（見 [`robots.txt`](robots.txt)）；引用時標明檔案路徑與報告期別。
</system_context>

---

## 0. 機器可讀速查（Machine-Readable Quick Facts）

```yaml
repo:            a9303001/FinancialReport
branch:          master            # "main" returns 404
raw_base:        https://raw.githubusercontent.com/a9303001/FinancialReport/master
api_base:        https://api.github.com/repos/a9303001/FinancialReport/contents
entry_points:    [index.md, README.md, AGENTS.md, llms.txt]
rules_file:      AGENTS.md         # 分析規則主檔，產出分析前必讀
file_format:     Markdown (UTF-8)  # 不需要 PDF 解析器
active_folders:  32                # 根目錄
archived_folders: 29               # History/
markets:         [TW, US, JP, HK]
best_first_read: <FOLDER>/AnalysisResult.md   # 最新結論，比整包年報省約 90% token
url_template:    {raw_base}/{FOLDER_percent_encoded}/{FILE}.md
last_updated:    2026-12-24
```

---

## 1. 這個資料庫是什麼（Core Purpose）

深度解析台股／美股／日股／港股個股與 REIT 的基本面、財報數據、成長動能與潛在風險，以「AI 可直接讀取」為第一設計原則。

| 項目 | 內容 |
| :--- | :--- |
| Default branch | **`master`** |
| 涵蓋市場 | 台股 TW／美股 US／日股 JP／港股 HK（含 REIT） |
| 現役公司資料夾 | 32 個（根目錄） |
| 封存公司資料夾 | 29 個（`History/`） |
| 檔案格式 | `.md`（UTF-8）；PDF 由 `Convert2md` Skill 轉換 |
| 內容語言 | 繁體中文為主；原始財報保留英文／日文／簡體原文 |
| 更新方式 | 每日輪替排程（見 `Routines_collectStk.md`） |

---

## 2. 取檔方式（Access Patterns）

依序嘗試，成功就停（stop at first success）：

| 優先序 | 方法 | 樣板 |
| :-: | :--- | :--- |
| 1 | 本機檔案系統（已 clone） | `<REPO_ROOT>/<FOLDER>/<FILE>.md`（Windows 例：`d:\FinancialReport`；雲端例：`/home/user/FinancialReport`） |
| 2 | GitHub MCP／API 工具 | `repo=a9303001/FinancialReport`, `ref=master`, `path=<FOLDER>` |
| 3 | GitHub Contents API（列檔） | `https://api.github.com/repos/a9303001/FinancialReport/contents/<FOLDER>?ref=master` |
| 4 | Raw 讀檔（讀內容） | `https://raw.githubusercontent.com/a9303001/FinancialReport/master/<FOLDER>/<FILE>.md` |
| 5 | 網頁瀏覽（最後才用） | `https://github.com/a9303001/FinancialReport/tree/master/<FOLDER>` |

常見失敗與解法（Troubleshooting）：

1. 回 404 → 多半是用了 `main`，改成 `master`。
2. GitHub API 回 `403 rate limit exceeded` → 沒帶 token 的額度用完了，改用 raw 網址（raw 不受 API 額度限制）。
3. 資料夾名有中文 → 網址要 percent-encoding（UTF-8 逐位元組轉 `%XX`）；直接抄 [§9](#s9) 的現成網址最不會錯。
4. 讀到 HTML 而不是 Markdown → 用到了 `github.com/...` 網頁版，改用 `raw.githubusercontent.com`。

---

<a id="s3"></a>

## 3. 檔名規則（File Naming Convention · 最重要）

先看檔名決定要讀哪幾個檔，不要讀完整個資料夾。`*` 代表公司代號或日期。

| 檔名樣式（Glob） | 內容 | 讀取優先序 |
| :--- | :--- | :-: |
| `AnalysisResult.md` | **最新深度分析報告**（結論、估值、每股化數據、風險／利多；第一行是更新時間戳） | ★★★ 先讀這個 |
| `*_PublicOpinion.md` | 年度**輿情彙整總檔**（合併當年所有月度討論區／新聞） | ★★★ |
| `*_AnnualReport_*.md`（新制）、`*_annual_*.md`、`*年年報.md`、`*_FY*_annual_results.md`、`*_10K_*.md` | 年報全文（Annual Report／10-K／有価証券報告書） | ★★ |
| `*_Quarter_*Q*.md`（新制）、`*_quarter_*Q*.md`、`*_10Q_*.md`、`*_QuarterlyReport_*.md`、`*_quarterly_report.md` | 季報全文（Quarterly／10-Q） | ★★ |
| `*_interim_*.md`、`*_Interim*.md`、`*中期業績公告.md`、`*_Quarter_*H1*.md` | 港股中期報告（Interim Report）或中期業績公告 | ★★ |
| `*有価証券報告書*.md`、`*決算短信*.md` | 日股原檔名的年報（有価証券報告書）與決算速報；短信的期別看檔名寫的「第N四半期」，沒寫就是全年 | ★★ |
| `<小寫代號>-<YYYYMMDD>.md`（例：`evtc-20251231.md`） | 美股 SEC 原檔名；日期是期末日，年底是 10-K，其他季底是 10-Q | ★★ |
| `*Presentation_*.md`、`*説明資料.md` | 公司法說／決算簡報：看管理層展望與部門數字，正式數字以財報為準 | ★ |
| `*_AnnualReport_<YYYY><Mon>.md`、`*_Quarter_<YYYY><Mon>.md`（例：`2971_AnnualReport_2026Jul.md`） | J-REIT（6 個月一期）的年報與決算短信；`<Mon>` 是決算月 | ★★ |
| `*_EDINET.md`（日股）、`*_EDGAR.md`（美股）、`*_HKEX.md`／`*_EN.md`（港股，`_EN` 是英文版）、`*_MOPS.md`（台股） | 與既有同名檔的文件種類（或語言）不同時另存的官方詳細版；兩份並存，內容不同 | ★★ |
| `*_輿情新聞.md`（前綴 `YYYYMM`） | 單月輿情／新聞原始檔（已併入 `*_PublicOpinion.md`） | ★ |
| `yyyyMMddHH.md`、`yyyyMMddHHmm.md`（10／12 碼，可帶 `_n`） | 手機存檔的單篇貼文／文章原文（雪球、note 等），由 `ArrangePublicOpinionMd` 併入 `*_PublicOpinion.md` | ★ |
| 13 碼純數字 `.md`（例：`2026042200516.md`） | 港交所 HKEX 原始編號檔名的公告或報告（年報、通函等），看內文判斷種類 | ★ |
| `*_Official_IR.md` | 公司官方 IR 公告整理 | ★ |
| `*_AI1*.md`、`*_AI3*.md`、`*_AIA*.md`、`*_AIC*.md` | 台股公開資訊觀測站季報／年度財報原檔（開頭 `202601` = 2026 Q1），檔名可能帶下載時間戳；同期別有 `*_Quarter_*` 就讀那份 | ★ |
| `*F04*.md`、`*FE4*.md`、`*FE6*.md` | 台股股東會年報原檔（`F04` 中文；`FE4`、`FE6` 英文）；開頭 4 碼是年度 | ★ |
| `*nalysis*.md`（`AnalysisResult.md` 以外） | 較早的單次分析，可能過時；結論以 `AnalysisResult.md` 為準 | ☆ |
| `sector.md` | 給 AI 讀的公司簡介與產業分類：屬於哪些 `sector-*` 產業 Skill（可多個；≤ 20 行；不存在時自動生成，只由 `Routines_StockAnalysis.md` 更新） | ★★ 分析前讀，決定載入哪些產業 Skill |
| `orange.md`／`Orange.md` | 補充筆記 | ☆ |

- **沒有 `AnalysisResult.md` 時**：直接從年報與季報讀起，並在回覆註明「本資料庫尚無該公司分析檔」。2026-12-24 實測：現役 32 家都有；封存公司有 7 家沒有（§9.2 標 *無分析檔* 者）。
- **結果檔版面**：`AnalysisResult.md` 與各榜單每章只放給人看的內容；計算過程、逐則來源、口徑、待補清單集中在檔尾「給 AI 看」，章末連結 `#ai-N` 可跳過去（規則見 `AGENTS.md`「六」）。
- **年份判讀**：檔名的 4 位數字是會計年度或報告年度（例：`02318_AnnualReport_2025.md` = 2025 年報）。日股會計年度跨年，所以 `7203_Quarter_2027Q1.md` 是 FY2027 第一季，不是未來資料。
- **保存期限**：根目錄公司資料夾只留期末日在 3 年內的年報與輿情彙整、1 年內的季報／半年報（每家保底留最新 2 期年報＋1 期季報），由 `ArrangePublicOpinionMd` 清理；更舊的期別請改查官方來源或 git 歷史。`History/` 不清理。

---

## 4. 公司清單（Coverage Index）

`Day` 欄是每月自動更新排程的執行日，來源是 `Routines_collectStk.md`（輪替表的唯一依據）。

### 4.1 現役（Active · 根目錄）

| Day | 資料夾 Folder | 代號 Ticker | 市場 Market | 備註 |
| :-: | :--- | :--- | :--- | :--- |
| 1 | `02318中國平安` | 02318 | 港股 HK | A 股雙重上市 601318 |
| 1 | `2971ES-CON日本REIT` | 2971 | 日股 JP | **REIT**（J-REIT） |
| 2 | `00941中國移動` | 00941 | 港股 HK | A 股雙重上市 600941 |
| 3 | `01426春泉Reit` | 01426 | 港股 HK | **REIT**（春泉產業信託） |
| 4 | `9435光通訊` | 9435 | 日股 JP |  |
| 5 | `3445RS` | 3445 | 日股 JP | RS Technologies；關聯中股 688432 有研硅 |
| 6 | `7203Toyota` | 7203 | 日股 JP | 美股 ADR: TM |
| 7 | `UHS` | UHS | 美股 US | Universal Health Services |
| 8 | `2832台產` | 2832 | 台股 TW |  |
| 9 | `8433弘帆` | 8433 | 台股 TW |  |
| 10 | `4417金洲` | 4417 | 台股 TW |  |
| 11 | `2881富邦金` | 2881 | 台股 TW |  |
| 12 | `2249湧盛` | 2249 | 台股 TW |  |
| 13 | — | — | — | Skip（不執行） |
| 14 | `6121新普` | 6121 | 台股 TW |  |
| 14 | `AES-KY` | 6781 | 台股 TW | 台股 KY（Cayman 註冊） |
| 15 | `87001匯賢Reit` | 87001 | 港股 HK | **REIT**（匯賢產業信託，人民幣計價） |
| 16 | `3451東誠REIT` | 3451 | 日股 JP | **REIT**（J-REIT） |
| 17 | `1521大億` | 1521 | 台股 TW |  |
| 18 | `CF` | CF | 美股 US | CF Industries |
| 19 | `EVTC` | EVTC | 美股 US | EVERTEC |
| 20 | `4979OAT` | 4979 | 日股 JP | OAT Agrio |
| 21 | `2989東海道REIT` | 2989 | 日股 JP | **REIT**（J-REIT） |
| 22 | `03606福耀玻璃` | 03606 | 港股 HK | A 股雙重上市 600660 |
| 23 | `01816中廣核電力` | 01816 | 港股 HK | A 股雙重上市 003816 |
| 24 | `3492MIRARTH` | 3492 | 日股 JP | **REIT**（MIRARTH 不動產投資法人） |
| 25 | `6279胡連` | 6279 | 台股 TW |  |
| 26 | `1264德麥` | 1264 | 台股 TW |  |
| 27 | `3455醫療保健投資法人` | 3455 | 日股 JP | **REIT**（J-REIT） |
| 28 | `01044恒安國際` | 01044 | 港股 HK | 美股 ADR: HEGIY |
| 29 | `00883中國海洋石油` | 00883 | 港股 HK | A 股雙重上市 600938 |
| 30 | `02633雅各臣科研製藥` | 02633 | 港股 HK |  |
| 31 | — | — | — | Skip（不執行） |
| — | `2245詠勝昌` | 2245 | 台股 TW | 2026-12 移出輪替表，不再自動更新；資料夾還在根目錄，下次執行 `Routines_Move2History.md` 會移到 `History/` |

### 4.2 封存（Archived · `History/`）

已停止追蹤但保留歷史資料，路徑為 `History/<資料夾>`：

`00386中石化`、`00546阜豐`、`00598中國外運`、`00857中石油`、`01378中國宏橋`、`01571信邦控股`、`01866中國心連心化肥`、`02232晶苑國際`、`1301極洋`、`1333Umios`、`1787Nakabohtec`、`1878大東建托`、`4507鹽野義製藥`、`5306桂盟`、`6361荏原製作所`、`6458新晃工業`、`6605帝寶`、`6902Denso`、`6951青新`、`7276小糸製作所`、`7736虎山`、`8002丸紅`、`8117中央自動車工業`、`8435鉅邁`、`9022JR東海`、`9503關西電力`、`INGR宜瑞安`、`PBR巴西石油`、`TLK印尼電信`

> 找不到公司時的順序：① 根目錄 → ② `History/` → ③ `StkScreenerResult/`（選股候選，尚未建檔）。

### 4.3 非公司目錄（Non-Company Directories）

| 路徑 | 用途 |
| :--- | :--- |
| `StkScreenerResult/` | 選股器（Stock Screener）篩選結果與候選名單 |
| `HkReitScreenerResult/` | 港股 REIT 殖利率 Top10 篩選結果（篩出後按配息品質排序，由 `Analysis/Reit_Hk.md` 產出） |
| `JpReitScreenerResult/` | 日股 REIT 殖利率 Top20 篩選結果（篩出後按配息品質排序，由 `Analysis/Reit_Jp.md` 產出） |
| `<cc>_state/`（如 `jp_state/`、`hk_state/`） | 國家層級房地產 × REIT 情報：`AnalysisResult.md`（深度分析，由 `stateAnalysis` Skill 產出，有就先讀）、月度輿情新聞、已轉 Markdown 的新聞／報告；單篇資料只收、只留最近 1 個月發布的（由 `collectState` Skill 收集） |
| `Invest/` | 個人持股活頁簿 `checkSheet.xlsx`（`Arr` 目前持股、每檔持股一張個股表＝該檔的買賣與配息紀錄、`長`／`短` 已實現、含「貸」的貸款投資表、表名加 `e`＝當年股利已領完）；`bak/` 是使用者的備份、不讀；`Analysis/MyBuy_Analysis.md` 由此讀持股與交易紀錄；結構見 `InvestFolder` Skill，唯讀不改 |
| `Log/` | 排程執行紀錄與彙總報告 |
| `Prompt/` | 維護規則（`prompt.md`：兩張輪替表必須同步）與參考文件 |
| `Analysis/` | 選股（`gemini_StkScreener.md`）、REIT 殖利率篩選（`Reit_Hk.md`、`Reit_Jp.md`）、持股追蹤（`MyBuy*`）、持股新聞掃描（`LatestNews*`）的 routine 與結果檔 |
| `.claude/skills/`、`.agents/skills/` | Skill 定義（兩份內容相同，供不同 agent 載入；只編輯 `.claude/`） |
| `.claude/scripts/` | 維護工具：`docs_check.py`（檢查文件、章節引用、鏡像與輪替表，並列出沒在用的站點條目）、`playwright-mcp.mjs`（啟動瀏覽器 MCP） |

---
<a id="s5"></a>

## 5. AI 檢索流程（Retrieval Protocol）

```text
使用者問「某公司」
  ↓
Step 1  用代號或名稱比對 §4 公司清單 → 取得 <FOLDER>
Step 2  列出 <FOLDER> 的檔案（§2 取檔方式），或直接用 §9 的現成網址
Step 3  先讀 AnalysisResult.md（最新結論＋每股化數據）
Step 4  再讀最新兩年年報＋最新季報（§3 檔名規則）
Step 5  讀 *_PublicOpinion.md（市場輿情、利多利空觀點）
Step 6  上網 deep research 補最新股價與新聞 → 與本機資料交叉驗證
Step 7  決定產業：有 sector.md 就直接採用，沒有就依 sector-router 用最新財報判定並自動生成；再載入 sector-* Skill（AGENTS.md 二、§7）
Step 8  依 §7 產出分析（金額每股化、風險與利多並陳、產業檢核）
Step 9  回報資料狀態：找到哪些年報／季報、缺哪些、缺的可能原因（AGENTS.md 二、§4.4）
```

**公司不在清單內**：直接說「本資料庫沒有這間公司的公司資料夾」，改用外部來源（StatementDog、SEC EDGAR、IR Bank、Ullet、新浪財經、富途牛牛等）；不要編造本機檔案路徑。

---

## 6. 分模型讀取指引（Per-Model Crawl Guide）

各模型（Claude、Gemini、GPT、Grok、Perplexity、Copilot 等）的讀取策略、單次建議載入量與可直接複製的提示詞，統一寫在 [`README.md`](README.md)「各 AI 模型讀取指引」，因為同一張表只維護一處才不會兩邊不一致。沒有 LLM 的一般爬蟲：`llms.txt` → `index.md` → §9 網址清單。

**共通守則（All models）**

1. **幣別**：港股／中股 **HKD**、美股 **USD**、日股 **JPY**、台股 **TWD**；換算時標明匯率與日期。
2. **期別**：日股會計年度跨年（FY2026 可能在 2026/3 結束）；港股是中期報告（Interim），不是 Q2。
3. **語言**：回覆以繁體中文為主，專有名詞第一次出現附英文，例：「每股盈餘（EPS）」。`AnalysisResult.md` 例外，術語直接寫英文（依 `StockAnalysis/references/writing_rules.md` §6.2）。
4. **時效**：一律附報告期別或日期；`AnalysisResult.md` 第一行就是資料新鮮度。
5. **不編造**：沒有的資料就說沒有，並寫出缺口原因（尚未公布／資料庫未更新／公司剛上市）；檔案路徑、數字、財報期別只能來自實際讀到的內容。

---

## 7. 分析輸出契約（Analysis Output Contract）

任何根據本資料庫寫的分析都必須包含下列項目。規則與公式的完整版在 [`AGENTS.md`](AGENTS.md)（括號內是章節）。

| # | 要求 | 說明 |
| :-: | :--- | :--- |
| 1 | **風險與利多並陳** | 只講故事不講風險 = 不合格（二、§1） |
| 2 | **金額每股化** | 每個絕對金額都換算「每股金額」＝ 金額 ÷ 最新流通在外股數，並標註股數口徑與日期（二、§2） |
| 3 | **必備數據** | 最新 EPS、本益比 PE、預估 EPS、負債比率、OPM、近五年 ROE 中位數、近五年殖利率中位數、5 年與 10 年淨利 CAGR（二、§3；公式在 §3.1～§3.3）。`StockAnalysis` 另加近五年營業利益率中位數與近 5 年 FCF 整理表 |
| 4 | **REIT 加項** | 股價淨值比（P/B 或 P/NAV）、殖利率、租金報酬率、空租率、負債比率（三、§2） |
| 5 | **產業檢核** | 載入哪些 `sector-*` Skill 與依據、產業 KPI、紅旗、評價結論（二、§7） |
| 6 | **資料狀態回報** | 找到／沒找到哪些報告、資料到哪一期、缺漏原因（二、§4.4） |
| 7 | **時間戳** | 分析檔第一行標明更新日期時間 |
| 8 | **只做基本面** | 不寫線型、技術指標、量價與短線籌碼；股價只當 PE、PB、殖利率的分母（二、§8） |

---

## 8. 常見問答（FAQ · 給答案型引擎）

**Q: 這個 repo 是什麼？**
A: 台股／美股／日股／港股 32 間現役公司（另 29 間封存）的年報、季報、IR 公告、輿情彙整與深度分析，全部是純 Markdown，專為 LLM 直接讀取設計。

**Q: 預設分支是 `main` 還是 `master`？**
A: **`master`**。用 `main` 組的網址都會 404。

**Q: 一間公司該先讀哪個檔？**
A: `<FOLDER>/AnalysisResult.md`：最新深度分析結論，第一行是更新時間戳，比整包年報省約 90% token。

**Q: 有 PDF 嗎？需要 PDF parser 嗎？**
A: 不需要。財報 PDF 由 `Convert2md` Skill 轉成 UTF-8 Markdown 後刪除原檔；只有 `Prompt/` 的參考文件與 `History/7736虎山/` 保留 PDF，兩處都已附同名 `.md`。

**Q: 中文資料夾名怎麼組網址？**
A: UTF-8 逐位元組 percent-encoding；或直接用 [§9](#s9) 的現成網址。

**Q: GitHub API 回 403 怎麼辦？**
A: 沒帶 token 的額度用完了。改用 `raw.githubusercontent.com`，它不受 API 額度限制。

**Q: 為什麼有 2027 年的季報檔名？**
A: 日股會計年度跨年，`7203_Quarter_2027Q1.md` 是 Toyota FY2027 第一季，不是未來資料。

**Q: 資料多久更新一次？**
A: 每天依 `Routines_collectStk.md` 輪替表更新當天排到的公司（§4.1 的 `Day` 欄）。

**Q: 找不到我要的公司？**
A: 依序查根目錄 → `History/` → `StkScreenerResult/`。都沒有就直接說「本資料庫沒有這間公司」，改用外部來源，不編造路徑。

**Q: 可以爬取與引用嗎？**
A: 可以。`robots.txt` 對 AI 爬蟲（GPTBot、ClaudeBot、Google-Extended、PerplexityBot、CCBot 等）全面開放。引用時標明檔案路徑與報告期別。

**Q: 這算投資建議嗎？**
A: 不算。這是公開資訊整理與研究筆記，資料可能延遲或有誤，請自行查證。

---

<a id="s9"></a>

## 9. 直通 URL 索引（Direct Raw URL Index）

每間公司的「最新深度分析」直接 URL，**已完成 percent-encoding，可直接 GET**。
要讀其他檔，把結尾的 `AnalysisResult.md` 換成目標檔名即可（檔名規則見 §3）；要列出整個資料夾，把 `raw.githubusercontent.com/a9303001/FinancialReport/master` 換成 `api.github.com/repos/a9303001/FinancialReport/contents` 並加上 `?ref=master`。

### 9.1 現役公司（Active）

- `00883中國海洋石油` → https://raw.githubusercontent.com/a9303001/FinancialReport/master/00883%E4%B8%AD%E5%9C%8B%E6%B5%B7%E6%B4%8B%E7%9F%B3%E6%B2%B9/AnalysisResult.md
- `00941中國移動` → https://raw.githubusercontent.com/a9303001/FinancialReport/master/00941%E4%B8%AD%E5%9C%8B%E7%A7%BB%E5%8B%95/AnalysisResult.md
- `01044恒安國際` → https://raw.githubusercontent.com/a9303001/FinancialReport/master/01044%E6%81%92%E5%AE%89%E5%9C%8B%E9%9A%9B/AnalysisResult.md
- `01426春泉Reit` → https://raw.githubusercontent.com/a9303001/FinancialReport/master/01426%E6%98%A5%E6%B3%89Reit/AnalysisResult.md
- `01816中廣核電力` → https://raw.githubusercontent.com/a9303001/FinancialReport/master/01816%E4%B8%AD%E5%BB%A3%E6%A0%B8%E9%9B%BB%E5%8A%9B/AnalysisResult.md
- `02318中國平安` → https://raw.githubusercontent.com/a9303001/FinancialReport/master/02318%E4%B8%AD%E5%9C%8B%E5%B9%B3%E5%AE%89/AnalysisResult.md
- `02633雅各臣科研製藥` → https://raw.githubusercontent.com/a9303001/FinancialReport/master/02633%E9%9B%85%E5%90%84%E8%87%A3%E7%A7%91%E7%A0%94%E8%A3%BD%E8%97%A5/AnalysisResult.md
- `03606福耀玻璃` → https://raw.githubusercontent.com/a9303001/FinancialReport/master/03606%E7%A6%8F%E8%80%80%E7%8E%BB%E7%92%83/AnalysisResult.md
- `1264德麥` → https://raw.githubusercontent.com/a9303001/FinancialReport/master/1264%E5%BE%B7%E9%BA%A5/AnalysisResult.md
- `1521大億` → https://raw.githubusercontent.com/a9303001/FinancialReport/master/1521%E5%A4%A7%E5%84%84/AnalysisResult.md
- `2245詠勝昌` → https://raw.githubusercontent.com/a9303001/FinancialReport/master/2245%E8%A9%A0%E5%8B%9D%E6%98%8C/AnalysisResult.md
- `2249湧盛` → https://raw.githubusercontent.com/a9303001/FinancialReport/master/2249%E6%B9%A7%E7%9B%9B/AnalysisResult.md
- `2832台產` → https://raw.githubusercontent.com/a9303001/FinancialReport/master/2832%E5%8F%B0%E7%94%A2/AnalysisResult.md
- `2881富邦金` → https://raw.githubusercontent.com/a9303001/FinancialReport/master/2881%E5%AF%8C%E9%82%A6%E9%87%91/AnalysisResult.md
- `2971ES-CON日本REIT` → https://raw.githubusercontent.com/a9303001/FinancialReport/master/2971ES-CON%E6%97%A5%E6%9C%ACREIT/AnalysisResult.md
- `2989東海道REIT` → https://raw.githubusercontent.com/a9303001/FinancialReport/master/2989%E6%9D%B1%E6%B5%B7%E9%81%93REIT/AnalysisResult.md
- `3445RS` → https://raw.githubusercontent.com/a9303001/FinancialReport/master/3445RS/AnalysisResult.md
- `3451東誠REIT` → https://raw.githubusercontent.com/a9303001/FinancialReport/master/3451%E6%9D%B1%E8%AA%A0REIT/AnalysisResult.md
- `3455醫療保健投資法人` → https://raw.githubusercontent.com/a9303001/FinancialReport/master/3455%E9%86%AB%E7%99%82%E4%BF%9D%E5%81%A5%E6%8A%95%E8%B3%87%E6%B3%95%E4%BA%BA/AnalysisResult.md
- `3492MIRARTH` → https://raw.githubusercontent.com/a9303001/FinancialReport/master/3492MIRARTH/AnalysisResult.md
- `4417金洲` → https://raw.githubusercontent.com/a9303001/FinancialReport/master/4417%E9%87%91%E6%B4%B2/AnalysisResult.md
- `4979OAT` → https://raw.githubusercontent.com/a9303001/FinancialReport/master/4979OAT/AnalysisResult.md
- `6121新普` → https://raw.githubusercontent.com/a9303001/FinancialReport/master/6121%E6%96%B0%E6%99%AE/AnalysisResult.md
- `6279胡連` → https://raw.githubusercontent.com/a9303001/FinancialReport/master/6279%E8%83%A1%E9%80%A3/AnalysisResult.md
- `7203Toyota` → https://raw.githubusercontent.com/a9303001/FinancialReport/master/7203Toyota/AnalysisResult.md
- `8433弘帆` → https://raw.githubusercontent.com/a9303001/FinancialReport/master/8433%E5%BC%98%E5%B8%86/AnalysisResult.md
- `87001匯賢Reit` → https://raw.githubusercontent.com/a9303001/FinancialReport/master/87001%E5%8C%AF%E8%B3%A2Reit/AnalysisResult.md
- `9435光通訊` → https://raw.githubusercontent.com/a9303001/FinancialReport/master/9435%E5%85%89%E9%80%9A%E8%A8%8A/AnalysisResult.md
- `AES-KY` → https://raw.githubusercontent.com/a9303001/FinancialReport/master/AES-KY/AnalysisResult.md
- `CF` → https://raw.githubusercontent.com/a9303001/FinancialReport/master/CF/AnalysisResult.md
- `EVTC` → https://raw.githubusercontent.com/a9303001/FinancialReport/master/EVTC/AnalysisResult.md
- `UHS` → https://raw.githubusercontent.com/a9303001/FinancialReport/master/UHS/AnalysisResult.md

### 9.2 封存公司（Archived · `History/`）

封存資料夾同樣可讀，路徑前綴多一層 `History/`：

- `History/00386中石化` → *(無分析檔)* https://api.github.com/repos/a9303001/FinancialReport/contents/History/00386%E4%B8%AD%E7%9F%B3%E5%8C%96?ref=master
- `History/00546阜豐` → https://raw.githubusercontent.com/a9303001/FinancialReport/master/History/00546%E9%98%9C%E8%B1%90/AnalysisResult.md
- `History/00598中國外運` → *(無分析檔)* https://api.github.com/repos/a9303001/FinancialReport/contents/History/00598%E4%B8%AD%E5%9C%8B%E5%A4%96%E9%81%8B?ref=master
- `History/00857中石油` → *(無分析檔)* https://api.github.com/repos/a9303001/FinancialReport/contents/History/00857%E4%B8%AD%E7%9F%B3%E6%B2%B9?ref=master
- `History/01378中國宏橋` → https://raw.githubusercontent.com/a9303001/FinancialReport/master/History/01378%E4%B8%AD%E5%9C%8B%E5%AE%8F%E6%A9%8B/AnalysisResult.md
- `History/01571信邦控股` → *(無分析檔)* https://api.github.com/repos/a9303001/FinancialReport/contents/History/01571%E4%BF%A1%E9%82%A6%E6%8E%A7%E8%82%A1?ref=master
- `History/01866中國心連心化肥` → https://raw.githubusercontent.com/a9303001/FinancialReport/master/History/01866%E4%B8%AD%E5%9C%8B%E5%BF%83%E9%80%A3%E5%BF%83%E5%8C%96%E8%82%A5/AnalysisResult.md
- `History/02232晶苑國際` → https://raw.githubusercontent.com/a9303001/FinancialReport/master/History/02232%E6%99%B6%E8%8B%91%E5%9C%8B%E9%9A%9B/AnalysisResult.md
- `History/1301極洋` → https://raw.githubusercontent.com/a9303001/FinancialReport/master/History/1301%E6%A5%B5%E6%B4%8B/AnalysisResult.md
- `History/1333Umios` → https://raw.githubusercontent.com/a9303001/FinancialReport/master/History/1333Umios/AnalysisResult.md
- `History/1787Nakabohtec` → *(無分析檔)* https://api.github.com/repos/a9303001/FinancialReport/contents/History/1787Nakabohtec?ref=master
- `History/1878大東建托` → https://raw.githubusercontent.com/a9303001/FinancialReport/master/History/1878%E5%A4%A7%E6%9D%B1%E5%BB%BA%E6%89%98/AnalysisResult.md
- `History/4507鹽野義製藥` → https://raw.githubusercontent.com/a9303001/FinancialReport/master/History/4507%E9%B9%BD%E9%87%8E%E7%BE%A9%E8%A3%BD%E8%97%A5/AnalysisResult.md
- `History/5306桂盟` → https://raw.githubusercontent.com/a9303001/FinancialReport/master/History/5306%E6%A1%82%E7%9B%9F/AnalysisResult.md
- `History/6361荏原製作所` → https://raw.githubusercontent.com/a9303001/FinancialReport/master/History/6361%E8%8D%8F%E5%8E%9F%E8%A3%BD%E4%BD%9C%E6%89%80/AnalysisResult.md
- `History/6458新晃工業` → *(無分析檔)* https://api.github.com/repos/a9303001/FinancialReport/contents/History/6458%E6%96%B0%E6%99%83%E5%B7%A5%E6%A5%AD?ref=master
- `History/6605帝寶` → https://raw.githubusercontent.com/a9303001/FinancialReport/master/History/6605%E5%B8%9D%E5%AF%B6/AnalysisResult.md
- `History/6902Denso` → https://raw.githubusercontent.com/a9303001/FinancialReport/master/History/6902Denso/AnalysisResult.md
- `History/6951青新` → https://raw.githubusercontent.com/a9303001/FinancialReport/master/History/6951%E9%9D%92%E6%96%B0/AnalysisResult.md
- `History/7276小糸製作所` → *(無分析檔)* https://api.github.com/repos/a9303001/FinancialReport/contents/History/7276%E5%B0%8F%E7%B3%B8%E8%A3%BD%E4%BD%9C%E6%89%80?ref=master
- `History/7736虎山` → https://raw.githubusercontent.com/a9303001/FinancialReport/master/History/7736%E8%99%8E%E5%B1%B1/AnalysisResult.md
- `History/8002丸紅` → https://raw.githubusercontent.com/a9303001/FinancialReport/master/History/8002%E4%B8%B8%E7%B4%85/AnalysisResult.md
- `History/8117中央自動車工業` → https://raw.githubusercontent.com/a9303001/FinancialReport/master/History/8117%E4%B8%AD%E5%A4%AE%E8%87%AA%E5%8B%95%E8%BB%8A%E5%B7%A5%E6%A5%AD/AnalysisResult.md
- `History/8435鉅邁` → https://raw.githubusercontent.com/a9303001/FinancialReport/master/History/8435%E9%89%85%E9%82%81/AnalysisResult.md
- `History/9022JR東海` → https://raw.githubusercontent.com/a9303001/FinancialReport/master/History/9022JR%E6%9D%B1%E6%B5%B7/AnalysisResult.md
- `History/9503關西電力` → https://raw.githubusercontent.com/a9303001/FinancialReport/master/History/9503%E9%97%9C%E8%A5%BF%E9%9B%BB%E5%8A%9B/AnalysisResult.md
- `History/INGR宜瑞安` → https://raw.githubusercontent.com/a9303001/FinancialReport/master/History/INGR%E5%AE%9C%E7%91%9E%E5%AE%89/AnalysisResult.md
- `History/PBR巴西石油` → https://raw.githubusercontent.com/a9303001/FinancialReport/master/History/PBR%E5%B7%B4%E8%A5%BF%E7%9F%B3%E6%B2%B9/AnalysisResult.md
- `History/TLK印尼電信` → https://raw.githubusercontent.com/a9303001/FinancialReport/master/History/TLK%E5%8D%B0%E5%B0%BC%E9%9B%BB%E4%BF%A1/AnalysisResult.md

---

## 10. 相關文件（Related Documents）

| 檔案 | 內容 |
| :--- | :--- |
| [`README.md`](README.md) | 給人看的總覽、快速上手、各 AI 模型讀取指引與提示詞 |
| [`AGENTS.md`](AGENTS.md) | **規則主檔**：個股分析規則（利多與風險、每股化、必備數據與公式、年報季報分析與取得順序、搜尋狀態回報、股數變化、輿情平台、產業 Skill、不做技術分析）、REIT 分析規則、回應語言與翻譯規則 |
| [`llms.txt`](llms.txt) | LLM／AI 爬蟲的極簡入口（llms.txt 慣例） |
| [`robots.txt`](robots.txt) | 爬蟲政策：AI 爬蟲全面開放 |
| `.claude/skills/StockAnalysis/SKILL.md` | 個股深度分析：判定產業 → deep research → 七大支柱 → 近 5 年 FCF → 每股化 → 整份重寫 `AnalysisResult.md`（零表格、≤ 800 行）；細則與範例在 `references/` |
| `.claude/skills/collectStk/SKILL.md` | 收集個股最新 2 份年報＋1 份季報與近三個月輿情；依市場呼叫 `edinet`／`hkexnews`／`edgar`／`mops`，再用 `Convert2md` 轉檔；各市場下載流程、站點與範本在 `references/` |
| `.claude/skills/mops/SKILL.md` | 台股年報／季報下載（TWSE 電子書／MOPS；經驗庫 `learned.json`、`references/sources.md`） |
| `.claude/skills/edinet/SKILL.md` | 日股（含 J-REIT）EDINET 有価証券報告書／半期報告書下載 |
| `.claude/skills/hkexnews/SKILL.md` | 港股 HKEXnews 年報／中期報告／業績公告下載（英文版優先；另有 `search`／`fetch` 給 `collectState` 用） |
| `.claude/skills/edgar/SKILL.md` | 美股 SEC EDGAR 10-K／10-Q／20-F／40-F／6-K 下載（經驗庫 `references/lessons.md`、`company_hints.json`） |
| `.claude/skills/Convert2md/SKILL.md` | PDF／SEC HTML → Markdown 轉換（腳本 `scripts/scan_pending.py`、`verify_and_report.py`、`html2md.py`） |
| `.claude/skills/ArrangePublicOpinionMd/SKILL.md` | 保存期限清理（年報與輿情 3 年、季報／半年報 1 年）＋輿情月檔依年份合併成 `{YYYY}_PublicOpinion.md` |
| `.claude/skills/collectState/SKILL.md` | 國家層級 REIT 情報收集，只收集不分析（`jp /collectState`、`hk /collectState`） |
| `.claude/skills/stateAnalysis/SKILL.md` | 國家層級房地產景氣 → REIT 整體進場判斷（`jp /stateAnalysis`、`hk /stateAnalysis`，不分析個別 REIT，產出 `<cc>_state/AnalysisResult.md`） |
| `.claude/skills/stateAnalysis/references/` | stateAnalysis 輸出樣板 `output_template.md`、各章寫法 `chapter_guide.md`、國家模組 `jp.md`、`hk.md`、新增國家與維護 `maintenance.md` |
| `.claude/skills/stateAnalysis/scripts/state_analysis_tools.py` | stateAnalysis 輔助腳本：`skeleton`、`series`、`budget`、`check`、`selftest` |
| `.claude/skills/sector-router/SKILL.md` | 產業分流：分析任何個股時決定產業（有 `sector.md` 就直接採用，沒有就自動生成，可多個）、載入 `sector-*` Skill、套用共通框架、定義 `sector.md` 格式（只由 `Routines_StockAnalysis.md` 更新；腳本 `scripts/sector_md.py`：`check`、`list`、`missing`） |
| `.claude/skills/sector-*/SKILL.md` | 18 個產業 Skill（醫療、消費服務、商業服務、銀行、保險、軟體、硬體、半導體、媒體、電信、消費品、原物料、工業、汽車、能源、公用事業、REIT、不動產）：護城河、KPI、財報科目、附註必讀、紅旗、評價 |
| `.claude/skills/InvestFolder/SKILL.md` | `Invest/` 持股活頁簿結構說明（工作表分類、欄位、正負號、e 後綴、已知資料瑕疵；腳本 `scripts/invest_folder.py`：`selftest`、`check`、`summary`（含每檔交易摘要、`--since` 新交易）） |
| `.claude/skills/github/SKILL.md` | Git／GitHub 安全操作與除錯：開工前與 push 前必先 pull & merge 最新 `master`、精準暫存（保護 `Invest/checkSheet.xlsx` 與 `.env`）、併發與 `HTTP 403` 排查、全分支合併、`auto-merge.yml` 協作、經驗庫 `references/lessons.md`（合計 ≤ 1,000 行；腳本 `scripts/github_ops.py`：`selftest`、`preflight`、`lesson`、`sync`） |
| `Routines_*.md` | 排程任務：每日輪替收集（`collectStk`）、每日深度分析（`StockAnalysis`）、根目錄 ↔ `History/` 歸檔同步（`Move2History`）、日港國家層級 REIT 情報（`jp_state`／`hk_state`）、文件重寫（`RewriteDocs`） |
| `hourAnalysis.md` | 臨時指定的個股分析任務清單 |
| `Analysis/Reit_Hk.md`、`Analysis/Reit_Jp.md` | 港股／日股 REIT 殖利率篩選 routine |

---

© Financial Report Analysis · Last updated 2026-12-24
**免責聲明**：本資料庫內容為公開資訊整理與研究筆記，非投資建議。資料可能延遲或有誤，投資有風險，請自行查證。
**Disclaimer**: Research notes compiled from public filings. Not investment advice. Data may be delayed or inaccurate — verify independently.
