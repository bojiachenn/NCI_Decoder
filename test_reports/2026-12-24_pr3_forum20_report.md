# PR 3 `nfc_forum_2_0_pkg` 改用欄位引擎：測試報告（2026-12-24）

分支 `refactor/optimize`，和 `4fd0fb8` 比對。

## 1. 修改內容

| 檔案 | 原本 | 現在 |
|---|---:|---:|
| `NCI_Core.py` | 595 | 304 |
| `RF_Management.py` | 664 | 295 |
| `NFCEE_Management.py` | 166 | 72 |
| `fields.py`（引擎） | 55 | 84 |
| **Python 合計** | **7,171** | **6,446** |

從最初的 7,685 行算起是 −16.1%。

所有指令 function、docstring、說明註解與 function 內的說明字串都保留。移除的是 `RF_Management.py` 的 `_SubRaw`、`_ShortField`、`_with_sub` 和幾個巢狀小函式，功能由引擎的 `Reader.sub` 提供。

## 2. 驗證

| 項目 | 結果 |
|---|---|
| 新舊比對：逐 byte 掃描 | 2,104,988 個封包、派發表、全部查表、3 份真實 log，0 差異 |
| 新舊比對：隨機與巢狀組合（新增） | 101,825 個封包，vendor 為 Nxp、None、St，含小寫 hex，0 差異 |
| 重跑 4 個產生器 | 無差異 |
| pytest、vitest、含 log 封包 | 全部通過 |
| `fuzz_parity.py` | 15,344 筆，mismatch 0 |
| 保留檢查 | 0 遺漏 |
| exe（4,791,714 bytes） | 和 `main` 的正式 exe 比對 10 種情境，全部相同 |

exe SHA-256：`4e51f6d4620a74ec2199c5772eab0d0d172acd1c89db171367f5cf93f042ab0c`

過程中發現並處理的問題：
- **隨機比對第一版抓不到故意改壞的 `Data Exchange LR`**：純隨機很難湊出正確的巢狀長度。改為逐欄組出 `RF_DISCOVER_NTF` 與 `RF_INTF_ACTIVATED_NTF` 後，6 種故意改壞都抓得到。
- **`LISTEN_MODE_ROUTING_INFO` 的呼叫方式一度改變**，8 個既有測試失敗。已恢復 `(raw, vendor, model)` 的介面，測試沒有修改。

## 3. 效能

| 項目 | `main` | PR 3 |
|---|---:|---:|
| exe 解真實 ST log，各 18 次交錯執行，中位數 | 2.05 秒 | 2.03 秒 |
| 解碼核心，每封包（3 次量測） | 29.0 到 31.7 µs | 30.9 到 33.8 µs（+5% 到 +7%） |

解碼核心固定慢約 2 µs。以 1,325 個封包的 ST log 計算約 3 毫秒，在 exe 執行時間中看不出來。`compare_exe.py` 第一次量到 +6.7%，增加輪次重量後沒有差異。

## 4. 未驗證

- 這次的 exe 沒有在真正的主控台視窗手動操作。
