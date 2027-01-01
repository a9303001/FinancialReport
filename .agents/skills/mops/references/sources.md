# mops 參考：台股財報來源知識庫

> **用途**：記錄 mops skill 的站點行為（§S1～§S3）與官網 IR 路徑（§S4），讓下次直接套用。流程與指令在 `../SKILL.md`；路徑成敗統計在 `../learned.json`（腳本自動維護）。
> **格式**：§S1、§S3 一站一條（做法 → 限制 → 備援），§S2 是清單檔名代碼對照表，§S4 一家公司一條；`[yyyy-mm]` = 最後一次用到或驗證的月份；沒在用的條目直接刪。維護規則見 `../SKILL.md` §7.3。

## §S1 官方來源（TWSE／MOPS）

**共通** [2027-01]：TWSE／MOPS 依來源 IP 封鎖。

- 台灣 IP 可直連。
- 雲端容器（Google Cloud 美國 IP）時擋時放：被擋就回 947 bytes「因為安全性考量…FOR SECURITY REASONS」頁，換 header／cookie／UA 無效；被擋比例每天不同：2026-12-24 約 25 次擋 4 次，2027-01-01 16 次擋 14 次。
- 雲端做法：腳本直連重試一次（`../SKILL.md` §1 步驟 3、6），仍被擋才走各條的 MCP 做法；不密集重試、不嘗試繞過封鎖。

- **TWSE 電子書清單** `doc.twse.com.tw/server-java/t57sb01?step=1&colorchg=1&co_id={代號}&year={民國年}&seamon=&mtype={A|F}&` [2027-01]
  - 參數：`mtype=A` 財報（`year` = 資料年度）、`mtype=F` 股東會資料（`year` = 開會年度，年報資料年度 = 開會年度 −1）。該年度還沒申報時只回「查無所需資料」。
  - **`mtype=A` 一律加 `check2858=Y`**：金控（2881 等）不帶時只回「公司代號／子公司」選單、沒有財報列（表單隱藏欄位就是它）；一般公司帶了結果不變（6279 實測）。`list_urls()` 已內建。
  - 做法（雲端）：`firecrawl_scrape`（`formats: ["html"]`、`proxy: "stealth"`、`maxAge: 0`、`onlyMainContent: false`）回 UTF-8 HTML，含說明欄。台灣 IP 直連的頁面是 Big5。
  - 限制：清單直連成功（腳本判成 `open_ip`）時，下載頁仍可能被擋（腳本會自動交還 MCP）。
- **TWSE 電子書下載頁** `…t57sb01?step=9&kind={A|F}&co_id={代號}&filename={檔名}&colorchg=1` [2026-12]
  - 做法（雲端）：`firecrawl_scrape`（stealth、html）取 `doc.twse.com.tw/pdf/{檔名去副檔名}_{yyyyMMdd_HHmmss}.pdf` 連結；連結帶時間戳，拿到就立刻抓 PDF。
- **TWSE 電子書 PDF** `doc.twse.com.tw/pdf/*.pdf` [2026-12]
  - 做法（先試）：`mops.py download --try-direct`；2026-12-24 雲端三份（1.6～14.8 MB）全部成功。
  - 做法（雲端直連被擋時）：Apify `call-actor`（`apify/web-fetch`、`formats: ["raw"]`）→ `get-dataset-items`（`fields: "raw,fetch.contentLengthBytes"`）→ 結果過大會自動存檔 → `mops.py ingest`。
  - 限制：actor 抓檔上限 120 秒、無逾時參數，成敗看 TWSE 當下回應速度（約 1.6 MB 需 6～95 秒）→ 逾時就重跑一次；step=9 連結數分鐘內可重用。
  - 無效路徑：`firecrawl_scrape`（`parsers: ["pdf"]`）與 Bright Data 直接解析 PDF（逾時）。
- **MOPS 新版** `mops.twse.com.tw/mops/#/web/t57sb01_q1`、**舊版** `mopsov.twse.com.tw` [2026-12]
  - 不使用：首頁連得上也只有 JS 外殼，查詢頁需 JS 表單，Firecrawl 只拿到空表單 → 財報檔一律走 TWSE 電子書；重訊走鉅亨（collectStk §5.1）。
- **MOPS 法說會簡報** `mopsov.twse.com.tw/nas/STR/{代號}{yyyyMMdd}M001.pdf` [2026-12]
  - 做法（先試）：`curl -sL -c cj -b cj -o <檔>.pdf`；台灣 IP 可直連，雲端時擋時放（同「共通」），所以檔頭不是 `%PDF`（307 + 947 bytes 封鎖頁）時重試一次。
  - 做法（重試仍被擋）：Apify `call-actor`（`apify/web-fetch`、`formats: ["markdown"]`）→ `get-dataset-items`（`fields: markdown`）取全文。
  - 連結可從 `poorstock.com/earningcall/{代號}` 取得；存成 `{代號}_Presentation_{yyyyMMdd}.md`。
- **TWSE OpenAPI** `openapi.twse.com.tw/v1/opendata/t187ap03_L`（上市公司基本資料）[2026-12]：雲端可直連 JSON，是 `mops.py lookup` 的資料來源，查代號也用它（代號、簡稱、英文簡稱、已發行普通股數（每股化用）、官網）。
- **TPEx OpenAPI** `tpex.org.tw/openapi/v1/mopsfin_t187ap03_O`（上櫃）、`mopsfin_t187ap03_R`（興櫃）[2026-12]：雲端可直連 JSON，用途同上；`DateOfListing` 可看出興櫃轉上櫃（2249：2026-10-22）。

## §S2 清單檔名規則（t57sb01）

| 檔名 | 意義 | mops 處理 |
| :--- | :--- | :--- |
| `{yyyy}0{季}_{代號}_AI1.pdf` | IFRS 合併財報（中文） | 季報首選；`{yyyy}04` = 年度財報（Q4） |
| `_AI3` / `_AI2` | 個體 / 個別財報（中文；無子公司的公司只有個體） | 沒有合併版時才選 |
| `_AIA` / `_AIC` / `_AIB` | 英文版 合併 / 個體 / 個別 | `--lang en` 或中文 CID 亂碼時用；通常晚中文 1~1.5 個月 |
| `{FY}_{代號}_{股東會日}F04.pdf` | 股東會年報（中文） | 年報首選；說明欄「股東會年報(尚未適用永續揭露準則)」 |
| `FE4` / `FE6` | 英文版股東會年報（FE6 見於 KY 公司 6781 的 2024 年度） | 英文偏好或中文缺件時用 |
| `F01` 開會通知、`F02` 議事手冊、`F05` 議事錄、`F13` 議案參考、`F17` 年報前十大股東關係表、`FE1`/`FE2` 英文版 | 非年報 | 一律忽略（說明欄含「前十大」也排除） |
| `股東會年報之永續專章`（代碼未知） | 100 億元以上公司 2027 年起另傳的永續資訊（櫃買中心 11501 宣導資料） | 說明欄含「永續專章」且代碼不是 F04／FE4／FE6 → 排除 |

## §S3 輔助來源（判斷「是否已公告」、PDF 抓不到時的替代）

- **鉅亨網關鍵字 API** [2026-12]：雲端可直連。確認「董事會通過第 N 季財報」重訊是否已出（collectStk §5.1）；董事會到 TWSE 上傳隔 1 天～1 週以上，董事會當天清單不會有新檔。
- **財報狗 e-report** `statementdog.com/analysis/{代號}/e-report` [2026-12]：只有 `firecrawl_scrape`（basic）穩定（`curl` 回 202 空頁）；可列出 `doc.twse.com.tw` 原始檔名，核對年度／季別。Exa 索引版本落後，不可用來判斷有無新財報。
- **MoneyDJ MOPS 轉載稿** [2026-12]：SSR，`curl` 可讀。財報 PDF 全部路徑都失敗時，「第N季綜合損益表，每股盈餘X元」轉載（JSON-LD `articleBody`）可暫代損益表；只能當速報，不可存成 `_Quarter_` 財報檔；報告列出待補檔名。

## §S4 官網 IR 路徑（`pdf.company_ir` 路徑；上架通常晚於 TWSE）

- 台產 2832：`www.tfmi.com.tw/investors-Financial`（不帶 `www` 會斷線）列出 `/Files/TFMI/各單位上傳/財務部/財務報告/{yyyy}年/{民國年}年第{N}季財務報告.pdf`，`curl` 可下載 [2026-12]。
- 胡連 6279 [2026-12]：`www.hulane.com.tw/financials`（季報）、`/conferences-and-meetings`（股東會年報），SSR，`curl` 可下載、0 CID。
  - PDF：`/admin/uploads/Investor/財務報告/{yyyy}/胡連{民國年}Q{N}合併財報電子書.pdf`、`/admin/uploads/Investor/股東會/{yyyy}/胡連-{FY}年報(中文版).pdf`。
- 新普 6121 [2026-12]：`simplo.com.tw/download.php?lang=tw&tb=2`（財報）／`tb=4`（法說）。
  - 下載鈕 `go_download('{base64}')` 解碼後 POST `include/download.php`（參數 `dl`），回傳頁含 `simplo.com.tw/archive/doc/download/{yyyy}Q{N}_新普合併財報.pdf`。
- 湧盛 2249：`young-shine.com.tw/financialreport.html`，PDF 在 `pdf/財務報表/{民國年}Q{N}*.pdf`；只上架半年報與年報 [2026-12]；雲端可直連，最舊到 FY2022 合併財報 `111Q4合併.pdf`（三大表是圖檔，要轉圖看，附註可抽文字）。
- AES-KY 6781：`advancedenergysolution.com.tw/download.php?lang=tw&tb=3&cid=-1`，下載為 JS `go_download`，不能直接 `curl`；上架晚 TWSE 數月 [2026-12]。
- 弘帆 8433：`http://www.bonfame.com/zh-tw/company.php?act=finance`（https 回 curl rc=35），PDF 在 `http://www.bonfame.com/zh-tw/data/finance/cover/{id}.pdf`，有加密但可轉檔 [2026-12]。
