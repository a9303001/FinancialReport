---
name: Convert2md
description: 掃描 FinancialReport 內公司資料夾，用 MCP 工具 convert_pdf_to_markdown 將 PDF 轉 Markdown；加 `--html` 時另用 scripts/html2md.py 把 SEC EDGAR 的 HTML／iXBRL（edgar skill 下載的 .htm）轉 Markdown。檢查 CID 亂碼並刪除失敗檔案，產生報告。collectStk、collectState 與 edinet、hkexnews、edgar、mops 下載新檔後呼叫；輸入 REPO、SCRATCH、選填 SCOPE（公司資料夾）與 --html，產出同名 .md 與 Log/conversion_summary.md。
---

# Convert2md — PDF／HTML 轉 Markdown

- **目的**：把公司資料夾裡的 PDF（加 `--html` 時含 SEC 的 HTML）轉成同名 `.md`，轉壞的刪掉，最後寫報告。
- **何時用**：`collectStk`、`collectState`、各下載 skill（`edinet`、`hkexnews`、`edgar`、`mops`）下載新檔後呼叫。
- **輸入**：`<REPO>`、`<SCRATCH>`、選填 `<SCOPE>`、選填 `--html`。
- **產出**：同名 `.md`、`<REPO>/Log/conversion_summary.md`；成功轉檔的來源檔會被刪除。

## 名詞

- `<REPO>`：repo 根目錄絕對路徑（Windows 本機如 `D:\FinancialReport`；Claude Code 雲端如 `/home/user/FinancialReport`）。
- `<SCRATCH>`：暫存工作目錄絕對路徑。
- 公司資料夾：`<REPO>` 底下以公司命名的子資料夾（如 `<REPO>/UHS`）。
- `<SCOPE>`（選填）：只掃描這個資料夾，必須是 `<REPO>` 內既有資料夾的絕對路徑；不填 = 掃整個 `<REPO>`。
- 待轉換檔：同目錄下沒有同名非空 `.md` 的 PDF（加 `--html` 時含 `.htm`／`.html`）。
  - 只看有沒有同名 `.md`，不比新舊；來源重抓過就先刪舊 `.md` 再轉，否則新檔會被略過。
- `<SKILL>`：本 skill 資料夾 `<REPO>/.claude/skills/Convert2md`（Claude 與 Gemini 都用這個路徑）。
- 指令寫 `python3`；Windows 改用 `python`，因為 macOS 與部分 Linux 沒有 `python` 這個指令。

## 不可違反規則

1. PDF 必須用 MCP 工具 `convert_pdf_to_markdown`（來自 `pymupdf4llm-mcp`）轉；HTML（`.htm`／`.html`）必須用 `scripts/html2md.py` 轉。三支腳本都只用 Python 標準函式庫。
2. 所有路徑一律用絕對路徑。
3. `image_path` 固定填 `<SCRATCH>/pdf_images`，因為填公司資料夾會在資料夾裡留下大量圖片。
4. 刪檔只透過 `scripts/verify_and_report.py` 執行，每次一個明確路徑，指令裡不用萬用字元 `*`。
5. 只刪三種檔：① 成功轉換的來源 PDF／HTML ② CID 失敗的 `.md` ③ 暫存圖片。其他檔一律保留；轉換失敗時保留來源檔。
6. 單一檔案失敗 → 記錄後繼續下一個，不中止整批。
7. HTML 只在加 `--html` 時處理（目前只有 `edgar` skill 會加）；不加時只轉 PDF。

## 流程（共 5 步）

```
步驟 1  scan_pending.py      → 產生待轉換清單 convert_tasks.json
步驟 2  檢查工具             → convert_pdf_to_markdown 能不能用？
步驟 3  逐一轉檔             → PDF：每個呼叫一次 MCP 工具；HTML：跑一次 html2md.py --tasks
步驟 4  verify_and_report.py → 品質檢查 + 刪檔 + 產生報告
步驟 5  回報結果             → 把報告貼給使用者
```

## 步驟 1 — 產生待轉換清單

```bash
python3 <SKILL>/scripts/scan_pending.py <REPO> <SCRATCH> [<SCOPE>] [--html]
```

- 只想轉某個資料夾時必須加 `<SCOPE>`（例：`collectState` 填 `<REPO>/jp_state`、`collectStk` 填公司資料夾），因為不填會把 `History/`、`Prompt/` 等不相干資料夾的 PDF 也轉掉並刪除。
- `<SCOPE>` 不在 `<REPO>` 內或不存在時，腳本印 `[錯誤]` 並結束。
- 同名但副檔名不同的來源（例：`X.htm` 與 `X.pdf`）只列第一個，其餘印 `[同名略過]` 並保留來源，因為兩個都轉會互相覆寫同一個 `.md`，之後兩個來源都被刪；要轉就先改名。
- `--html`：一併列出 `.htm`／`.html`。`edgar` skill 印出 `CONVERT2MD_HTML=1` 時要加。
- 輸出 `<SCRATCH>/convert_tasks.json`（每筆有 `company`、`type`、`src`、`md`、`save_path`），並逐筆印出待轉換清單。其中 `save_path` 欄位是資料夾，步驟 3b 不用它。
- 略過的資料夾：`.git`、`.github`、`.claude`、`.agents`、`Log`、`node_modules`、`__pycache__`、`.venv`。
- 如果待轉換為 0，就跳過步驟 2、3，直接做步驟 4。
- 多個子代理人平行轉檔時，每家公司用自己的 `<SCRATCH>/c2m_{TICKER}/` 當 `<SCRATCH>`，因為共用同一份 `convert_tasks.json` 會處理到別家的任務 [2026-12]。

## 步驟 2 — 檢查工具

- 如果清單有 `type: pdf`，就確認 `convert_pdf_to_markdown` 可用；不可用就跳過 PDF 的步驟 3（HTML 照轉），並在報告寫上錯誤訊息。
- 如果清單只有 `type: html`，就不需要 MCP，直接做步驟 3a。

## 步驟 3 — 逐一轉檔

**3a. HTML**（清單有 `type: html` 才做）：一次轉完全部；單檔失敗會印 `FAIL` 並繼續，結束碼 1 代表有檔案失敗。

```bash
python3 <SKILL>/scripts/html2md.py --tasks <SCRATCH>/convert_tasks.json
```

**3b. PDF**：對清單中每個 `type: pdf` 呼叫一次 `convert_pdf_to_markdown`：

| 參數 | 值 |
| :--- | :--- |
| `file_path` | 清單的 `src` 欄位（PDF 絕對路徑） |
| `save_path` | 清單的 `md` 欄位（輸出 `.md` 的完整檔案路徑），不是清單的 `save_path` 欄位（資料夾） |
| `image_path` | `<SCRATCH>/pdf_images`（固定值） |

- `save_path` 必填，因為不填時工具會把整份 Markdown 回傳到對話裡，塞爆 context。工具說明寫 directory，但填資料夾會回 `[Errno 21] Is a directory`，所以要填檔案路徑 [2026-11]。
- 每次呼叫後確認輸出的 `.md` 檔名 = PDF 檔名換成 `.md`；不一致就改名成清單 `md` 欄位的名字。工具回傳錯誤時依不可違反規則 6 處理。

## 步驟 4 — 品質檢查、刪檔、報告

```bash
python3 <SKILL>/scripts/verify_and_report.py <SCRATCH>/convert_tasks.json
```

- 報告寫到 `<REPO>/Log/conversion_summary.md`（加不加 `<SCOPE>` 都寫這裡），同時印到畫面。
- 成功的 `.md` 會自動移除指向暫存 `pdf_images/` 的死圖連結；最後刪除 `<SCRATCH>/pdf_images/`。
- 文字過少：去掉空白與圖片連結後不到 200 字就判失敗，因為純掃描檔沒有文字層，刪了來源就沒有內容；要換文字版來源或另做 OCR。
- CID 亂碼：PDF 嵌入式字型（CIDFont）解不開時會產出 `(cid:123)` 這類字串。佔比 ≥ 5% 或出現 ≥ 50 次就判定失敗，不嘗試修補。

刪檔規則：

| 結果 | `.md` | 來源 PDF／HTML |
| :--- | :--- | :--- |
| ✅ 成功 | 保留 | 刪除 |
| ❌ CID 亂碼 | 刪除 | 保留 |
| ❌ 未產生／0 KB／文字不到 200 字 | 刪除 | 保留 |

## 步驟 5 — 回報

把 `verify_and_report.py` 印出的報告貼給使用者，說明掃描幾個 PDF（／HTML）、成功幾個、失敗幾個。如果是被其他 Skill（如 `collectStk`）呼叫，就把同樣內容回報給呼叫方，由它寫進自己的報告。

## 錯誤處理

步驟內已寫的情況（工具不存在、清單是空的、檔名不同、單檔失敗）照該步驟處理；其他情況：

| 狀況 | 處理 |
| :--- | :--- |
| 輸出 `.md` 是 0 KB | 交給 `verify_and_report.py` 處理 |
| 公司資料夾出現 `.png`／`.jpg` | `image_path` 填錯了：刪掉這些圖片，改填 `<SCRATCH>/pdf_images` |
| `.md` 內有 `pdf_images` 圖片連結 | `verify_and_report.py` 會自動移除（只處理成功的檔） |
| 150 頁以上回「timed out after 60s」 | 伺服器仍在背景寫檔：不重送，等 `.md` 出現且大小連續 30 秒不變，再直接做步驟 4（不重跑步驟 1，原因見下）[2026-12] |
| `html2md.py` 印 `FAIL` | 記錄錯誤訊息 → 繼續；如果是腳本 bug，修 `scripts/html2md.py`，再跑下一列的兩個 selftest |
| HTML 轉出的 `.md` 還有大量 `<div`／`ix:` 標籤 | `html2md.py` 沒處理到新的 HTML 寫法 → 修 `scripts/html2md.py`、在 `verify_and_report.py selftest` 補案例，再跑它和 `edgar.py selftest --offline`（兩者都含 html2md 案例） |
| 任一腳本有 bug | 修 `.claude/skills/Convert2md/scripts/` 下對應的檔 → `python3 <SKILL>/scripts/verify_and_report.py selftest`（預期 `selftest：OK`）→ `python3 .claude/scripts/docs_check.py sync` 同步到 `.agents/` |

- 逾時後不重跑 `scan_pending.py`、沿用原本的 `convert_tasks.json`，因為背景寫完的 `.md` 會讓 PDF 被判為已轉換、清單變空，步驟 4 就不會刪 PDF。
