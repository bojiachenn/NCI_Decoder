# 完整驗收測試報告（2026-12-17）

對象：origin/main `93346f8`（含 val-too-short、選單 1 raw hex、hidden 封包修正三輪）。工作目錄乾淨，exe 為 `dist/NCI_Decoder_v2.0_1211.exe`（7,501,754 bytes，由目前的原始碼打包）。

## 1. 自動化測試

| 項目 | 結果 |
|---|---|
| `python -m pytest -q` | ✅ 238 passed |
| `npx vitest run` | ✅ 6 個檔案，1119 passed、71 skipped |
| `LOG_GOLDEN_PACKETS=1 npx vitest run` | ✅ 1167 passed、23 skipped |
| `fuzz_parity.py` | ✅ 15344 筆：exact 15101、normalized 231、mismatch 0、py_raises_other 0、js_throws 0（py_keyerror 12 為兩邊都不認得的指令，預期內） |
| 重新產生 `gen_golden.py`、`gen_log_golden.py`，重新 `npm run build` | ✅ `git status` 無任何變動：golden 與 `dist/index.html` 都和原始碼一致 |

## 2. exe 與原始碼（選單 1 + 選單 2）

同一份輸入（選單 1 讀多個檔案 → 選單 2 解 12 個封包 → 離開），分別交給 exe 和 `python Decoder.py`，在各自的目錄執行：

| 項目 | 結果 |
|---|---|
| vendor=St：`sx6_000F_Lv3.log`（真實 ST log）、`st_sample.log`、ST 測試 log、hidden 測試 log | ✅ 所有 `_d.txt` 逐位元組相同 |
| vendor=Nxp：`NCI_ref/raw_log.txt`、`sx5w_open.txt`（真實 NXP log）、`nxp_sample.log`、`log_golden/raw_log.txt`、NXP 測試 log | ✅ 所有 `_d.txt` 逐位元組相同 |
| console 輸出（選單 2 的 12 個封包：正常、Payload error、Unknown raw data、奇數長度、非 hex、ERROR_NOT_FOUND、HDLL） | ✅ 相同；唯一差異是選單每次隨機顯示的顏文字 |
| 兩者都正常結束 | ✅ exit code 0 |

真實 log 的解碼結果：
- `sx6_000F_Lv3.log`：1325 個封包。1219 個是 `ERROR_NOT_FOUND`，因為 ST 專用套件尚未實作，Proprietary 指令都找不到，屬於預期。其餘 Error 字樣都是 log 本身的一般行。沒有 INCOMPLETE／REDACTED。
- `sx5w_open.txt`：180 個封包，解碼錯誤 0 個。
- 兩份 log 的每個標題行都附有 raw hex。

## 3. 網頁版與 Python（真實 log）

用 JS `decodeLog` 解碼真實 log，和 Python 的 `_d.txt` 逐行比對。統一 CRLF 並略過 `ERROR_NOT_FOUND` 區塊內文，因為這部分 README 已記載為既有差異。

| log | 結果 |
|---|---|
| `sx6_000F_Lv3.log`（41110 行） | ✅ 0 差異 |
| `sx5w_open.txt`（30764 行） | ⚠️ 34 行不同，全部是 log 中夾帶二進位設定值的一般行（`find found NXP_RF_CONF_BLK_*=` 等），不是 NCI 封包。Python 以 `errors='ignore'` 讀檔、略過非 UTF-8 位元組，JS 則換成 `�`。原本就有，和這幾輪的修改無關。NCI 封包部分 0 差異 |

## 4. 網頁版 UI（實際發布的 `dist/index.html`）

用本機 HTTP server 載入 `dist/index.html`（`python -m http.server`）：

| 項目 | 結果 |
|---|---|
| Decode 頁（vendor NXP，文字模式，7 個封包） | ✅ 輸出和 Python 選單 2 逐字相同 |
| Log 頁貼上 `st_sample.log`，keyword auto | ✅ 自動偵測為 ST 格式；封包 12、錯誤 5；INCOMPLETE／REDACTED（含 `visible segment(s)`）和 `Total 18` 都和 golden 相同；錯誤封包標紅 |
| console | ✅ 沒有錯誤 |

## 5. 觀察到、但不屬於這幾輪的問題

- **非 UTF-8 位元組的處理不同**：見第 3 節。只影響一般 log 行。
- **內建預覽用 `file://` 開啟 `dist/index.html` 時頁面無法初始化**：該環境禁止 `localStorage`，`decodePage.js` 讀 `localStorage` 時直接拋出 SecurityError。一般 Chrome／Edge 以 file:// 開啟時可以使用 `localStorage`，不受影響。只有在禁用儲存空間的環境（例如某些隱私設定）才會出現。
- 先前報告已列的「這次不處理」項目維持不變：
  - NXP 不足 3 bytes 的行被略過；
  - `EOFError`；
  - vendor=None 時 keyword 不會切換解碼套件；
  - 沒有起始段的 continuation；
  - MT 統計；
  - Notepad++ 摺疊；
  - 「只看錯誤」會藏起 INCOMPLETE／REDACTED 行。
- 另外，選單 1 一次讀兩個同名檔案（例如兩個 `raw_log.txt`）時，輸出都寫到 `NCI_output/raw_log.txt_d.txt`，後一個會覆蓋前一個。
