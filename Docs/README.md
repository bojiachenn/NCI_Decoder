# NCI Decoder — Command Payload 與 Parsing Table 文件

本資料夾整理 `NCI_Decoder` 專案（repo 根目錄的 `nci_decoder/`）中所有 NCI command 的 payload 格式、解析方式與對照表（`tbl_*`），以程式碼實作為準，並附實際執行 decoder 取得的範例輸出。

## 目錄

| Package | 文件 | 內容 |
|---|---|---|
| `nfc_forum_2_0_pkg`（預設） | [NCI_Core.md](nfc_forum_2_0/NCI_Core.md) | GID 0x0 NCI Core（CORE_RESET / INIT / SET_CONFIG / GET_CONFIG / CONN_* ...） |
| | [RF_Management.md](nfc_forum_2_0/RF_Management.md) | GID 0x1 RF Management（RF_DISCOVER / INTF_ACTIVATED / DEACTIVATE / Listen Mode Routing ...） |
| | [NFCEE_Management.md](nfc_forum_2_0/NFCEE_Management.md) | GID 0x2 NFCEE Management |
| | [Tables.md](nfc_forum_2_0/Tables.md) | `nfc_forum_2_0_pkg/__table__.py` 全部對照表 + MT/GID 表 |
| `Nxp_pkg`（vendor = `Nxp`） | [NCI_Core.md](nxp/NCI_Core.md) | NXP 版 NCI Core（含 NXP 專屬 config parameter） |
| | [RF_Management.md](nxp/RF_Management.md) | NXP 版 RF Management + SN2x0 擴充 NTF |
| | [NFCEE_Management.md](nxp/NFCEE_Management.md) | NXP 版 NFCEE Management |
| | [Proprietary.md](nxp/Proprietary.md) | GID 0xF Proprietary（2F/4F/6F） |
| | [HDLL.md](nxp/HDLL.md) | NXP HDLL 下載協定（2-byte header + CRC16） |
| | [Tables.md](nxp/Tables.md) | `Nxp_pkg/__table__.py` 全部對照表（含與 forum 版差異） |
| `nfc_forum_2_3_pkg`（未接上 dispatch） | [README.md](nfc_forum_2_3/README.md) | NCI 2.3 相對 2.0 的增量 command 與表格 |

## NCI 封包結構

### Control Packet（CMD / RSP / NTF）

```
Octet 0                         Octet 1                 Octet 2          Octet 3..
+-------+-----+---------+       +-----+-----------+     +-------------+  +---------+
| MT(3) |PBF(1)| GID(4) |       | RFU | OID (6)   |     | Payload Len |  | Payload |
+-------+-----+---------+       +-----+-----------+     +-------------+  +---------+
```

| MT (bits 7-5) | 類型 | Octet 0 高 nibble |
|---|---|---|
| `000b` | DATA | `0x0_` |
| `001b` | CMD | `0x2_` |
| `010b` | RSP | `0x4_` |
| `011b` | NTF | `0x6_` |
| `100b`-`111b` | RFU | — |

| GID | 群組 | CMD / RSP / NTF 首 byte |
|---|---|---|
| `0000b` | NCI Core | `20` / `40` / `60` |
| `0001b` | RF Management | `21` / `41` / `61` |
| `0010b` | NFCEE Management | `22` / `42` / `62` |
| `0011b` | NFCC Management | `23` / `43` / `63`（未實作 handler） |
| `0100b` | Test Management | `24` / `44` / `64`（未實作 handler） |
| `1111b` | Proprietary | `2F` / `4F` / `6F`（僅 Nxp_pkg） |

PBF = 1 表示分段封包，decoder 會在輸出最後印出 `PBF: 1`。

### Data Packet

```
Octet 0: MT=000 | PBF | Conn ID(4)    Octet 1: RFU(6) | Credits(2)    Octet 2: Payload Len    Octet 3..: Data
```

Conn ID `0` = Static RF Connection（DH ↔ Remote NFC Endpoint）、`1` = Static HCI Connection、其他 = 動態分配。Data payload 目前只印 raw hex，不再解析。

## 解碼流程（`nci_decoder/Decoder_Main.py` → `NFC_NCI_DECODER`）

0. 輸入檢查：不是偶數長度的 hex → `Error: NCI raw data invalid (not an even-length hex string)`；不足 3 bytes → `Error: Unknown raw data!`。這類無法解碼的封包，在選單 2 只印這行錯誤（輸入的 hex 已在 `decoding... <hex>` 印過、沒有 `#end`）；在選單 1（log 檔）則和其他封包一樣印標題行 `<< ERROR_UNKNOWN_DATA >>  <raw>`，接著印錯誤與 `#end`，讓 hex 一定出現在錯誤旁邊。`ERROR_NOT_FOUND` 則兩種模式都印標題。選單 2 的輸入會先移除 `0x`（不分大小寫）、逗號和所有空白字元；進入選單 2 時重設跨封包狀態，之後在選單 2 內連續輸入的封包仍會互相影響（例如 HDLL 的 RSP 需要前一個 CMD）。
1. `vendor_registry.resolve(vendor)` 取得 package：`"Nxp"`（不分大小寫）→ `Nxp_pkg`，其他 → `nfc_forum_2_0_pkg`。
2. 解析 Octet 0 → MT / PBF / GID，Octet 1 → OID，Octet 2 → Payload Length。
3. 若 `Payload Length == 封包總長 - 3`：
   - DATA → 直接印出 Conn ID / Credits / data。
   - 控制封包 → 呼叫 `pkg.tbl_nci_ctrl[GID][OID][MT](payload_hex)`（定義於各 package 的 `__ctrl__.py`）；找不到則印 `<< ERROR_NOT_FOUND >>`、`Error: control code not found (GID <名稱或 hex> / OID <oid> / <MT>) for <vendor label>, please check the documentation.` 與 `#end`，文字和網頁版相同。GID 是 Proprietary 而所選 vendor 沒有專屬指令時，再多印一行說明。
4. 否則若符合 NXP HDLL 長度規則（13-bit frame length == 封包總長 - 4）→ `pkg.HDLL(raw, mode)`，見 [nxp/HDLL.md](nxp/HDLL.md)。所選 vendor 沒有 HDLL（例如 forum）時印 `<< HDLL >>`、`Error: HDLL frames are only decoded with the NXP vendor (current: <vendor label>).` 與 `#end`；label 定義在 `vendor_registry.py`，與網頁版相同。
5. 都不符合 → `Error: Unknown raw data!`（選單 1 的格式同第 0 步）。

選單 1 讀 ST 這類分段 log 時，未湊滿或被隱藏的封包都不會被丟掉，已收到的 hex 一定會印出：
- 檔案結尾仍未湊滿：`[INCOMPLETE: packet #<seq> never reached its declared length (<已收到> of <宣告> byte(s), raw <hex>)]`；header 不足 3 bytes、還不知道宣告長度時寫成 `(<已收到> byte(s), raw <hex>)`，完全沒有 hex 時寫成 `(0 byte(s))`。
- 同一序號出現新的起始段（大寫 `Tx`/`Rx`，包括 `Rx (hidden)`）：舊片段先印 `[INCOMPLETE: packet #<seq> restarted before reaching its declared length (...)]`；舊片段是被隱藏的封包時印 REDACTED。
- 封包的任何一段是 `(hidden)`：整個封包無法解碼，只印一行 `[REDACTED: packet #<seq> payload hidden by HAL]`；若同一封包還有可見的片段（在 hidden 之前或之後），後面加上 `, visible segment(s) (<n> byte(s), raw <hex>)`。
- 封包的任何一段是損毀的 log 行（見下）：整個封包不解碼，只印一行 `<時間>  DH <-- NFCC  [DAMAGED: packet #<seq> has a broken log line and can't be decoded (raw <各段原文>)]`，在同序號的下一個起始段或檔案結尾印出。
- 以上每個封包各計入封包數一次。

選單 1 遇到損毀的 log 行（logcat 的一行被另一行蓋掉或截斷）時不會拿剩下的 hex 硬解。判斷規則在 `log_profiles.py` 的 `_damage()`，網頁版相同：
- hex 後面緊接著其他文字，或只剩半個 byte（`400001000`、`61Z6020300`、`22b`）；應該是 hex 的位置完全不是 hex（`topTimer`）。即使前面的 hex 已湊滿宣告長度，也視為損毀。
- NXP：`len = N` 大於實際的 byte 數。hex 比 `N` 多時不算損毀，照常解碼。
- ST：hex 之後隔著空白還有其他文字，而且封包到這一段還沒湊滿。
- 隔著空白的文字若出現在完整的封包之後，不算損毀，照常解碼。
- NXP 的損毀行印 `<< ERROR_UNKNOWN_DATA >>  <原文>`、`Error: Log line is damaged (<原因>), the packet can't be decoded.` 與 `#end`，並計入封包數。沒有損毀但不足 3 bytes 的 NXP 行仍然略過。

log 檔的編碼：依檔頭 BOM 判斷 UTF-16（PowerShell 5.1 的 `adb logcat > x.log`）或 UTF-8；沒有 BOM 一律當成 UTF-8，所以沒有 BOM 的 UTF-16 檔無法解讀。

每個 handler 用 `nci_decoder/fields.py` 的 `Reader`（以下簡稱 `r`）逐欄讀取並印出，`@handler` 負責回傳最終 offset（hex 字元數，1 byte = 2）；若 ≠ `2 × (封包長 - 3)`，印出 `Error: Payload error!!` 與 `Check Len`。欄位值以 `range_lookup.lookup()` 查表（`r.enum(標籤, "tbl_xxx")` 內部就是用它；先比對完整 key，再比對涵蓋該值的 `XX-YY` 範圍 key），查不到的值顯示 `RFU`。

handler 收到的 payload 是 `StrictHex`（`nci_decoder/strict_hex.py`）：讀取超過封包尾端時不再印空欄位或丟 `ValueError`，而是停止解析並印 `Error: Payload too short: need <k> byte(s), <r> left`，接著照常印 `#end`（HDLL 會先印 CRC 再 `#end`）。網頁版輸出相同。另有欄位名稱版本 `* Error: <結構名稱>: Payload too short: need <k> byte(s) for <欄位>, <r> left`，用在以宣告長度為界的子結構（見 [nfc_forum_2_0/RF_Management.md](nfc_forum_2_0/RF_Management.md)），印完會繼續解析下一個欄位。

## 參考

- NCI 2.0 規範與表格比對：`NCI_ref/NCI_commands_table_ref.md`（位於 repo 外的工作資料夾 `E:\Project\NCI_Decoder\NCI_ref\`，未納入版本控制）
- 新增 command / vendor 的步驟：[`CLAUDE.md`](../CLAUDE.md)
- 網頁版 parsing tool：[`Web_ver/`](../Web_ver/README.md)（其 Reference 頁面顯示的就是本資料夾的內容）
