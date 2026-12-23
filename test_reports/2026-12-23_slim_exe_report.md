# 縮小單一檔案 exe（PR P）：測試報告（2026-12-23）

## 1. 修改內容

單一檔案 exe 每次啟動都要先解壓縮。`NCI_Decoder.spec` 的 `excludes` 排除了解碼器用不到的模組：`bz2`、`decimal`、`hashlib`／`ssl`（OpenSSL）、`lzma`、`socket`／`select`、`unicodedata`。程式碼與檔名不變。

| | 舊 exe | 新 exe |
|---|---|---|
| 檔案（`dist\`） | `NCI_Decoder_v2.0_1211_backup_20261223.exe` | `NCI_Decoder_v2.0_1211.exe` |
| 大小 | 7,501,754 bytes | 4,803,084 bytes（−36%） |
| SHA-256 | `59a459963b66d8d3…` | `3fead1bf2470b5c6…` |
| 內含的 DLL／pyd | 10 個 | 2 個（Python 與 VC 執行環境） |

新 exe 由 `main`（`419688f`）打包，程式碼和舊 exe 相同，只有打包設定不同。exe 不在 git 內。

## 2. 執行時間

解真實 ST log（5 MB），新舊交錯執行，取中位數：

| 輪次 | 舊 | 新 | 變化 |
|---|---:|---:|---:|
| 優化分支，第 1 輪（各 9 次） | 2.11 秒 | 1.70 秒 | −19.3% |
| 優化分支，第 2 輪（各 7 次） | 2.11 秒 | 1.66 秒 | −21.3% |
| **`main` 的正式 exe（各 7 次）** | **2.24 秒** | **1.86 秒** | **−16.9%** |

兩版都偶爾出現 3.6 到 4.1 秒的尖峰，所以比較中位數。三輪都高於 15% 的門檻，實際約快 17% 到 21%。

## 3. 功能比對

`tools/compare_exe.py`（目前在 `refactor/optimize` 分支）讓新舊 exe 接收相同輸入，比對畫面、錯誤輸出、結束代碼與所有 `_d.txt`：

| 情境 | 結果 |
|---|---|
| Nxp：`sx5w_open.txt`、`raw_log.txt`、`nxp_sample.log` | ✅ 逐位元組相同 |
| ST：`sx6_000F_Lv3.log`、`st_sample.log` | ✅ 逐位元組相同 |
| 整個資料夾加 filter | ✅ 相同 |
| vendor 為 None，手動輸入 keyword | ✅ 相同 |
| 選單 2：14 筆輸入（正常、HDLL、CRC 錯誤、長度錯誤、非 hex、未知指令），Nxp 與 forum 各一輪 | ✅ 相同 |
| 錯誤的選單輸入、`r` 重新載入、找不到檔案 | ✅ 相同 |
| 沒有 `config.json`、`config.json` 格式錯誤 | ✅ 相同 |
| 輸入提前結束 | ✅ 同樣以 EOFError 結束；traceback 相同 |

比對時忽略選單上隨機的顏文字、程序編號與 traceback 行號。以上在優化分支與 `main` 的 exe 各跑過一次，結果相同。`main` 的 pytest 238 個通過。

真正的主控台視窗：使用者雙擊優化分支打包的 exe，確認正常。

## 4. 未驗證

- 其他電腦上的啟動時間與防毒軟體反應。
