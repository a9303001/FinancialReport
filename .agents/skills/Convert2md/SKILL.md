---
name: Convert2md
description: 掃描 FinancialReport 內公司資料夾，用 MCP 工具 convert_pdf_to_markdown 將 PDF 轉 Markdown；加 `--html` 時另用 scripts/html2md.py 把 SEC EDGAR 的 HTML／iXBRL（edgar skill 下載的 .htm）轉 Markdown。檢查 CID 亂碼並刪除失敗檔案，產生報告。
---

# Convert2md — PDF／HTML 轉 Markdown

把公司資料夾裡的 PDF 用 MCP 工具轉成 `.md`（加 `--html` 時，HTML 用 `scripts/html2md.py` 轉），轉壞的刪掉，最後寫報告。

## 規則

1. PDF 轉檔**只能**用 MCP 工具 `convert_pdf_to_markdown`；HTML（`.htm`/`.html`）**只能**用 `scripts/html2md.py`（SEC iXBRL 實測 2026-11）。三支腳本都只用 Python 標準函式庫
2. 所有路徑一律用**絕對路徑**
3. `image_path` 填 `<SCRATCH>/pdf_images`，**不可**填公司資料夾
4. 刪檔只透過 `scripts/verify_and_report.py` 執行，**禁止**用萬用字元 `*`
5. 單一檔案失敗 → 記錄後**繼續下一個**，不可中止
6. 只能刪：①成功轉換的來源 PDF／HTML ②CID 失敗的 `.md` ③暫存圖片。**其他不可刪**
7. HTML 只在加 `--html` 時才處理（目前只有 `edgar` skill 會加）；不加就和以前一樣只轉 PDF

## 名詞

- `<REPO>`：儲存庫根目錄絕對路徑（Windows 本機如 `D:\FinancialReport`；Claude Code 雲端如 `/home/user/FinancialReport`）
- `<SCRATCH>`：暫存工作目錄絕對路徑
- 公司資料夾：`<REPO>` 底下以公司名命名的子資料夾（如 `<REPO>/UHS`）
- `<SCOPE>`（選填）：只掃描這個資料夾（`<REPO>` 內的絕對路徑）。不填 = 掃整個 `<REPO>`（預設行為）
- 待轉換檔：同目錄下沒有同名非空 `.md` 的 PDF（加 `--html` 時含 `.htm`/`.html`）
- `<SKILL>`：本 skill 資料夾（Claude `<REPO>/.claude/skills/Convert2md`；Gemini `<REPO>/.agents/skills/Convert2md`，內容相同）

## 流程（共 5 步）

```
步驟 1  scan_pending.py      → 產生待轉換清單 convert_tasks.json
步驟 2  檢查工具   → convert_pdf_to_markdown 能不能用？
步驟 3  逐一轉檔   → PDF：每個呼叫一次 MCP 工具；HTML：跑一次 html2md.py --tasks
步驟 4  verify_and_report.py → 品質檢查 + 刪檔 + 產生報告
步驟 5  回報結果   → 把報告貼給使用者
```

---

## 步驟 1 — 產生待轉換清單

```bash
python <SKILL>/scripts/scan_pending.py <REPO> <SCRATCH> [<SCOPE>] [--html]
```

- 只想轉某個資料夾時**一定要加 `<SCOPE>`**（例：`collectState` 加 `<REPO>/jp_state`、collectStk 加公司資料夾），否則會把 `History/`、`Prompt/` 等不相干資料夾的 PDF 也轉掉並刪除。
- `--html`：一併列出 `.htm`/`.html`（`edgar` skill 印出 `CONVERT2MD_HTML=1` 時要加）。
- 輸出 `<SCRATCH>/convert_tasks.json`（每筆：`company`、`type`、`src`、`md`、`save_path`）並逐筆印出待轉換清單；略過 `.git`、`.github`、`.claude`、`.agents`、`Log` 等資料夾。

**待轉換為 0** → 跳過步驟 2、3，直接做步驟 4。

---

## 步驟 2 — 檢查工具

清單有 `type: pdf` 時：確認 MCP 工具 `convert_pdf_to_markdown`（來自 `pymupdf4llm-mcp`）可用。不可用 → PDF 跳過步驟 3（HTML 照轉），報告加註錯誤訊息。
清單只有 `type: html` → 不需要 MCP。

---

## 步驟 3 — 逐一轉檔

**3a. HTML**（清單有 `type: html` 才做）：一次轉完全部，單檔失敗會印 `FAIL` 並繼續：

```bash
python <SKILL>/scripts/html2md.py --tasks <SCRATCH>/convert_tasks.json
```

**3b. PDF**：對清單中每個 `type: pdf` 呼叫 `convert_pdf_to_markdown`，參數：

| 參數 | 值 |
|------|-----|
| `file_path` | 清單的 `src` 欄位（PDF 絕對路徑） |
| `save_path` | 清單的 `md` 欄位（**輸出 `.md` 的完整檔案絕對路徑**）。⚠️ 工具說明寫「directory」但實測（2026-09、2026-11）填資料夾會回 `[Errno 21] Is a directory`，必須填檔案路徑 |
| `image_path` | `<SCRATCH>/pdf_images`（固定值） |

**`save_path` 必填**，否則工具會把整份 Markdown 吐回 context，塞爆對話。

呼叫後：
1. 確認輸出的 `.md` 檔名 = PDF 檔名換成 `.md`。不一致就改名。
2. 工具回傳錯誤 → 記下錯誤，**繼續下一個**。

---

## 步驟 4 — 品質檢查 + 刪檔 + 報告

```bash
python <SKILL>/scripts/verify_and_report.py <SCRATCH>/convert_tasks.json
```

報告寫到 `<REPO>/Log/conversion_summary.md`（加不加 `<SCOPE>` 都寫這裡）並印到畫面。成功的 `.md` 會自動移除指向暫存 `pdf_images/` 的死圖連結。

### 刪檔規則

| 結果 | `.md` | 來源 PDF／HTML |
|------|-------|-----|
| ✅ 成功 | 保留 | 刪除 |
| ❌ CID 亂碼 | 刪除 | **保留** |
| ❌ 未產生/0KB | 刪除 | **保留** |

> **轉換失敗時絕不刪來源檔。**

### CID 亂碼

PDF 嵌入式字型（CIDFont）解不開，產出 `(cid:123)` 亂碼。判定失敗門檻：佔比 ≥ 5% 或出現 ≥ 50 次。不要嘗試修補。

---

## 步驟 5 — 回報

把 `verify_and_report.py` 印出的報告貼給使用者，說明：掃描幾個 PDF（／HTML）、成功幾個、失敗幾個。

---

## 錯誤處理

| 狀況 | 處理 |
|------|------|
| 某 PDF 工具回傳錯誤 | 記錄 → 繼續下一個 |
| 輸出 `.md` 檔名不同 | 改名成清單 `md` 欄位的名字 |
| 輸出 `.md` 是 0 KB | `verify_and_report.py` 會處理 |
| 工具不存在 | 跳過步驟 3，直接步驟 4，報告加錯誤訊息 |
| 待轉換清單空 | 跳過步驟 2、3，直接步驟 4 |
| 公司資料夾出現 `.png/.jpg` | `image_path` 填錯了，刪圖片，改填 `<SCRATCH>/pdf_images` |
| `.md` 內有 pdf_images 圖片連結 | `verify_and_report.py` 會自動移除（成功的檔才處理） |
| 150 頁以上回「timed out after 60s」 | 伺服器仍在背景寫檔：不要重送，等 `.md` 出現且大小不再變動再做步驟 4。**不要重跑 `scan_pending.py`**（背景寫完的 `.md` 會讓 PDF 被判為已轉換、pending 變空，步驟 4 就不刪 PDF）；沿用原本的 `convert_tasks.json` [2026-12] |
| 多個子代理人平行轉檔 | 每家用自己的 `<SCRATCH>/c2m_{TICKER}/`，不可共用同一份 `convert_tasks.json`（會處理到別家任務）[2026-12] |
| html2md 印 `FAIL` | 記錄錯誤訊息 → 繼續；若是腳本 bug，修 `scripts/html2md.py`，`edgar.py selftest --offline` 有 html2md 測試案例 |
| HTML 轉出的 `.md` 還有大量 `<div`／`ix:` 標籤 | html2md 沒處理到的新 HTML 寫法 → 修 `scripts/html2md.py` 並在 `edgar.py selftest` 補案例 |
| 任一腳本有 bug | 修 `scripts/` 下對應檔；`.claude/skills/Convert2md/` 是唯一編輯來源，改完跑 `python .claude/skills/collectStk/scripts/selfcheck.py --fix` 同步 `.agents` 並編譯檢查 |
