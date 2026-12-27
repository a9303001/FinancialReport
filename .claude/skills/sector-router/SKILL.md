---
name: sector-router
description: 個股分析的產業分流 Skill。分析任何個股（StockAnalysis、hourAnalysis、對話中的個股分析）時必先載入；輸入公司資料夾與最新年報／季報部門資訊，有 sector.md 就直接採用它的產業，沒有就依財報判定主副產業（上限 3 個）並自動生成 sector.md，再載入對應 sector-* Skill 套用共通框架與產業指標，產出「產業檢核」。已存在的 sector.md 只由 Routines_StockAnalysis.md 重新判定並更新，其他情況只讀。
---

# sector-router — 產業分流、`sector.md` 與共通框架

> **目的與時機**：分析任何個股前，先判斷公司屬於哪一種生意，再載入對應產業 Skill 檢查財報，因為錯用產業指標（例：拿自由現金流利潤率（FCF Margin）評銀行、拿景氣高峰低本益比（PE）買循環股）是最常見的分析失誤。
> **輸入與產出**：輸入為公司資料夾（可能尚無）與最新年報／季報部門資訊；產出為分析報告或對話回覆中的「產業檢核」段落（§6）；`<COMPANY_FOLDER>/sector.md` 不存在時自動生成，已存在時只由 `Routines_StockAnalysis.md` 更新（格式見 §3）。
> **版面限制**：本檔、各 `sector-*` 與 `sector.md` 一律使用條列、不使用表格，因為 `AnalysisResult.md` 採零表格版面；`sector.md` 另有更嚴的格式（只有 front matter、≤ 20 行，§3）。

---

## 0. 什麼時候用

- **必用**：執行 `StockAnalysis`（Step 1）、`hourAnalysis.md` 臨時分析，或對話中任何分析公司／個股的請求（`AGENTS.md` 二、§7）。
- **可參考**：執行 `collectStk` 收集輿情時，可先讀 `sector.md` 找出對應產業 Skill，用其中的關鍵績效指標（KPI）與紅旗決定搜尋關鍵字。
- **不適用**：指數股票型基金（ETF）、不動產投資信託（REIT）ETF、純總經議題（國家層級房市與 REIT 改用 `stateAnalysis`）。

## 1. 工作流程（5 步，每次分析依序執行）

1. **有 `sector.md` 就直接用**：採用它的 `sectors`，不依財報重新判定，跳到第 3 步。例外：執行 `Routines_StockAnalysis.md` 時一律做第 2 步。
2. **判定**：依 §2 用最新年報／季報的部門資訊判定主、副產業（可多個，上限 3 個 Skill）。
3. **載入 Skill**：讀取 `.claude/skills/<skill>/SKILL.md`（`.agents/skills/` 內容相同）；副產業只讀 `scope` 指定的段落。
4. **執行分析**：先過 §5 共通框架，再用載入之產業 Skill 的必看 KPI、財報科目、附註必讀、紅旗與評價方法做加碼檢查，依 §6 輸出。
5. **處理 `sector.md`**：不存在 → 任何流程都依 §3 自動生成；已存在 → 只有 `Routines_StockAnalysis.md` 更新，其他流程不動它。
   寫入後執行 §3.4 `check <公司資料夾>`（預期結束碼 `0`），並和本輪產出一起 commit。沒有公司資料夾或不能寫檔時，只在回覆寫判定結果。

### 1.1 不可違反規則

- 已存在的 `sector.md` 只能由 `Routines_StockAnalysis.md` 更新。
- 執行 `Routines_StockAnalysis.md` 時必須依最新財報重新判定，不可照抄舊的 `sector.md`，因為公司會轉型，而其他流程都直接採用它的結果。
- 個股的產業判定只存進公司資料夾的 `sector.md` 與分析報告的產業檢核，投資結論只寫在 `AnalysisResult.md`；本檔與各 `sector-*` 都不可寫實際個股（§7）。
- 部門比重與 KPI 數字必須來自財報或可回查來源並註明出處；如果查不到，就依 `AGENTS.md`「一、核心原則」第 4 條寫明缺口與原因，不可用訓練記憶補數字。

## 2. 判定規則

### 2.1 依據（依序採用）

1. 最新年報／季報的部門資訊：台股年報「營運部門資訊」附註、日股有価証券報告書「セグメント情報（せぐめんとじょうほう）」、港股年報「分部資料」、美股 10-K Note「Segment Reporting」。
2. 上一版 `AnalysisResult.md` 支柱 1（賺什麼錢）——僅作線索，仍須回財報核對。
3. 交易所產業分類（全球行業分類標準（GICS）、台灣證交所產業別、東證 33 業種、恒生行業分類）——僅作參考，因為官方分類常與實際獲利來源不符。

### 2.2 主、副產業

- **比重口徑**：優先採用**營業利益**佔比；如果不揭露部門利益或有部門虧損導致比例失真，就改用營收佔比，並在 `share` 註明口徑。
- **主產業（`primary`）**：比重最大的業務。如果前兩大業務差距 < 10 個百分點且各自 ≥ 35%，就將兩個都列為 `primary`（雙主業）。
- **副產業（`secondary`）**：其他比重 ≥ 20% 的業務，或比重雖未達 20% 但可能讓每股盈餘（EPS）變動 > 10% 的業務（例：大額投資部位、專屬融資子公司）。
- **數量上限**：主＋副合計最多 3 個 Skill；如果超過 3 個，就只留比重前 3 大，其餘寫進 `AnalysisResult.md` 的「載入 Skill」欄（§6.1）。
- **同 Skill 合併**：如果兩個營運部門屬於同一個 `sector-*` Skill，就合併計算比重，不重複列出。

### 2.3 特殊結構（命中時寫進 `special`）

- **`financial-holding`（金控）**：同時含銀行、壽險、產險、證券時，載入 `sector-banks` ＋ `sector-insurance`，以獲利佔比較大者為 `primary`。
- **`reit`（REIT／產業信託／投資法人）**：以 `sector-reits` 為 `primary`，並同時執行 `StockAnalysis` §3.4 配息品質與 `AGENTS.md`「三、REIT 分析規則」。
- **`property-developer`（建商／開發商／包租代管）**：載入 `sector-real-estate`；如果同時持有大量出租物業，加載 `sector-reits`（`scope` 填 `§3、§4 物業段落`）。
- **`holding-company`（投資控股）**：市值大部分來自轉投資持股時，依本業選 Skill，評價另做加總估值法（SOTP）：`上市持股市值 × (1 − 控股折價 20–40%) ＋ 本業估值 ＋ 淨現金`。
- **`captive-finance`（專屬融資）**：本業 Skill 為 `primary`，加載 `sector-banks`（`scope` 填 `§10 專屬融資三項 KPI`）。
- **`conglomerate`（綜合商社／多元集團）**：載入 `sector-industrials`（商社段落），資源部門另加載 `sector-energy` 或 `sector-materials`。
- **`no-exact-fit`（無完全對應 Skill）**：選最接近的 1–2 個 Skill，`special` 填 `[no-exact-fit]`，並在 `business` 用一句話寫出商業模式差異；如果同類公司常出現，依 §7 新增 Skill。

## 3. `sector.md` 規格

### 3.1 位置與原則

- 路徑：`<COMPANY_FOLDER>/sector.md`（檔名全小寫；`History/` 內的封存公司資料夾同樣適用），隨公司資料夾搬移。
- **只給 AI 讀**：用途只有一個——讓 AI 一眼知道這是哪家公司、屬於什麼產業。不必顧慮人看不看得懂，不寫解說。
- **全檔 ≤ 20 行、單行 ≤ 120 字**，只有 front matter、沒有正文；3 個產業剛好 20 行，所以不可加空行或其他欄位。
- **每次執行 `Routines_StockAnalysis.md` 都更新**：產業沒變就更新 `updated`、`basis_period` 與比重；產業變了就改寫 `sectors`。只留最新一次判定（歷史看 `git log`）。
- **不寫**：判定過程、資料來源路徑、與上次差異、股價、估值、買賣結論；判定依據與產業變更原因寫進 `AnalysisResult.md` 的產業檢核（§6.1）。
- **比重來源**：必須來自 `basis_period` 列出的財報；如果財報未揭露部門比重，`share` 填 `不揭露`。

### 3.2 格式（只有 front matter，沒有正文）

```markdown
---
company_folder: 9999範例
business: 範例汽車（Example Motors，日股 9999）：整車廠，另有汽車金融
updated: 2026-12-01
basis_period: FY2025 年報＋2026 Q3 季報
special: [captive-finance]
sectors:
  - skill: sector-autos
    role: primary
    share: 營業利益 82.0%
    scope: 全部
  - skill: sector-banks
    role: secondary
    share: 營業利益 18.0%（EPS 影響 > 10%）
    scope: §10 專屬融資三項 KPI
---
```

### 3.3 欄位規則

- `company_folder`：必須與所在公司資料夾名稱完全一致。
- `business`：一行寫出「公司名（英文名，市場＋代號）：靠什麼賺錢」（不可空白）。
- `updated`：判定當日台北時間日期 `yyyy-MM-dd`，用 `TZ=Asia/Taipei date +%F` 取得，因為雲端容器預設 UTC，可能差一天。
- `basis_period`：本次判定使用的財報期別（不可空白）。
- `special`：§2.3 代碼清單（例：`[reit]`）；無特殊結構填 `[]`。
- `sectors`：1–3 筆；每筆必填 `skill`（§4 清單內的資料夾名）、`role`（`primary` 1–2 筆，其餘 `secondary`）、`share`（口徑＋數字，或 `不揭露`）、`scope`（`全部` 或指定章節）。

### 3.4 驗證與查詢腳本 `scripts/sector_md.py`

```bash
python3 .claude/skills/sector-router/scripts/sector_md.py check [資料夾 ...]
python3 .claude/skills/sector-router/scripts/sector_md.py list [--skill sector-reits]
python3 .claude/skills/sector-router/scripts/sector_md.py missing
python3 .claude/skills/sector-router/scripts/sector_md.py selftest
```

- `check`：驗證格式（全檔 ≤ 20 行、單行 ≤ 120 字、沒有正文、`business` 有填、Skill 名稱存在、`primary` 1–2 筆、總數 ≤ 3、日期存在、格式正確且不晚於台北今天、資料夾名一致）；不帶參數時掃描根目錄與 `History/` 所有已有 `sector.md` 的公司資料夾。預期結果：印出 `✅ <資料夾>` 與 `失敗 0 個`，結束碼 `0`。
- `list`：列出已判定公司與產業，加 `--skill` 可篩出同產業公司做同業比較（名稱要用 §4 的完整 Skill 名，打錯會印可用名稱並以 `2` 結束）；`missing`：列出尚未建立 `sector.md` 的公司資料夾。
- `selftest`：改過腳本後執行，預期最後一行 `selftest 13/13`。
- 結束碼：全部通過 `0`、驗證失敗 `1`、命令列參數錯誤 `2`。腳本自動從 `.claude/skills/sector-*`（排除 `sector-router`）讀取合法 Skill 名稱。Windows 環境將 `python3` 改為 `python`。

## 4. 產業 Skill 清單（18 個）與判定關鍵字

> 關鍵字涵蓋 GICS、台灣證交所、東證 33 業種、恒生行業分類；最終判定一律以 §2 實際獲利結構為準。

- **`sector-healthcare`**：製藥、學名藥、生技、醫材、健保／管理式醫療、醫院與醫療設施、臨床試驗受託機構（CRO）、醫藥通路。關鍵字：醫藥品、Pharmaceuticals、Biotechnology、Health Care Equipment、Managed Health Care、Health Care Facilities、生技醫療業。
- **`sector-consumer-services`**：餐飲、零售（實體／電商）、飯店休閒、郵輪、博彩、教育。關鍵字：小売業、Consumer Discretionary Distribution & Retail、Restaurants、Hotels, Resorts & Cruise、Casinos、貿易百貨業、觀光餐旅業、數位雲端（電商）、運動休閒（場館）。
- **`sector-business-services`**：支付處理、資料與資訊服務、IT 外包、人力派遣、顧問、廢棄物處理、環保服務、保有顧客型代理與轉售服務。
  關鍵字：サービス業、Data Processing & Outsourced Services、Transaction & Payment Processing Services、Environmental Services、綠能環保（環保）、數位雲端（支付）、其他業（服務）。
- **`sector-banks`**：商業銀行、金控的銀行子公司、信用卡、消費金融、證券經紀。關鍵字：銀行業、Banks、Financial Services、金融保險業（銀行）、その他金融業。
- **`sector-insurance`**：壽險、產險、再保、保險經紀、資產管理公司。關鍵字：保険業、Insurance、Asset Management、金融保險業（保險）。
- **`sector-software`**：企業軟體、軟體即服務（SaaS）、資安、網路平台、系統整合中的軟體授權業務。關鍵字：Software、Internet Services、Interactive Media & Services（搜尋、社群）、資訊服務業、數位雲端（雲端、資安）、情報・通信業（ソフト）。
- **`sector-hardware`**：電腦與伺服器、網通、儲存、電子零組件、被動元件、電源與電池模組（含備援電池模組（BBU））、原廠委託設計代工／電子製造服務（ODM／EMS）、光學、連接器。關鍵字：Technology Hardware、Electronic Equipment、電腦及週邊設備業、電子零組件業、通信網路業、光電業、其他電子業、電気機器。
- **`sector-semiconductors`**：晶圓代工、整合元件製造（IDM）、IC 設計、記憶體、封測、半導體設備、矽晶圓與材料（含再生晶圓）。關鍵字：Semiconductors、Semiconductor Equipment、半導體業。
- **`sector-media`**：出版、廣播電視、有線電視、串流、電影娛樂、遊戲、廣告代理、音樂版權。關鍵字：Media & Entertainment、Interactive Home Entertainment（遊戲）、文化創意業。
- **`sector-telecom`**：行動與固網電信、寬頻、行動虛擬網路電信商（MVNO）／通路轉售、電塔、海纜與網際網路資料中心（IDC，電信商經營）。關鍵字：Telecommunication Services、通信網路業（電信服務）、情報・通信業（通信）。
- **`sector-consumer-goods`**：食品、飲料、家用與個人護理、菸草、成衣鞋類品牌、消費品代工（OEM／ODM）、食品原料代理通路。關鍵字：食料品、繊維製品、Food Products、Beverages、Household & Personal Products、Textiles & Apparel、食品工業、紡織纖維、運動休閒（鞋類、用品）、居家生活（家用品）。
- **`sector-materials`**：化工、化肥、農藥、鋼鐵、有色金屬、紙漿紙業、水泥、玻璃（建材）、塑化、發酵化工。關鍵字：化学、鉄鋼、非鉄金属、パルプ・紙、Chemicals、Metals & Mining、Paper、塑膠工業、化學工業、鋼鐵工業、水泥工業、造紙工業、玻璃陶瓷。
- **`sector-industrials`**：機械、電機設備、航太國防、營建工程、建材與空調設備、運輸物流（航運、航空、鐵路、貨運）、綜合商社、工業用製品（如漁網）。關鍵字：機械、建設業、陸運業、海運業、空運業、卸売業（商社）、Capital Goods、Transportation、航運業、電機機械、電器電纜、居家生活（工具五金）。
- **`sector-autos`**：整車、汽車零組件（原廠委託製造（OEM）與售後維修市場（AM））、輪胎、車用玻璃、車燈、二輪與自行車零件。關鍵字：輸送用機器、Automobiles & Components、汽車工業、汽車零組件、橡膠工業（輪胎）、運動休閒（自行車）。
- **`sector-energy`**：上游探勘生產（E&P）、中游管線、下游煉油與銷售、整合型石油、油田服務、煤炭。關鍵字：鉱業、石油・石炭製品、Energy、Oil, Gas & Consumable Fuels、油電燃氣業（油氣部分）。
- **`sector-utilities`**：電力（受管制／自由化）、核電、燃氣、水務、再生能源發電。關鍵字：電気・ガス業、Utilities、Independent Power Producers、油電燃氣業（電力部分）、綠能環保（發電、儲能案場）。
- **`sector-reits`**：J-REIT、港股 REIT、美股 REIT、台股 REIT、新加坡 REIT（S-REIT）。關鍵字：REIT、投資法人、產業信託、不動產投資信託。
- **`sector-real-estate`**：建商、不動產開發、包租代管、物業管理、不動產仲介與服務。關鍵字：不動産業、Real Estate Management & Development、建材營造業（建商）。

## 5. 共通框架（所有產業必先通過，產業 Skill 為加碼檢查）

### 5.1 投資基本原則

1. **做功課**：讀完整年報、看同業、翻歷年財報，把研究期間當冷靜期。
2. **找護城河**：高獲利必引來競爭並向平均回歸；只有具備經濟護城河的公司能長期維持超額報酬。
3. **留安全邊際**：只在市價明顯低於內在價值時買進，吸收判斷誤差與外部衝擊。
4. **長期持有**：減少頻繁交易的摩擦成本與稅負，讓企業獲利複利累積。
5. **知道何時賣**：只在「買進論點證實錯誤、基本面結構性惡化、股價遠超內在價值、出現風險調整後更好的標的」四種情況賣出，不因股價短期漲跌買賣。

### 5.2 常見分析偏誤（動筆寫結論前自我檢查）

- 追逐小型高風險投機股想打全壘打；相信「這次不一樣」；把「好產品」直接當成「好股票」。
- 市場大跌時恐慌殺出、試圖抓短線進出場時機；忽略估值倍數；只看會計帳面盈餘而不看自由現金流（FCF）。

### 5.3 護城河檢查

- **先驗獲利證據**：股東權益報酬率（ROE）、資產報酬率（ROA）、投入資本報酬率（ROIC）長期高於同業與資金成本，且盈餘能穩定轉成 FCF；沒有財務證據的護城河只是故事。
- **辨識來源**：無形資產（品牌定價力、專利、特許執照）、客戶轉換成本、網路效應、成本優勢（規模、製程、地理位置、低成本資源）。
- **評估持久度**：檢查技術變遷、法規開放或新進者是否正在填平護城河；壞產業結構裡極少出現長期贏家。
- **輸出寫法**：在支柱 6 寫明「護城河：寬／窄／無」＋ 1 個財務數據證據 ＋ 最大侵蝕威脅。

### 5.4 10 分鐘快篩（9 題；不及格項目必須寫入利空並說明原因）

1. 是否有完整營運歷史且商業模式清楚易懂？
2. 是否曾穩定創造營業利益？
3. 營業現金流（OCF）是否穩定為正？
4. ROE 是否持續 > 10% 且財務槓桿合理？
5. 盈餘成長是穩定推進還是劇烈擺動？
6. 資產負債表是否乾淨（商譽、有息負債、表外負債可控）？
7. 是否持續產生正 FCF？
8. 「其他」科目（其他收入、其他資產、其他負債）佔比是否正常偏低？
9. 近幾年流通在外股數是否穩定或減少（未被大量增發或股票酬勞稀釋）？

> 金融業第 3、7 題改看 ROE 穩定度與資本適足率；公用事業第 7 題改與同業比較並看配息覆蓋（依各產業 Skill）。

### 5.5 財報警訊與會計陷阱（全產業通用掃描）

- **帳面盈餘成長但 OCF 下滑**：最核心的獲利品質警訊，特別是 `OCF ÷ 淨利` 連續 3 年 < 80%。
- **年年出現「一次性」重組或減損費用**：實質為經常性營業成本，估值時必須扣回。
- **連續併購堆營收**：有機成長不明、商譽與無形資產佔總資產比重過高、併購會計調整頻繁。
- **治理警訊**：財務長或簽證會計師頻繁更換、延遲公告財報、內控出現重大缺失。
- **營運資金惡化**：應收帳款或存貨增速明顯快於營收（應收帳款天數（DSO）、存貨週轉天數連 2 期上升）。
- **資產虛胖與費用遞延**：「其他」科目異常膨脹；研發、軟體、客戶取得成本或利息資本化比例上升。
- **業外與假設美化**：調高退休金精算報酬率假設；把資產處分、公允價值評價、政府補助或匯兌利得混入營業利益。
- **口徑偏離與塞貨**：非一般公認會計原則（non-GAAP）調整後盈餘與 GAAP 差距逐年擴大；期末塞貨通路（bill-and-hold、未開票合約資產暴增）。

### 5.6 評價共通原則

- **倍數須配合產業特性並同時比歷史、比同業**：股價營收比（P/S）、股價淨值比（P/B）、PE、本益成長比（PEG）、殖利率、現金報酬率 `（FCF ＋ 淨利息費用）÷ 企業價值（EV）`。
- **內在價值**：以現金流折現法（DCF）或循環中段（mid-cycle）正常化盈餘估算。
- **安全邊際參考門檻**：寬護城河折價 ≥ 20%、窄護城河 ≥ 30%、無護城河 ≥ 40–50%。
- **景氣循環股 PE 陷阱**：景氣頂部盈餘最高導致帳面 PE 最低，景氣谷底盈餘萎縮導致 PE 最高或無意義，不可在低 PE 高峰追買。

### 5.7 用詞的預設門檻（各 `sector-*` 沒寫數字時套用）

- 「長期／持續／連年」＝近 3 個完整會計年度方向相同；「連續幾季」＝連 3 季。
- 「過高／偏低／大幅」＝同時比自己 5 年中位數與同業中位數，兩個都較差才算命中；只有一個較差列為需追蹤（⚪）。
- 紅旗門檻寫成區間（例：`配息率 > 80–90%`）＝進入區間列為需追蹤（⚪），越過較嚴重的一端才算命中（🔴）。
- 資料年數不足時，用現有期數判斷並註明「僅 N 期」。

## 6. 輸出規格

### 6.1 `AnalysisResult.md`（對接 `StockAnalysis` §3.5）

- 在第 6 段建立小節 **「產業檢核（Sector Lens）」**（≤ 40 行，零表格），依序輸出下列 7 欄；其中「載入 Skill」是給 AI 看的，放第 12 段的 `### 第 6 段：推導算式與產業 Skill`（錨點 `ai-6`），其他 6 欄放產業檢核小節：
  - **載入 Skill**（放第 12 段）：主／副 Skill 名稱＋一句判定依據（附財報出處；直接採用時寫「依 `sector.md`（`updated` 日期）」）；如果產業和上次不同，加寫「從 X 改成 Y（原因）」；有未載入業務就列出名稱與比重。
  - **產業 KPI**：每個載入的 Skill 從其 §3 開頭的「優先 KPI」挑 2–4 個（合計 3–8 個；公司情況特殊時可換成 §3 其他項並寫原因），附最新數值、同業比較與資料日期。
  - **附註檢查結果**：只寫查出異常的項目與每股影響；若全數正常，寫「已檢查 N 項，無異常」。
  - **紅旗掃描**：列出命中（🔴）與需追蹤（⚪）項目（不用 ⏸，因為 `StockAnalysis/references/writing_rules.md` §5.4 的 ⏸ 代表「沿用」）；命中且重要性 ≥ 高者，必須同步寫入第 3 段速覽與第 5 段利空。
  - **10 分鐘快篩**：寫 `x/9`，並列出未通過題號與原因。
  - **產業評價**：至少採用 1 個產業 Skill 指定的評價方法給出結論（例：P/B 對 ROE、股價對每單位淨資產價值比（P/NAV）、mid-cycle PE）。
  - **所以呢**：一句話總結產業視角對買賣決策的意義。
- 多產業公司：各部門分開列對應 Skill 的 KPI（標明部門），整體評價優先採用 SOTP。
- 產業特有的利多與利空回寫第 3、5 段；產業 Skill 指定的 FCF 調整口徑或替代指標放第 4 段。

### 6.2 對話回覆（對接 `AGENTS.md` 二、§7）

- 回覆中加一段「產業檢核」：列出載入的 Skill 與依據、3–8 個產業 KPI（含同業比較與日期）、命中的紅旗、產業評價結論。

## 7. 維護規則

- **不寫實際個股**：規則見 §1.1；產業 Skill 的例子一律寫成通則或「例：某類公司」。
- **補充書籍或新知**：將觀點融入對應 `sector-*` 的既有章節，不按書籍章節另開新節；再於該檔「參考來源」加一行 `書名（作者，年份）｜補充段落`。通用觀點融入本檔 §5。
- **記錄產業經驗**：分析時新發現的產業通則寫進對應 `sector-*` 末尾「經驗補充」，格式 `- yyyy-MM-dd｜學到什麼`（寫成不看公司名也懂的通則；日期是最後一次用到或重新驗證的日子，用到就更新，因為超過 12 個月沒用到的條目會被清掉）。沒有經驗時寫 ``- （尚無；新增格式見 `sector-router` §7）``。
- **新增產業 Skill**：同步更新本檔 §4、`AGENTS.md` 二、§7、`README.md`、`index.md`；`scripts/sector_md.py` 會自動讀取資料夾名稱，無須改程式碼。
- **18 個 `sector-*` 統一骨架**：新寫、改寫或增刪任何 `sector-*` 的章節前，先讀 `.claude/skills/sector-router/references/skeleton.md`（固定順序、標準編號與既有例外）；既有編號不改號，因為 `sector.md` 的 `scope` 與其他檔寫死了編號。
- **用詞**：主產業的 Skill 寫「載入」，副產業或部分章節寫「加載」；引用其他 Skill 一律寫成 `` `Skill 名` §N ``。
- **鏡像同步**：只編輯 `.claude/skills/`，改完執行 `python3 .claude/scripts/docs_check.py sync`（Windows 用 `python`）同步到 `.agents/skills/`，預期印出 `剩餘差異 0`。

## 參考來源

- 《股市真規則》（The Five Rules for Successful Stock Investing，Pat Dorsey，2004）｜§5 共通框架
