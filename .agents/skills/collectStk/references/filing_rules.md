# collectStk 參考：財報命名與下載驗證（§7.1、§7.2）

> **何時讀**：Phase 2 下載第一份財報之前。盤點指令與來源順序見 `../SKILL.md` §7.1、§7.3。

## §7.1 先盤點，再下載：命名

- 新檔一律用統一命名：

| 類型 | 命名 | 範例 |
| :--- | :--- | :--- |
| 年報 | `{TICKER}_AnnualReport_{FY}.{ext}` | `8433_AnnualReport_2025.pdf` |
| 季報 | `{TICKER}_Quarter_{FY}Q{N}.{ext}` | `8433_Quarter_2026Q2.pdf` |
| 半年報 | `{TICKER}_Quarter_{FY}H1.{ext}` | `00883_Quarter_2026H1.pdf` |
| 港股業績公告（完整報告未出時的速報） | 上列檔名加 `_Results` | `02633_Quarter_2027H1_Results.md` |
| J-REIT（6 個月一期） | `{TICKER}_AnnualReport_{YYYY}{Mon}`／`{TICKER}_Quarter_{YYYY}{Mon}`（決算短信） | `2971_AnnualReport_2026Jul` |
| 與既有同名但文件種類不同 | 日股 `_EDINET`、美股 `_EDGAR`、港股 `_HKEX`（同名檔是中文版時英文版加 `_EN`）、台股 `_MOPS`（各下載腳本自動處理） | `2971_AnnualReport_2026Jul_EDINET.pdf` |

- `{FY}` 是財報所屬年度／期間，不是申報日或下載日；檔名不加時間戳或表單代碼。3 月決算公司用會計年度結束年（2026 年 4～6 月 → `{TICKER}_Quarter_2027Q1`；2026/4–9 半期報 → `2027H1`）。
- 舊檔名不用改名，`inventory.py` 與各下載腳本（`edinet.py`、`edgar.py`、`hkexnews.py`、`mops.py`）都認得：
  - 通用：`{TICKER}_annual_{FY}`、`{TICKER}_quarter_{FY}Q{N}`、`{TICKER}_interim_{FY}`、`{TICKER}_QuarterlyReport_{FY}Q{N}`。
  - 台股：`{FY}_{TICKER}_{申報日}F04/FE4`（年報）、`{yyyyMM}_{TICKER}_AI1`（季報）。
  - 美股：`{TICKER}_10K_{期末日}`／`{TICKER}_10Q_{期末日}`／SEC 原檔名 `{ticker}-{YYYYMMDD}`。
  - 日股：`…有価証券報告書…{期末日}`、`…決算短信…`；決算短信英文版 `{TICKER}_FY{YYYY}_annual_results`、`{TICKER}_FY{YYYY}_Q{N}_results`（只有 `inventory.py` 認得）。

## §7.2 下載驗證（每份下載完立刻做）

| 檢查 | 不合格處置 |
| :--- | :--- |
| 檔案 < 10KB | 刪除，換來源 |
| 前 4 頁沒有公司名稱或代碼 | 刪除，換來源 |
| `(cid:` ≥ 50 次或佔比 ≥ 5%（與 `Convert2md` 同門檻） | 字型缺字無法修復 → 刪除，改抓英文版或換來源 |
| PDF 開頭不是 `%PDF`（封鎖頁 HTML） | 刪除，照 §3 換工具或來源 |
| 網路錯誤 | 照 §3.3 |

- PDF 階段用 `pdfinfo` 看頁數與 Producer；轉 md 後用下載 skill 的 `verify` 或 `check_md.py`（怎麼分見 §9）做名稱與 CID 檢查。日文 PDF 的好壞也用這兩步判斷，因為 `pdftotext` 常因缺 Adobe-Japan1 字型而失敗。
- **語言版本**：港股英文版優先，因為 `_c.pdf` 常有 `(cid:` 亂碼、英文版通常乾淨。台股由 mops skill 決定（中文優先、英文備援；TWSE 中文 PDF 2026-11 實測 0 個 `(cid:`）。日股 EDINET 的日文 PDF（Producer = EDINET）實測 0 個 `(cid:`，直接用。
- 保留原始副檔名（`.pdf`／`.html`），轉檔交給 Convert2md，不手動改成 `.md`。
