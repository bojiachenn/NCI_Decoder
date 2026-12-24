# PR 5 `nfc_forum_2_3_pkg` 改用欄位引擎：測試報告（2026-12-24）

分支 `refactor/optimize`，和 `4fd0fb8` 比對。

## 1. 修改內容

| 檔案 | 原本 | 現在 |
|---|---:|---:|
| `RF_Management.py` | 851 | 343 |
| `NCI_Core.py` | 588 | 302 |
| `__table__.py` | 400 | 162 |
| `NFCEE_Management.py` | 179 | 66 |
| **Python 合計** | **5,742** | **4,597** |

從最初的 7,685 行算起是 **−40.2%**。2.3 仍然沒有接上派發，輸出格式維持 2.3 自己的寫法。

## 2. 驗證

2.3 沒有派發入口，也沒有網頁版可以對照，只能直接呼叫指令函式，和原版比對輸出與例外訊息。

| 項目 | 結果 |
|---|---|
| 新舊比對：逐 byte 掃描 | 2,104,988 個封包（含 2.3）、派發表、全部查表、3 份真實 log，0 差異 |
| 新舊比對：隨機 | 每組 163,852 個封包（含 2.3），2 組種子，0 差異 |
| 重跑 4 個產生器、pytest、vitest、`fuzz_parity.py` | 全部通過 |
| 保留檢查 | 0 遺漏；110 行註解只留在 2.0 的表（65）或函式（45） |
| 故意改壞 6 處 | 全部抓得到。短 AID 那處第一次沒抓到，補上結構化的路由項目後抓得到 |
| 解碼核心 | 每封包 28.3 → 28.9 µs（+2%；PR 4 時為 +11% 到 +14%，差異來自量測波動） |
| exe（4,778,792 bytes） | 和 `main` 的正式 exe 比對 10 種情境，全部相同；時間 1.76 秒、1.76 秒 |

exe SHA-256：`507d80ef382e0e17d5755d55d536fad9c28b7521d0bfdc1751272a681954fb90`。2.3 不在 exe 內，這項只能證明其他套件沒有受影響。

## 3. 2.3 的既有錯誤（沒有修改）

重構時逐一確認並原樣保留：

| 位置 | 現況 |
|---|---|
| `RF_INTF_ACTIVATED_NTF` | Number of Credits 當十進位解析：`10` 印 10（應為 16），`0A` 會丟 `ValueError` |
| `RF_DISCOVER_SELECT_CMD` | RF Interface 未知時，括號內印的是 RF Protocol 的值 |
| `LISTEN_MODE_ROUTING_INFO` | AID 不到 3 bytes 時不印；`SC Route` 的編號用成外層項目的編號；Reference data 與 Mask 只印 1 byte |
| `RF_INTF_ACTIVATED_NTF` | NFC-DEP Poll（Table 102）沒有解析 Data Exchange LR |
| `CORE_INIT_RSP` | Max Routing Table Size、Max NFC-V RF Frame Size 沒有轉換 little endian |
| Conn ID | 少了右括號 |

這些多半是 2.0 已修正、2.3 沒有同步的項目。

## 4. 未驗證

- 這次的 exe 沒有在真正的主控台視窗手動操作。
