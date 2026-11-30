---
name: sector-router
description: 個股分析的「產業分流」Skill — 分析任何個股（StockAnalysis、hourAnalysis、對話中的個股分析）時第一個載入：依營收／營業利益結構判定公司所屬產業，再載入對應的 sector-* 產業 Skill（可多個），並套用 Pat Dorsey《股市真規則》（The Five Rules for Successful Stock Investing）的共通框架（五大規則、護城河、10 分鐘測試、財報造假警訊、七大錯誤、評價）。內含本 repo 追蹤公司 → 產業 Skill 對照清單。
---

# sector-router — 產業分流與共通框架

> **一句話**：先判斷「這是哪一種生意」，再用那個產業的眼鏡看財報。
> 不同產業的「好公司」長得完全不一樣：銀行看逾放與資本、軟體看遞延收入、公用事業看准許報酬率。
> 用錯眼鏡（例如拿 FCF Margin 去評銀行、拿低 PE 去買景氣循環股的高峰）是最常見的分析錯誤。
> **本檔也守零表格**：全文只用條列。

---

## 0. 什麼時候用

- **必用**：執行 `StockAnalysis`（Step 4 分析前）、`hourAnalysis.md` 臨時分析、對話中任何「分析某公司／個股」的請求（AGENTS.md 二、§7）。
- **選用**：`collectStk` 收集輿情時，可參考產業 Skill 的「KPI」與「紅旗」決定要搜哪些關鍵字。
- **不用**：ETF、REIT ETF（AGENTS.md 三、§1 已排除）、純總經題目（改用 `stateAnalysis`）。

---

## 1. 判定流程（每次分析都走一遍，約 5 分鐘）

1. **先查 §3 對照清單**：公司已在清單 → 直接載入列出的 Skill，跳到第 5 步。
2. **讀分部資訊**：年報「營運部門資訊（Segment information）」附註／有価証券報告書「セグメント情報（せぐめんとじょうほう）」／
   港股年報「分部資料」／10-K Note「Segment Reporting」。抓各部門的營收與營業利益佔比。
3. **主產業**：營業利益（或營收，營業利益不揭露時）佔比 ≥ 50% 的部門 → 主 Skill。
4. **副產業**：其他部門營業利益佔比 ≥ 20%，或「可能讓每股 EPS 變動 > 10%」的部門（例如大額投資部位、
   專屬融資子公司）→ 加載副 Skill。**最多載 3 個**，超過就只載前 3 大。
5. **特殊結構（直接套用，不必算佔比）**
   - **金控**（銀行＋壽險＋產險＋證券）→ `sector-banks` ＋ `sector-insurance`；壽險子公司獲利佔比高時以 insurance 為主。
   - **REIT／產業信託／投資法人** → `sector-reits`（並執行 StockAnalysis §3.4 配息品質）。
   - **不動產開發、建商、包租代管** → `sector-real-estate`；若同時持有大量出租物業，再加 `sector-reits` 的 NOI 段落。
   - **投資控股型**（大部分市值來自持股，如持有上市子公司）→ 主 Skill 依本業，另做 **SOTP（分部加總估值）**：
     上市持股市值 × (1 − 控股折價 20–40%) ＋ 本業估值 ＋ 淨現金。
   - **汽車廠的專屬融資（captive finance）** → `sector-autos` 為主，融資部門借用 `sector-banks` 的信用成本、
     殘值、資金成本三項 KPI。
   - **綜合商社／集團**（如丸紅）→ `sector-industrials`（商社段落），各資源部門再借 `sector-energy`／`sector-materials`。
6. **載入**：讀 `.claude/skills/<skill>/SKILL.md`（或 `.agents/skills/<skill>/SKILL.md`，內容相同）。
7. **寫回**：新公司判定完，把結果加進 §3 對照清單（一行），兩份 skills 資料夾同步改。

---

## 2. 產業 Skill 清單（18 個）與判定關鍵字

> 關鍵字涵蓋 GICS、台灣證交所產業別、東證 33 業種、港股恒生行業分類，用來快速對號入座。
> 括號內為《股市真規則》2004 年版對應章節；「延伸」表示書中沒有獨立章節，依本 repo 需求與一般產業知識補寫。

- **`sector-healthcare`**（第 14 章）：製藥、學名藥、生技、醫材、健保／管理式醫療、醫院與醫療設施、CRO、醫藥通路。
  關鍵字：醫藥品、Pharmaceuticals、Biotechnology、Health Care Equipment、Managed Health Care、Health Care Facilities、生技醫療業。
- **`sector-consumer-services`**（第 15 章）：餐飲、零售（實體／電商）、飯店休閒、博彩、教育。
  關鍵字：小売業、Retailing、Restaurants、Hotels, Resorts & Cruise、Casinos、貿易百貨業、觀光餐旅業。
- **`sector-business-services`**（第 16 章）：支付處理、資料與資訊服務、外包、人力派遣、顧問、廢棄物處理、環保服務。
  關鍵字：サービス業、情報・通信業（非電信者）、Data Processing、Transaction & Payment Processing、Environmental Services、其他業（服務）。
- **`sector-banks`**（第 17 章）：商業銀行、金控的銀行子公司、信用卡、消費金融、證券（經紀）。
  關鍵字：銀行業、Banks、Diversified Financials、金融保險業（銀行）、その他金融業。
- **`sector-insurance`**（第 18 章）：壽險、產險、再保、保險經紀、資產管理公司。
  關鍵字：保険業、Insurance、Asset Management、金融保險業（保險）、證券・商品先物取引業（資產管理部分）。
- **`sector-software`**（第 19 章）：企業軟體、SaaS、資安、遊戲以外的網路平台、IT 系統整合中的軟體授權部分。
  關鍵字：Software、Internet Services、資訊服務業、情報・通信業（ソフト）。
- **`sector-hardware`**（第 20 章）：電腦與伺服器、網通、儲存、電子零組件、被動元件、電源與電池模組、ODM／EMS、光學。
  關鍵字：Technology Hardware、Electronic Equipment、電腦及週邊設備業、電子零組件業、通信網路業、光電業、電気機器。
- **`sector-semiconductors`**（第 20 章延伸）：晶圓代工、IDM、IC 設計、記憶體、封測、半導體設備、矽晶圓與材料（含再生晶圓）。
  關鍵字：Semiconductors、Semiconductor Equipment、半導體業、電子零組件（矽晶圓）。
- **`sector-media`**（第 21 章）：出版、廣播電視、有線電視、串流、電影娛樂、遊戲、廣告代理、音樂。
  關鍵字：Media & Entertainment、Interactive Media、文化創意業、數位雲端（內容）。
- **`sector-telecom`**（第 22 章）：行動與固網電信、MVNO／通路轉售、電塔、海纜與 IDC（電信經營者）。
  關鍵字：Telecommunication Services、通信網路業（電信服務）、情報・通信業（通信）。
- **`sector-consumer-goods`**（第 23 章）：食品、飲料、家用與個人護理、菸草、成衣鞋類與品牌、代工（OEM／ODM）消費品、食品原料通路。
  關鍵字：食料品、繊維製品、Food Products、Beverages、Household & Personal Products、Textiles & Apparel、食品工業、紡織纖維。
- **`sector-materials`**（第 24 章「基礎原物料」）：化工、化肥、農藥、鋼鐵、有色金屬、紙漿、水泥、玻璃（建材）、塑化。
  關鍵字：化学、鉄鋼、非鉄金属、パルプ・紙、Chemicals、Metals & Mining、Paper、塑膠工業、化學工業、鋼鐵工業、水泥工業。
- **`sector-industrials`**（第 24 章「工業」）：機械、電機設備、航太國防、營建工程、建材設備、運輸物流（航運、航空、鐵路、貨運）、
  綜合商社、工業用製品。關鍵字：機械、建設業、陸運業、海運業、空運業、卸売業（商社）、Capital Goods、Transportation、航運業、電機機械。
- **`sector-autos`**（延伸，套用第 3、24 章框架）：整車、汽車零組件（OEM 與 AM 售後市場）、輪胎、車用玻璃、二輪與自行車零件。
  關鍵字：輸送用機器、Automobiles & Components、汽車工業、汽車零組件。
- **`sector-energy`**（第 25 章）：上游探勘生產、中游管線、下游煉油、整合型石油、油服、煤炭。
  關鍵字：鉱業、石油・石炭製品、Energy、Oil, Gas & Consumable Fuels、油電燃氣業（油氣部分）。
- **`sector-utilities`**（第 26 章）：電力（受管制／自由化）、核電、燃氣、水務、再生能源發電。
  關鍵字：電気・ガス業、Utilities、Independent Power Producers、油電燃氣業（電力部分）。
- **`sector-reits`**（延伸）：J-REIT、港股 REIT、美股 REIT、台股 REIT、S-REIT。關鍵字：REIT、投資法人、產業信託、不動產投資信託。
- **`sector-real-estate`**（延伸）：建商、不動產開發、包租代管、物業管理、不動產服務。
  關鍵字：不動産業、Real Estate Management & Development、建材營造業（建商）。

---

## 3. 本 repo 追蹤公司 → 產業 Skill 對照

> 格式：`資料夾`：主 Skill（＋副 Skill）—— 判定依據一句話。新增公司時照格式加一行；搬進 `History/` 的公司保留在下方「封存」區。
> 判定依據以最近一次 `AnalysisResult.md` 的支柱 1（賺什麼錢）為準；營收結構大幅改變時要重新判定。

**現役（根目錄）**

- `00883中國海洋石油`：sector-energy —— 上游油氣探勘生產為主。
- `00941中國移動`：sector-telecom —— 行動、固網寬頻與政企雲。
- `01044恒安國際`：sector-consumer-goods —— 紙巾、衛生巾、紙尿褲等家用個人護理品。
- `01426春泉Reit`：sector-reits —— 港股產業信託，持有中國辦公樓等物業。
- `01816中廣核電力`：sector-utilities —— 核電為主的發電商。
- `02318中國平安`：sector-insurance ＋ sector-banks（＋ sector-real-estate 的不動產曝險段落）—— 壽險為主，合併平安銀行。
- `02633雅各臣科研製藥`：sector-healthcare —— 學名藥與保健品（含香港藥品通路）。
- `03606福耀玻璃`：sector-autos —— 汽車玻璃（OEM 為主）。
- `1264德麥`：sector-consumer-goods —— 烘焙原物料代理與自製，B2B 食品原料通路。
- `1521大億`：sector-autos —— 車燈，OEM 代工為主。
- `2245詠勝昌`：sector-autos —— 美國售後維修（AM）汽車零件。
- `2249湧盛`：sector-autos —— 汽車冷氣壓縮機，售後維修（AM）市場為主。
- `2832台產`：sector-insurance —— 產險。
- `2881富邦金`：sector-insurance ＋ sector-banks —— 金控，富邦人壽獲利佔比高，另有台北富邦銀行。
- `2971ES-CON日本REIT`：sector-reits —— J-REIT（商業設施、底地等）。
- `2989東海道REIT`：sector-reits —— J-REIT（東海道沿線物業）。
- `3445RS`：sector-semiconductors —— 再生晶圓與矽晶圓（含中國子公司持股）。
- `3451東誠REIT`：sector-reits —— J-REIT（東京圈中小型舊樓翻新）。
- `3455醫療保健投資法人`：sector-reits（＋ sector-healthcare 的照護營運商段落）—— 醫療照護設施 J-REIT。
- `3492MIRARTH`：sector-reits —— J-REIT（住宅、辦公、商業、飯店綜合型）。
- `4417金洲`：sector-industrials（＋ sector-materials）—— 漁網、養殖網箱等工業用纖維製品。
- `4979OAT`：sector-materials —— 農藥與肥料・biostimulant（農業化學）。
- `6121新普`：sector-hardware —— 筆電電池模組，另持有 AES-KY（做 SOTP）。
- `6279胡連`：sector-autos（＋ sector-hardware）—— 車用連接器與端子。
- `7203Toyota`：sector-autos（＋ sector-banks 的專屬融資三項 KPI）—— 整車，含金融服務部門。
- `8433弘帆`：sector-consumer-goods —— 飾品配件與小家電代工，另有租金收入。
- `87001匯賢Reit`：sector-reits —— 港股產業信託，持有北京東方廣場等中國物業。
- `9435光通訊`：sector-telecom ＋ sector-business-services —— 通訊轉售與保險代理等「保有顧客」型經常性收入，另有大額投資持股（做 SOTP）。
- `AES-KY`：sector-hardware —— 伺服器備援電池（BBU）與儲能模組。
- `CF`：sector-materials —— 氮肥（氨、尿素、UAN）。
- `EVTC`：sector-business-services（＋ sector-software）—— 拉美支付處理與金融軟體。
- `UHS`：sector-healthcare —— 美國急性照護醫院與行為健康醫院。

**封存（`History/`）**

- `00386中石化`、`00857中石油`、`PBR巴西石油`：sector-energy。
- `00546阜豐`：sector-materials —— 味精、黃原膠（發酵化工）。
- `00598中國外運`：sector-industrials —— 物流與貨代。
- `01378中國宏橋`：sector-materials —— 鋁。
- `01571信邦控股`、`5306桂盟`、`6605帝寶`、`6902Denso`、`7276小糸製作所`、`7736虎山`、`8117中央自動車工業`：sector-autos。
- `01866中國心連心化肥`：sector-materials —— 氮肥。
- `02232晶苑國際`：sector-consumer-goods —— 成衣代工。
- `1301極洋`、`1333Umios`、`INGR宜瑞安`：sector-consumer-goods —— 水產食品／食品原料。
- `1787Nakabohtec`：sector-industrials —— 防蝕工程。
- `1878大東建托`：sector-real-estate —— 出租住宅建設與包租代管。
- `4507鹽野義製藥`：sector-healthcare —— 新藥研發。
- `6361荏原製作所`：sector-industrials（＋ sector-semiconductors）—— 泵浦與半導體 CMP 設備。
- `6458新晃工業`：sector-industrials —— 空調設備。
- `6951青新`：sector-business-services —— 醫療與事業廢棄物清運（hard-asset-based 服務）。
- `8002丸紅`：sector-industrials（商社段落＋ sector-energy／sector-materials）。
- `8435鉅邁`：待判定 —— 首次重新分析時依支柱 1 判定後寫回。
- `9022JR東海`：sector-industrials —— 鐵路運輸。
- `9503關西電力`：sector-utilities —— 電力（含核電）。
- `TLK印尼電信`：sector-telecom。

---

## 4. Dorsey 共通框架（所有產業都要先過這一關）

> 出處：《股市真規則》第 1–12 章。產業 Skill 是「加碼檢查」，不取代本節。

### 4.1 五大規則（第 1 章）

1. **做功課（Do your homework）**：讀完整年報、看同業、翻歷年財報；研究期間就是冷靜期。
2. **找護城河（Find economic moats）**：高獲利會引來競爭、向平均回歸；只有有護城河的公司能長期維持超額報酬。
3. **留安全邊際（Have a margin of safety）**：只在價格明顯低於內在價值時買。
4. **長期持有（Hold for the long haul）**：降低交易成本與稅，讓複利工作。
5. **知道何時賣（Know when to sell）**：論點錯了、基本面惡化、價格遠超價值、有更好的標的時賣。

### 4.2 七大錯誤（第 2 章，寫結論前自我檢查）

- 想打全壘打（追高風險、小型投機股）。
- 相信「這次不一樣」。
- 愛上產品（好產品 ≠ 好投資）。
- 市場下跌時恐慌。
- 想抓進出場時機。
- 忽略評價。
- 只看盈餘（Relying on earnings for the whole story）→ 一定要看現金流。

### 4.3 護城河檢查（第 3 章）

- **先看獲利證據**：ROE、ROA、ROIC 長期高於同業與資金成本，FCF 能穩定轉成現金。沒有數字證據的護城河只是故事。
- **護城河來源（第 3 章「Building an Economic Moat」）**：真實的產品差異化、品牌帶來的認知差異化、成本優勢（規模、流程、地理）、
  鎖住客戶（轉換成本）、擋住對手（專利、執照、法規、網路效應）。
  Dorsey 2008 年《The Little Book That Builds Wealth》再歸納為四類：無形資產、轉換成本、網路效應、成本優勢。
- **持久度**：護城河能撐幾年？技術變遷、法規、新進者會不會填平它？
- **產業結構**：產業整體是否有利潤（集中度、議價力、替代品）；壞產業裡很難有好公司。
- **寫法**：在支柱 6 寫「護城河：寬／窄／無」＋ 1 個數字證據 ＋ 最大威脅。

### 4.4 10 分鐘測試（第 12 章，9 題快篩；任一題不及格要在利空寫原因）

1. 公司是否通過最低品質門檻（有完整營運歷史、看得懂的生意）？
2. 公司是否曾經有過營業利益？
3. 營業現金流是否穩定為正？
4. ROE 是否持續 > 10%，且槓桿合理？
5. 盈餘成長是穩定還是忽高忽低？
6. 資產負債表乾不乾淨（商譽、有息負債、表外負債）？
7. 是否產生自由現金流（FCF）？
8. 「其他」項目有多少（其他收入、其他資產、其他負債佔比異常大）？
9. 近幾年流通在外股數是否明顯增加（稀釋）？

### 4.5 財報造假與會計陷阱警訊（第 8 章「Avoiding Financial Fakery」重點，所有產業通用）

- **盈餘成長但營業現金流下滑**：最重要的警訊；用 OCF ÷ 淨利 連 3 年 < 80% 判定。
- **年年都有「一次性」重組費用**：一次性變常態 → 視為經常性成本扣回。
- **連續併購者**：靠併購堆營收，有機成長看不到；商譽與無形資產膨脹、併購會計調整頻繁。
- **財務長或會計師頻繁更換**、延遲公告財報、內控重大缺失。
- **應收帳款或存貨成長遠快於營收**（DSO、存貨天數連 2 期上升）。
- **「其他」科目異常膨脹**：其他收入、其他流動資產、其他負債佔比突然變大。
- **把費用資本化**：開發成本、客戶取得成本、利息資本化比例上升。
- **退休金假設**：折現率、預期報酬率調高來美化盈餘。
- **一次性利得藏在營業利益**：處分利益、評價利益、補助款、匯兌利益。
- **非 GAAP／調整後指標**和 GAAP 差距逐年擴大。
- **營收認列提前**：期末塞貨、bill-and-hold、合約資產暴增。

### 4.6 評價共通原則（第 9–10 章）

- **倍數要跟歷史與同業比，也要配合產業**：P/S（虧損或低毛利公司）、P/B（金融、景氣循環谷底）、PE、PEG、
  殖利率（yield）、cash return ＝（FCF ＋ 淨利息費用）÷ 企業價值（EV）。
- **內在價值**：DCF（現金流折現）；景氣循環產業用「循環中段（mid-cycle）」盈餘，不用高峰或谷底盈餘。
- **安全邊際**：寬護城河 ≥ 20% 折價、窄護城河 ≥ 30%、無護城河 ≥ 40–50% 才算便宜（經驗值，視確定性調整）。
- **景氣循環股的 PE 陷阱**：高峰時 PE 最低、谷底時 PE 最高（或無意義）；買點通常在 PE 看起來很貴的時候。

---

## 5. 輸出規格（載入產業 Skill 後一定要交出的東西）

### 5.1 寫進 `AnalysisResult.md`（StockAnalysis §3.5）

- 第 6 段新增小節 **「產業檢核（Sector Lens）」**，≤ 40 行，欄位依序：
  - **載入 Skill**：主／副 Skill 名稱與判定依據（一行）。
  - **產業 KPI**：產業 Skill 的「必看 KPI」中挑 3–6 個最關鍵的，每個寫數字＋同業比較＋資料日期（序列式或比較式，零表格）。
  - **附註檢查結果**：產業 Skill「附註必讀」逐項掃過，寫「有問題」的項目與每股影響；全部沒問題就寫一行「已檢查 N 項，無異常」。
  - **紅旗掃描**：命中的紅旗（🔴）與未命中但需追蹤的（⏸）；命中且重要性 ≥ 高 → 必進第 3 段速覽與第 5 段利空。
  - **10 分鐘測試**：9 題通過數 `x/9`，不及格題目列出。
  - **產業評價**：用產業 Skill 建議的評價方法給出 1 個數字結論（例：P/B 對 ROE、P/NAV、mid-cycle PE）。
  - **所以呢**：一句話。
- 產業特有的利多與利空要回寫到第 3、5 段，不能只停留在第 6 段。
- 產業 Skill 指定「FCF 口徑調整」或「必備數據改看什麼」時，照該 Skill 的寫法放進第 4 段（例：銀行 FCF 寫不適用、
  公用事業 FCF 跟同業比）。

### 5.2 對話回覆（AGENTS.md 二、§7）

- 在個股分析回覆中加一段「產業檢核」：載入哪些 Skill、3–6 個產業 KPI、命中的紅旗、產業評價結論。
- 找不到數據時照 AGENTS.md 一、§4 寫明缺口與原因，**不可用訓練記憶補數字**。

---

## 6. 維護

- 新增公司、公司轉型或營收結構改變 → 更新 §3。
- 產業 Skill 內容有誤或分析時學到新的產業陷阱 → 直接改該 Skill，在該 Skill 末尾「經驗補充」加一行（日期＋公司＋學到什麼）。
- **兩份同步**：`.claude/skills/` 與 `.agents/skills/` 內容必須完全相同；改完用 `diff -r` 確認。
- 新增產業 Skill → 同步更新本檔 §2、`AGENTS.md` 二、§7、`StockAnalysis` §3.5、`README.md` 與 `index.md` 的 Skill 清單。
