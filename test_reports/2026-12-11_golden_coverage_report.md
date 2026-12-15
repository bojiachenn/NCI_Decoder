# Golden 覆蓋率報告（2026-12-11，2026-12-15 依 verify 結果修正）

## 1. 目的

golden 測試和 `fuzz_parity.py` 只比對 golden 語料，或從 golden 衍生出來的封包。golden 走不到的程式碼，Python 和網頁版兩邊都沒有比對過。

本輪做了三件事：
- 加入兩個量測工具；
- 找出 golden 走不到的程式碼；
- 補上 golden 範例。

計畫先經 sub agent 審查，依審查意見修正後才實作：
- 審查發現 DATA 封包完全沒有範例。
- 審查指出 `BIT_RATE_TEXT` 的 proprietary 分支其實是死碼。
- 原本以「行到行」的量法看不到 `and`／`or` 短路。

實作完成後，另一個 sub agent 獨立驗證，結果見第 7 節，本報告的數字都已依驗證後的修正重新量測。

## 2. 新增的工具

| 工具 | 量測對象 | 方法 |
|---|---|---|
| `Web_ver/scripts/golden_coverage.py` | Python：`Decoder_Main`、`strict_hex`、`nfc_forum_2_0_pkg`、`Nxp_pkg`（不含 `__table__.py`） | `sys.monitoring` 的 LINE 與 BRANCH 事件（3.14 以上改用 BRANCH_LEFT／RIGHT） |
| `npm run coverage`（`@vitest/coverage-v8@5.0.4`，devDependency） | JS：`src/core/**`、`src/handlers/**`、`src/render/text.js` | 只跑 `tests/golden.test.js`，也就是 fuzz 看得到的範圍 |

`golden_coverage.py` 的細節：
- 每個分支指令分成三類：兩側都走過、只走過一側、完全沒被判斷過（unreached）。
- 分支百分比 = 兩側都走過 ÷ 全部分支。
- 能涵蓋 `and`／`or` 短路、三元運算、generator expression 內的條件、巢狀函式與 class method。
- 判斷「走了哪一側」時，用下一個指令的 offset 當作 fall-through 目標，不依賴各版本 `dis` 的屬性。
- 在 3.13 驗證過；3.12 與 3.14 用同一套寫法。
- 結束或出錯時都會關閉事件、取消 callback、釋放 tool id，並還原解碼器狀態。
- 只輸出報告，一律 exit 0。也可以附上候選輸入檔試算。

`npm run coverage` 的細節：
- coverage 設定預設不啟用，不影響 `npm test`、`vite build` 和 fuzz。
- 輸出在 `Web_ver/coverage/`，不進 git。
- `render/html.js` 只供 UI 使用，golden 走不到，所以不量。

## 3. 結果

新增 `Web_ver/tests/golden_inputs/coverage_gaps.json`，共 54 筆，每筆附 `note`。

| | 補之前 | 補之後 |
|---|---|---|
| Python 行覆蓋 | 96.9%（3435 行，漏 105） | **98.8%**（3436 行，漏 41） |
| Python 分支兩側都走過 | 86.7%（554／639；78 個只走一側，7 個沒判斷過） | **94.8%**（606／639；31 個只走一側，2 個沒判斷過） |
| JS statements | 96.66% | **98.01%** |
| JS branches | 89.66% | **93.26%** |
| JS lines | 97.4% | **98.7%** |
| `fuzz_parity.py` 案例數 | 9448 | **10970** |

量測方式補充：
- 「補之前」是在 commit `2023f3e`（有工具，還沒有範例）的 worktree，用修正後的工具與 coverage 設定重新量測的。
- Python 多出的 1 行是第 6 節的 CMA 修正。

`fuzz_parity.py` 補之後的結果：

- 不一致 0 筆，Python 丟其他例外 0 筆，JS throw 0 筆。
- dispatch-miss 的 `KeyError` 有 12 筆，兩邊都判定為「找不到指令」：
  - 原本的 7 筆；
  - 2 筆 HDLL 大封包截斷後，第 3 byte 剛好等於 len−3，被當成 NCI 控制封包；
  - 3 筆衍生自「DATA header 的 RFU 位元被設起來」那筆範例。

### 新增範例涵蓋的分支

- **DATA 封包**：之前 Python 和 JS 都完全沒測過。涵蓋 Conn ID 0、1、動態（5）、credits、PBF = 1，以及 RFU 位元。
- **HDLL 大封包**：
  - `DL_SEC_WRITE` 首包（len 502，506 bytes）；
  - `DL_CERT_FRAME`（len 788，792 bytes），之前從沒執行過；
  - 兩筆的 CRC 都經獨立重算確認。
- **forum**：
  - `CORE_INIT_RSP` 的 Discovery Cfg Mode 01；NXP 的 Max Logical Connections 0F；
  - Len = 0 的參數；
  - `RF_NFCEE_ACTION_NTF` 的 application-specific 觸發（10）且沒有資料。
- **NXP NCI_Core**：
  - `A1xx` 參數 ID；
  - RF_TRANSITION_CFG 的 register 4F，以及 register AB 沒有值的情況；
  - LPCD 有 bit5 但沒有 retry；
  - Card Mode Cfg 的 DLMA 只開 F。
- **NXP Proprietary**：
  - 各 RSP 的 status 分支（ESE／LOW_POWER／FLUSH／RF_GET_TRANSITION／PRBS）；
  - PRBS 的 tech 與 bitrate；
  - SWP 的 power mode 00；
  - L1／L2 debug：各 CLIF state、length 9／11／12、CMA 的 CLT_TX、WUPA 以及其他 type；
  - L1 不合法長度：預期印 Payload error。
- **JS 專屬的數字格式模擬**（只有 JS 有這些分支，最容易和 Python 不一致）：
  - `pyFixed` 遇到剛好 .5 的情況，用四捨六入五成雙：
    - RSSI 0.125 → `0.12`、0.375 → `0.38`（JS 原生的 `toFixed` 會分別印成 `0.13` 和 `0.38`）；
    - DPC_HELPER_RSP 功率 0.1875 → `0.188`、0.5625 → `0.562`。
  - `pyFloat` 的科學記號：`2.2222222222222223e-05`，以及只有一位有效數字的 `1e+16`。
  - 其中 0.375 與 `1e+16` 兩筆不增加分支覆蓋，但檢查的是實際輸出值，所以保留。

比對結果：
- 53 筆兩邊輸出逐字元相同。
- 另 1 筆（DATA RFU 位元）在 Python 會 raise dispatch-miss `KeyError`，所以 golden 只檢查 JS 不 throw。

## 4. 刻意不補的缺口

### Python（剩下 41 行、31 個只走一側、2 個沒判斷過的分支）

| 類別 | 內容 |
|---|---|
| 死碼 | `READ_OPTION_CMD/RSP` 的 `AST_LOOP == '01'/'02'`（包含 TXLDO_CURRENT）：`AST_LOOP` 只會被設成 `'00'`，JS 也一樣 |
| 死碼 | `BIT_RATE_TEXT` 第 647–651 行：`tbl_bit_rates` 已有 `'80-FE'` 範圍 key，查表時會先命中；傳入的值也一定是 hex。JS 的 `bitRateText` 也一樣 |
| 死碼 | elif 鏈最後一個必然成立的條件：forum `NCI_Core.py:893`、`NFCEE_Management.py:136`、`RF_Management.py:961`；NXP `NCI_Core.py:659` |
| 死碼 | `CORE_CONN_CREATE_CMD`（forum `NCI_Core.py:429`）的 `and` 短路：`tbl_nfcee_id` 中以 `(` 開頭的值必定以 `)` 結尾 |
| 死碼 | `Nxp_pkg/__ctrl__.HDLL` 的 `hdll_payload != len(raw)`：依 dispatch 的長度條件，這個值必然等於 `len(raw)` |
| 防禦性程式碼 | `StrictHex.__getitem__` 的非 slice、step、負數起點分支；`_SubRaw.read` 的 `n < 0`；`ACTIVATION_PARA.raw_params` 的 `remaining() > 0` |
| golden 範圍外 | mode 1 的 `print(raw)` 路徑：golden 只跑 mode 2，mode 1 由 log golden 與 3 份真實 log 驗證；`reset_state`：由 pytest 涵蓋；`except` 的例外比對指令 |

### JS（剩下 47 個 statement、73 個 branch）

| 類別 | 內容 |
|---|---|
| 死碼 | `READ_OPTION_*` 的 `AST_LOOP` 分支（`proprietary.js` 約 258–288 行）；`bitRateText` 的 proprietary 分支 |
| 防禦性程式碼 | `decoder.js` 的 `!h.fn`（已由 `registry.test.js` 保證不會發生）、HDLL 外層的非 `DecodeError` catch；`context.js` 的未知表名；`lookup.js` 的 NaN／空表；`PyValueError`、`IndexError` |
| 防禦性程式碼 | `pyFloat` 的 nan／inf／-0；`pyFixed` 的負數 tie；`pad` 的字串比欄寬長；`RF Transition Val` 空值時的 `\|\| []` |
| golden 只檢查不 throw | 非 NXP vendor 的 Proprietary 提示（`decoder.js:70`）：Python 端會 raise |
| golden 範圍外 | `render/text.js` 的 mode 1 標題分支：由 `LOG_GOLDEN_PACKETS=1` 的 log golden 驗證 |

## 5. 待查事項

**NXP 與 forum 的 bit rate 顯示不同**（`Nxp_pkg/NCI_Core.py:480`，例如 `20 02 04 01 18 01 <val>`）：

| 值 | NXP vendor | forum vendor |
|---|---|---|
| `7F` | For proprietary use | RFU |
| `80` | 212 Kbit/s & 424 Kbit/s | For proprietary use |
| `FF` | For proprietary use | RFU |

- 依 NCI Table 132，7F／FF 應為 RFU。
- 80 可能是 NXP 專屬的值，要查 NXP UM 才能判斷。
- 這些值**刻意沒有放進 golden**，避免把可能錯誤的行為鎖死。

## 6. 驗證

| 項目 | 結果 |
|---|---|
| `python -m pytest -q` | ✅ 223 passed（新增 3 個 CMA 測試） |
| `npx vitest run` | ✅ 1107 passed、71 skipped |
| `LOG_GOLDEN_PACKETS=1 npx vitest run` | ✅ 1155 passed、23 skipped |
| 重新產生 golden（`gen_golden.py`、`gen_log_golden.py`） | ✅ 既有 golden 只有預期的變化：`docs.json` 多了 1 筆 CMA EMD 範例；log golden 零變化 |
| `python Web_ver/scripts/fuzz_parity.py` | ✅ 10970 筆，不一致 0 筆，12 筆 dispatch-miss |
| `golden_coverage.py` 自身 | ✅ 用測試模組驗證 if 兩側、空迴圈與非空迴圈的方向、genexpr 內的 if、`and` 短路；故意丟例外後 monitoring 已關閉、callback 不再觸發、狀態已還原 |
| exe 重打（`NCI_Decoder_v2.0_1211.exe`，7,495,592 bytes） | ✅ mode 2：`6F3607A6100020000D01` 不再出現 Payload error；`6F3606A5100020000D`、`6F3607A6100020000301` 輸出不變 |
| exe mode 1：3 份真實 log | ✅ 新舊 exe 輸出逐位元組相同（5／180／1325 個封包） |
| 網頁版（dev server） | ✅ NXP vendor 輸入 `6F 36 07 A6 10 00 20 00 0D 01`，輸出與 exe 逐行相同，console 沒有錯誤；`dist/index.html` 已重新 build |

## 7. Verify 後的修正（2026-12-15）

sub agent 獨立驗證後，確認沒有功能退化，但指出以下問題，均已修正。

### 解碼器：CMA 額外資料計入已讀長度（Python + JS）

- **問題**：L2_DEBUG_NTF 的 CMA 事件，trig `0D` EMD_DETECTED 與 RFU 沒有子欄位。Extra data 印出後沒有計入已讀長度，格式正確的封包也會多印 `Error: Payload error!!`。
- **修正**：
  - 兩邊都改為依 L − 5 計入已讀長度，最多到資料結尾；
  - `Docs/nxp/Proprietary.md` 已更新並附範例；
  - 新增 pytest。

### 報告錯誤

- 原報告說 `proprietary.js` 的 `pyFixed` tie 分支「實際上無法觸發」，這是錯的。
- verify 找到 1511 組 DPC 輸入會落在 tie，且 Python／JS 全部一致，所以不是 parity bug。
- 已補上 DPC 範例。

### 工具

修正 `golden_coverage.py` 的以下問題：
- 3.12 會 crash：原本使用 3.13 才有的 `ins.jump_target`。
- 沒判斷過的分支有算進分母，卻沒有列為缺口，所以分支百分比偏高：原報告寫 87.6%／95.1%，正確值為 86.7%／94.8%。
- 3.13 的 FOR_ITER 方向標反。
- genexpr 內的分支被整段略過。
- 缺口數是用文字比對計算的。
- 出錯時清理不完整。

### 範例

- 刪除 7 筆：
  - 2 筆與既有 golden 完全重複；
  - 1 筆 CMA 0D，改由 Docs 範例涵蓋；
  - 4 筆 Python 與 JS 兩邊都沒有覆蓋貢獻（逐筆 leave-one-out 量測，同時刪除也確認兩邊零損失）。
- 新增 1 筆 DPC tie 範例。
- 修正 note：
  - RF_NFCEE_ACTION_NTF 的觸發是 application-specific，不是 RFU；
  - L1 不合法長度：預期 Payload error；
  - DATA RFU：Python raise，只檢查 JS；
  - 兩筆純數值檢查：註明沒有額外的分支覆蓋。

### 其他

- **JS 量測範圍**：加入決定文字輸出的 `src/render/text.js`。
- **原報告數字**：JS branches 原寫 92.84%，實際為 92.93%；本報告已全部重新量測。
- **文件**：commit `2023f3e` 的 README／CLAUDE.md 已寫「約 11000 筆」，但要到 `256913f` 加入範例後才成立。
