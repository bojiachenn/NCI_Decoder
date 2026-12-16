# 設定參數值太短時明確報錯：測試報告（2026-12-16）

## 1. 問題

Python 的 handler 收到的 payload 是 `StrictHex`，讀超過封包尾端時會印 `Payload too short`。但它切片後回傳一般 `str`；JS 端對值字串用的也是一般的 slice。所以在 CORE_SET_CONFIG_CMD／CORE_GET_CONFIG_RSP 裡，「先截出參數值、再在值裡面切」的讀法沒有邊界檢查。參數宣告的 Len 比解析需要的短時（封包本身完整），會出現以下錯誤表現：

| 封包 | 修正前 |
|---|---|
| `20 02 04 01 00 01 01`（TOTAL_DURATION 1 byte） | 兩邊都悄悄印出錯誤的 `1 ms` |
| `20 02 05 01 A0 0E 01 09`（NXP PMU_CFG 1 byte） | 7 個空白欄位，沒有錯誤 |
| `20 02 05 01 A0 68 01 01`（NXP LPCD 1 byte） | Python 丟 `ValueError`、沒有 `#end`；JS 印 `Error: ValueError: …` |
| `20 02 04 01 53 01 01`（forum LF_T3T_FLAGS 1 byte） | Python 丟 `ValueError`；JS 印 `Error: LF_T3T_FLAGS needs 2 octets`，兩邊不一致 |

這類情況，golden 只檢查 JS 不 throw，`fuzz_parity.py` 也只會截斷整個封包，所以完全沒有比對到。新增 fuzz 衍生規則後量測：在修正前，4271 筆「改變參數 Len」的案例中，有 1856 筆 Python 會丟 `ValueError`（這是加入本輪 golden 範例之前的語料；以最終語料重算為 4312 筆中 1871 筆）。

計畫先經 sub agent 審查，依審查意見做了以下修正後才實作：
- 保留文件中合法的短值行為：A0AF、T3T 10 octets。
- A068 的 `Mode:` 行改成先讀完再印，避免和 JS 不一致。
- JS 要涵蓋 `v()`／`take()`／`le2` 等所有讀取路徑。
- 訊息改用「Len／至少需要」的寫法。
- fuzz 的參數切割依 vendor 決定，並檢查 Status 偏移。

## 2. 修正內容

- **輸出**：在該參數下印 `      * Error: Val too short: Len <m>, need at least <n> byte(s) (raw <val>)`。
  - `n` = ceil(失敗那次切片的 stop ÷ 2)。
  - 已印出的欄位保留，接著解析下一個參數，封包照常 `#end`。
  - 網頁版以 error level 輸出，封包會被標示為有錯誤。
- **Python**：
  - `strict_hex.py` 新增 `ValTooShort(PayloadTooShort)`、`strict_val()`、`val_too_short_line()`。
  - forum／NXP 的 `VALUE_OF_CFG_PARA`，以及 NXP 的 `VALUE_OF_REGISTER`（原本的內容改名為 `VALUE_OF_REGISTER_BODY`），都改成包裝 value 並接住 `ValTooShort`。
- **JS**：
  - 新增 `src/core/valSlice.js`（`ValTooShort`、`valSlice`、`valTooShortLine`）。
  - 值解析函式中直接對 `val` 的切片、`v()`／`take()`、讀 value 的 `le2`，全部改走 `valSlice`。
  - 刪掉 forum `53` 的專屬 throw。
- **保留合法的短值行為**：
  - A0AF 的 Ref VDDPA F 改用 `peek`：不足 8 octets 時只印 AB。
  - LF_T3T_IDENTIFIERS 只有 10 octets（NCI 1.x）時，不印 PAD 欄位。
- **A068**：`* Mode:` 行改為讀完兩個 octet 後才印，Error 會獨立成一行（兩邊一致）。
- **fuzz**：`fuzz_parity.py` 新增 `param_len` 衍生規則。
  - 對每個 SET_CONFIG／GET_CONFIG 參數，Len 改為 1…m−1 與 m+1。
  - 只有 NXP 把 A0／A1 視為 2-byte ID；GET_CONFIG_RSP 先跳過 Status。
  - 參數走訪必須剛好吃完 payload，否則跳過。
- **golden**：新增 `golden_inputs/val_too_short.json`，共 10 筆。
- **Docs**：
  - forum／NXP NCI_Core 加上新行為、範例與修正紀錄；
  - 指向 `NCI_Core.py` 的 124 個行號連結依修改前後的對照表重新對應；
  - 順便修正：
    - Proprietary 的 12 個連結：上一輪 CMA 修正後沒有更新；
    - NXP 寄存器表格中 64 個顯示文字與連結不一致的行號。

## 3. 輸出變化

既有 golden 只有 3 筆改變。這 3 筆都是原本刻意加入的 T3T 短值 edge case，屬於預期內：

| 封包 | 修正前 | 修正後 |
|---|---|---|
| `40 03 0B 00 03 00 00 02 00 4F 03 12 34 56` | NFCID2 只印 1 byte（`56`）、PAD 空白 | `Val too short: Len 3, need at least 10 byte(s)` |
| `20 02 0B 03 A0 02 11 22 4F 01 AB 2A 01 10` | System Code 印 `AB`，其他欄位空白 | `Val too short: Len 1, need at least 2 byte(s)`，後面的 2A 參數照常解析 |
| `40 03 06 00 01 4F 02 88 B4`（Nxp） | NFCID2、PAD 空白 | `Val too short: Len 2, need at least 10 byte(s)` |

log golden、Docs 範例的 golden，以及其他所有 golden 都沒有變化。

## 4. 列為已知問題、這次不改

都已記錄在 Docs 的已知問題中：
- **CORE_CONN_CREATE_CMD**：TLV 值太短時，欄位印成空白（`20 04 05 00 01 00 01 01` 印 `RF Protocol: RFU ()`）。
- **A00D**：value 只有 2 octets 時，GSN 欄位印 `00000`（`val[4:]` 是開放結尾切片，不在檢查範圍內）。
- **HDLL**：`code_num` > 4 時，第 5 個以後的 code section 印成空白。verify 時把 Docs 範例 5 的 code_num 改成 06 實測確認，第 5、6 列都印成空白 `()`。
- **NXP 版 VALUE_OF_CFG_PARA 沒有同步 forum 2026-10 的修正**（已實測確認）：
  - `60` LN_WT 仍印 `ms`；
  - `3C` 的 ADC 仍取 b2；
  - bit rate `07` 印 `For proprietary use`（forum 印 `RFU`）。

## 5. 驗證

| 項目 | 結果 |
|---|---|
| `python -m pytest -q` | ✅ 234 passed（新增 11 個：`strict_val`／`ValTooShort` 單元測試與代表性封包） |
| `npx vitest run` | ✅ 1117 passed、71 skipped |
| `LOG_GOLDEN_PACKETS=1 npx vitest run` | ✅ 1165 passed、23 skipped |
| `python Web_ver/scripts/fuzz_parity.py` | ✅ 15344 筆（新增 `param_len` 4312 筆），不一致 0、`py_raises_other` 0（修正前 1856）、JS throw 0；dispatch-miss 仍是 12 筆 |
| `golden_coverage.py` | 行 98.8%、分支兩側 93.7% |
| `npm run coverage` | statements 97.95%、branches 93.18%、lines 98.71%；`valSlice.js` 100% |
| exe 重打（`NCI_Decoder_v2.0_1211.exe`，7,501,159 bytes） | ✅ 見下方 |
| exe mode 1：3 份真實 log | ✅ 新舊 exe 輸出逐位元組相同（5／180／1325 個封包；其中兩份分別有 78 行與 21 行 SET_CONFIG／GET_CONFIG），真實的設定值都不受影響 |
| 網頁版（dev server） | ✅ NXP vendor 輸入 `20 02 07 02 00 01 01 02 01 01`：Error 行以錯誤樣式顯示，封包外框標示為錯誤，下一個參數照常解析；console 沒有錯誤；`dist/index.html` 已重新 build |
| Docs 行號連結 | ✅ 335 個函式連結都指向正確的 `def`（剩下 3 個是檢查腳本把中文字誤判為函式名） |

exe mode 2 實測：
- `20020401000101`、`20020501A0680101`、`4003060001A00E0109`：都印出 Error 行與 `#end`。
- `20020702000101020101`：Error 後接著解析第 2 個參數。

覆蓋率說明：
- Python 分支覆蓋率比上一輪的 94.8% 低，因為新增的 `_StrictVal` 防禦性分支（4 個）和 `except ValTooShort` 類型不符的那一側（2 個），都和既有的 `StrictHex`／`except` 屬於同一類，golden 走不到。
- 新的報錯路徑兩邊都有被 golden 走到。

## 6. Verify 後的修正

sub agent 獨立驗證後，確認沒有程式 bug，也沒有造成任何退化：
- 它自建了 100,615 筆短值案例，Python 與 JS 檢查的讀取完全一致；印出 Val too short 的 8,913 筆兩邊逐字相同。
- 合法長度的輸入和修改前相比，唯一的差異是 T3T 10 octets 不再印 PAD 行（預期內）。

依它指出的問題做了以下修正：
- **報告**：
  - fuzz 數字改為最終語料的 15344 筆（`param_len` 4312 筆）；
  - T3T 案例更正為「NFCID2 只印 1 byte」；
  - HDLL `code_num` > 4 改為已實測確認。
- **Docs**：
  - `Docs/nxp/NCI_Core.md` 的 CORE_CONN_CREATE_RSP 備註原本寫「Conn ID 缺少右括號」，但 2026-10 已修正，改為修正紀錄並附範例；
  - forum `VALUE_OF_CFG_PARA` 的行號 656 改為 657，並加上連結。
- **JS `valSlice`**：未傳起點時視為 0 並照樣檢查，與 Python 的 `val[:b]` 一致。目前所有呼叫都有傳起點，所以輸出不變。

**verify 另外發現、尚未處理的既有不一致**：value 遠超過合法長度時，兩邊輸出不同。這不是這輪造成的，舊版 JS 也一樣；fuzz 只把 Len 加長 1，所以碰不到。例如：
- A009／A00A 的 value 超過約 128 octets 時，Python 丟 `OverflowError`，JS 印 `inf` 或位數不同的浮點數；
- forum `60` 的 Len 在 7 以上時，JS 的 BigInt 轉成 Number 會失去精度。

驗證：pytest 234 passed、vitest 1117 passed、`LOG_GOLDEN_PACKETS=1` 1165 passed、fuzz 15344 筆不一致 0；重新產生 golden 零差異；`dist/index.html` 已重新 build。
