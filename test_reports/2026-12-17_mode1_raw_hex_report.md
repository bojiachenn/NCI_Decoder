# 選單 1 解碼失敗時補上 raw hex：測試報告（2026-12-17）

## 1. 問題

端到端驗證發現，選單 1（讀 log 檔）有些失敗情況看不到封包的 hex，違反「解碼失敗一定要附 raw hex」的規則。網頁版 Log 頁下載的 `_d.txt` 為了和 Python 一致，同樣缺 hex。

| 情況 | 修正前 |
|---|---|
| 長度不符（宣告長度和資料對不上，或 ST 分段湊出來的資料超過宣告長度） | `...  NxpNciRError: Unknown raw data!`：標籤和 Error 黏在一起、沒有 hex、沒有 `#end` |
| ST 分段封包到檔案結尾仍未湊滿 | `[INCOMPLETE: packet #0000B never reached its declared length]`：不附已收到的 hex |
| ST 同序號出現新的起始段 | 舊片段被直接覆蓋，沒有任何輸出；被覆蓋的是 `(hidden)` 時，連 REDACTED 也消失 |

計畫先經 reviewer 審查。審查指出的修正如下：
- 「奇數長度」和「不足 3 bytes」在選單 1 其實碰不到，只為 API 一致而處理；
- INCOMPLETE 的 raw 要轉大寫，並規定沒有 hex 時的格式；
- 文件清單補上 `Docs/nxp/HDLL.md`；
- 測試改為擴充既有的 harness；
- 網頁版驗證不比對整份 `_d.txt`，因為 `ERROR_NOT_FOUND` 的文字原本就和 CLI 不同。

它另外發現了兩項，由使用者決定：
- **NXP 不足 3 bytes 的行被靜默略過**：真實 log 的最小封包是 3 bytes，只有合成的測試 log 有。決定維持原樣。
- **ST 同序號重新開始時覆蓋舊片段**：真實 ST log（1325 筆）中沒有發生過。決定一起修。

## 2. 修正內容

只改選單 1；選單 2 和網頁版 Decode 頁的輸出不變。

- **無法解碼的封包**：比照 `ERROR_NOT_FOUND`，改成標題格式，最後印 `#end`：
  ```
  08-21 06:14:35.850  DH <-- NFCC  NxpNciR  << ERROR_UNKNOWN_DATA >>  000C010203040506070809A1B2
  Error: Unknown raw data!
  #end
  ```
  - Python：`Decoder_Main._undecodable()`；JS：`decoder.js` 的 `undecodable()`。
- **INCOMPLETE**：附上已收到的 byte 數和大寫 raw。
  - 一般：`(8 of 13 byte(s), raw 61050A0102030405)`。
  - header 不足 3 bytes：`(2 byte(s), raw 6105)`。
  - 沒有 hex：`(0 byte(s))`。
  - Python：`Decoder.fragment_info()`；JS：`decodeLog.js` 的 `fragmentInfo()`。
- **同序號重新開始**：覆蓋前先在當下的位置輸出，並計入封包數。
  - 舊片段未湊滿：`[INCOMPLETE: packet #0000F restarted before reaching its declared length (7 of 9 byte(s), raw 20040603010102)]`。
  - 舊片段是 `(hidden)`：輸出 REDACTED。
  - 小寫 `rx (hidden)` 接在還沒湊滿的可見片段後面：見第 6 節（驗證後改為合併成一行 REDACTED）。
- **文件**：
  - `Docs/README.md`、`Docs/nxp/HDLL.md`：補上選單 1 的格式；
  - `CLAUDE.md`：補上 INCOMPLETE 附 hex、重新開始時會回報舊片段；
  - `Web_ver/README.md`：補一句 log golden 的比對範圍。

## 3. 輸出變化

- **log golden**：只有預期的變化。
  - nxp_sample：每份 2 處變成 `ERROR_UNKNOWN_DATA` 區塊；
  - st_sample：每份 2 處 INCOMPLETE 附上 hex，多了 1 行 `#0000F restarted`，封包數從 17 變 18；
  - raw_log.txt：不變。
- **mode 2 golden**：重新產生後零差異。

## 4. 驗證

| 項目 | 結果 |
|---|---|
| `python -m pytest -q` | ✅ 238 passed：新增 mode 1 的 3 個出口測試，以及 1 個選單 1 端到端測試（涵蓋 ST 各種情況與 NXP 長度不符） |
| `npx vitest run` | ✅ 1119 passed、71 skipped：新增「重新開始／結尾 INCOMPLETE」和「mode 1 與 mode 2 的差異」兩個測試 |
| `LOG_GOLDEN_PACKETS=1 npx vitest run` | ✅ 1167 passed、23 skipped |
| `fuzz_parity.py` | ✅ 15344 筆，不一致 0；數字和上一輪相同 |
| Python／JS 逐字比對 | ✅ 暫存的 ST、NXP 測試 log 用 Python `mode_1` 和 JS `decodeLog` 跑，輸出逐位元組相同 |
| exe 重打（7,501,587 bytes） | ✅ 3 份真實 log 新舊 exe 逐位元組相同；測試 log 的 exe 輸出和 Python 相同 |
| 網頁版 Log 頁（dev server） | ✅ 貼上 ST 測試 log：`ERROR_UNKNOWN_DATA` 封包標紅，INCOMPLETE／REDACTED 行都有顯示，console 沒有錯誤；`dist/index.html` 已重新 build |

## 5. 這次不處理

- NXP 不足 3 bytes 的行被靜默略過（使用者決定維持原樣）。
- 輸入提前結束時（例如以 pipe 輸入、內容用完），`input()` 丟出 `EOFError` traceback。
- vendor 設成 None 時，輸入的 keyword 不會切換解碼套件。
- ST 沒有起始段的 continuation 被當成起始段，可能從封包中段開始解碼（hex 有印出來）。
- 長度不符的封包在網頁版仍有 MT 標籤，也會被計入 MT 統計。
- ST 的輸出沒有 `NciR`/`NciX`，所以 Notepad++ 的 UDL 不會摺疊。
- 網頁版 Log 頁勾「只看錯誤」時，INCOMPLETE／REDACTED 這些附 hex 的行也會被藏起來。

## 6. 驗證後修正

verify agent 確認上述修改正確，另外找到 3 項，已一起修正：

1. **小寫 `rx (hidden)` 接在可見片段後面，同一個封包被算兩次**：先印一行 "restarted" 的 INCOMPLETE，檔案結尾又印一行 REDACTED，封包數加 2，而且封包其實沒有重新開始。
   - 改為：hidden 的 continuation 把整個封包標成 REDACTED，但保留已收到的 hex；只在結尾印一行、算一次。
2. **`(hidden)` 之後的可見片段被直接丟掉**（原本就有）：例如 `(#3) Rx (hidden)` 後面接 `(#3) rx 40 00 01 00`，`40000100` 完全不會出現。
   - 改為：被隱藏封包的可見片段累積起來，附在 REDACTED 行後面：
     ```
     [REDACTED: packet #00008 payload hidden by HAL, visible segment(s) (4 byte(s), raw 40000100)]
     ```
   - 沒有可見片段時，REDACTED 行和以前完全相同。
   - Python：`Decoder.redacted_note()`；JS：`decodeLog.js` 的 `redactedNote()`。
3. **文件不精確**：
   - `Docs/README.md`：header 不足 3 bytes 時的格式其實也附 raw；改寫成條列，補上 hidden 片段與 visible segment(s) 的規則；
   - `CLAUDE.md`：補上同樣的規則。

大寫 `Rx (hidden)`（新的起始段）蓋過未湊滿的片段時，仍視為重新開始，印 INCOMPLETE restarted，這是正確的。

**輸出變化**：
- log golden 只有 st_sample 的 `#00010` 一行附上原本被丟掉的 `visible segment(s) (3 byte(s), raw 010203)`，封包數不變。
- 真實 log 中沒有 `(hidden)`，3 份真實 log 輸出不變。

**驗證**：

| 項目 | 結果 |
|---|---|
| `python -m pytest -q` | ✅ 238 passed；選單 1 端到端測試改成新預期，並新增 hidden 後接可見片段、hidden 封包被重新開始兩種情況 |
| `npx vitest run` | ✅ 1119 passed、71 skipped |
| `LOG_GOLDEN_PACKETS=1 npx vitest run` | ✅ 1167 passed、23 skipped |
| `gen_golden.py` | ✅ mode 2 golden 零差異 |
| Python／JS 亂數比對 | ✅ 600 份亂數 ST log（35% 的行是 `(hidden)`；266 份含 visible segment(s)、220 份含 restarted）：599 份逐字相同，剩 1 份是 README 已記載、無關的 `ERROR_NOT_FOUND` 文字差異 |
| exe 重打（7,501,754 bytes） | ✅ 3 份真實 log 與 nxp 測試 log：除 `File Path:` 行的斜線寫法（輸入路徑不同）外，和上一版 exe 逐字相同；st 測試 log 只有 `#00004` 由兩行合併成一行、封包數 10 → 9；hidden 測試 log 與 st 測試 log 的 exe 輸出和 Python 相同 |
| 網頁版 Log 頁（dev server） | ✅ 貼上 hidden 測試 log，REDACTED 行附 visible segment(s)、restarted 行正確顯示，console 沒有錯誤；`dist/index.html` 已重新 build |
