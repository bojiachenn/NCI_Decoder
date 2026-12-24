# NCI Parsing Tool — 網頁版

`NCI_Decoder`（Python CLI）的 JavaScript 版本。純前端執行，log 檔只在瀏覽器內處理，不會上傳。

## 使用

- **直接開啟**：`dist/index.html` 是單一檔案（JS/CSS/文件全部內嵌），可以複製給同事，或放到任何 web server。
- **開發**：`npm install` → `npm run dev`（http://localhost:5173）

頁面：
| 頁面 | 功能 |
|---|---|
| Decode | 貼上 hex（一行一個封包，依序解碼，可解析 HDLL CMD → DL_OK 這類前後相依的封包）。可切換結構 / 文字檢視；滑過欄位會標示對應的 bytes；點指令名或表名開啟文件 |
| Log | 拖放 / 選擇 / 貼上 logcat。Decode keyword 預設 `auto`，會自動偵測 NXP（`NxpNciX/NciR`）或 ST（`StNfcHal: (#N) Tx/Rx`）格式，NXP log 也會自動改用 NXP vendor。可依類型、錯誤、關鍵字篩選，並下載與 CLI 相同格式的 `<檔名>_d.txt` |
| Reference | 瀏覽 repo 根目錄 `Docs/` 的全部文件（build 時內嵌）；可用指令名、header hex（如 `61 05`）、表名搜尋。標題的位置名稱和 GitHub 相同，所以文件內的 `#標題` 連結兩邊都能用；`tests/docs.test.js` 檢查所有站內連結都有目標。指令較多的七份文件在總覽捲出畫面後，右下角會出現「回到總覽」按鈕（清單：`docs.js` 的 `OVERVIEW_BUTTON`） |

右上角的 Vendor 對應 CLI `config.json` 的 `vendor`：`NFC Forum NCI 2.0`（預設）或 `NXP`。

## 開發

```
npm test              # golden 比對 + 單元測試
npm run build         # 產出 dist/index.html
npm run tables        # Python __table__.py 有變更時：重新匯出 src/data/tables.*.json
npm run golden        # 重新以 Python decoder 產生 tests/golden/*.json
python scripts/gen_log_golden.py   # log 模式的 golden
```

- 架構與移植慣例：[PORTING.md](PORTING.md)
- 行為以 Python 為準：`tests/golden/*.json` 是 Python 的實際輸出。JS 必須逐行一致，例外有兩類：
  - `tests/known_diffs/*.json`：刻意修正 Python bug 的案例，每筆都附原因。目前全部清空（2026-12 起兩邊完全一致）；之後若 JS 先修了 Python 的 bug，才在這裡登記，Python 跟上後要刪除。
  - Python 本身會 crash 的案例：只要求 JS 不 crash（目前只剩 `6F 25 00` 這類找不到指令的 KeyError）。
- log 模式的 golden（`tests/log_golden/golden.json`）逐字比對封包區塊以外的所有行（標頭、passthrough、REDACTED／INCOMPLETE、封包數）；封包區塊只在 `LOG_GOLDEN_PACKETS=1` 時比對，而且有 `Error:` 行的區塊一律跳過（例外：`damaged_*` 兩個案例比對整份輸出，包含錯誤文字）。所以 `ERROR_NOT_FOUND` 這類錯誤區塊的文字差異（例如上面的 KeyError 訊息）不會被抓到。
- 截斷／邊界封包的一致性：`python scripts/fuzz_parity.py`（從 repo 根目錄執行則為 `python Web_ver/scripts/fuzz_parity.py`）。它會從 golden 衍生約 15000 筆封包：截斷與邊界封包，以及把 CORE_SET_CONFIG_CMD／CORE_GET_CONFIG_RSP 每個參數的 Len 改短或加長的封包，分別用 Python 和 JS 解碼後比對，有不一致時 exit 1（`--show N` 顯示前 N 筆差異）。產物在 `fuzz_out/`（不進 git）。限制：輸入只從 golden 衍生，沒有 golden 範例的分支測不到；mode 1（標題後接 raw）沒有比對。修改 handler 後建議執行。
- golden 覆蓋率（哪些程式碼 golden 從沒走過，也就是上面兩項都比對不到）：
  - Python：`python scripts/golden_coverage.py`。列出 `Decoder_Main`、共用模組（`fields`、`strict_hex` 等）、forum／NXP 套件中沒執行過的行，以及只走過一邊或完全沒被判斷過的分支（含 `and`／`or` 短路、三元運算、generator expression 內的條件）；分支百分比是「兩邊都走過」佔全部分支的比例。加上 `--summary` 只看各檔數字；也可以附上候選輸入檔（格式同 `tests/golden_inputs/*.json`），先試算再決定要不要加進 golden。只輸出報告、一律 exit 0。
  - JS：`npm run coverage`。只跑 `tests/golden.test.js`，量 `src/core`、`src/handlers` 與 `src/render/text.js`（`render/html.js` 只供 UI 使用，golden 走不到，所以不量）；結果在 `coverage/`（不進 git）。
  - 有些缺口是刻意保留的死碼或防禦性程式碼（例如 `READ_OPTION_*` 的 `AST_LOOP` 分支），清單見 `test_reports/` 最新的 golden coverage 報告。
- 讀超過封包尾端：Python 由 `nci_decoder/strict_hex.py` 的 `StrictHex` 偵測，JS 由 `Reader.need()` 偵測，兩邊都印 `Error: Payload too short: need <k> byte(s), <r> left`。只「偷看」不消耗的值，Python 用 `strict_hex.peek()`、JS 用 `peekHex()`，兩者都不做邊界檢查。Python handler 以 `nci_decoder/fields.py` 的 `Reader` 讀欄位，角色等同 JS 的 `Reader`。
- 在 Python 端新增 command 時：先在 `src/core/ctrl_spec.js` 加入名稱（由 `__ctrl__.py` 產生），再到 `src/handlers/<vendor>/` 實作 handler。`tests/registry.test.js` 會檢查是否有遺漏的 handler。
