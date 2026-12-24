# LN_WT 修正：測試報告（2026-12-24）

設定參數 `60`（LN_WT）的 2.0 與 NXP 解碼改為相同，Python 與網頁版一起修改。

## 1. 修改內容

| 情況 | 2.0 原本 | NXP 原本 | 現在（兩者相同） |
|---|---|---|---|
| `0A` | `10 (0A)`，309.314 ms | `10 ms (0A)` | `10 (0A)`，309.314 ms |
| `0F` | RFU | `15 ms (0F)` | RFU |
| `1A`（高 4 bits 不是 0） | RFU | `26 ms (1A)` | WT = 10，309.314 ms，加印 `* Warning: upper 4 bits are RFU, expected 0 (raw 1A)` |
| `0A 05`（Len 2） | 整段當成一個數字 | 整段當成一個數字 | 只解第 1 個 byte，加印 `* Warning: Len 2, expected 1 (raw 0A05)` |

NXP 不再有自己的寫法：Python 直接呼叫 2.0 的函式，網頁版兩邊共用 `LN_WT()`。

## 2. 依據

- NCI 2.0：LN_WT 長度 1 byte，值是 [DIGITAL] 的 Waiting Time，預設 10，高 4 bits 為 RFU。
- ECMA-340 第 3 版 12.5.1.2.1：`RWT = (256 × 16 / fc) × 2^WT`，WT 為 0 到 14，15 為 RFU；WT = 0 是 302 µs，WT = 14 是 4,949 ms。
- Linux 核心 `net/nfc/digital_dep.c` 的 15 格逾時表和公式一致（差距小於 0.5 ms）。
- 手邊沒有 [DIGITAL] 文件，尚未直接對照它的 RWT 定義。

## 3. 驗證

比對方法：由規格獨立寫出預測程式，把舊輸出換算成預期輸出，再要求新輸出逐字相同。

| 項目 | 結果 |
|---|---|
| 新程式與預期輸出，窮舉比對 | 2,190,652 個封包，0 差異 |
| 新程式與預期輸出，隨機封包 | 163,902 個，0 差異 |
| `tools/accept.py`（新基準 `68a22b8`） | 全部通過 |
| pytest／vitest | 322／1,242 通過 |
| `fuzz_parity.py` | 15,620 筆，Python 與網頁版逐字相同 |
| 38 份真實 log，新舊 Python 比對 | 封包總數不變；只有 11 處 `LN_WT` 改變，都是 `0A` |
| exe 與 Python 原始碼，4 份真實 log | 位元組相同 |
| 新舊 exe，6 種情境逐行比對 | 只有 NXP log 的 1 處 `LN_WT` 不同 |
| 重建後的網頁 | `0A`、`1A`、`0F` 在 2.0 與 NXP 都正確，console 沒有錯誤 |

## 4. exe

- 新版：`dist/NCI_Decoder_v2.0_1211.exe`，4,783,271 bytes，SHA-256 `56f92952b485c7ffe69663966e467bb522134e362bb0a0a0a2d88415f6a9a74a`
- 前一版（B1）備份：`dist/NCI_Decoder_v2.0_1211_backup_20261224e.exe`

## 5. 沒有處理

- NCI 2.3 套件的 `LN_WT` 仍印毫秒。這個套件還沒和 2.3 規格比對，也無法從選單使用。
- NXP 未定義的 bit rate（例如 `07`）仍印 `For proprietary use`，2.0 印 `RFU`。
