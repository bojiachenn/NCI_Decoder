# 被註解掉的舊程式碼：刪除清單

- 對象：分支 `refactor/optimize` 目前的程式。行號以刪除前的檔案為準
- 已確認並刪除（2026-12-23），保留基準為 tag `opt/comments-base`
- 已在記憶體內試刪並比對語法樹：16 個檔案的程式碼完全沒有變化，只少了註解

| 類別 | 行數 | 建議 |
|---|---:|---|
| A. 整段停用的舊函式 | 742 | 刪除 |
| B. 除錯用 print（函式名、空行、#end） | 470 | 刪除 |
| C. 停用的查表載入 | 75 | 刪除 |
| D. 其他停用的程式碼 | 75 | 刪除 |
| **刪除合計** | **1362** | |
| E. 帶說明，保留 | 62 | 保留 |

行數多於先前估計的 1,078 行，因為整段停用的函式現在以整個區塊計算，包含裡面的 `else:` 和說明文字。

## E. 保留（請優先看這一段）

| 位置 | 原因 |
|---|---|
| `Nxp_pkg/__ctrl__.py` 第 75, 78, 79, 80, 87, 88, 89 行 | 替代指令對照與「找不到實作」 |
| `Nxp_pkg/NCI_Core.py` 第 1228-1239 行 | DPC entry 各 byte 的意義與正負號算法 |
| `Nxp_pkg/NCI_Core.py` 第 762, 765 行 | A007 設定值與結果的關係 |
| `Nxp_pkg/NCI_Core.py` 第 1138 行 | LPCD 設定值的意義 |
| `Nxp_pkg/NCI_Core.py` 第 1192 行 | 參考文件 AN13076 |
| `Nxp_pkg/NCI_Core.py` 第 1298, 1302, 1306 行 | 另一種欄位解讀（單位、位元組順序） |
| `Nxp_pkg/NCI_Core.py` 第 1385-1388 行 | NFC-F 位元的名稱 |
| `Nxp_pkg/NCI_Core.py` 第 1470 行 | 等效 TX 電壓公式 |
| `nfc_forum_2_0_pkg/NCI_Core.py` 第 171 行 | Octet 3 保留給廠商 |
| `nfc_forum_2_0_pkg/RF_Management.py` 第 304-309 行 | Discovery Frequency 的規格說明 |
| `nfc_forum_2_3_pkg/RF_Management.py` 第 271-276 行 | Discovery Frequency 的規格說明 |
| `Nxp_pkg/__table__.py` 第 159-164 行 | Table 5 的內容與說明 |
| `nfc_forum_2_0_pkg/__table__.py` 第 128-133 行 | Table 5 的內容與說明 |
| `nfc_forum_2_3_pkg/__table__.py` 第 132-137 行 | Table 5 的內容與說明 |

## A. 整段停用的舊函式

這些函式在 `nfc_forum_2_0_pkg` 都有使用中的版本。已逐行比對，裡面的說明文字在 2.0 都找得到，刪除不會遺失說明。

| 檔案 | 行 | 函式 |
|---|---|---|
| `Nxp_pkg/RF_Management.py` | 30-149 | `LISTEN_MODE_ROUTING_INFO` |
| `Nxp_pkg/RF_Management.py` | 216-389 | `RF_TECH_SPEC_PARA` |
| `template_pkg/NCI_Core.py` | 231-454 | `VALUE_OF_CFG_PARA` |
| `template_pkg/RF_Management.py` | 30-149 | `LISTEN_MODE_ROUTING_INFO` |
| `template_pkg/RF_Management.py` | 216-389 | `RF_TECH_SPEC_PARA` |

## D. 其他停用的程式碼（逐行）

**`Decoder.py`**

```text
   74  # sys.stdout.write(f"\033[{row};0H{text}")
   75  # sys.stdout.flush()
   88  # print_at(1, "{0:>70}".format("")+"r: Reload json file")
  201  # print_at(14, " " * 115)
  217  # print(f"The path '{file_path}' is a file.")
  221  # print(f"The path '{file_path}' is a directory.")
  258  # os.system("PAUSE")
  259  # clear_below(12)
  260  # sys.exit(0)
  264  # print_at(14, " " * 200)
  265  # print_at(14, "Input the \"\033[33mNCI raw data\033[0m\" or \"\033[31m-1\033[0m\" back to Menu: ")
  278  # clear_below(14)
  285  # clear_below(14)
  286  # print(e)
```

**`Nxp_pkg/HDLL.py`**

```text
  166  # print("  * Nb of data sections:", data_num, "("+raw[p_payload:(p_payload+2*1)]+")")
  169  # print("  * Nb of code sections:", code_num, "("+raw[p_payload:(p_payload+2*1)]+")")
```

**`Nxp_pkg/NCI_Core.py`**

```text
  149  # print("  * Parameter:")
  169  # print("    * Val: "+para_val)
  176  # if(i < n-1):
  264  # print("  * Parameter:")
  285  # print("    * Val: "+para_val)
  292  # if(i < n-1):
 1126  # print("    * Val:", val)
 1391  # print(b_cfg_ab)
 1392  # print(b_cfg_f)
 1456  # print(val_len)
 1466  # print("      * Entry_{0:<2}".format(i), end="")
 1468  # print("      * ID: {0:<2}".format(int(bin(int(entry_val[0:2], 16))[2::].zfill(8)[2:], 2)), end="")
 1478  # print(i)
```

**`Nxp_pkg/Proprietary.py`**

```text
  451  # if(prbs_mode == '00' or prbs_mode == '01'):
 1177  # print(raw[p_payload:(p_payload+2*6)])
```

**`Nxp_pkg/__ctrl__.py`**

```text
  126  # print("  * Frame Len:", frame_len)
  130  # print("  * Op Code:", op_code)
  134  # print("  * Payload:", msg)
  157  # print("  * Frame Len:", frame_len)
  158  # print("  * Op Code:", op_code)
  159  # print("  * Payload:", msg)
```

**`nfc_forum_2_0_pkg/NCI_Core.py`**

```text
   91  # print("    * octet0: "+bin(int(feature[0:2],16))[2::].zfill(8)+" ("+feature[0:2]+")")
   92  # print("    * octet1: "+bin(int(feature[2:4],16))[2::].zfill(8)+" ("+feature[2:4]+")")
  226  # if(i < n-1):
  251  # print("  * Parameter:")
  266  # print("    * Val: "+para_val)
  270  # if(i < n-1):
  355  # print("  * Parameter:")
  370  # print("    * Val: "+id_val)
  374  # if(i < n-1):
  402  # print("  * Destination-specific Parameter:")
  443  # if(i < n-1):
  532  # print("  * Entry:")
  544  # if(i < n-1):
```

**`nfc_forum_2_0_pkg/NFCEE_Management.py`**

```text
  141  # if(i < m-1):
```

**`nfc_forum_2_0_pkg/RF_Management.py`**

```text
   61  # print("  * Mapping Configuration: ")
   77  # if(i < n-1):
  122  # print("  * Routing Entry:")
  205  # if(i < n-1):
  301  # if(i < n-1):
  812  # SENSF_RES_PARSER(sensf_res_data,len_sensf_res)
  814  # if(i < n-1):
  914  # if(i < n-1):
  979  # if(i < n-1):
```

**`nfc_forum_2_3_pkg/NCI_Core.py`**

```text
   92  # print("    * octet0: "+bin(int(feature[0:2],16))[2::].zfill(8)+" ("+feature[0:2]+")")
   93  # print("    * octet1: "+bin(int(feature[2:4],16))[2::].zfill(8)+" ("+feature[2:4]+")")
  253  # print("  * Parameter:")
  267  # print("    * Val: "+para_val)
  354  # print("  * Parameter:")
  368  # print("    * Val: "+id_val)
  398  # print("  * Destination-specific Parameter:")
  531  # print("  * Entry:")
```

**`nfc_forum_2_3_pkg/RF_Management.py`**

```text
   23  # print("  * Mapping Configuration: ")
   81  # print("  * Routing Entry:")
  151  # aid_value = val_raw[val_payload:]
  402  # SENSF_RES_PARSER(sensf_res_rsp,sensf_res_rsp_len)
  855  # SENSF_RES_PARSER(sensf_res_data,len_sensf_res)
 1480  # print("  * Parameter:")
 1517  # print("  * Parameter:")
```

## B、C. 重複樣式（只列統計）

| 檔案 | B 除錯用 print | C 查表載入 |
|---|---:|---:|
| `Nxp_pkg/NCI_Core.py` | 24 | 0 |
| `Nxp_pkg/NFCEE_Management.py` | 9 | 0 |
| `Nxp_pkg/Proprietary.py` | 38 | 0 |
| `Nxp_pkg/RF_Management.py` | 46 | 0 |
| `nfc_forum_2_0_pkg/NCI_Core.py` | 40 | 1 |
| `nfc_forum_2_0_pkg/NFCEE_Management.py` | 20 | 1 |
| `nfc_forum_2_0_pkg/RF_Management.py` | 81 | 1 |
| `nfc_forum_2_3_pkg/NCI_Core.py` | 40 | 18 |
| `nfc_forum_2_3_pkg/NFCEE_Management.py` | 20 | 9 |
| `nfc_forum_2_3_pkg/RF_Management.py` | 91 | 45 |
| `template_pkg/NCI_Core.py` | 18 | 0 |
| `template_pkg/NFCEE_Management.py` | 9 | 0 |
| `template_pkg/RF_Management.py` | 34 | 0 |
