# A1 損毀的 log 行、檔案編碼、自動偵測：測試報告（2026-12-24）

依 `plans/2026-12-24_interrogate_fix_plan.md` 的批次 A1，Python 與網頁版同步修正。

## 1. 修改內容

| # | 原本 | 現在 |
|---|---|---|
| 1 | log 行被蓋掉或截斷時，用剩下的 hex 硬解，或整行默默消失 | 印出該行原文與原因，不解碼，並計入封包數。NXP 印 `ERROR_UNKNOWN_DATA`，ST 整個封包印一行 `[DAMAGED: ...]` |
| 2 | UTF-16 log（PowerShell 5.1 的 `adb logcat > x.log`）讀不出封包 | 依 BOM 判斷 UTF-16 LE/BE 與 UTF-8 |
| 3 | `config.json` 含中文、BOM、`null` 或最外層是陣列時 exe 閃退 | 可讀 UTF-8、UTF-16 與 ANSI；型別不對的值忽略，最外層不是物件時印訊息並改用預設值 |
| 4 | 網頁版認不出 `StNfcHal( 1234):` 格式，且只看檔案前 4 MB | 都能偵測 |

網頁 Log 頁另外把 DAMAGED 算進錯誤數，「只看錯誤」時也會顯示；沒有訊息類型的封包標示為「無法辨識」。

判斷損毀的完整規則在 `Docs/README.md`。

## 2. 驗證

| 項目 | 結果 |
|---|---|
| `tools/accept.py` | 全部通過；新舊 Python 2,104,988 個封包 0 差異 |
| 38 份真實 log，新舊 Python 比對 | 37 份輸出相同；`nfc_logcat.txt` 有 83 個封包改印 DAMAGED，總封包數不變（3,380） |
| 網頁版與 Python，3 份真實 log | 兩份 ST log 0 差異（未知指令的錯誤文字除外，屬於 A3）；NXP log 只有非 UTF-8 位元組的既有差異 |
| exe，9 種 log 與設定檔 | 新 exe 全部正確；舊 exe 在其中 4 種設定檔直接結束（exit 1） |
| `tools/compare_exe.py` | 10 種情境中 8 種相同。另外 2 種不同是預期的：`nxp_sample.log` 有一行寫 `len = 6` 但只有 3 bytes，錯誤文字改為指出缺少的 byte；資料夾情境還多了新的損毀樣本 |
| 速度（真實 ST log） | 1.71 → 1.67 秒，在量測誤差內 |
| 瀏覽器 | UTF-16 檔、ST time 格式與「只看錯誤」都正常，沒有 console 錯誤 |

exe：`dist/NCI_Decoder_v2.0_1211.exe`，4,781,127 bytes，SHA-256 `74db1a489a38e1c3bd988a503bc6c3b22fce08dd92908c770a02bcf6f7eb21f6`。前一版備份為 `NCI_Decoder_v2.0_1211_backup_20261224b.exe`。

## 3. 限制

- hex 已湊滿宣告長度、但後面直接黏著其他文字時，也判為損毀。`nfc_logcat.txt` 的 `#04AE4`（`61 07 01 01utException: ...`）原本解得出來，現在印 DAMAGED；同序號另有一行完整的紀錄，仍正常解碼。
- 沒有 BOM 的 UTF-16 檔無法解讀。
- 一行被蓋掉後，如果內容剛好仍是合法的 hex 且長度正確，無法察覺。
- NXP 完整但不足 3 bytes 的行仍然略過（先前的決定）。
