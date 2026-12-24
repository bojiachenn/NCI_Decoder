# 審查發現（12 項）與規格不符（6 項）修正計畫

- 日期：2026-12-24，基準 `a7783a4`
- 狀態：**已完成**（2026-12-24，A1、A2、A3、B1），見 `test_reports/2026-12-24_final_acceptance_report.md`
- 規格依據：`test_reports/2026-12-24_nci20_table_check.md`
- 原則：Python 與網頁版一起改，兩邊文字相同；每項先寫會失敗的測試，再修正

## A. 審查發現的 12 項

### PR A1：不丟資料、不當掉（1 到 4）

| # | 位置 | 修正 | 測試 |
|---|---|---|---|
| 1 | `log_profiles._extract_hex`、`Decoder.decode_file`；`Web_ver/src/log/profiles.js`、`decodeLog.js` | hex 之後緊接著非空白字元（單一 hex 字元或 `ZZ`），或行內有 `len = N` 且和 byte 數不同時，視為壞行：印 `<< ERROR_UNKNOWN_DATA >>  <該行 hex 區段原文>`、原因與 `#end`，計入封包數。ST 的片段同樣處理 | 審查用的 4 行輸入，兩邊各一組 |
| 2 | `Decoder.decode_file`；`Web_ver/src/ui/logPage.js` 讀檔 | 依 BOM 選 UTF-16 或 UTF-8。沒有 BOM 的 UTF-16 不處理 | UTF-16 LE、BE、UTF-8 BOM 各一份 |
| 3 | `Decoder.load_config` | 以 `utf-8-sig` 讀取，失敗時改用系統編碼（相容舊的 ANSI 設定檔）；值不是字串或最外層不是物件時，印出訊息並用預設值 | 中文、BOM、cp950、`null`、陣列 |
| 4 | `Web_ver/src/log/detect.js` | 規則接受 `StNfcHal( 1234):`；取消只看前 400 萬字元的限制 | 兩種輸入；用 5 MB 真實 log 量偵測時間 |

注意：
- 第 1 項維持先前的決定：完整但不足 3 bytes 的 NXP 行仍然略過。
- 第 1 項風險最高。合法 log 若在 hex 後面加註文字（中間有空白），不能誤判。3 份真實 log 的輸出必須逐位元組相同。
- 第 2 項的網頁版還沒測過，動手前先確認現況。

### PR A2：網頁操作（5 到 7）

| # | 位置 | 修正 |
|---|---|---|
| 5 | `logPage.js:198` | 改用該檔案自己的 vendor：`VENDORS[r.vendor].docDir` |
| 6 | `main.js` 的 `route()`、`decodePage.js` | Decode 頁已開啟時，網址改變也要套用新的 vendor 與封包 |
| 7 | `referencePage.js` | 換文件時整頁也捲回頂端；搜尋結果改用 `go()`，重複點同一筆也會跳 |

驗證：在瀏覽器以寬、窄兩種寬度實際操作。

### PR A3：Python 與網頁版一致（8 到 12）

| # | 位置 | 修正 |
|---|---|---|
| 8 | `Decoder_Main.py` 找不到指令的分支、`Decoder.py` 兩處 `except KeyError` | 改用網頁版的文字（含 GID、OID、類型與 `#end`）；不再丟 `KeyError` |
| 9 | `Decoder.mode_2` | 不分大小寫移除 `0x`，並移除所有空白字元 |
| 10 | `forum20/nciCore.js` 的 LN_WT | 改用 BigInt 印出 |
| 11 | PB_AFI | 2.0 與 NXP、兩個版本都改成一個空格 |
| 12 | `Decoder.mode_2` | 進入選單 2 時呼叫一次 `reset_state()`；同一次選單 2 內的多個封包仍然互相影響（HDLL 需要） |

注意：
- 第 8 項會改變真實 ST log 的輸出：`sx6_000F_Lv3.log` 有 1,219 處錯誤文字會變，這是預期的。
- 第 8 項完成後，原本被跳過的「Python 丟例外」golden 案例可以納入比對。
- 第 11 項說明 golden 比對會忽略連續空格。改為逐字比對前，先統計還有多少處只差空格，再決定是否一起收緊。

## B. 與 NCI 2.0 規格不符的 6 項

### PR B1

| # | 位置 | 修正 | 規格 |
|---|---|---|---|
| S1 | NFCEE Power Supply（`NFCEE_DISCOVER_NTF`） | 2.0：`00` 改為 NFCC 不控制電源，`01` 改為 NFCC 控制電源。**NXP 待確認** | Table 117 |
| S2 | 2.0 的 `LB_FWI_ADC_FO`（`3C`） | ADC 欄位改回取 b2。2026-10 的修正（`cbefee5`）改成 b3 是錯的，NXP 現在的 b2 才正確 | Table 37 |
| S3 | `RF_PARAMETER_UPDATE_CMD` 參數 `03` | `Minimum TR3` 改為 `Minimum TR2` | Table 92 |
| S4 | NXP `tbl_cfg_para` | 補回 `03` POWER_STATE（目前印 RFU，但後面仍依 POWER_STATE 解析） | Table 138 |
| S5 | `tbl_status_codes`、`tbl_rf_tech`、`tbl_rf_if_exten`、`tbl_rst_trig`、`tbl_dest_type`、`tbl_d_spec_type`、Table 53 | 廠商專屬範圍由 `RFU` 改為 `For proprietary use` | 各表 |
| S6 | `tbl_nfcee_ntf_trig` 的 `04` | `TAPDU` 改為 `APDU`（錯字） | Table 88 |

注意：S5 的表由 NXP 繼承，NXP 會跟著改變，除非用 `drop` 排除。

## C. 每個 PR 的驗收

1. `python tools/accept.py`。預期會改變輸出的 PR，先逐條列出差異，確認只有預期的項目後，把比對基準改到新的 commit。
2. 3 份真實 log 前後比對：A1 必須完全相同；A3、B1 只能有列出的差異。
3. 更新 `Docs/` 的說明與範例，跑 `tools/doc_links.py`，重建網頁版。
4. A1、A3、B1 重新打包 exe，並用 `compare_exe.py` 比對。
5. 寫測試報告。commit 分開；push 另外徵求同意。

順序：A1 → A2 → A3 → B1，各自可以單獨還原。

## D. 需要決定

1. S1 的 NXP 文字：2.0 規格明確，但 NXP 現有文字（UICCx／eSE）可能來自 NXP 文件。建議 2.0 先改，NXP 等你確認 UM 後再改。
2. NXP 沒有定義的專屬值（例如狀態 `E0`）：建議一律顯示 `For proprietary use`，和規格一致；目前顯示 `RFU`。
3. 第 8 項的錯誤文字：建議採用網頁版的寫法。

## E. 不在範圍

- 控制封包分段（PBF=1）合併、ST 沒有起始段的接續行。
- 2.3 套件：`TR3`、`TAPDU` 也出現在 2.3，但還沒和 2.3 規格比對，先不改。
- NXP 專屬的表與暫存器：需要 NXP UM 才能驗證。
