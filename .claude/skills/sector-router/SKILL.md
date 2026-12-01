---
name: sector-router
description: 個股分析的「產業分流」Skill — 分析任何個股（StockAnalysis、hourAnalysis、對話中的個股分析）時都要載入：先讀公司資料夾的 sector.md（上次判定，只當線索），再依最新財報的營收／營業利益結構重新判定產業（可同時屬於多個產業），載入對應的 sector-* 產業 Skill，套用通用的共通框架（護城河、10 分鐘快篩、財報警訊、評價原則），最後在公司資料夾建立或更新 sector.md，並用 scripts/sector_md.py 驗證。
---

# sector-router — 產業分流、sector.md 與共通框架

> **目的**：先判斷「這是哪一種生意」，再用那個產業的 Skill 看財報，最後把判定結果寫進公司資料夾的 `sector.md`。
> 因為用錯產業眼鏡（拿 FCF Margin 評銀行、拿高峰低 PE 買景氣循環股）是最常見的分析錯誤。
> **輸入**：公司資料夾（可能沒有）、最新年報／季報的部門資訊。**產出**：`<COMPANY_FOLDER>/sector.md`，以及分析輸出裡的「產業檢核」段（§6）。
> **本檔不列任何個股**，且本檔與 `sector.md` 都只用條列、不用表格。

---

## 0. 什麼時候用

- **必用**：`StockAnalysis`（Step 1）、`hourAnalysis.md` 臨時分析、對話中任何「分析某公司／個股」的請求（AGENTS.md 二、§7）。
- **可參考**：`collectStk` 收集輿情時，讀 `sector.md` 找出產業 Skill，用它的「KPI」「紅旗」決定搜尋關鍵字。
- **不用**：ETF、REIT ETF、純總經題目（改用 `stateAnalysis`）。

## 1. 工作流程（5 步，每次分析都走）

1. **讀線索**：如果公司資料夾有 `sector.md`，就讀它（上次的產業與依據）；否則視為首次判定。
2. **判定**：依 §2，用最新年報／季報的部門資訊重新判定主、副產業（可多個，上限 3 個 Skill）；因為公司會轉型、部門比重會變。
3. **載入**：讀 `.claude/skills/<skill>/SKILL.md`（`.agents/skills/` 內容相同）；副產業只讀 `scope` 指定的段落。
4. **分析**：先過 §5 共通框架，再用產業 Skill 的 KPI、附註必讀、紅旗、評價方法做加碼檢查；依 §6 輸出。
5. **寫回 `sector.md`**：依 §3 建立或更新，再跑 `python3 .claude/skills/sector-router/scripts/sector_md.py check <COMPANY_FOLDER>`
   （Windows 用 `python`；預期結束碼 0）。如果驗證不過，就地修正後重跑。

### 1.1 不可違反規則

- 每次分析都必須用最新財報重新判定產業，`sector.md` 只當線索。
- 個股的產業判定只寫在公司資料夾的 `sector.md`，投資結論只寫在 `AnalysisResult.md`；本檔與各 `sector-*` 都不寫個股（§7）。
- 比重、KPI 數字必須來自財報或查得到的來源並寫出處；查不到就寫缺口與原因（AGENTS.md 一、§4），不可用訓練記憶補。
- repo 沒有該公司資料夾時，不建立資料夾，只在回覆寫明產業。

## 2. 判定規則

### 2.1 依據（依序參考）

1. 最新年報／季報的部門資訊：年報「營運部門資訊」附註、有価証券報告書「セグメント情報（せぐめんとじょうほう）」、
   港股年報「分部資料」、10-K Note「Segment Reporting」。
2. 上一版 `AnalysisResult.md` 支柱 1（賺什麼錢）——只當線索。
3. 交易所產業分類（GICS、台灣證交所產業別、東證 33 業種、恒生行業分類）——只當參考，常與實際獲利來源不符。

### 2.2 主、副產業

- **比重口徑**：優先用**營業利益**佔比；不揭露或有部門虧損時改用營收佔比，並在 `share` 註明口徑。
- **主產業（primary）**：比重最大的業務。前兩大差距 < 10 個百分點且都 ≥ 35% → 兩個都列 primary（雙主業）。
- **副產業（secondary）**：其他業務比重 ≥ 20%，或「可能讓每股 EPS 變動 > 10%」（例：大額投資部位、專屬融資子公司）。
- **上限**：主＋副合計最多 3 個 Skill；超過只留比重前 3 大，其餘寫在 `sector.md` 的「未載入業務」。
- **同一 Skill 不重複列**：兩個部門屬於同一產業 Skill 時合併比重。

### 2.3 特殊結構（直接套用，寫進 `special`）

- **`financial-holding` 金控**（銀行＋壽險＋產險＋證券）→ `sector-banks` ＋ `sector-insurance`；獲利較大者為 primary。
- **`reit`** REIT／產業信託／投資法人 → `sector-reits` primary（並執行 StockAnalysis §3.4 配息品質）。
- **`property-developer`** 建商、開發商、包租代管 → `sector-real-estate`；持有大量出租物業時加 `sector-reits`（範圍：§3、§4 物業段落）。
- **`holding-company`** 投資控股（市值大部分來自持股）→ 依本業選 Skill，另做 SOTP：
  上市持股市值 × (1 − 控股折價 20–40%) ＋ 本業估值 ＋ 淨現金。
- **`captive-finance`** 專屬融資 → 本業 Skill 為 primary，加 `sector-banks`（範圍：§10 三項 KPI）。
- **`conglomerate`** 綜合商社／集團 → `sector-industrials`（範圍：商社段落）＋ 資源部門借 `sector-energy`／`sector-materials`。
- **找不到合適 Skill** → 選最接近的 1–2 個，`special` 寫 `no-exact-fit`，依據欄寫差異；同類公司常出現時依 §7 新增 Skill。

## 3. `sector.md` 規格

### 3.1 位置與原則

- 路徑：`<COMPANY_FOLDER>/sector.md`（檔名全小寫；`History/` 內的公司同樣適用）；公司資料夾增減或搬進 `History/` 時，`sector.md` 跟著走。
- **每次分析都更新**：產業沒變 → 只更新 `updated`、`basis_period`、比重與依據；產業變了 → 改寫 `sectors`，
  並在「與上次差異」寫「從 X 改成 Y（原因）」。只留**最新一次**判定，不累積歷史（版本歷史看 git log）。
- **只寫產業判定**，不寫投資結論、股價、估值（那些屬於 `AnalysisResult.md`）。
- 數字（比重）必須來自財報並寫明出處；查不到比重時 `share` 寫 `不揭露`，依據欄說明用什麼判斷。

### 3.2 格式（front matter 供腳本讀取，正文給人看；兩者內容必須一致）

```markdown
---
company_folder: 9999範例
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

# 9999範例 產業分類

- **主產業**：`sector-autos`（汽車與零組件）—— 營業利益 82.0%
- **副產業**：`sector-banks`（只用 §10 專屬融資）—— 營業利益 18.0%，EPS 影響 > 10%
- **特殊結構**：專屬融資（captive finance）
- **未載入業務**：無
- **判定依據**：FY2025 年報部門資訊，汽車部門營業利益 x 億、金融部門 y 億；2026 Q3 比重相近
- **資料來源**：`9999範例/9999_AnnualReport_2025.md`（部門資訊附註）
- **與上次差異**：首次判定
```

> 上面是虛構範例，數字僅示範格式。

### 3.3 欄位規則

- `company_folder`：資料夾名稱，必須與所在資料夾一致。
- `updated`：判定日期 `yyyy-MM-dd`（台北時間，實際取系統時間）。
- `basis_period`：判定所用財報期別。
- `special`：§2.3 代碼清單，無則 `[]`。
- `sectors`：1–3 筆；每筆 `skill`（必須是 §4 清單內的資料夾名）、`role`（`primary`／`secondary`，primary 1–2 筆）、
  `share`（口徑＋數字，或 `不揭露`）、`scope`（`全部` 或指定段落）。
- 正文 7 欄順序固定：主產業、副產業（無則寫「無」）、特殊結構、未載入業務、判定依據、資料來源、與上次差異。

### 3.4 腳本 `scripts/sector_md.py`

- `check [資料夾 ...]`：驗證格式與欄位（Skill 是否存在、primary 數量、上限 3 個、日期格式、資料夾名一致）；不帶資料夾就掃全部公司資料夾與 `History/`。
- `list [--skill sector-xxx]`：列出已判定的公司與產業（例：找出所有 `sector-reits` 公司做同業比較）。
- `missing`：列出還沒有 `sector.md` 的公司資料夾。
- 結束碼：全部通過 0、有錯誤 1。
- 腳本只讀 `sector.md`；合法 Skill 名稱取自 `.claude/skills/` 底下 `sector-*` 資料夾名（排除 `sector-router`），不解析各 `sector-*` 的 `SKILL.md` 內容。

## 4. 產業 Skill 清單（18 個）與判定關鍵字

> 關鍵字涵蓋 GICS、台灣證交所產業別、東證 33 業種、恒生行業分類；最終以 §2 的獲利結構為準。

- **`sector-healthcare`**：製藥、學名藥、生技、醫材、健保／管理式醫療、醫院與醫療設施、CRO、醫藥通路。
  關鍵字：醫藥品、Pharmaceuticals、Biotechnology、Health Care Equipment、Managed Health Care、Health Care Facilities、生技醫療業。
- **`sector-consumer-services`**：餐飲、零售（實體／電商）、飯店休閒、博彩、教育。
  關鍵字：小売業、Retailing、Restaurants、Hotels, Resorts & Cruise、Casinos、貿易百貨業、觀光餐旅業。
- **`sector-business-services`**：支付處理、資料與資訊服務、外包、人力派遣、顧問、廢棄物處理、環保服務、保有顧客型代理與轉售服務。
  關鍵字：サービス業、Data Processing、Transaction & Payment Processing、Environmental Services、其他業（服務）。
- **`sector-banks`**：商業銀行、金控的銀行子公司、信用卡、消費金融、證券（經紀）。
  關鍵字：銀行業、Banks、Diversified Financials、金融保險業（銀行）、その他金融業。
- **`sector-insurance`**：壽險、產險、再保、保險經紀、資產管理公司。
  關鍵字：保険業、Insurance、Asset Management、金融保險業（保險）。
- **`sector-software`**：企業軟體、SaaS、資安、網路平台、IT 系統整合中的軟體授權部分。
  關鍵字：Software、Internet Services、資訊服務業、情報・通信業（ソフト）。
- **`sector-hardware`**：電腦與伺服器、網通、儲存、電子零組件、被動元件、電源與電池模組、ODM／EMS、光學、連接器。
  關鍵字：Technology Hardware、Electronic Equipment、電腦及週邊設備業、電子零組件業、通信網路業、光電業、電気機器。
- **`sector-semiconductors`**：晶圓代工、IDM、IC 設計、記憶體、封測、半導體設備、矽晶圓與材料（含再生晶圓）。
  關鍵字：Semiconductors、Semiconductor Equipment、半導體業。
- **`sector-media`**：出版、廣播電視、有線電視、串流、電影娛樂、遊戲、廣告代理、音樂。
  關鍵字：Media & Entertainment、Interactive Media、文化創意業、數位雲端（內容）。
- **`sector-telecom`**：行動與固網電信、MVNO／通路轉售、電塔、海纜與 IDC（電信經營者）。
  關鍵字：Telecommunication Services、通信網路業（電信服務）、情報・通信業（通信）。
- **`sector-consumer-goods`**：食品、飲料、家用與個人護理、菸草、成衣鞋類與品牌、消費品代工（OEM／ODM）、食品原料代理通路。
  關鍵字：食料品、繊維製品、Food Products、Beverages、Household & Personal Products、Textiles & Apparel、食品工業、紡織纖維。
- **`sector-materials`**：化工、化肥、農藥、鋼鐵、有色金屬、紙漿、水泥、玻璃（建材）、塑化、發酵化工。
  關鍵字：化学、鉄鋼、非鉄金属、パルプ・紙、Chemicals、Metals & Mining、Paper、塑膠工業、化學工業、鋼鐵工業、水泥工業。
- **`sector-industrials`**：機械、電機設備、航太國防、營建工程、建材設備、運輸物流（航運、航空、鐵路、貨運）、綜合商社、工業用製品。
  關鍵字：機械、建設業、陸運業、海運業、空運業、卸売業（商社）、Capital Goods、Transportation、航運業、電機機械。
- **`sector-autos`**：整車、汽車零組件（OEM 與 AM 售後市場）、輪胎、車用玻璃、二輪與自行車零件。
  關鍵字：輸送用機器、Automobiles & Components、汽車工業、汽車零組件。
- **`sector-energy`**：上游探勘生產、中游管線、下游煉油、整合型石油、油服、煤炭。
  關鍵字：鉱業、石油・石炭製品、Energy、Oil, Gas & Consumable Fuels、油電燃氣業（油氣部分）。
- **`sector-utilities`**：電力（受管制／自由化）、核電、燃氣、水務、再生能源發電。
  關鍵字：電気・ガス業、Utilities、Independent Power Producers、油電燃氣業（電力部分）。
- **`sector-reits`**：J-REIT、港股 REIT、美股 REIT、台股 REIT、S-REIT。關鍵字：REIT、投資法人、產業信託、不動產投資信託。
- **`sector-real-estate`**：建商、不動產開發、包租代管、物業管理、不動產服務。
  關鍵字：不動産業、Real Estate Management & Development、建材營造業（建商）。

## 5. 共通框架（所有產業都要先過這一關）

> 產業 Skill 是「加碼檢查」，不取代本節。

### 5.1 投資基本原則

1. **做功課**：讀完整年報、看同業、翻歷年財報；研究期間就是冷靜期。
2. **找護城河**：高獲利會引來競爭、向平均回歸；只有有護城河的公司能長期維持超額報酬。
3. **留安全邊際**：只在價格明顯低於內在價值時買。
4. **長期持有**：降低交易成本與稅，讓複利工作。
5. **知道何時賣**：論點錯了、基本面惡化、價格遠超價值、有更好的標的時賣。

### 5.2 常見錯誤（寫結論前自我檢查）

- 想打全壘打（追高風險、小型投機股）；相信「這次不一樣」；愛上產品（好產品 ≠ 好投資）。
- 市場下跌時恐慌、想抓進出場時機；忽略評價；只看盈餘、不看現金流。

### 5.3 護城河檢查

- **先看獲利證據**：ROE、ROA、ROIC 長期高於同業與資金成本，FCF 能穩定轉成現金。沒有數字證據的護城河只是故事。
- **來源**：無形資產（品牌、專利、執照）、轉換成本、網路效應、成本優勢（規模、流程、地理、資源）。
- **持久度**：技術變遷、法規、新進者會不會填平它？**產業結構**：壞產業裡很難有好公司。
- **寫法**：支柱 6 寫「護城河：寬／窄／無」＋ 1 個數字證據 ＋ 最大威脅。

### 5.4 10 分鐘快篩（9 題；不及格要在利空寫原因）

1. 有完整營運歷史、看得懂的生意？
2. 曾經有過營業利益？
3. 營業現金流穩定為正？
4. ROE 持續 > 10%，且槓桿合理？
5. 盈餘成長穩定還是忽高忽低？
6. 資產負債表乾不乾淨（商譽、有息負債、表外負債）？
7. 有產生自由現金流（FCF）？
8. 「其他」項目（其他收入、其他資產、其他負債）佔比是否異常大？
9. 近幾年流通在外股數是否明顯增加（稀釋）？

> 金融業第 3、7 題改看 ROE 穩定度與資本適足；公用事業第 7 題改跟同業比（依各產業 Skill）。

### 5.5 財報警訊與會計陷阱（所有產業通用）

- **盈餘成長但營業現金流下滑**：最重要的警訊；OCF ÷ 淨利 連 3 年 < 80%。
- **年年都有「一次性」重組費用** → 視為經常性成本扣回。
- **連續併購者**：有機成長看不到；商譽與無形資產膨脹、併購會計調整頻繁。
- **財務長或會計師頻繁更換**、延遲公告財報、內控重大缺失。
- **應收帳款或存貨成長遠快於營收**（DSO、存貨天數連 2 期上升）。
- **「其他」科目異常膨脹**；**費用資本化**比例上升（開發成本、客戶取得成本、利息）。
- **退休金假設**調高美化盈餘；**一次性利得藏在營業利益**（處分、評價、補助、匯兌）。
- **非 GAAP／調整後指標**和 GAAP 差距逐年擴大；**營收提前認列**（期末塞貨、bill-and-hold、合約資產暴增）。

### 5.6 評價共通原則

- **倍數要配合產業並與歷史、同業比**：P/S、P/B、PE、PEG、殖利率、cash return ＝（FCF ＋ 淨利息費用）÷ EV。
- **內在價值**：DCF；景氣循環產業用循環中段（mid-cycle）盈餘。
- **安全邊際**（經驗值）：寬護城河 ≥ 20% 折價、窄 ≥ 30%、無 ≥ 40–50%。
- **景氣循環股 PE 陷阱**：高峰 PE 最低、谷底 PE 最高（或無意義）。

## 6. 輸出規格

### 6.1 `AnalysisResult.md`（StockAnalysis §3.5）

- 第 6 段小節 **「產業檢核（Sector Lens）」**，≤ 40 行，欄位依序：
  - **載入 Skill**：主／副 Skill ＋ 一句依據（詳細依據在 `sector.md`，寫「詳見 sector.md」）。
  - **產業 KPI**：每個載入的 Skill 挑 2–4 個最關鍵 KPI（全部合計 3–8 個），數字＋同業比較＋資料日期。
  - **附註檢查結果**：只寫有問題的項目與每股影響；全部沒問題寫「已檢查 N 項，無異常」。
  - **紅旗掃描**：命中（🔴）與需追蹤（⏸）；命中且重要性 ≥ 高 → 必進第 3 段速覽與第 5 段利空。
  - **10 分鐘快篩**：`x/9`，列不及格題目。
  - **產業評價**：至少 1 個產業 Skill 建議的評價方法結論（例：P/B 對 ROE、P/NAV、mid-cycle PE）。
  - **所以呢**：一句話。
- 多產業公司：各 Skill 的 KPI 分開列（標明屬於哪個部門），評價優先用 SOTP。
- 產業特有的利多與利空回寫第 3、5 段；產業 Skill 指定的 FCF 口徑或替代指標放第 4 段。

### 6.2 對話回覆（AGENTS.md 二、§7）

- 加一段「產業檢核」：載入哪些 Skill 與依據、3–8 個產業 KPI、命中的紅旗、產業評價結論，並說明 `sector.md` 已建立／更新／未建立（無資料夾）。
- 找不到數據時依 §1.1 寫明缺口與原因。

## 7. 維護

- **不在 Skill 裡寫個股**：個股的產業只在 `sector.md`、結論只在 `AnalysisResult.md`。
- **補充書籍或新知**：融入對應產業 Skill 的段落（護城河、KPI、附註、紅旗、評價、檢核清單），不按書的章節另開段落；
  再在該 Skill「參考來源」加一行「書名（作者，年份）｜補了哪些段落」。通用觀點融入本檔 §5，並在本檔「參考來源」加一行。
- **分析時學到的產業陷阱**：寫進該產業 Skill 末尾「經驗補充」，一條一行，格式 `- yyyy-MM-dd｜學到什麼`，寫成不看公司名也能懂的通則。
- **新增產業 Skill**：更新本檔 §4、`AGENTS.md` 二、§7、`README.md`、`index.md`；`scripts/sector_md.py` 不用改（自動讀資料夾名）。
- **`sector-*` 檔案結構**（18 個共用，讀完一個就會讀其他的）：
  - 開頭一行「用法」：由本 Skill 載入，先過 §5、輸出依 §6；必要時加一行「相關」。
  - §1～§7 固定：產業本質 → 護城河 → 必看 KPI（子產業分組用 `### 3.x`）→ 財報三表重點科目 → 附註必讀 → 紅旗 → 評價方法。
  - §8 起（號碼依各檔，不改號）：市場別注意（台灣 → 日本 → 中國／香港 → 美國）、對接 StockAnalysis、檢核清單；金融業另有「必備數據的寫法」。
  - 結尾：「參考來源」「經驗補充」（無編號）。本檔 §5、§6、§7 的通用規則不在各 `sector-*` 重抄。
- **兩份同步**：`.claude/skills/` 與 `.agents/skills/` 必須完全相同。改完跑 `python3 .claude/skills/collectStk/scripts/selfcheck.py --fix` 同步，再用 `diff -rq .claude/skills .agents/skills` 確認沒有輸出。

## 參考來源

> 書籍觀點只作參考，已融入上面各段，不按書的章節編排；新增書籍依 §7。

- 《股市真規則》（The Five Rules for Successful Stock Investing，Pat Dorsey，2004）｜§5 共通框架
