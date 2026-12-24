# B1 修正與 NCI 2.0 規格不符的內容：測試報告（2026-12-24）

依 `plans/2026-12-24_interrogate_fix_plan.md` 的批次 B1（S1 到 S6）。規格：NFCForum-TS-NCI-2.0。

## 1. 修改內容

| # | 規格 | 原本 | 現在 | 影響 |
|---|---|---|---|---|
| S1 | Table 117 | NFCEE Power Supply `00`：`NFCC control power supply for any NFCEE_UICCx`；`01`：`... for NFCEE_eSE and NFCEE_NDEF` | `00`：`NFCC has no control of the NFCEE Power Supply`；`01`：`NFCC has control of ...` | 2.0（含 ST）。NXP 不變 |
| S2 | Table 37 | `LB_FWI_ADC_FO` 的 ADC 取 b3 | 取 b2。[DIGITAL] 從 1 起算，所以稱為 b3 | 2.0。NXP 原本就正確 |
| S3 | Table 92 | `Minimum TR3` | `Minimum TR2` | 2.0、NXP |
| S4 | Table 138 | NXP 設定參數 `03` 印 `RFU` | `POWER_STATE` | NXP |
| S5 | Table 5、13、16、53、129、130、135 | 廠商專屬範圍印 `RFU` | `For proprietary use` | 2.0、NXP |
| S6 | Table 88 | `TAPDU Pattern-based` | `APDU Pattern-based` | 2.0、NXP |

實作時另外處理的兩點：

- NXP 的 `NFCEE_DISCOVER_NTF` 直接呼叫 2.0 的函式。電源文字因此移到新的對照表 `tbl_nfcee_pwr_supply`，2.0 與 NXP 各有一份。
- NXP 專屬指令的狀態碼查表（`print_status`）在 Python 只認精確 key，網頁版認得範圍 key。Python 改用 `lookup()`，兩邊輸出才會一致。

`compare_trees.py` 與 `random_packets.py` 的預設比對基準移到 `1d48100`；`accept.py` 要求的 fuzz 案例數改為 15,587。

## 2. 驗證

比對方法：把舊程式的輸出套上這 6 項修改，算出預期輸出，再要求新程式的輸出逐字相同。多改或漏改都會算成差異。

| 項目 | 結果 |
|---|---|
| 新程式與預期輸出，窮舉比對 | 2,119,180 個封包，0 差異；只有預期中的對照表內容改變 |
| 新程式與預期輸出，隨機封包 | 163,902 個，0 差異 |
| `tools/accept.py`（新基準） | 全部通過 |
| pytest／vitest | 321／1,230 通過 |
| `fuzz_parity.py` | 15,587 筆，Python 與網頁版逐字相同 |
| 38 份真實 log，新舊 Python 比對 | 封包總數不變；21 份相同，17 份共改變 71 行：電源文字 62 行、Reset Trigger `A0` 9 行 |
| 38 份真實 log，網頁版與 Python 比對 | 27 份逐字相同；其餘 11 份只有含非 UTF-8 位元組的原樣輸出行不同（既有差異） |
| exe 與 Python 原始碼，4 份真實 log | 位元組相同 |
| 新舊 exe，6 種情境逐行比對 | 只有 ST log 的電源文字 2 行不同 |
| `tools/compare_exe.py` | 10 種情境中 9 種相同；ST log 一種不同，即上一列的電源文字。時間 1.88 → 1.82 s，在誤差範圍內 |
| 文件連結 | 759 個，0 問題；原有 753 個連結所指的程式行都沒有變 |
| 瀏覽器開啟重建後的網頁 | 6 項在 2.0 與 NXP 都正確，console 沒有錯誤 |

新增 68 個 golden 案例（`golden_inputs/spec_nci20.json`），涵蓋各範圍的邊界值。原本把 ADC 取 b3 當成正確答案的測試已改正。

## 3. exe

- 新版：`dist/NCI_Decoder_v2.0_1211.exe`，4,781,819 bytes，SHA-256 `94c9b9696421d231abb0e4bc47fc5af9185a4772001bb5719bf8bde3f185b9a8`
- 前一版（A3）備份：`dist/NCI_Decoder_v2.0_1211_backup_20261224d.exe`

## 4. 沒有處理或沒有驗證

- NXP 的 NFCEE Power Supply 文字：待 NXP UM 確認。
- NXP Reset Trigger `A5`：NXP 表明確寫 `RFU`，維持不變。
- NXP `TEST_PRBS_RSP`：這個指令只接受 `00`、`05`、`06`、`09`，其他值（含 `E0` 以上）仍印 `RFU`。
- NCI 2.3 套件：還沒和 2.3 規格比對，`TR3`、`TAPDU` 維持不變。它的部分對照表沿用 2.0，因此 Destination Type 的 `C1`–`FE` 會跟著改；其他欄位只查精確 key，輸出不變。這個套件目前無法從選單使用。
