# Golden 覆蓋率報告（2026-12-11）

## 1. 目的

golden 測試和 `fuzz_parity.py` 只比對 golden 語料，或從 golden 衍生出來的封包。golden 走不到的程式碼，Python 和網頁版兩邊都沒有比對過。

本輪做了三件事：
- 加入兩個量測工具；
- 找出 golden 走不到的程式碼；
- 補上 golden 範例。

計畫先經 sub agent 審查。審查用另一種方法重新量測，結果如下：
- 抓到 DATA 封包完全沒有範例。
- 指出 `BIT_RATE_TEXT` 的 proprietary 分支其實是死碼。
- 發現原本以「行到行」的量法看不到 `and`／`or` 短路。

計畫依這些意見修正後才實作。

## 2. 新增的工具

| 工具 | 量測對象 | 方法 |
|---|---|---|
| `Web_ver/scripts/golden_coverage.py` | Python：`Decoder_Main`、`strict_hex`、`nfc_forum_2_0_pkg`、`Nxp_pkg`（不含 `__table__.py`） | `sys.monitoring` 的 LINE 與 BRANCH 事件（Python 3.12 以上，相容 3.14）。能涵蓋 `and`／`or` 短路、三元運算、巢狀函式與 class method。只輸出報告，一律 exit 0。也可以附上候選輸入檔試算 |
| `npm run coverage`（`@vitest/coverage-v8@5.0.4`，devDependency） | JS：`src/core/**`、`src/handlers/**` | 只跑 `tests/golden.test.js`，也就是 fuzz 看得到的範圍。設定預設不啟用，不影響 `npm test`、`vite build` 和 fuzz；輸出在 `Web_ver/coverage/`，不進 git |

## 3. 結果

新增 `Web_ver/tests/golden_inputs/coverage_gaps.json`，共 60 筆，每筆附 `note`。既有的 golden 完全沒有變動。

| | 補之前 | 補之後 |
|---|---|---|
| Python 行覆蓋 | 96.9%（3435 行，漏 105） | **98.8%**（漏 41） |
| Python 分支兩側都走過 | 87.6%（635 個，79 個只走過一側） | **95.1%**（31 個只走過一側） |
| JS statements | 96.68% | **97.83%** |
| JS branches | 89.77% | **92.84%** |
| JS lines | 97.4% | **98.56%** |
| `fuzz_parity.py` 案例數 | 9448 | **10963** |

`fuzz_parity.py` 補之後的結果：

- 不一致 0 筆，Python 丟其他例外 0 筆，JS throw 0 筆。
- dispatch-miss 的 `KeyError` 有 12 筆，兩邊都判定為「找不到指令」：
  - 原本的 7 筆；
  - 2 筆 HDLL 大封包截斷後，第 3 byte 剛好等於 len−3，被當成 NCI 控制封包；
  - 3 筆衍生自「DATA header 的 RFU 位元被設起來」那筆範例。

### 新增範例涵蓋的分支

- **DATA 封包**：之前 Python 和 JS 都完全沒測過。涵蓋 Conn ID 0、1、動態（5）、credits、PBF = 1，以及 RFU 位元。
- **HDLL 大封包**：`DL_SEC_WRITE` 首包（len 502，506 bytes），以及 `DL_CERT_FRAME`（len 788，792 bytes，之前從沒執行過）。CRC 都正確。
- **forum**：
  - `CORE_INIT_RSP` 的 Discovery Cfg Mode 01；NXP 的 Max Logical Connections 0F；
  - Polling Disabled；
  - Len = 0 的參數；
  - `RF_NFCEE_ACTION_NTF` 的 RFU 觸發且沒有資料。
- **NXP NCI_Core**：
  - `A1xx` 參數 ID；
  - RF_TRANSITION_CFG 的 register 4F，以及 register AB 沒有值的情況；
  - LPCD 有 bit5 但沒有 retry；
  - Card Mode Cfg 的 DLMA 只開 F。
- **NXP Proprietary**：
  - 各 RSP 的 status 分支（ESE／LOW_POWER／FLUSH／RF_GET_TRANSITION／PRBS）；
  - PRBS 的 tech 與 bitrate；
  - SWP 的 power mode 00；
  - L1／L2 debug：TX 事件、各 CLIF state、length 9／11／12、CMA 的 CLT_TX、WUPA 以及其他 type。
- **JS 專屬的數字格式模擬**（只有 JS 有這些分支，最容易和 Python 不一致）：
  - `pyFixed` 遇到剛好 .5 的情況，用四捨六入五成雙：RSSI 0.125 → `0.12`、0.375 → `0.38`。JS 原生的 `toFixed` 會分別印成 `0.13` 和 `0.38`。
  - `pyFloat` 的科學記號：`2.2222222222222223e-05`，以及只有一位有效數字的 `1e+16`。

兩邊輸出全部逐字元相同，**沒有發現新的 Python／JS 差異**，所以 handler 沒有修改，也不需要重打 exe 或重新 build `dist`。

## 4. 刻意不補的缺口

### Python（剩下 41 行、31 個只走過一側的分支）

| 類別 | 內容 |
|---|---|
| 死碼 | `READ_OPTION_CMD/RSP` 的 `AST_LOOP == '01'/'02'`（包含 TXLDO_CURRENT）：`AST_LOOP` 只會被設成 `'00'`，JS 也一樣 |
| 死碼 | `BIT_RATE_TEXT` 第 647–651 行：`tbl_bit_rates` 已有 `'80-FE'` 範圍 key，查表時會先命中；傳入的值也一定是 hex。JS 的 `bitRateText` 也一樣 |
| 死碼 | elif 鏈最後一個必然成立的條件：forum `NCI_Core.py:893`、`NFCEE_Management.py:136`、`RF_Management.py:961`、`CORE_CONN_CREATE_CMD:429`；NXP `NCI_Core.py:659` |
| 死碼 | `Nxp_pkg/__ctrl__.HDLL` 的 `hdll_payload != len(raw)`：frame 長度在 dispatch 時已經檢查過 |
| 防禦性程式碼 | `StrictHex.__getitem__` 的非 slice、step、負數起點分支；`_SubRaw.read` 的 `n < 0`；`ACTIVATION_PARA.raw_params` 的 `remaining() > 0` |
| golden 範圍外 | mode 1 的 `print(raw)` 路徑：golden 只跑 mode 2，mode 1 由 3 份真實 log 抽查；`reset_state`：由 pytest 涵蓋；`except` 的例外比對指令 |

### JS（剩下 51 個 statement、77 個 branch）

| 類別 | 內容 |
|---|---|
| 死碼 | `READ_OPTION_*` 的 `AST_LOOP` 分支（`proprietary.js` 約 258–299 行）；`bitRateText` 的 proprietary 分支 |
| 防禦性程式碼 | `decoder.js` 的 `!h.fn`（已由 `registry.test.js` 保證不會發生）、HDLL 外層的非 `DecodeError` catch、`context.js` 的未知表名、`lookup.js` 的 NaN／空表、`PyValueError`、`IndexError`；`pyFloat` 的 nan／inf／-0；`pyFixed` 的負數 tie |
| 實際上無法觸發 | `proprietary.js` 的 `pyFixed` tie 分支：輸入是 `1.5 + code * 0.05` 這類二進位無法精確表示的值，不會剛好落在 .5 |
| golden 只檢查不 throw | 非 NXP vendor 的 Proprietary 提示（`decoder.js:70`）：Python 端會 raise |

## 5. 待查事項

- **NXP 與 forum 的 bit rate 顯示不同**（`Nxp_pkg/NCI_Core.py:480`，例如 `20 02 04 01 18 01 <val>`）：

  | 值 | NXP vendor | forum vendor |
  |---|---|---|
  | `7F` | For proprietary use | RFU |
  | `80` | 212 Kbit/s & 424 Kbit/s | For proprietary use |
  | `FF` | For proprietary use | RFU |

  依 NCI Table 132，7F／FF 應為 RFU。80 可能是 NXP 專屬的值，要查 NXP UM 才能判斷。這些值**刻意沒有放進 golden**，避免把可能錯誤的行為鎖死。

## 6. 驗證

| 項目 | 結果 |
|---|---|
| `python -m pytest -q` | ✅ 220 passed |
| `npx vitest run` | ✅ 1112 passed、71 skipped |
| `LOG_GOLDEN_PACKETS=1 npx vitest run` | ✅ 1160 passed、23 skipped |
| 既有 golden | ✅ 重新產生後零變化，只多了 `coverage_gaps.json` |
| `python Web_ver/scripts/fuzz_parity.py` | ✅ 10963 筆，不一致 0 筆，12 筆 dispatch-miss |
| handler／exe／`dist` | 沒有修改，不需要重新 build |
