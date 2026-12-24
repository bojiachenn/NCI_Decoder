# NXP 未定義值與同名檔案覆蓋：測試報告（2026-12-24）

## 1. NXP 未定義的值

**查證**

- NCI 2.0 Table 122、131、132、133、134 都定義了專屬範圍。
- NXP 的對照表從 2024 年第一版就沒有這些範圍，不是 NXP 另有定義。
- 手邊的 `PN7150.pdf` 是硬體規格書，沒有這些值的說明。
- 38 份真實 log 沒有出現過這些值。

**修改**（Python 與網頁版相同；NXP 有定義的值都不變）

| 欄位 | 值 | 原本 | 現在 |
|---|---|---|---|
| 五個 `*_BIT_RATE` 設定參數 | `07`–`1F`、`21`–`7F`、`FF` | For proprietary use | RFU |
| RF 訊息的 bit rate（Tx、Rx） | `81`–`FE` | RFU | For proprietary use |
| RF Protocol | `81`–`FE` | RFU | For proprietary use |
| RF Interface | `82`、`84`–`FE` | RFU | For proprietary use |
| RF Technology and Mode | `70`、`72`–`7F` | RFU | Reserved for Proprietary Technologies in Poll Mode |
| RF Technology and Mode | `F0`–`FF` | RFU | Reserved for Proprietary Technologies in Listen Mode |
| NFCEE Status（`NFCEE_STATUS_NTF`） | `80`–`FF` 中未定義的值 | RFU | Proprietary |

## 2. 同名檔案覆蓋（Python 與 exe）

**查證**：以 exe 依序解 `phoneA/nfc.log`、`phoneB/nfc.log`，只剩下第二份結果，沒有提示。一次解一個資料夾時不會發生。

**修改**

| 情況 | 結果 |
|---|---|
| 重新解同一份 log（路徑寫法不同也算） | 覆蓋它自己的結果檔 |
| 另一份同名的 log | 寫到 `nfc.log_d_2.txt`、`_3`……，並印出 `Note:` |
| 已有的結果檔看不出來源 | 保留不動，新結果使用下一個編號 |

判斷方式：結果檔的第一行 `File Path:`。網頁版每個檔案分開顯示與下載，不需要修改。

注意：把 log 移到別的資料夾再解，會視為另一份 log，產生新編號的檔案。畫面上的 `Output File:` 會顯示實際檔名。

## 3. 驗證

比對方法：依規格另外寫出預測程式，把舊輸出換算成預期輸出，再要求新輸出逐字相同。

| 項目 | 結果 |
|---|---|
| 新程式與預期輸出，窮舉比對 | 2,197,593 個封包，0 差異；只有第 1 節的 5 張 NXP 表內容改變 |
| 新程式與預期輸出，隨機封包 | 163,902 個，0 差異 |
| `tools/accept.py`（新基準 `7543a51`） | 全部通過 |
| pytest／vitest | 346／1,266 通過 |
| `fuzz_parity.py` | 15,693 筆，Python 與網頁版逐字相同 |
| 38 份真實 log，新舊 Python 比對 | 全部相同 |
| exe 解同名檔案，連續兩輪 | 兩份結果都保留；第二輪覆蓋各自的結果，沒有多出檔案 |
| exe 與 Python 原始碼，4 份真實 log | 位元組相同 |
| 新舊 exe，6 種情境逐行比對 | 全部相同 |
| `tools/compare_exe.py` | 10 種情境全部相同 |
| exe 解真實 ST log 的時間，新舊交替各 20 次 | 較快的一半平均 1.97 → 2.00 秒，中位數 2.23 → 2.31 秒；單次在 1.7 到 4.2 秒之間變動，差異在誤差內。第一次量 9 輪時為 +11.5%，因此加量重測 |
| 38 份真實 log，網頁版與 Python 比對 | 27 份逐字相同；其餘 11 份只有含非 UTF-8 位元組的原樣輸出行不同（既有差異），沒有封包行 |
| 重建後的網頁 | 第 1 節的值在 2.0 與 NXP 都正確，console 沒有錯誤 |

## 4. exe

- 新版：`dist/NCI_Decoder_v2.0_1211.exe`，4,783,692 bytes，SHA-256 `4a3c7d6355c336e456f828e24dca23c199b6cb525b1b95f331bba053c05e4c24`
- 前一版（LN_WT）備份：`dist/NCI_Decoder_v2.0_1211_backup_20261224f.exe`
