# edgar 經驗庫（執行前先讀；執行後依 SKILL.md §9 更新）

> **用途**：記錄 SEC EDGAR 的站點行為、公司特例、命名與轉檔經驗，讓下次直接套用。
> **格式**：一條一事實，`- [yyyy-mm] **key**：內容（證據）`；`[yyyy-mm]` 是最後一次用到或驗證的月份。
> **寫入**：一律用 `edgar.py lesson --section {sec|company|naming|convert} --key … --text …`（依序對應 A～D 節）；同 key 會改寫舊條目（合併不追加），並自動同步 `.claude`／`.agents` 兩份。
> **維護**：過時、沒在用（例：公司已移到 `History/`）、或已被腳本處理掉的條目直接刪除。A～D 四節標題必須保持原文，因為 `lesson` 靠標題找到要寫入的那一節。

## A. SEC／EDGAR 行為

- [2026-12] **User-Agent**：雲端與本機都能直連 www.sec.gov、data.sec.gov；SEC 接受通用 UA（`FinancialReport-edgar-skill/… (research; contact admin@example.com)`）。
  - 被擋時回 403，或內容含「Undeclared Automated Tool／Request Rate Threshold Exceeded」的 HTML 頁。
- [2026-12] **filing index**：`{accession}/index.json` 只有檔名沒有附件類型；要類型（EX-99.1、EX-13）讀 `{accession}-index.htm` 的表格。accession 打錯時回 HTTP 404（「Filing Not Available」頁），腳本報 `NOT_FOUND`。
- [2026-12] **6-K 與 XBRL**：外國發行人的 6-K 財報多半 `isXBRL=0`，不能靠 XBRL 旗標找季報；改用整份提交大小（submissions 的 `size`）當第一道篩選。
  - 門檻不可高於腳本預設的 400 KB：TM 半期報告書英譯本整份只有 529 KB（決算短信英譯 9～16 MB，月報與新聞稿約 20 KB）。

## B. 公司特例

- [2026-12] **TM（Toyota ADR）**：20-F 每年 6 月提交（FYE 3/31）；6-K 主文件只是封面，財報在附件。
  - 附件位置：Q1＝EX-99.1「FY20XX FIRST QUARTER FINANCIAL SUMMARY」、半年＝EX-99.2「FY20XX SEMI-ANNUAL FINANCIAL SUMMARY」（例 accession 0001193125-26-448368）。
  - 半期報告書英譯本（含附註，比決算短信詳細）約 11 月底另送一份 6-K 的 EX-99.1（例 0001193125-26-479077，2026-11-27 提交）；提交後腳本會改選這一份。
  - 命名：TM_Quarter_2027H1 與 edinet 的 7203_Quarter_2027H1 是同一期。
  - 日文詳細版由 edinet 抓到 7203Toyota/；要 SEC 英文版才用 --out 7203Toyota --ticker TM。
- [2026-12] **UHS 股數**：多類股（Class A/B/C/D），companyfacts 沒有 dei:EntityCommonStockSharesOutstanding → 流通股數看 10-Q/10-K 封面。
- [2026-12] **HEGIY（恒安國際 ADR）**：unsponsored OTC ADR，不在 SEC 代碼表 → 走港股 HKEX。

## C. 命名與會計年度

- [2026-11] **6-K 期末日挑法**：日本企業英譯決算短信把比較期（2025-09-30）與本期（2026-09-30）並列、次數一樣多，還有財測日（2027-03-31）→ 不可取「最常出現」的日期；腳本已取「足夠常出現的日期中最新且不晚於提交日者」；`list` 印出的期末日仍要核對。

## D. HTML 轉檔與驗證

- [2026-11] **html2md 體積**：轉完約為原檔 5～6%（UHS 10-Q iXBRL 5.8MB → 342KB）；明顯更小時要查是否漏表格。
