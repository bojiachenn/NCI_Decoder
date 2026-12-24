# 對照表與 NCI 2.0 規格比對（2026-12-24）

- 規格：`E:\nci_decoder_project\NFC\NFCForum-TS-NCI-2.0 .pdf`（NCI 2.0，2016-11-30，207 頁）
- 程式：`a7783a4`
- 結論：**定義值全部正確；廠商專屬範圍有 7 張表顯示成 RFU；另有 3 個欄位解析與規格不符，1 個錯字**

## 1. 比對方法

- 28 張以 1 個 octet 查表的對照表，逐一比對全部 256 個值。Table 129、138 直接從 PDF 文字解析，其餘依 PDF 內容整理。
- bit 欄位類的表（10、22、26、30、34、36、37、39、41、43、45、47、49、52、59、65、92、101、115、120）比對位元位置與意義。Table 10 的 Octet 0、36、37、43、49、92 與 117 另以頁面影像確認，排除文字擷取錯位。
- 指令編號比對 Table 139。

## 2. 2.0 套件

| 項目 | 結果 |
|---|---|
| 28 張表的定義值 | 全部符合 |
| 28 張表的全部 256 個值 | 22 張完全符合；6 張的專屬範圍顯示 `RFU`（見下） |
| Table 138 設定參數名稱 | 256 個值全部符合 |
| Table 139 指令編號與 CMD／RSP／NTF | 全部符合 |
| Power State 的螢幕與鎖定說明（Sub-State 1 到 3） | 和第 6.3.2 節建議的對應一致 |

專屬範圍應為 "For proprietary use"，目前顯示 `RFU`：

| 規格表 | 對照表 | 範圍 |
|---|---|---|
| 129 | `tbl_status_codes` | E0-FF |
| 130 | `tbl_rf_tech` | 80-FE |
| 135 | `tbl_rf_if_exten` | 80-FE |
| 42 頁（CORE_RESET_NTF 的 Reset Trigger） | `tbl_rst_trig` | A0-FF |
| 13 | `tbl_dest_type` | C1-FE |
| 16 | `tbl_d_spec_type` | A0-FF |
| 53 | `tbl_L_mode_routing_entry_type`（4 bits，未列入上面 28 張） | A-F |

## 3. 欄位解析與規格不符

| 欄位 | 封包 | 目前輸出 | 規格 |
|---|---|---|---|
| NFCEE Power Supply | `62 00 05 81 00 00 00 00` | `NFCC control power supply for any NFCEE_UICCx` | `00`：NFCC **不**控制電源；`01`：NFCC 控制電源（PDF 第 169 頁） |
| `LB_FWI_ADC_FO` 的 ADC | `20 02 04 01 3C 01 04` | 2.0 印 0（取 b3） | 在 b2，應印 1（Table 37，第 76 頁）。NXP 取 b2，正確 |
| NFC-B Data Exchange Config 的 b1–b0 | `21 0B 04 01 03 01 02` | `Minimum TR3` | `Minimum TR2`（Table 92，第 130 頁） |

`LB_FWI_ADC_FO` 是 2026-10 的 `cbefee5` 為了和網頁版一致而改錯的，網頁版的 2.0 也錯。

錯字：`tbl_nfcee_ntf_trig` 的 `04` 寫成 `TAPDU Pattern-based`，應為 `APDU Pattern-based`（Table 88）。

## 4. NXP 套件（只比對標準值）

- 標準值只有一處不符：`tbl_cfg_para` 缺少 `03` POWER_STATE，目前印 `RFU (03)`。
- 專屬範圍內由 NXP 定義的名稱（例如狀態 `E3`、介面 `80`）規格不涵蓋，無法用這份 PDF 驗證。
- 專屬範圍內 NXP 沒有定義的值顯示 `RFU`；依規格屬於專屬範圍，不是 RFU。

## 5. 沒有驗證

- NXP 專屬的表（`tbl_rf_trans_id`、`tbl_register`、`tbl_in_clk_freq` 等）與暫存器：需要 NXP UM。
- 2.3 套件：需另外和 2.3 規格比對。
