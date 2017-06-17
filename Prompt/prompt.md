# 維護規則：兩張輪替表必須同步

- `Routines_collectStk.md` 的「每日輪替表」是唯一真實依據（Single Source of Truth）。
- `Routines_StockAnalysis.md` 的「每日輪替表」必須與它**完全一致**：同一組「執行日期 × COMPANY_FOLDER」、**相同順序**（同一日期有多間公司時，先後順序也要一樣）。
- 新增、刪除或調整任何一間公司時，兩個檔一起改；改完再跑 `Routines_Move2History.md` 讓根目錄資料夾與輪替表一致，並更新 `index.md` §4、§9。
