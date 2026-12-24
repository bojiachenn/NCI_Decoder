# nfc_forum_2_0_pkg 對照表（Tables）

本文件完整列出 `nci_decoder/nfc_forum_2_0_pkg/__table__.py` 中所有 `tbl_*` 對照表（共 35 張），以及 `Decoder_Main.py` 內的 `tbl_mt_val`、`tbl_gid_val`。內容以程式碼為準；spec Table 編號取自程式中的 `'name'` 欄位或註解，頁碼參考 `NCI_ref/NCI_commands_table_ref.md`（無頁碼者表示該文件未記錄）。

「使用的 handler」列出 `nfc_forum_2_0_pkg` 下 `NCI_Core.py`、`RF_Management.py`、`NFCEE_Management.py` 中用到該表的函式（可用 grep `tbl_xxx` 查證）；NFCEE ID 與 Power State 兩種欄位由引擎的 `r.nfcee_id()`、`r.power_state()` 查表，連結指向呼叫它的函式；若使用處位於共用 helper（`LISTEN_MODE_ROUTING_INFO`、`RF_TECH_SPEC_PARA`、`VALUE_OF_CFG_PARA`），另列出呼叫該 helper 的 handler。

共通說明：

- 每張表都有一個 `'name'` key（表的說明字串），屬於 metadata，不是可查的值，以下值表中不列出（另列於各表資訊欄）。
- 查表大多為 `r.enum(標籤, "tbl_xxx")`，內部是 `range_lookup.lookup()`：先精確 key，再找涵蓋該值的 `'XX-YY'` 範圍 key，皆無則 `"RFU"`，因此範圍 key 可以命中。少數呼叫端仍使用 `.get(value, <fallback>)`（例如 RF Discovery ID、NFCEE ID 的精確部分），此時範圍 key 只有在先呼叫 `range_lookup.find_range_key(table, int_value)` 時才會命中（各表「實作備註」逐一說明）。
- 未以 dict 實作、只寫成 docstring 結構說明的規範表（Table 52、54~58、68~76）不在本文件範圍，其解析邏輯寫在 handler 內。被註解掉的 `tbl_rst_msg`（Table 5）不生效，亦不列入（舊版 `tbl_tlv_type`（Table 119）的註解區塊已於 2026-10 刪除）。

## 總覽

| # | 表名 | Spec Table | 定義位置 | 項目數（不含 `name`） | 使用的 handler |
|---|---|---|---|---|---|
| 1 | [`tbl_status_codes`](#tbl_status_codes) | Table 129 | [`__table__.py:8`](../../nci_decoder/nfc_forum_2_0_pkg/__table__.py#L8) | 28 | `CORE_RESET_RSP`, `CORE_INIT_RSP`, `CORE_SET_CONFIG_RSP`, `CORE_GET_CONFIG_RSP`, `CORE_CONN_CREATE_RSP`, `CORE_CONN_CLOSE_RSP`, `CORE_GENERIC_ERROR_NTF`, `CORE_INTERFACE_ERROR_NTF`, `CORE_SET_POWER_SUB_STATE_RSP`, `RF_DISCOVER_MAP_RSP`, `RF_SET_LISTEN_MODE_ROUTING_RSP`, `RF_GET_LISTEN_MODE_ROUTING_RSP`, `RF_DISCOVER_RSP`, `RF_DISCOVER_SELECT_RSP`, `RF_DEACTIVATE_RSP`, `RF_T3T_POLLING_RSP`, `RF_T3T_POLLING_NTF`, `RF_PARAMETER_UPDATE_RSP`, `RF_INTF_EXT_START_RSP`, `RF_INTF_EXT_STOP_RSP`, `RF_EXT_AGG_ABORT_RSP`, `RF_NDEF_ABORT_RSP`, `RF_ISO_DEP_NAK_PRESENCE_RSP`, `RF_ISO_DEP_NAK_PRESENCE_NTF`, `RF_SET_FORCED_NFCEE_ROUTING_RSP`, `NFCEE_DISCOVER_RSP`, `NFCEE_MODE_SET_RSP`, `NFCEE_MODE_SET_NTF`, `NFCEE_POWER_AND_LINK_CNTRL_RSP` |
| 2 | [`tbl_bit_rates`](#tbl_bit_rates) | Table 132 | [`__table__.py:46`](../../nci_decoder/nfc_forum_2_0_pkg/__table__.py#L46) | 9 | `CORE_SET_CONFIG_CMD`, `CORE_GET_CONFIG_RSP`, `RF_INTF_ACTIVATED_NTF`, `RF_PARAMETER_UPDATE_CMD` |
| 3 | [`tbl_rf_proto`](#tbl_rf_proto) | Table 133 | [`__table__.py:60`](../../nci_decoder/nfc_forum_2_0_pkg/__table__.py#L60) | 9 | `CORE_CONN_CREATE_CMD`, `RF_DISCOVER_MAP_CMD`, `RF_SET_LISTEN_MODE_ROUTING_CMD`, `RF_GET_LISTEN_MODE_ROUTING_NTF`, `RF_DISCOVER_NTF`, `RF_DISCOVER_SELECT_CMD`, `RF_INTF_ACTIVATED_NTF`, `RF_NFCEE_ACTION_NTF`, `RF_NFCEE_DISCOVERY_REQ_NTF` |
| 4 | [`tbl_nfcee_proto`](#tbl_nfcee_proto) | Table 136 | [`__table__.py:74`](../../nci_decoder/nfc_forum_2_0_pkg/__table__.py#L74) | 7 | `CORE_CONN_CREATE_CMD`, `NFCEE_DISCOVER_NTF` |
| 5 | [`tbl_nfcee_id`](#tbl_nfcee_id) | Table 116 | [`__table__.py:86`](../../nci_decoder/nfc_forum_2_0_pkg/__table__.py#L86) | 6 | `CORE_CONN_CREATE_CMD`, `RF_SET_LISTEN_MODE_ROUTING_CMD`, `RF_GET_LISTEN_MODE_ROUTING_NTF`, `RF_NFCEE_ACTION_NTF`, `RF_NFCEE_DISCOVERY_REQ_NTF`, `RF_SET_FORCED_NFCEE_ROUTING_CMD`, `NFCEE_DISCOVER_NTF`, `NFCEE_MODE_SET_CMD`, `NFCEE_STATUS_NTF`, `NFCEE_POWER_AND_LINK_CNTRL_CMD` |
| 6 | [`tbl_rf_if`](#tbl_rf_if) | Table 134 | [`__table__.py:97`](../../nci_decoder/nfc_forum_2_0_pkg/__table__.py#L97) | 6 | `CORE_INIT_RSP`, `RF_DISCOVER_MAP_CMD`, `RF_DISCOVER_SELECT_CMD`, `RF_INTF_ACTIVATED_NTF` |
| 7 | [`tbl_rf_if_exten`](#tbl_rf_if_exten) | Table 135 | [`__table__.py:108`](../../nci_decoder/nfc_forum_2_0_pkg/__table__.py#L108) | 3 | `CORE_INIT_RSP`, `RF_INTF_EXT_START_CMD`, `RF_INTF_EXT_STOP_CMD` |
| 8 | [`tbl_conn_id`](#tbl_conn_id) | Table 4 | [`__table__.py:122`](../../nci_decoder/nfc_forum_2_0_pkg/__table__.py#L122) | 3 | `CORE_CONN_CREATE_RSP`, `CORE_CONN_CLOSE_CMD`, `CORE_CONN_CREDITS_NTF`, `CORE_INTERFACE_ERROR_NTF` |
| 9 | [`tbl_rst_trig`](#tbl_rst_trig) | Table 5 | [`__table__.py:135`](../../nci_decoder/nfc_forum_2_0_pkg/__table__.py#L135) | 4 | `CORE_RESET_NTF` |
| 10 | [`tbl_nci_ver`](#tbl_nci_ver) | Table 6 | [`__table__.py:144`](../../nci_decoder/nfc_forum_2_0_pkg/__table__.py#L144) | 3 | `CORE_RESET_NTF` |
| 11 | [`tbl_cfg_status`](#tbl_cfg_status) | Table 7 | [`__table__.py:152`](../../nci_decoder/nfc_forum_2_0_pkg/__table__.py#L152) | 2 | `CORE_RESET_CMD`, `CORE_RESET_NTF` |
| 12 | [`tbl_nfcc_feat_oct1`](#tbl_nfcc_feat_oct1) | Table 10 | [`__table__.py:159`](../../nci_decoder/nfc_forum_2_0_pkg/__table__.py#L159) | 6 | `CORE_INIT_RSP` |
| 13 | [`tbl_nfcc_feat_oct2`](#tbl_nfcc_feat_oct2) | Table 10 | [`__table__.py:170`](../../nci_decoder/nfc_forum_2_0_pkg/__table__.py#L170) | 4 | `CORE_INIT_RSP` |
| 14 | [`tbl_dest_type`](#tbl_dest_type) | Table 13 | [`__table__.py:179`](../../nci_decoder/nfc_forum_2_0_pkg/__table__.py#L179) | 4 | `CORE_CONN_CREATE_CMD` |
| 15 | [`tbl_init_credits`](#tbl_init_credits) | Table 15 | [`__table__.py:188`](../../nci_decoder/nfc_forum_2_0_pkg/__table__.py#L188) | 1 | `CORE_CONN_CREATE_RSP` |
| 16 | [`tbl_d_spec_type`](#tbl_d_spec_type) | Table 16 | [`__table__.py:194`](../../nci_decoder/nfc_forum_2_0_pkg/__table__.py#L194) | 3 | `CORE_CONN_CREATE_CMD` |
| 17 | [`tbl_cfg_para`](#tbl_cfg_para) | Table 138 | [`__table__.py:202`](../../nci_decoder/nfc_forum_2_0_pkg/__table__.py#L202) | 83 | `CORE_SET_CONFIG_CMD`, `CORE_SET_CONFIG_RSP`, `CORE_GET_CONFIG_CMD`, `CORE_GET_CONFIG_RSP` |
| 18 | [`tbl_rf_field_status`](#tbl_rf_field_status) | Table 22 | [`__table__.py:315`](../../nci_decoder/nfc_forum_2_0_pkg/__table__.py#L315) | 2 | `RF_FIELD_INFO_NTF` |
| 19 | [`tbl_mode`](#tbl_mode) | Table 49 | [`__table__.py:322`](../../nci_decoder/nfc_forum_2_0_pkg/__table__.py#L322) | 4 | `RF_DISCOVER_MAP_CMD` |
| 20 | [`tbl_more`](#tbl_more) | Table 51 | [`__table__.py:331`](../../nci_decoder/nfc_forum_2_0_pkg/__table__.py#L331) | 2 | `RF_SET_LISTEN_MODE_ROUTING_CMD`, `RF_GET_LISTEN_MODE_ROUTING_NTF` |
| 21 | [`tbl_L_mode_routing_entry_type`](#tbl_l_mode_routing_entry_type) | Table 53 | [`__table__.py:348`](../../nci_decoder/nfc_forum_2_0_pkg/__table__.py#L348) | 11 | `RF_SET_LISTEN_MODE_ROUTING_CMD`, `RF_GET_LISTEN_MODE_ROUTING_NTF` |
| 22 | [`tbl_pwr_state`](#tbl_pwr_state) | Table 59 | [`__table__.py:410`](../../nci_decoder/nfc_forum_2_0_pkg/__table__.py#L410) | 6 | `RF_SET_LISTEN_MODE_ROUTING_CMD`, `RF_GET_LISTEN_MODE_ROUTING_NTF`, `RF_SET_FORCED_NFCEE_ROUTING_CMD`, `NFCEE_DISCOVER_NTF` |
| 23 | [`tbl_rf_dis_id`](#tbl_rf_dis_id) | Table 67 | [`__table__.py:423`](../../nci_decoder/nfc_forum_2_0_pkg/__table__.py#L423) | 3 | `CORE_CONN_CREATE_CMD`, `RF_DISCOVER_NTF`, `RF_DISCOVER_SELECT_CMD`, `RF_INTF_ACTIVATED_NTF` |
| 24 | [`tbl_deactivate_type`](#tbl_deactivate_type) | Table 80 | [`__table__.py:508`](../../nci_decoder/nfc_forum_2_0_pkg/__table__.py#L508) | 5 | `RF_DEACTIVATE_CMD`, `RF_DEACTIVATE_NTF` |
| 25 | [`tbl_deactivate_reason`](#tbl_deactivate_reason) | Table 81 | [`__table__.py:518`](../../nci_decoder/nfc_forum_2_0_pkg/__table__.py#L518) | 6 | `RF_DEACTIVATE_NTF` |
| 26 | [`tbl_nfcee_disc_req_type`](#tbl_nfcee_disc_req_type) | Table 85 | [`__table__.py:529`](../../nci_decoder/nfc_forum_2_0_pkg/__table__.py#L529) | 4 | `RF_NFCEE_DISCOVERY_REQ_NTF` |
| 27 | [`tbl_nfcee_ntf_trig`](#tbl_nfcee_ntf_trig) | Table 88 | [`__table__.py:538`](../../nci_decoder/nfc_forum_2_0_pkg/__table__.py#L538) | 9 | `RF_NFCEE_ACTION_NTF` |
| 28 | [`tbl_rf_commu_para_id`](#tbl_rf_commu_para_id) | Table 91 | [`__table__.py:553`](../../nci_decoder/nfc_forum_2_0_pkg/__table__.py#L553) | 5 | `RF_PARAMETER_UPDATE_CMD`, `RF_PARAMETER_UPDATE_RSP` |
| 29 | [`tbl_rf_tech`](#tbl_rf_tech) | Table 130 | [`__table__.py:563`](../../nci_decoder/nfc_forum_2_0_pkg/__table__.py#L563) | 5 | `RF_SET_LISTEN_MODE_ROUTING_CMD`, `RF_GET_LISTEN_MODE_ROUTING_NTF`, `RF_NFCEE_ACTION_NTF` |
| 30 | [`tbl_rf_tech_mode`](#tbl_rf_tech_mode) | Table 131 | [`__table__.py:573`](../../nci_decoder/nfc_forum_2_0_pkg/__table__.py#L573) | 14 | `RF_DISCOVER_CMD`, `RF_DISCOVER_NTF`, `RF_INTF_ACTIVATED_NTF`, `RF_NFCEE_DISCOVERY_REQ_NTF`, `RF_PARAMETER_UPDATE_CMD` |
| 31 | [`tbl_len_rdu_val`](#tbl_len_rdu_val) | Table 137 | [`__table__.py:592`](../../nci_decoder/nfc_forum_2_0_pkg/__table__.py#L592) | 6 | `RF_INTF_ACTIVATED_NTF` |
| 32 | [`tbl_tlv_type`](#tbl_tlv_type) | Table 118 | [`__table__.py:609`](../../nci_decoder/nfc_forum_2_0_pkg/__table__.py#L609) | 7 | `NFCEE_DISCOVER_NTF` |
| 33 | [`tbl_nfcee_disc_status`](#tbl_nfcee_disc_status) | Table 117 | [`__table__.py:621`](../../nci_decoder/nfc_forum_2_0_pkg/__table__.py#L621) | 4 | `NFCEE_DISCOVER_NTF` |
| 34 | [`tbl_nfcee_pwr_supply`](#tbl_nfcee_pwr_supply) | Table 117 | [`__table__.py:630`](../../nci_decoder/nfc_forum_2_0_pkg/__table__.py#L630) | 2 | `NFCEE_DISCOVER_NTF` |
| 35 | [`tbl_nfcee_status`](#tbl_nfcee_status) | Table 122 | [`__table__.py:134`](../../nci_decoder/nfc_forum_2_0_pkg/__table__.py#L134) | 5 | `NFCEE_STATUS_NTF` |

## Decoder_Main.py 內的表：tbl_mt_val / tbl_gid_val

這兩張表是 [`Decoder_Main.py`](../../nci_decoder/Decoder_Main.py#L8) 的模組層級常數 `TBL_MT_VAL` / `TBL_GID_VAL`，不屬於任何 vendor package，所有 vendor 共用。用途是解析 3-byte header 的 Octet 0：先把第一個 byte 轉成 8-bit 二進位字串 `first_oct_b`，`first_oct_b[0:3]` 查 `TBL_MT_VAL` 得到 MT，`first_oct_b[3:4]` 為 PBF，`first_oct_b[4:]` 查 `TBL_GID_VAL` 得到 GID 群組名稱；之後以 `pkg.tbl_nci_ctrl[gid_val][oid][mt_val]`（`__ctrl__.py`）取得 handler 並以 `raw[6:]`（header 之後的 payload）呼叫。

<a id="tbl_mt_val"></a>
### tbl_mt_val

Spec：Table 2: MT Values（p.23）。定義於 [`Decoder_Main.py:8`](../../nci_decoder/Decoder_Main.py#L8)。key 為 **3-bit 二進位字串**。查表為 `TBL_MT_VAL.get(first_oct_b[0:3], "RFU")`。

| 值 (bin) | 對應首 byte 範圍 | 意義 |
|---|---|---|
| `000` | `0x00`~`0x1F` | DATA |
| `001` | `0x20`~`0x3F` | CMD |
| `010` | `0x40`~`0x5F` | RSP |
| `011` | `0x60`~`0x7F` | NTF |

實作備註：

- MT = DATA 且 Octet 1 高 6 bits 為 0 時走 DATA packet 分支（Conn ID / Credits 由程式硬編碼解析，不使用 `tbl_conn_id`）；其餘都當作 Control packet 進行 dispatch。
- `100`~`111` 查無時得到 `"RFU"`，`tbl_nci_ctrl` 沒有 `"RFU"`，所以印 `<< ERROR_NOT_FOUND >>` 與 `Error: control code not found (... / RFU) ...`。

<a id="tbl_gid_val"></a>
### tbl_gid_val

Spec：Table 139（程式註解 `#table 139`；p.191）。定義於 [`Decoder_Main.py:16`](../../nci_decoder/Decoder_Main.py#L16)。key 為 **4-bit 二進位字串**。查表為 `TBL_GID_VAL.get(first_oct_b[4:])`（**無 fallback**，查無時為 `None`）。

| 值 (bin) | GID (hex) | 意義 | nfc_forum_2_0_pkg `__ctrl__.py` 是否有此群組 |
|---|---|---|---|
| `0000` | 0x0 | NCI Core | 有 |
| `0001` | 0x1 | RF Management | 有 |
| `0010` | 0x2 | NFCEE Management | 有 |
| `0011` | 0x3 | NFCC Management | 無 |
| `0100` | 0x4 | Test Management | 無 |
| `1111` | 0xF | Proprietary | 無 |

實作備註（vendor = `'None'` 實測）：

- GID 為 `0x3`/`0x4`/`0xF` 時 `tbl_nci_ctrl` 沒有對應群組：例如 `23 00 00` 印出 `<< ERROR_NOT_FOUND >>` 與 `Error: control code not found (GID NFCC Management / OID 00 / CMD) for NFC Forum NCI 2.0, please check the documentation.`；`2F 00 00` 的 GID 印 `Proprietary`，並多印一行「專屬指令目前只支援 NXP」的說明。
- 表中未列出的 GID（如 `0x5`）查表得 `None`，錯誤訊息改印 GID 的 hex：`25 00 00` 印 `GID 5 / OID 00 / CMD`。

<a id="tbl_status_codes"></a>
## tbl_status_codes

| 項目 | 值 |
|---|---|
| Spec Table | Table 129: Status Codes（p.182） |
| 程式 `name` | `Table 129: Status Codes:` |
| 定義位置 | [`__table__.py:8`](../../nci_decoder/nfc_forum_2_0_pkg/__table__.py#L8)（Global Table 區段） |
| key 型別 | hex 字串（2 字元，或 `XX-YY` 範圍） |

使用的 handler：

| 檔案 | 函式 | 行號 | 經由 helper 呼叫的 handler |
|---|---|---|---|
| `NCI_Core.py` | `CORE_RESET_RSP` | [L24](../../nci_decoder/nfc_forum_2_0_pkg/NCI_Core.py#L24) | — |
| `NCI_Core.py` | `CORE_INIT_RSP` | [L75](../../nci_decoder/nfc_forum_2_0_pkg/NCI_Core.py#L75) | — |
| `NCI_Core.py` | `CORE_SET_CONFIG_RSP` | [L145](../../nci_decoder/nfc_forum_2_0_pkg/NCI_Core.py#L145) | — |
| `NCI_Core.py` | `CORE_GET_CONFIG_RSP` | [L177](../../nci_decoder/nfc_forum_2_0_pkg/NCI_Core.py#L177) | — |
| `NCI_Core.py` | `CORE_CONN_CREATE_RSP` | [L224](../../nci_decoder/nfc_forum_2_0_pkg/NCI_Core.py#L224) | — |
| `NCI_Core.py` | `CORE_CONN_CLOSE_RSP` | [L246](../../nci_decoder/nfc_forum_2_0_pkg/NCI_Core.py#L246) | — |
| `NCI_Core.py` | `CORE_GENERIC_ERROR_NTF` | [L269](../../nci_decoder/nfc_forum_2_0_pkg/NCI_Core.py#L269) | — |
| `NCI_Core.py` | `CORE_INTERFACE_ERROR_NTF` | [L279](../../nci_decoder/nfc_forum_2_0_pkg/NCI_Core.py#L279) | — |
| `NCI_Core.py` | `CORE_SET_POWER_SUB_STATE_RSP` | [L306](../../nci_decoder/nfc_forum_2_0_pkg/NCI_Core.py#L306) | — |
| `RF_Management.py` | `RF_DISCOVER_MAP_RSP` | [L31](../../nci_decoder/nfc_forum_2_0_pkg/RF_Management.py#L31) | — |
| `RF_Management.py` | `RF_SET_LISTEN_MODE_ROUTING_RSP` | [L116](../../nci_decoder/nfc_forum_2_0_pkg/RF_Management.py#L116) | — |
| `RF_Management.py` | `RF_GET_LISTEN_MODE_ROUTING_RSP` | [L134](../../nci_decoder/nfc_forum_2_0_pkg/RF_Management.py#L134) | — |
| `RF_Management.py` | `RF_DISCOVER_RSP` | [L169](../../nci_decoder/nfc_forum_2_0_pkg/RF_Management.py#L169) | — |
| `RF_Management.py` | `RF_DISCOVER_SELECT_RSP` | [L349](../../nci_decoder/nfc_forum_2_0_pkg/RF_Management.py#L349) | — |
| `RF_Management.py` | `RF_DEACTIVATE_RSP` | [L406](../../nci_decoder/nfc_forum_2_0_pkg/RF_Management.py#L406) | — |
| `RF_Management.py` | `RF_T3T_POLLING_RSP` | [L444](../../nci_decoder/nfc_forum_2_0_pkg/RF_Management.py#L444) | — |
| `RF_Management.py` | `RF_T3T_POLLING_NTF` | [L457](../../nci_decoder/nfc_forum_2_0_pkg/RF_Management.py#L457) | — |
| `RF_Management.py` | `RF_PARAMETER_UPDATE_RSP` | [L556](../../nci_decoder/nfc_forum_2_0_pkg/RF_Management.py#L556) | — |
| `RF_Management.py` | `RF_INTF_EXT_START_RSP` | [L581](../../nci_decoder/nfc_forum_2_0_pkg/RF_Management.py#L581) | — |
| `RF_Management.py` | `RF_INTF_EXT_STOP_RSP` | [L602](../../nci_decoder/nfc_forum_2_0_pkg/RF_Management.py#L602) | — |
| `RF_Management.py` | `RF_EXT_AGG_ABORT_RSP` | [L620](../../nci_decoder/nfc_forum_2_0_pkg/RF_Management.py#L620) | — |
| `RF_Management.py` | `RF_NDEF_ABORT_RSP` | [L638](../../nci_decoder/nfc_forum_2_0_pkg/RF_Management.py#L638) | — |
| `RF_Management.py` | `RF_ISO_DEP_NAK_PRESENCE_RSP` | [L656](../../nci_decoder/nfc_forum_2_0_pkg/RF_Management.py#L656) | — |
| `RF_Management.py` | `RF_ISO_DEP_NAK_PRESENCE_NTF` | [L665](../../nci_decoder/nfc_forum_2_0_pkg/RF_Management.py#L665) | — |
| `RF_Management.py` | `RF_SET_FORCED_NFCEE_ROUTING_RSP` | [L689](../../nci_decoder/nfc_forum_2_0_pkg/RF_Management.py#L689) | — |
| `NFCEE_Management.py` | `NFCEE_DISCOVER_RSP` | [L25](../../nci_decoder/nfc_forum_2_0_pkg/NFCEE_Management.py#L25) | — |
| `NFCEE_Management.py` | `NFCEE_MODE_SET_RSP` | [L100](../../nci_decoder/nfc_forum_2_0_pkg/NFCEE_Management.py#L100) | — |
| `NFCEE_Management.py` | `NFCEE_MODE_SET_NTF` | [L109](../../nci_decoder/nfc_forum_2_0_pkg/NFCEE_Management.py#L109) | — |
| `NFCEE_Management.py` | `NFCEE_POWER_AND_LINK_CNTRL_RSP` | [L145](../../nci_decoder/nfc_forum_2_0_pkg/NFCEE_Management.py#L145) | — |

| 值 (hex) | 意義 |
|---|---|
| `00` | STATUS_OK |
| `01` | STATUS_REJECTED |
| `03` | STATUS_FAILED |
| `04` | STATUS_NOT_INITIALIZED |
| `05` | STATUS_SYNTAX_ERROR |
| `06` | STATUS_SEMANTIC_ERROR |
| `09` | STATUS_INVALID_PARAM |
| `0A` | STATUS_MESSAGE_SIZE_EXCEEDED |
| `11` | STATUS_OK_1_BIT |
| `12` | STATUS_OK_2_BIT |
| `13` | STATUS_OK_3_BIT |
| `14` | STATUS_OK_4_BIT |
| `15` | STATUS_OK_5_BIT |
| `16` | STATUS_OK_6_BIT |
| `17` | STATUS_OK_7_BIT |
| `A0` | DISCOVERY_ALREADY_STARTED |
| `A1` | DISCOVERY_TARGET_ACTIVATION_FAILED |
| `A2` | DISCOVERY_TEAR_DOWN |
| `02` | RF_FRAME_CORRUPTED |
| `B0` | RF_TRANSMISSION_EXCEPTION |
| `B1` | RF_PROTOCOL_EXCEPTION |
| `B2` | RF_TIMEOUT_EXCEPTION |
| `B3` | RF_UNEXPECTED_DATA |
| `C0` | NFCEE_INTERFACE_ACTIVATION_FAILED |
| `C1` | NFCEE_TRANSMISSION_ERROR |
| `C2` | NFCEE_PROTOCOL_ERROR |
| `C3` | NFCEE_TIMEOUT_ERROR |
| `E0-FF` | For proprietary use |

實作備註：

- 未列出的值顯示 `RFU`；`E0`~`FF`（Proprietary Status Codes）顯示 `For proprietary use`（2026-12 依規格補上，之前顯示 `RFU`）。
- `02 RF_FRAME_CORRUPTED` 在原始碼中放在「RF Interface Specific Status Codes」區段；`B2`、`B3` 後方有 `# 'DISCOVERY_TEAR_DOWN'` 註解，但實際值以 dict 內容為準。

<a id="tbl_bit_rates"></a>
## tbl_bit_rates

| 項目 | 值 |
|---|---|
| Spec Table | Table 132: Bit Rates（p.184） |
| 程式 `name` | `Table 132: Bit Rates:` |
| 定義位置 | [`__table__.py:46`](../../nci_decoder/nfc_forum_2_0_pkg/__table__.py#L46)（Global Table 區段） |
| key 型別 | hex 字串（2 字元，或 `XX-YY` 範圍） |

使用的 handler：

| 檔案 | 函式 | 行號 | 經由 helper 呼叫的 handler |
|---|---|---|---|
| `NCI_Core.py` | `BIT_RATE_TEXT` | [L324](../../nci_decoder/nfc_forum_2_0_pkg/NCI_Core.py#L324) | `CORE_SET_CONFIG_CMD`, `CORE_GET_CONFIG_RSP`（經 `VALUE_OF_CFG_PARA`） |
| `RF_Management.py` | `RF_INTF_ACTIVATED_NTF` | [L385](../../nci_decoder/nfc_forum_2_0_pkg/RF_Management.py#L385), [L386](../../nci_decoder/nfc_forum_2_0_pkg/RF_Management.py#L386) | — |
| `RF_Management.py` | `RF_PARAMETER_UPDATE_CMD` | [L537](../../nci_decoder/nfc_forum_2_0_pkg/RF_Management.py#L537), [L539](../../nci_decoder/nfc_forum_2_0_pkg/RF_Management.py#L539) | — |

| 值 (hex) | 意義 |
|---|---|
| `00` | 106 Kbit/s |
| `01` | 212 Kbit/s |
| `02` | 424 Kbit/s |
| `03` | 848 Kbit/s |
| `04` | 1695 Kbit/s |
| `05` | 3390 Kbit/s |
| `06` | 6780 Kbit/s |
| `20` | 26 Kbit/s |
| `80-FE` | For proprietary use |

實作備註：

- ✅ 已修正（2026-10）：`RF_INTF_ACTIVATED_NTF`、`RF_PARAMETER_UPDATE_CMD` 與 `VALUE_OF_CFG_PARA`（經 `BIT_RATE_TEXT`）都以 `lookup` 查表，`80-FE` 範圍 key 可命中。
- ✅ 已修正（2026-10）：`VALUE_OF_CFG_PARA` 改用 `BIT_RATE_TEXT`，只有 `80`~`FE` 顯示 `For proprietary use`，其他未列出值（如 `07`）顯示 `RFU`，與 RF_Management 一致。
- `VALUE_OF_CFG_PARA` 只對 `PF_BIT_RATE`(18)、`PI_BIT_RATE`(21)、`LB_BIT_RATE`(3E)、`LI_A_BIT_RATE`(5B)、`PACM_BIT_RATE`(68) 使用此表。

<a id="tbl_rf_proto"></a>
## tbl_rf_proto

| 項目 | 值 |
|---|---|
| Spec Table | Table 133: RF Protocols（p.185） |
| 程式 `name` | `Table 133: RF Protocols:` |
| 定義位置 | [`__table__.py:60`](../../nci_decoder/nfc_forum_2_0_pkg/__table__.py#L60)（Global Table 區段） |
| key 型別 | hex 字串（2 字元，或 `XX-YY` 範圍） |

使用的 handler：

| 檔案 | 函式 | 行號 | 經由 helper 呼叫的 handler |
|---|---|---|---|
| `NCI_Core.py` | `CORE_CONN_CREATE_CMD` | [L201](../../nci_decoder/nfc_forum_2_0_pkg/NCI_Core.py#L201) | — |
| `RF_Management.py` | `RF_DISCOVER_MAP_CMD` | [L20](../../nci_decoder/nfc_forum_2_0_pkg/RF_Management.py#L20) | — |
| `RF_Management.py` | `LISTEN_MODE_ROUTING_INFO` | [L78](../../nci_decoder/nfc_forum_2_0_pkg/RF_Management.py#L78) | `RF_SET_LISTEN_MODE_ROUTING_CMD`, `RF_GET_LISTEN_MODE_ROUTING_NTF` |
| `RF_Management.py` | `RF_DISCOVER_NTF` | [L318](../../nci_decoder/nfc_forum_2_0_pkg/RF_Management.py#L318) | — |
| `RF_Management.py` | `RF_DISCOVER_SELECT_CMD` | [L339](../../nci_decoder/nfc_forum_2_0_pkg/RF_Management.py#L339) | — |
| `RF_Management.py` | `RF_INTF_ACTIVATED_NTF` | [L373](../../nci_decoder/nfc_forum_2_0_pkg/RF_Management.py#L373) | — |
| `RF_Management.py` | `RF_NFCEE_ACTION_NTF` | [L479](../../nci_decoder/nfc_forum_2_0_pkg/RF_Management.py#L479) | — |
| `RF_Management.py` | `RF_NFCEE_DISCOVERY_REQ_NTF` | [L513](../../nci_decoder/nfc_forum_2_0_pkg/RF_Management.py#L513) | — |

| 值 (hex) | 意義 |
|---|---|
| `00` | UNDETERMINED |
| `01` | T1T |
| `02` | T2T |
| `03` | T3T |
| `04` | ISO-DEP |
| `05` | NFC-DEP |
| `06` | T5T |
| `07` | NDEF |
| `80-FE` | For proprietary use |

實作備註：

- ✅ 已修正（2026-10）：所有呼叫端改用 `lookup`，`0x80`~`0xFE` 顯示 `For proprietary use`。

<a id="tbl_nfcee_proto"></a>
## tbl_nfcee_proto

| 項目 | 值 |
|---|---|
| Spec Table | Table 136: NFCEE Protocols / Interfaces（p.186） |
| 程式 `name` | `Table 136: NFCEE Protocols / Interfaces:` |
| 定義位置 | [`__table__.py:74`](../../nci_decoder/nfc_forum_2_0_pkg/__table__.py#L74)（Global Table 區段） |
| key 型別 | hex 字串（2 字元，或 `XX-YY` 範圍） |

使用的 handler：

| 檔案 | 函式 | 行號 | 經由 helper 呼叫的 handler |
|---|---|---|---|
| `NCI_Core.py` | `CORE_CONN_CREATE_CMD` | [L209](../../nci_decoder/nfc_forum_2_0_pkg/NCI_Core.py#L209) | — |
| `NFCEE_Management.py` | `NFCEE_DISCOVER_NTF` | [L51](../../nci_decoder/nfc_forum_2_0_pkg/NFCEE_Management.py#L51) | — |

| 值 (hex) | 意義 |
|---|---|
| `00` | APDU |
| `01` | RFU |
| `02` | Type 3 Tag Command Set |
| `03` | Transparent |
| `04-7F` | RFU |
| `80-FE` | For proprietary use |
| `FF` | RFU |

實作備註：

- ✅ 已修正（2026-10）：`CORE_CONN_CREATE_CMD`、`NFCEE_DISCOVER_NTF` 改用 `lookup`，`04-7F` 顯示 `RFU`、`80-FE` 顯示 `For proprietary use`（`62 00 06 00 00 01 80 00 00` 輸出 `For proprietary use (80)`）。

<a id="tbl_nfcee_id"></a>
## tbl_nfcee_id

| 項目 | 值 |
|---|---|
| Spec Table | Table 116: NFCEE IDs（p.155） |
| 程式 `name` | `Table 116: NFCEE IDs:` |
| 定義位置 | [`__table__.py:86`](../../nci_decoder/nfc_forum_2_0_pkg/__table__.py#L86)（Global Table 區段） |
| key 型別 | hex 字串（2 字元，或 `XX-YY` 範圍） |

使用的 handler：

| 檔案 | 函式 | 行號 | 經由 helper 呼叫的 handler |
|---|---|---|---|
| `NCI_Core.py` | `CORE_CONN_CREATE_CMD` | [L205](../../nci_decoder/nfc_forum_2_0_pkg/NCI_Core.py#L205) | — |
| `RF_Management.py` | `LISTEN_MODE_ROUTING_INFO` | [L61](../../nci_decoder/nfc_forum_2_0_pkg/RF_Management.py#L61), [L61](../../nci_decoder/nfc_forum_2_0_pkg/RF_Management.py#L61) | `RF_SET_LISTEN_MODE_ROUTING_CMD`, `RF_GET_LISTEN_MODE_ROUTING_NTF` |
| `RF_Management.py` | `RF_NFCEE_ACTION_NTF` | [L463](../../nci_decoder/nfc_forum_2_0_pkg/RF_Management.py#L463), [L463](../../nci_decoder/nfc_forum_2_0_pkg/RF_Management.py#L463) | — |
| `RF_Management.py` | `RF_NFCEE_DISCOVERY_REQ_NTF` | [L495](../../nci_decoder/nfc_forum_2_0_pkg/RF_Management.py#L495), [L495](../../nci_decoder/nfc_forum_2_0_pkg/RF_Management.py#L495) | — |
| `RF_Management.py` | `RF_SET_FORCED_NFCEE_ROUTING_CMD` | [L669](../../nci_decoder/nfc_forum_2_0_pkg/RF_Management.py#L669), [L669](../../nci_decoder/nfc_forum_2_0_pkg/RF_Management.py#L669) | — |
| `NFCEE_Management.py` | `NFCEE_DISCOVER_NTF` | [L30](../../nci_decoder/nfc_forum_2_0_pkg/NFCEE_Management.py#L30), [L30](../../nci_decoder/nfc_forum_2_0_pkg/NFCEE_Management.py#L30) | — |
| `NFCEE_Management.py` | `NFCEE_MODE_SET_CMD` | [L84](../../nci_decoder/nfc_forum_2_0_pkg/NFCEE_Management.py#L84), [L84](../../nci_decoder/nfc_forum_2_0_pkg/NFCEE_Management.py#L84) | — |
| `NFCEE_Management.py` | `NFCEE_STATUS_NTF` | [L113](../../nci_decoder/nfc_forum_2_0_pkg/NFCEE_Management.py#L113), [L113](../../nci_decoder/nfc_forum_2_0_pkg/NFCEE_Management.py#L113) | — |
| `NFCEE_Management.py` | `NFCEE_POWER_AND_LINK_CNTRL_CMD` | [L124](../../nci_decoder/nfc_forum_2_0_pkg/NFCEE_Management.py#L124), [L124](../../nci_decoder/nfc_forum_2_0_pkg/NFCEE_Management.py#L124) | — |

| 值 (hex) | 意義 |
|---|---|
| `00` | DH-NFCEE |
| `01` | HCI-NTWK-NFCEE (RFU) |
| `02-0F` | (Static IDs) |
| `10-7F` | (NFCEE) |
| `80-FE` | (HCI-NFCEE) |
| `FF` | (RFU) |

實作備註：

- RF_Management / NFCEE_Management 的呼叫端都同時做「精確 key 查表」與「`find_range_key` 範圍查表」，兩個結果並列輸出（查不到者為空字串）。`LISTEN_MODE_ROUTING_INFO` 的精確查表 fallback 為原始 hex 值；`RF_SET_FORCED_NFCEE_ROUTING_CMD` 也是精確 + 範圍並列。
- ✅ 已修正（2026-10）：`CORE_CONN_CREATE_CMD` 的 NFCEE ID 改用此表（`lookup`，並去掉表值外層括號，如 `HCI-NFCEE (80)`），不再以 if/elif 硬寫。

<a id="tbl_rf_if"></a>
## tbl_rf_if

| 項目 | 值 |
|---|---|
| Spec Table | Table 134: RF Interfaces（p.185） |
| 程式 `name` | `Table 134: RF Interfaces:` |
| 定義位置 | [`__table__.py:97`](../../nci_decoder/nfc_forum_2_0_pkg/__table__.py#L97)（Global Table 區段） |
| key 型別 | hex 字串（2 字元，或 `XX-YY` 範圍） |

使用的 handler：

| 檔案 | 函式 | 行號 | 經由 helper 呼叫的 handler |
|---|---|---|---|
| `NCI_Core.py` | `CORE_INIT_RSP` | [L119](../../nci_decoder/nfc_forum_2_0_pkg/NCI_Core.py#L119) | — |
| `RF_Management.py` | `RF_DISCOVER_MAP_CMD` | [L22](../../nci_decoder/nfc_forum_2_0_pkg/RF_Management.py#L22) | — |
| `RF_Management.py` | `RF_DISCOVER_SELECT_CMD` | [L340](../../nci_decoder/nfc_forum_2_0_pkg/RF_Management.py#L340) | — |
| `RF_Management.py` | `RF_INTF_ACTIVATED_NTF` | [L372](../../nci_decoder/nfc_forum_2_0_pkg/RF_Management.py#L372) | — |

| 值 (hex) | 意義 |
|---|---|
| `00` | NFCEE Direct |
| `01` | Frame |
| `02` | ISO-DEP |
| `03` | NFC-DEP |
| `06` | NDEF |
| `80-FE` | For proprietary use |

實作備註：

- ✅ 已修正（2026-10）：所有呼叫端改用 `lookup`，`0x80`~`0xFE` 顯示 `For proprietary use`。
- ✅ 已修正（2026-10）：`RF_DISCOVER_SELECT_CMD` 印 RF Interface 時，括號內改印 `rf_if` 本身。
- ✅ 已修正（2026-10）：`RF_INTF_ACTIVATED_NTF` 改以 RF Interface 的 hex code（而非查表結果字串）判斷 Activation Parameters 的解析分支。

<a id="tbl_rf_if_exten"></a>
## tbl_rf_if_exten

| 項目 | 值 |
|---|---|
| Spec Table | Table 135: RF Interface Extensions（p.186） |
| 程式 `name` | `Table 135: RF Interface Extensions:` |
| 定義位置 | [`__table__.py:108`](../../nci_decoder/nfc_forum_2_0_pkg/__table__.py#L108)（Global Table 區段） |
| key 型別 | hex 字串（2 字元，或 `XX-YY` 範圍） |

使用的 handler：

| 檔案 | 函式 | 行號 | 經由 helper 呼叫的 handler |
|---|---|---|---|
| `NCI_Core.py` | `CORE_INIT_RSP` | [L121](../../nci_decoder/nfc_forum_2_0_pkg/NCI_Core.py#L121) | — |
| `RF_Management.py` | `RF_INTF_EXT_START_CMD` | [L571](../../nci_decoder/nfc_forum_2_0_pkg/RF_Management.py#L571) | — |
| `RF_Management.py` | `RF_INTF_EXT_STOP_CMD` | [L592](../../nci_decoder/nfc_forum_2_0_pkg/RF_Management.py#L592) | — |

| 值 (hex) | 意義 |
|---|---|
| `00` | Frame Aggregated RF Interface Extension |
| `01` | LLCP Symmetry RF Interface Extension |
| `80-FE` | For proprietary use |

實作備註：

- 未列出的值顯示 `RFU`；`80-FE` 顯示 `For proprietary use`（2026-12 依規格補上，之前顯示 `RFU`）。

<a id="tbl_conn_id"></a>
## tbl_conn_id

| 項目 | 值 |
|---|---|
| Spec Table | Table 4: Conn ID（p.28） |
| 程式 `name` | `Table 4: Conn ID` |
| 定義位置 | [`__table__.py:122`](../../nci_decoder/nfc_forum_2_0_pkg/__table__.py#L122)（NCI_Core Table 區段） |
| key 型別 | 4-bit 二進位字串 |

使用的 handler：

| 檔案 | 函式 | 行號 | 經由 helper 呼叫的 handler |
|---|---|---|---|
| `NCI_Core.py` | `CONN_ID_TEXT` | [L320](../../nci_decoder/nfc_forum_2_0_pkg/NCI_Core.py#L320) | `CORE_CONN_CREATE_RSP`, `CORE_CONN_CLOSE_CMD`, `CORE_CONN_CREDITS_NTF`, `CORE_INTERFACE_ERROR_NTF` |

| 值 (bin) | 意義 |
|---|---|
| `0000` | Static: DH -- Remote NFC Endpoint |
| `0001` | Static: DH -- HCI Network |
| `0010-1111` | Dynamically assigned |

實作備註：

- key 為 **4-bit 二進位字串**（非 hex）。呼叫端把 Conn ID byte 轉成 8-bit 二進位後取低 4 bits 查表；`0010-1111` 這個 key 不會被 `.get` 命中，實際由 fallback 字串 `"Dynamically assigned by the NFCC"` 呈現。
- DATA packet 的 Conn ID 由 `Decoder_Main.py` 以 if/else 硬編碼處理，不使用此表。

<a id="tbl_rst_trig"></a>
## tbl_rst_trig

| 項目 | 值 |
|---|---|
| Spec Table | Table 5: Control Messages to Reset the NFCC（其中 CORE_RESET_NTF 的 Reset Trigger 欄位）（p.29） |
| 程式 `name` | `Table 5: Control Messages to Reset the NFCC:` |
| 定義位置 | [`__table__.py:135`](../../nci_decoder/nfc_forum_2_0_pkg/__table__.py#L135)（NCI_Core Table 區段） |
| key 型別 | hex 字串（2 字元，或 `XX-YY` 範圍） |

使用的 handler：

| 檔案 | 函式 | 行號 | 經由 helper 呼叫的 handler |
|---|---|---|---|
| `NCI_Core.py` | `CORE_RESET_NTF` | [L38](../../nci_decoder/nfc_forum_2_0_pkg/NCI_Core.py#L38) | — |

| 值 (hex) | 意義 |
|---|---|
| `00` | Unrecoverable error occurred in the NFCC |
| `01` | NFCC was powered on |
| `02` | CORE_RESET_CMD |
| `A0-FF` | For proprietary use |

實作備註：

- 未列出的值顯示 `RFU`；`A0-FF` 顯示 `For proprietary use`（2026-12 依規格補上，之前顯示 `RFU`）。原始碼中另有被註解掉的 `tbl_rst_msg`（內容與 `tbl_cfg_status` 相同），未生效。

<a id="tbl_nci_ver"></a>
## tbl_nci_ver

| 項目 | 值 |
|---|---|
| Spec Table | Table 6: NCI Version（p.30） |
| 程式 `name` | `Table 6: NCI Version:` |
| 定義位置 | [`__table__.py:144`](../../nci_decoder/nfc_forum_2_0_pkg/__table__.py#L144)（NCI_Core Table 區段） |
| key 型別 | hex 字串（2 字元，或 `XX-YY` 範圍） |

使用的 handler：

| 檔案 | 函式 | 行號 | 經由 helper 呼叫的 handler |
|---|---|---|---|
| `NCI_Core.py` | `CORE_RESET_NTF` | [L40](../../nci_decoder/nfc_forum_2_0_pkg/NCI_Core.py#L40) | — |

| 值 (hex) | 意義 |
|---|---|
| `10` | 1.0 |
| `11` | 1.1 |
| `20` | 2.0 |

實作備註：

- 精確查表，未列出值顯示 `RFU`。

<a id="tbl_cfg_status"></a>
## tbl_cfg_status

| 項目 | 值 |
|---|---|
| Spec Table | Table 7: Configuration Status（p.30） |
| 程式 `name` | `Table 7: Configuration Status:` |
| 定義位置 | [`__table__.py:152`](../../nci_decoder/nfc_forum_2_0_pkg/__table__.py#L152)（NCI_Core Table 區段） |
| key 型別 | hex 字串（2 字元，或 `XX-YY` 範圍） |

使用的 handler：

| 檔案 | 函式 | 行號 | 經由 helper 呼叫的 handler |
|---|---|---|---|
| `NCI_Core.py` | `CORE_RESET_CMD` | [L15](../../nci_decoder/nfc_forum_2_0_pkg/NCI_Core.py#L15) | — |
| `NCI_Core.py` | `CORE_RESET_NTF` | [L39](../../nci_decoder/nfc_forum_2_0_pkg/NCI_Core.py#L39) | — |

| 值 (hex) | 意義 |
|---|---|
| `00` | Keep Config |
| `01` | Reset Config |

實作備註：

- `CORE_RESET_CMD` 用它解讀 Reset Type，`CORE_RESET_NTF` 用它解讀 Configuration Status（原始碼註解「same as table 7」）。

<a id="tbl_nfcc_feat_oct1"></a>
## tbl_nfcc_feat_oct1

| 項目 | 值 |
|---|---|
| Spec Table | Table 10: NFCC Features（Octet 1）（p.34） |
| 程式 `name` | `Table 10: NFCC Features:` |
| 定義位置 | [`__table__.py:159`](../../nci_decoder/nfc_forum_2_0_pkg/__table__.py#L159)（NCI_Core Table 區段） |
| key 型別 | int（bit 位置） |

使用的 handler：

| 檔案 | 函式 | 行號 | 經由 helper 呼叫的 handler |
|---|---|---|---|
| `NCI_Core.py` | `CORE_INIT_RSP` | [L94](../../nci_decoder/nfc_forum_2_0_pkg/NCI_Core.py#L94) | — |

| Bit | 意義 |
|---|---|
| bit 6 | Forced NFCEE routing |
| bit 5 | APDU Pattern based routing |
| bit 4 | System Code based routing |
| bit 3 | AID based routing |
| bit 2 | Protocol based routing |
| bit 1 | Technology based routing |

實作備註：

- key 為 **int bit 位置**。`CORE_INIT_RSP` 對 NFCC Features 第 2 個 byte（輸出標示 `Octet 1`）由 bit 6 往 bit 1 逐一查表，bit = 1 印 `Support`，否則 `Not support`。bit 7 與 bit 0 不解析。

<a id="tbl_nfcc_feat_oct2"></a>
## tbl_nfcc_feat_oct2

| 項目 | 值 |
|---|---|
| Spec Table | Table 10: NFCC Features（Octet 2）（p.34） |
| 程式 `name` | `Table 10: NFCC Features:` |
| 定義位置 | [`__table__.py:170`](../../nci_decoder/nfc_forum_2_0_pkg/__table__.py#L170)（NCI_Core Table 區段） |
| key 型別 | int（bit 位置） |

使用的 handler：

| 檔案 | 函式 | 行號 | 經由 helper 呼叫的 handler |
|---|---|---|---|
| `NCI_Core.py` | `CORE_INIT_RSP` | [L96](../../nci_decoder/nfc_forum_2_0_pkg/NCI_Core.py#L96) | — |

| Bit | 意義 |
|---|---|
| bit 3 | RF Cfg in Switched Off State |
| bit 2 | Switched On Sub-Mode States |
| bit 1 | Switched Off State |
| bit 0 | Battery Off State |

實作備註：

- key 為 **int bit 位置**。`CORE_INIT_RSP` 對 NFCC Features 第 3 個 byte（輸出標示 `Octet 2`）由 bit 3 往 bit 0 逐一查表，bit = 1 印 `Support`，否則 `Not support`。bit 7~4 不解析。

<a id="tbl_dest_type"></a>
## tbl_dest_type

| 項目 | 值 |
|---|---|
| Spec Table | Table 13: Destination Types（p.39） |
| 程式 `name` | `Table 13: Destination Types:` |
| 定義位置 | [`__table__.py:179`](../../nci_decoder/nfc_forum_2_0_pkg/__table__.py#L179)（NCI_Core Table 區段） |
| key 型別 | hex 字串（2 字元，或 `XX-YY` 範圍） |

使用的 handler：

| 檔案 | 函式 | 行號 | 經由 helper 呼叫的 handler |
|---|---|---|---|
| `NCI_Core.py` | `CORE_CONN_CREATE_CMD` | [L192](../../nci_decoder/nfc_forum_2_0_pkg/NCI_Core.py#L192) | — |

| 值 (hex) | 意義 |
|---|---|
| `01` | NFCC Loopback |
| `02` | Remote NFC Endpoint |
| `03` | NFCEE |
| `C1-FE` | For proprietary use |

實作備註：

- 未列出的值顯示 `RFU`；`C1-FE` 顯示 `For proprietary use`（2026-12 依規格補上，之前顯示 `RFU`）。

<a id="tbl_init_credits"></a>
## tbl_init_credits

| 項目 | 值 |
|---|---|
| Spec Table | Table 15: Initial Number of Credits |
| 程式 `name` | `Table 15: Initial Number of Credits:` |
| 定義位置 | [`__table__.py:188`](../../nci_decoder/nfc_forum_2_0_pkg/__table__.py#L188)（NCI_Core Table 區段） |
| key 型別 | hex 字串（2 字元，或 `XX-YY` 範圍） |

使用的 handler：

| 檔案 | 函式 | 行號 | 經由 helper 呼叫的 handler |
|---|---|---|---|
| `NCI_Core.py` | `CORE_CONN_CREATE_RSP` | [L227](../../nci_decoder/nfc_forum_2_0_pkg/NCI_Core.py#L227), [L227](../../nci_decoder/nfc_forum_2_0_pkg/NCI_Core.py#L227) | — |

| 值 (hex) | 意義 |
|---|---|
| `FF` | Data flow control is not used |

實作備註：

- 以 `num_credits in tbl_init_credits` 判斷：命中（`FF`）印表中字串，否則印十進位數值。

<a id="tbl_d_spec_type"></a>
## tbl_d_spec_type

| 項目 | 值 |
|---|---|
| Spec Table | Table 16: Destination-specific Parameters（p.40） |
| 程式 `name` | `Table 16: Destination-specific Parameters:` |
| 定義位置 | [`__table__.py:194`](../../nci_decoder/nfc_forum_2_0_pkg/__table__.py#L194)（NCI_Core Table 區段） |
| key 型別 | hex 字串（2 字元，或 `XX-YY` 範圍） |

使用的 handler：

| 檔案 | 函式 | 行號 | 經由 helper 呼叫的 handler |
|---|---|---|---|
| `NCI_Core.py` | `CORE_CONN_CREATE_CMD` | [L194](../../nci_decoder/nfc_forum_2_0_pkg/NCI_Core.py#L194) | — |

| 值 (hex) | 意義 |
|---|---|
| `00` | RF Discovery ID + RF Protocol |
| `01` | NFCEE ID + NFCEE Interface Protocol |
| `A0-FF` | For proprietary use |

實作備註：

- 未列出的值顯示 `RFU`；`A0-FF` 顯示 `For proprietary use`（2026-12 依規格補上，之前顯示 `RFU`）。

<a id="tbl_cfg_para"></a>
## tbl_cfg_para

| 項目 | 值 |
|---|---|
| Spec Table | Table 138: Configuration Parameter Tags（p.187） |
| 程式 `name` | `Table 138: Configuration Parameter Tags:` |
| 定義位置 | [`__table__.py:202`](../../nci_decoder/nfc_forum_2_0_pkg/__table__.py#L202)（NCI_Core Table 區段） |
| key 型別 | hex 字串（2 字元，或 `XX-YY` 範圍） |

使用的 handler：

| 檔案 | 函式 | 行號 | 經由 helper 呼叫的 handler |
|---|---|---|---|
| `NCI_Core.py` | `CORE_SET_CONFIG_CMD` | [L125](../../nci_decoder/nfc_forum_2_0_pkg/NCI_Core.py#L125) | — |
| `NCI_Core.py` | `CORE_SET_CONFIG_RSP` | [L150](../../nci_decoder/nfc_forum_2_0_pkg/NCI_Core.py#L150) | — |
| `NCI_Core.py` | `CORE_GET_CONFIG_CMD` | [L163](../../nci_decoder/nfc_forum_2_0_pkg/NCI_Core.py#L163) | — |
| `NCI_Core.py` | `CORE_GET_CONFIG_RSP` | [L167](../../nci_decoder/nfc_forum_2_0_pkg/NCI_Core.py#L167) | — |

| 值 (hex) | 意義 |
|---|---|
| `00` | TOTAL_DURATION |
| `01` | RFU |
| `02` | CON_DISCOVERY_PARAM |
| `03` | POWER_STATE |
| `04-07` | RFU |
| `08` | PA_BAIL_OUT |
| `09` | PA_DEVICES_LIMIT |
| `0A-0F` | RFU |
| `10` | PB_AFI |
| `11` | PB_BAIL_OUT |
| `12` | PB_ATTRIB_PARAM1 |
| `13` | PB_SENSB_REQ_PARAM |
| `14` | PB_DEVICES_LIMIT |
| `15-17` | RFU |
| `18` | PF_BIT_RATE |
| `19` | PF_BAIL_OUT |
| `1A` | PF_DEVICES_LIMIT |
| `1B-1F` | RFU |
| `20` | PI_B_H_INFO |
| `21` | PI_BIT_RATE |
| `22-27` | RFU |
| `28` | PN_NFC_DEP_PSL |
| `29` | PN_ATR_REQ_GEN_BYTES |
| `2A` | PN_ATR_REQ_CONFIG |
| `2B-2E` | RFU |
| `2F` | PV_DEVICES_LIMIT |
| `30` | LA_BIT_FRAME_SDD |
| `31` | LA_PLATFORM_CONFIG |
| `32` | LA_SEL_INFO |
| `33` | LA_NFCID1 |
| `34-37` | RFU |
| `38` | LB_SENSB_INFO |
| `39` | LB_NFCID0 |
| `3A` | LB_APPLICATION_DATA |
| `3B` | LB_SFGI |
| `3C` | LB_FWI_ADC_FO |
| `3D` | RFU |
| `3E` | LB_BIT_RATE |
| `3F` | RFU |
| `40` | LF_T3T_IDENTIFIERS_1 |
| `41` | LF_T3T_IDENTIFIERS_2 |
| `42` | LF_T3T_IDENTIFIERS_3 |
| `43` | LF_T3T_IDENTIFIERS_4 |
| `44` | LF_T3T_IDENTIFIERS_5 |
| `45` | LF_T3T_IDENTIFIERS_6 |
| `46` | LF_T3T_IDENTIFIERS_7 |
| `47` | LF_T3T_IDENTIFIERS_8 |
| `48` | LF_T3T_IDENTIFIERS_9 |
| `49` | LF_T3T_IDENTIFIERS_10 |
| `4A` | LF_T3T_IDENTIFIERS_11 |
| `4B` | LF_T3T_IDENTIFIERS_12 |
| `4C` | LF_T3T_IDENTIFIERS_13 |
| `4D` | LF_T3T_IDENTIFIERS_14 |
| `4E` | LF_T3T_IDENTIFIERS_15 |
| `4F` | LF_T3T_IDENTIFIERS_16 |
| `51` | RFU |
| `52` | LF_T3T_MAX |
| `53` | LF_T3T_FLAGS |
| `55` | LF_T3T_RD_ALLOWED |
| `50` | LF_PROTOCOL_TYPE |
| `54` | RFU |
| `56-57` | RFU |
| `58` | LI_A_RATS_TB1 |
| `59` | LI_A_HIST_BY |
| `5A` | LI_B_H_INFO_RESP |
| `5B` | LI_A_BIT_RATE |
| `5C` | LI_A_RATS_TC1 |
| `5D-5F` | RFU |
| `60` | LN_WT |
| `61` | LN_ATR_RES_GEN_BYTES |
| `62` | LN_ATR_RES_CONFIG |
| `63-67` | RFU |
| `68` | PACM_BIT_RATE |
| `69-7F` | RFU |
| `80` | RF_FIELD_INFO |
| `81` | RF_NFCEE_ACTION |
| `82` | NFCDEP_OP |
| `83` | LLCP_VERSION |
| `84` | RFU |
| `85` | NFCC_CONFIG_CONTROL |
| `86-9F` | RFU |
| `A0-FE` | Reserved |
| `FF` | RFU |

實作備註：

- ✅ 已修正（2026-10）：所有呼叫端改用 `lookup`，範圍 key（如 `04-07`、`A0-FE`）可命中（例如 `A0` 顯示 `Reserved`）。
- `LF_T3T_*` 區段的 `51`/`52`/`53`/`55` 與 NFC-F 區段的 `50`/`54`/`56-57` 在原始碼中交錯排列，但 key 值各自唯一。

<a id="tbl_rf_field_status"></a>
## tbl_rf_field_status

| 項目 | 值 |
|---|---|
| Spec Table | Table 22: RF Field Status |
| 程式 `name` | `Table 22: RF Field Status:` |
| 定義位置 | [`__table__.py:315`](../../nci_decoder/nfc_forum_2_0_pkg/__table__.py#L315)（RF_Management Table 區段） |
| key 型別 | hex 字串（2 字元，或 `XX-YY` 範圍） |

使用的 handler：

| 檔案 | 函式 | 行號 | 經由 helper 呼叫的 handler |
|---|---|---|---|
| `RF_Management.py` | `RF_FIELD_INFO_NTF` | [L426](../../nci_decoder/nfc_forum_2_0_pkg/RF_Management.py#L426), [L426](../../nci_decoder/nfc_forum_2_0_pkg/RF_Management.py#L426) | — |

| 值 (hex) | 意義 |
|---|---|
| `00` | No Operating field generated by Remote NFC Endpoint. |
| `01` | Operating field generated by Remote NFC Endpoint. |

實作備註：

- ✅ 已修正（2026-10）：查無時改印 `RFU (xx)`，不再 fallback 成 `00` 的文字。

<a id="tbl_mode"></a>
## tbl_mode

| 項目 | 值 |
|---|---|
| Spec Table | Table 49: Value Field for Mode（p.74） |
| 程式 `name` | `Table 49: Value Field for Mode:` |
| 定義位置 | [`__table__.py:322`](../../nci_decoder/nfc_forum_2_0_pkg/__table__.py#L322)（RF_Management Table 區段） |
| key 型別 | hex 字串（2 字元，或 `XX-YY` 範圍） |

使用的 handler：

| 檔案 | 函式 | 行號 | 經由 helper 呼叫的 handler |
|---|---|---|---|
| `RF_Management.py` | `RF_DISCOVER_MAP_CMD` | [L21](../../nci_decoder/nfc_forum_2_0_pkg/RF_Management.py#L21) | — |

| 值 (hex) | 意義 |
|---|---|
| `00` | Error |
| `01` | Polling |
| `02` | Listen |
| `03` | Listen/Polling |

實作備註：

- 精確查表，未列出值顯示 `RFU`。

<a id="tbl_more"></a>
## tbl_more

| 項目 | 值 |
|---|---|
| Spec Table | Table 51: More field values（p.78） |
| 程式 `name` | `Table 51: More field values:` |
| 定義位置 | [`__table__.py:331`](../../nci_decoder/nfc_forum_2_0_pkg/__table__.py#L331)（RF_Management Table 區段） |
| key 型別 | hex 字串（2 字元，或 `XX-YY` 範圍） |

使用的 handler：

| 檔案 | 函式 | 行號 | 經由 helper 呼叫的 handler |
|---|---|---|---|
| `RF_Management.py` | `LISTEN_MODE_ROUTING_INFO` | [L46](../../nci_decoder/nfc_forum_2_0_pkg/RF_Management.py#L46) | `RF_SET_LISTEN_MODE_ROUTING_CMD`, `RF_GET_LISTEN_MODE_ROUTING_NTF` |

| 值 (hex) | 意義 |
|---|---|
| `00` | Last Message |
| `01` | More Message(s) to follow |

實作備註：

- 精確查表，未列出值顯示 `RFU`。

<a id="tbl_l_mode_routing_entry_type"></a><a id="tbl_L_mode_routing_entry_type"></a>
## tbl_L_mode_routing_entry_type

| 項目 | 值 |
|---|---|
| Spec Table | Table 53: Listen Mode Routing Entry Types（p.79） |
| 程式 `name` | `Table 53: Listen Mode Routing Entry Types:` |
| 定義位置 | [`__table__.py:348`](../../nci_decoder/nfc_forum_2_0_pkg/__table__.py#L348)（RF_Management Table 區段） |
| key 型別 | 單一 hex 字元 |

使用的 handler：

| 檔案 | 函式 | 行號 | 經由 helper 呼叫的 handler |
|---|---|---|---|
| `RF_Management.py` | `LISTEN_MODE_ROUTING_INFO` | [L49](../../nci_decoder/nfc_forum_2_0_pkg/RF_Management.py#L49) | `RF_SET_LISTEN_MODE_ROUTING_CMD`, `RF_GET_LISTEN_MODE_ROUTING_NTF` |

| 值 (hex) | 意義 |
|---|---|
| `0` | Technology-based routing entry |
| `1` | Protocol-based routing entry |
| `2` | AID-based routing entry |
| `3` | System Code-based routing entry |
| `4` | APDU Pattern-based routing entry |
| `A` | For proprietary use |
| `B` | For proprietary use |
| `C` | For proprietary use |
| `D` | For proprietary use |
| `E` | For proprietary use |
| `F` | For proprietary use |

實作備註：

- key 為**單一 hex 字元**。呼叫端取 Qualifier-Type byte 的低 4 bits（`q_type[1:2]`）查表；高 4 bits 的 Qualifier（Table 52）由程式以 bit 判斷硬編碼處理。
- `A`~`F` 顯示 `For proprietary use`（2026-12 依規格補上）；`5`~`9` 顯示 `RFU`。因為 key 只有一個字元，範圍查表不適用，所以六個值逐一列出。

<a id="tbl_pwr_state"></a>
## tbl_pwr_state

| 項目 | 值 |
|---|---|
| Spec Table | Table 59: Value Field for Power State（p.81） |
| 程式 `name` | `Table 59: Value Field for Power State:` |
| 定義位置 | [`__table__.py:410`](../../nci_decoder/nfc_forum_2_0_pkg/__table__.py#L410)（RF_Management Table 區段） |
| key 型別 | int（bit 位置） |

使用的 handler：

| 檔案 | 函式 | 行號 | 經由 helper 呼叫的 handler |
|---|---|---|---|
| `RF_Management.py` | `LISTEN_MODE_ROUTING_INFO` | [L34](../../nci_decoder/nfc_forum_2_0_pkg/RF_Management.py#L34) | `RF_SET_LISTEN_MODE_ROUTING_CMD`, `RF_GET_LISTEN_MODE_ROUTING_NTF` |
| `RF_Management.py` | `RF_SET_FORCED_NFCEE_ROUTING_CMD` | [L669](../../nci_decoder/nfc_forum_2_0_pkg/RF_Management.py#L669) | — |
| `NFCEE_Management.py` | `NFCEE_DISCOVER_NTF` | [L30](../../nci_decoder/nfc_forum_2_0_pkg/NFCEE_Management.py#L30) | — |

| Bit | 意義 |
|---|---|
| bit 5 | Screen Off lock (Sub-State 3) |
| bit 4 | Screen On lock (Sub-State 2) |
| bit 3 | Screen off unlock (Sub-State 1) |
| bit 2 | Battery Off State |
| bit 1 | Switch Off State |
| bit 0 | Switch On State |

實作備註：

- key 為 **int bit 位置**（bit 7、6 在原始碼中被註解為 RFU）。呼叫端由 bit 5 往 bit 0 逐一查表，bit = 1 印 `Apply`，否則 `Not apply`。

<a id="tbl_rf_dis_id"></a>
## tbl_rf_dis_id

| 項目 | 值 |
|---|---|
| Spec Table | Table 67: RF Discovery ID（p.95） |
| 程式 `name` | `Table 67: RF Discovery ID: ` |
| 定義位置 | [`__table__.py:423`](../../nci_decoder/nfc_forum_2_0_pkg/__table__.py#L423)（RF_Management Table 區段） |
| key 型別 | hex 字串（2 字元，或 `XX-YY` 範圍） |

使用的 handler：

| 檔案 | 函式 | 行號 | 經由 helper 呼叫的 handler |
|---|---|---|---|
| `NCI_Core.py` | `CORE_CONN_CREATE_CMD` | [L200](../../nci_decoder/nfc_forum_2_0_pkg/NCI_Core.py#L200) | — |
| `RF_Management.py` | `RF_DISCOVER_NTF` | [L317](../../nci_decoder/nfc_forum_2_0_pkg/RF_Management.py#L317) | — |
| `RF_Management.py` | `RF_DISCOVER_SELECT_CMD` | [L338](../../nci_decoder/nfc_forum_2_0_pkg/RF_Management.py#L338) | — |
| `RF_Management.py` | `RF_INTF_ACTIVATED_NTF` | [L371](../../nci_decoder/nfc_forum_2_0_pkg/RF_Management.py#L371) | — |

| 值 (hex) | 意義 |
|---|---|
| `00` | RFU |
| `01-FF` | Dynamically assigned by the NFCC |
| `FF` | RFU |

實作備註：

- ✅ 已修正（2026-10）：`CORE_CONN_CREATE_CMD` 改用 `lookup`，`01`~`FE` 命中 `01-FF` 顯示 `Dynamically assigned by the NFCC`（`FF` 精確 key 優先，仍為 `RFU`）。
- `RF_DISCOVER_NTF`、`RF_DISCOVER_SELECT_CMD`、`RF_INTF_ACTIVATED_NTF` 仍為 `.get(rf_dis_id, rf_dis_id)`：只有 `00`、`FF` 會命中，其餘值（`01`~`FE`）直接印原始 hex。`01-FF` 與 `FF` 兩個 key 範圍重疊。

<a id="tbl_deactivate_type"></a>
## tbl_deactivate_type

| 項目 | 值 |
|---|---|
| Spec Table | Table 80: Deactivation Types（p.104） |
| 程式 `name` | `Table 80: Deactivation Types:` |
| 定義位置 | [`__table__.py:508`](../../nci_decoder/nfc_forum_2_0_pkg/__table__.py#L508)（RF_Management Table 區段） |
| key 型別 | hex 字串（2 字元，或 `XX-YY` 範圍） |

使用的 handler：

| 檔案 | 函式 | 行號 | 經由 helper 呼叫的 handler |
|---|---|---|---|
| `RF_Management.py` | `RF_DEACTIVATE_CMD` | [L397](../../nci_decoder/nfc_forum_2_0_pkg/RF_Management.py#L397) | — |
| `RF_Management.py` | `RF_DEACTIVATE_NTF` | [L416](../../nci_decoder/nfc_forum_2_0_pkg/RF_Management.py#L416) | — |

| 值 (hex) | 意義 |
|---|---|
| `00` | Idle Mode |
| `01` | Sleep Mode |
| `02` | Sleep_AF Mode |
| `03` | Discovery |
| `04-FF` | RFU |

實作備註：

- ✅ 已修正（2026-10）：改用 `lookup`，`04-FF` 範圍 key 可命中（輸出同為 `RFU`）。

<a id="tbl_deactivate_reason"></a>
## tbl_deactivate_reason

| 項目 | 值 |
|---|---|
| Spec Table | Table 81: Deactivation Reasons（p.105） |
| 程式 `name` | `Table 81: Deactivation Reasons:` |
| 定義位置 | [`__table__.py:518`](../../nci_decoder/nfc_forum_2_0_pkg/__table__.py#L518)（RF_Management Table 區段） |
| key 型別 | hex 字串（2 字元，或 `XX-YY` 範圍） |

使用的 handler：

| 檔案 | 函式 | 行號 | 經由 helper 呼叫的 handler |
|---|---|---|---|
| `RF_Management.py` | `RF_DEACTIVATE_NTF` | [L417](../../nci_decoder/nfc_forum_2_0_pkg/RF_Management.py#L417) | — |

| 值 (hex) | 意義 |
|---|---|
| `00` | DH_Request |
| `01` | Endpoint_Request |
| `02` | RF_Link_Loss |
| `03` | NFC-B_Bad_AFI |
| `04` | DH request failed due to error |
| `05-FF` | RFU |

實作備註：

- ✅ 已修正（2026-10）：改用 `lookup`，`05-FF` 範圍 key 可命中（輸出同為 `RFU`）。

<a id="tbl_nfcee_disc_req_type"></a>
## tbl_nfcee_disc_req_type

| 項目 | 值 |
|---|---|
| Spec Table | Table 85: TLV Coding for RF Discovery Request from NFCEE（p.108） |
| 程式 `name` | `Table 85: TLV Coding for RF Discovery Request from NFCEE:` |
| 定義位置 | [`__table__.py:529`](../../nci_decoder/nfc_forum_2_0_pkg/__table__.py#L529)（RF_Management Table 區段） |
| key 型別 | hex 字串（2 字元，或 `XX-YY` 範圍） |

使用的 handler：

| 檔案 | 函式 | 行號 | 經由 helper 呼叫的 handler |
|---|---|---|---|
| `RF_Management.py` | `RF_NFCEE_DISCOVERY_REQ_NTF` | [L506](../../nci_decoder/nfc_forum_2_0_pkg/RF_Management.py#L506) | — |

| 值 (hex) | 意義 |
|---|---|
| `00` | Added to list |
| `01` | Removed from list |
| `02-7F` | RFU |
| `80-FF` | For proprietary use |

實作備註：

- `RF_NFCEE_DISCOVERY_REQ_NTF` 以 `lookup()` 查表，範圍 key 可正確命中；輸出不附原始 hex。

<a id="tbl_nfcee_ntf_trig"></a>
## tbl_nfcee_ntf_trig

| 項目 | 值 |
|---|---|
| Spec Table | Table 88: Trigger in NFCEE Action Notification（p.109） |
| 程式 `name` | `Table 88: Trigger in NFCEE Action Notification:` |
| 定義位置 | [`__table__.py:538`](../../nci_decoder/nfc_forum_2_0_pkg/__table__.py#L538)（RF_Management Table 區段） |
| key 型別 | hex 字串（2 字元，或 `XX-YY` 範圍） |

使用的 handler：

| 檔案 | 函式 | 行號 | 經由 helper 呼叫的 handler |
|---|---|---|---|
| `RF_Management.py` | `RF_NFCEE_ACTION_NTF` | [L472](../../nci_decoder/nfc_forum_2_0_pkg/RF_Management.py#L472) | — |

| 值 (hex) | 意義 |
|---|---|
| `00` | [ISO/IEC_7816-4] SELECT command with an AID |
| `01` | Protocol-based Route Selection Process (ref to Table 133) |
| `02` | Technology-based Route Selection Process (ref to Table 130) |
| `03` | System Code-based Route Selection Process |
| `04` | APDU Pattern-based Route Selection Process (as defined in Table 58) |
| `05` | Forced NFCEE Routing is used (See Table 130) |
| `06-0F` | RFU |
| `10-7F` | Application specific |
| `80-FF` | RFU |

實作備註：

- `RF_NFCEE_ACTION_NTF` 以 `lookup()` 查表，範圍 key 可正確命中。

<a id="tbl_rf_commu_para_id"></a>
## tbl_rf_commu_para_id

| 項目 | 值 |
|---|---|
| Spec Table | Table 91: TLV Coding for RF Communication Parameter ID（p.117） |
| 程式 `name` | `Table 91: TLV Coding for RF Communication Parameter ID:` |
| 定義位置 | [`__table__.py:553`](../../nci_decoder/nfc_forum_2_0_pkg/__table__.py#L553)（RF_Management Table 區段） |
| key 型別 | hex 字串（2 字元，或 `XX-YY` 範圍） |

使用的 handler：

| 檔案 | 函式 | 行號 | 經由 helper 呼叫的 handler |
|---|---|---|---|
| `RF_Management.py` | `RF_PARAMETER_UPDATE_CMD` | [L528](../../nci_decoder/nfc_forum_2_0_pkg/RF_Management.py#L528) | — |
| `RF_Management.py` | `RF_PARAMETER_UPDATE_RSP` | [L560](../../nci_decoder/nfc_forum_2_0_pkg/RF_Management.py#L560) | — |

| 值 (hex) | 意義 |
|---|---|
| `00` | RF Technology and Mode (coded as defined in Table 131) |
| `01` | Transmit Bit Rate (coded as defined in Table 132) |
| `02` | Receive Bit Rate (coded as defined in Table 132) |
| `03` | NFC-B Data Exchange Configuration (coded as defined in Table 92) |
| `80-FF` | Proprietary |

實作備註：

- ✅ 已修正（2026-10）：改用 `lookup`，`80`~`FF` 顯示 `Proprietary`。
- ✅ 已修正（2026-10）：`02` 的說明字串已改為「coded as defined in Table 132」，與 `RF_PARAMETER_UPDATE_CMD` 實際以 `tbl_bit_rates` 解讀 Rx 值一致。

<a id="tbl_rf_tech"></a>
## tbl_rf_tech

| 項目 | 值 |
|---|---|
| Spec Table | Table 130: RF Technologies（p.183） |
| 程式 `name` | `Table 130: RF Technologies:` |
| 定義位置 | [`__table__.py:563`](../../nci_decoder/nfc_forum_2_0_pkg/__table__.py#L563)（RF_Management Table 區段） |
| key 型別 | hex 字串（2 字元，或 `XX-YY` 範圍） |

使用的 handler：

| 檔案 | 函式 | 行號 | 經由 helper 呼叫的 handler |
|---|---|---|---|
| `RF_Management.py` | `LISTEN_MODE_ROUTING_INFO` | [L71](../../nci_decoder/nfc_forum_2_0_pkg/RF_Management.py#L71) | `RF_SET_LISTEN_MODE_ROUTING_CMD`, `RF_GET_LISTEN_MODE_ROUTING_NTF` |
| `RF_Management.py` | `RF_NFCEE_ACTION_NTF` | [L481](../../nci_decoder/nfc_forum_2_0_pkg/RF_Management.py#L481) | — |

| 值 (hex) | 意義 |
|---|---|
| `00` | NFC_RF_TECHNOLOGY_A |
| `01` | NFC_RF_TECHNOLOGY_B |
| `02` | NFC_RF_TECHNOLOGY_F |
| `03` | NFC_RF_TECHNOLOGY_V |
| `80-FE` | For proprietary use |

實作備註：

- 未列出的值顯示 `RFU`；`80-FE` 顯示 `For proprietary use`（2026-12 依規格補上，之前顯示 `RFU`）。

<a id="tbl_rf_tech_mode"></a>
## tbl_rf_tech_mode

| 項目 | 值 |
|---|---|
| Spec Table | Table 131: RF Technology and Mode（p.184） |
| 程式 `name` | `Table 131: RF Technology and Mode:` |
| 定義位置 | [`__table__.py:573`](../../nci_decoder/nfc_forum_2_0_pkg/__table__.py#L573)（RF_Management Table 區段） |
| key 型別 | hex 字串（2 字元，或 `XX-YY` 範圍） |

使用的 handler：

| 檔案 | 函式 | 行號 | 經由 helper 呼叫的 handler |
|---|---|---|---|
| `RF_Management.py` | `RF_DISCOVER_CMD` | [L151](../../nci_decoder/nfc_forum_2_0_pkg/RF_Management.py#L151) | — |
| `RF_Management.py` | `RF_TECH_SPEC_PARA` | [L178](../../nci_decoder/nfc_forum_2_0_pkg/RF_Management.py#L178) | `RF_DISCOVER_NTF`, `RF_INTF_ACTIVATED_NTF` |
| `RF_Management.py` | `RF_DISCOVER_NTF` | [L319](../../nci_decoder/nfc_forum_2_0_pkg/RF_Management.py#L319) | — |
| `RF_Management.py` | `RF_INTF_ACTIVATED_NTF` | [L374](../../nci_decoder/nfc_forum_2_0_pkg/RF_Management.py#L374), [L384](../../nci_decoder/nfc_forum_2_0_pkg/RF_Management.py#L384) | — |
| `RF_Management.py` | `RF_NFCEE_DISCOVERY_REQ_NTF` | [L512](../../nci_decoder/nfc_forum_2_0_pkg/RF_Management.py#L512) | — |
| `RF_Management.py` | `RF_PARAMETER_UPDATE_CMD` | [L535](../../nci_decoder/nfc_forum_2_0_pkg/RF_Management.py#L535) | — |

| 值 (hex) | 意義 |
|---|---|
| `00` | A_PASSIVE_POLL |
| `01` | B_PASSIVE_POLL |
| `02` | F_PASSIVE_POLL |
| `03` | ACTIVE_POLL |
| `04-05` | RFU |
| `06` | V_PASSIVE_POLL |
| `07-6F` | RFU |
| `70-7F` | Reserved for Proprietary Technologies in Poll Mode |
| `80` | A_PASSIVE_LISTEN |
| `81` | B_PASSIVE_LISTEN |
| `82` | F_PASSIVE_LISTEN |
| `83` | ACTIVE_LISTEN |
| `84-EF` | RFU |
| `F0-FF` | Reserved for Proprietary Technologies in Listen Mode |

實作備註：

- ✅ 已修正（2026-10）：所有呼叫端改用 `lookup`，範圍 key（如 `70-7F`、`F0-FF`）可命中。
- ✅ 已修正（2026-10）：`RF_TECH_SPEC_PARA` 與 `RF_INTF_ACTIVATED_NTF` 改以 RF Technology and Mode 的 hex code 判斷後續參數格式的分支（不受各 vendor 表名稱字串影響）。

<a id="tbl_len_rdu_val"></a>
## tbl_len_rdu_val

| 項目 | 值 |
|---|---|
| Spec Table | Table 137: Length Reduction Values（p.186） |
| 程式 `name` | `Table 137: Length Reduction Value` |
| 定義位置 | [`__table__.py:592`](../../nci_decoder/nfc_forum_2_0_pkg/__table__.py#L592)（RF_Management Table 區段） |
| key 型別 | hex 字串（2 字元，或 `XX-YY` 範圍） |

使用的 handler：

| 檔案 | 函式 | 行號 | 經由 helper 呼叫的 handler |
|---|---|---|---|
| `RF_Management.py` | `ACTIVATION_PARA` | [L296](../../nci_decoder/nfc_forum_2_0_pkg/RF_Management.py#L296), [L296](../../nci_decoder/nfc_forum_2_0_pkg/RF_Management.py#L296) | `RF_INTF_ACTIVATED_NTF` |

| 值 (hex) | 意義 |
|---|---|
| `00` | No PSL_REQ and PSL_RES were exchanged |
| `01` | 254 Bytes |
| `02` | 192 Bytes |
| `03` | 128 Bytes |
| `04` | 64 Bytes |
| `05-FF` | RFU |

實作備註：

- ✅ 已修正（2026-10）：改用 `lookup`，`05-FF` 範圍 key 可命中（輸出同為 `RFU`）；NFC-DEP Poll（Table 102）與 Listen（Table 103）兩個分支現在都會讀 Data Exchange Length Reduction 並查此表。

<a id="tbl_tlv_type"></a>
## tbl_tlv_type

| 項目 | 值 |
|---|---|
| Spec Table | Table 118: TLV Coding for NFCEE Discovery（p.158） |
| 程式 `name` | `Table 118: TLV Coding for NFCEE Discovery:` |
| 定義位置 | [`__table__.py:609`](../../nci_decoder/nfc_forum_2_0_pkg/__table__.py#L609)（NFCEE_Management Table 區段） |
| key 型別 | hex 字串（2 字元，或 `XX-YY` 範圍） |

使用的 handler：

| 檔案 | 函式 | 行號 | 經由 helper 呼叫的 handler |
|---|---|---|---|
| `NFCEE_Management.py` | `NFCEE_DISCOVER_NTF` | [L59](../../nci_decoder/nfc_forum_2_0_pkg/NFCEE_Management.py#L59), [L59](../../nci_decoder/nfc_forum_2_0_pkg/NFCEE_Management.py#L59) | — |

| 值 (hex) | 意義 |
|---|---|
| `00` | Hardware / Registration Identification |
| `01` | ATR Bytes |
| `02` | T3T Command Set Interface Supplementary Information |
| `03` | Host ID in the HCI Network |
| `04` | NDEF |
| `05-9F` | RFU |
| `A0-FF` | For proprietary use |

實作備註：

- `NFCEE_DISCOVER_NTF` 以 `lookup()` 查表，範圍 key 可正確命中。
- ✅ 已修正（2026-10）：原始碼中被註解掉、標為 Table 119 的舊版 `tbl_tlv_type` 已刪除。

<a id="tbl_nfcee_disc_status"></a>
## tbl_nfcee_disc_status

| 項目 | 值 |
|---|---|
| Spec Table | Table 117: NFCEE_DISCOVER_NTF 的 NFCEE Status 欄位（p.156） |
| 程式 `name` | `Table 117: NFCEE_DISCOVER_NTF NFCEE Status:` |
| 定義位置 | [`__table__.py:621`](../../nci_decoder/nfc_forum_2_0_pkg/__table__.py#L621)（NFCEE_Management Table 區段） |
| key 型別 | hex 字串（2 字元，或 `XX-YY` 範圍） |

使用的 handler：

| 檔案 | 函式 | 行號 | 經由 helper 呼叫的 handler |
|---|---|---|---|
| `NFCEE_Management.py` | `NFCEE_DISCOVER_NTF` | [L45](../../nci_decoder/nfc_forum_2_0_pkg/NFCEE_Management.py#L45) | — |

| 值 (hex) | 意義 |
|---|---|
| `00` | Enabled |
| `01` | Disabled |
| `02` | Unresponsive |
| `03-FF` | RFU |

實作備註：

- 精確查表；`03-FF` 範圍 key 不被範圍查詢，但 fallback 同為 `RFU`。與 `tbl_nfcee_status`（Table 122）是不同欄位，勿混用。

<a id="tbl_nfcee_pwr_supply"></a>
## tbl_nfcee_pwr_supply

| 項目 | 值 |
|---|---|
| Spec Table | Table 117: NFCEE_DISCOVER_NTF 的 NFCEE Power Supply 欄位（p.157） |
| 程式 `name` | `Table 117: NFCEE_DISCOVER_NTF NFCEE Power Supply:` |
| 定義位置 | [`__table__.py:630`](../../nci_decoder/nfc_forum_2_0_pkg/__table__.py#L630)（NFCEE_Management Table 區段） |
| key 型別 | hex 字串（2 字元） |

使用的 handler：

| 檔案 | 函式 | 行號 | 經由 helper 呼叫的 handler |
|---|---|---|---|
| `NFCEE_Management.py` | `NFCEE_DISCOVER_NTF` | [L80](../../nci_decoder/nfc_forum_2_0_pkg/NFCEE_Management.py#L80) | — |

| 值 (hex) | 意義 |
|---|---|
| `00` | NFCC has no control of the NFCEE Power Supply |
| `01` | NFCC has control of the NFCEE Power Supply |

實作備註：

- 以 `r.choice()` 精確查表：命中只印意義，未列出的值印 `RFU (xx)`。
- 2026-12 之前兩個值的說明和規格不符。NXP 套件有自己的表，仍使用原本的文字，見 [NXP Tables](../nxp/Tables.md#tbl_nfcee_pwr_supply)。

<a id="tbl_nfcee_status"></a>
## tbl_nfcee_status

| 項目 | 值 |
|---|---|
| Spec Table | Table 122: NFCEE_STATUS_NTF 的 NFCEE Status 欄位（p.165） |
| 程式 `name` | `Table 122: NFCEE_STATUS_NTF NFCEE Status:` |
| 定義位置 | [`__table__.py:637`](../../nci_decoder/nfc_forum_2_0_pkg/__table__.py#L637)（NFCEE_Management Table 區段） |
| key 型別 | hex 字串（2 字元，或 `XX-YY` 範圍） |

使用的 handler：

| 檔案 | 函式 | 行號 | 經由 helper 呼叫的 handler |
|---|---|---|---|
| `NFCEE_Management.py` | `NFCEE_STATUS_NTF` | [L120](../../nci_decoder/nfc_forum_2_0_pkg/NFCEE_Management.py#L120) | — |

| 值 (hex) | 意義 |
|---|---|
| `00` | Unrecoverable error |
| `01` | NFCEE Initialization sequence started |
| `02` | NFCEE Initialization sequence completed |
| `03-7F` | RFU |
| `80-FF` | Proprietary |

實作備註：

- ✅ 已修正（2026-10）：`NFCEE_STATUS_NTF` 改用 `lookup`，`0x80`~`0xFF` 顯示 `Proprietary`（`62 02 02 82 81` 輸出 `NFCEE Status: Proprietary (81)`）。
