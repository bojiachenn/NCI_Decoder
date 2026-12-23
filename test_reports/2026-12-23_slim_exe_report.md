# 縮小單一檔案 exe（PR P）：測試報告（2026-12-23）

## 1. 修改內容

單一檔案 exe 每次啟動都要先解壓縮。`NCI_Decoder.spec` 的 `excludes` 排除了解碼器用不到的模組：`bz2`、`decimal`、`hashlib`／`ssl`（OpenSSL）、`lzma`、`socket`／`select`、`unicodedata`。程式碼與檔名不變。

| | 舊 exe | 新 exe |
|---|---|---|
| 路徑 | `NCI_Decoder\dist` | `NCI_Decoder_opt\dist` |
| 大小 | 7,501,754 bytes | 4,802,650 bytes（−36%） |
| SHA-256 | `59a459963b66d8d3…` | `d16b8702dad41522…` |
| 內含的 DLL／pyd | 10 個 | 2 個（Python 與 VC 執行環境） |

新 exe 由優化分支打包，所以也包含刪除舊註解後的原始碼，程式邏輯相同。

## 2. 執行時間

解真實 ST log（5 MB），新舊交錯執行，取中位數：

| 輪次 | 舊 | 新 | 變化 |
|---|---:|---:|---:|
| 第 1 輪（各 9 次） | 2.11 秒 | 1.70 秒 | −19.3% |
| 第 2 輪（各 7 次） | 2.11 秒 | 1.66 秒 | −21.3% |

兩版都偶爾出現 3.6 到 4.1 秒的尖峰，所以比較中位數。兩輪都高於 15% 的門檻。

## 3. 功能比對

`tools/compare_exe.py` 讓新舊 exe 接收相同輸入，比對畫面、錯誤輸出、結束代碼與所有 `_d.txt`：

| 情境 | 結果 |
|---|---|
| Nxp：`sx5w_open.txt`、`raw_log.txt`、`nxp_sample.log` | ✅ 逐位元組相同 |
| ST：`sx6_000F_Lv3.log`、`st_sample.log` | ✅ 逐位元組相同 |
| 整個資料夾加 filter | ✅ 相同 |
| vendor 為 None，手動輸入 keyword | ✅ 相同 |
| 選單 2：14 筆輸入（正常、HDLL、CRC 錯誤、長度錯誤、非 hex、未知指令），Nxp 與 forum 各一輪 | ✅ 相同 |
| 錯誤的選單輸入、`r` 重新載入、找不到檔案 | ✅ 相同 |
| 沒有 `config.json`、`config.json` 格式錯誤 | ✅ 相同 |
| 輸入提前結束 | ✅ 同樣以 EOFError 結束；traceback 只有行號不同，因為刪除了註解 |

比對時忽略選單上隨機的顏文字、程序編號與 traceback 行號。

## 4. 未驗證

- **真正的主控台視窗**：以上都用 pipe 輸入。曾嘗試自動操作主控台，兩次都因測試程式無法送入按鍵而沒有結果。請雙擊新 exe 手動確認一次。
- 其他電腦上的啟動時間與防毒軟體反應。
