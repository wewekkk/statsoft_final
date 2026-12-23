# 李育丞的 Python 正文重跑查核

2026 年 12 月 23 日收到李育丞的重跑回報及下列六份指標表。回報環境為 Windows 10 Home 22H2（Build 19045.6466）、Python 3.9.25、scikit-learn 1.6.1，分析快照為 [7736f4e3b48e967b1ad07e1d8070a945b6a81968](https://github.com/wewekkk/statsoft_final/commit/7736f4e3b48e967b1ad07e1d8070a945b6a81968)。

## 輸入與執行

使用同一批組內留存的校對人類節錄與同文體外測 AI 回覆，以及快照內的 AI 開發回覆，從正文重抽特徵並重擬模型。此驗收範圍為三個正式子題及同文體外測。組內語料另行交接。

執行用的 PowerShell 指令如下。從固定快照的根目錄執行，並使用已依 `requirements.txt` 建好的 Python 3.9 虛擬環境：

```powershell
$env:PYTHONPATH = "src/python"
$python = ".\.venv\Scripts\python.exe"
& $python -m unittest discover -s tests
& $python src/python/evaluate_rq1_six_authors.py
& $python src/python/evaluate_rq2_passages.py
& $python src/python/evaluate_rq3_internal.py
& $python src/python/evaluate_rq3_external.py
```

原始 PowerShell 日誌記錄 12 月 23 日 22:44:49 至 22:45:19 的執行過程。兩項單元測試通過，測試指令與四支分析程式的結束碼均為 0。日誌亦有 jieba 相依套件的棄用警告。[終端日誌節錄與原檔校驗碼](c_python_replay_log_excerpt.txt)。

李育丞另回報四張主分析矩陣的 33 項特徵與快照一致。四張矩陣合計 763 列，各任務會使用部分相同的節錄。逐篇彙整的隨機森林結果，作家為 78／90，AI 三段版為 89／90，均與快照一致。特徵矩陣及逐篇預測檔尚未隨六份指標表存入本資料夾。

## 從 CSV 直接核對的結果

六份 CSV 以模型鍵和欄名與固定快照比對。僅截距、平均句長和正則化邏輯斯迴歸在六份表的數值均一致。下表為隨機森林的判對數。

| 分析 | 固定快照 | Windows 重跑 | 本次輸出 |
| --- | ---: | ---: | --- |
| 六作家辨識，逐段 | 188／253 | 190／253 | [指標表](c_python_metrics/rq1_six_authors_metrics.csv) |
| 三 AI 來源辨識，中央段 | 87／90 | 87／90 | [指標表](c_python_metrics/rq2_passages_central_metrics.csv) |
| 三 AI 來源辨識，三段版逐段 | 259／270 | 257／270 | [指標表](c_python_metrics/rq2_passages_up_to_three_metrics.csv) |
| 人機分類，中央段內測 | 172／180 | 172／180 | [指標表](c_python_metrics/rq3_internal_central_metrics.csv) |
| 人機分類，多段內測 | 503／523 | 503／523 | [指標表](c_python_metrics/rq3_internal_multi_metrics.csv) |
| 人機分類，同文體外測 | 51／60 | 51／60 | [指標表](c_python_metrics/rq3_external_metrics.csv) |

多段內測的平均折 ROC-AUC 只有浮點末位差異（0.9945360541679445 與 0.9945360541679447）。兩項多分類的逐段判對總數各差 2，差異發生於這次 Windows 重跑。判對總數各差 2 代表正確筆數的淨差。要判斷有幾筆改判，須取得 Windows 的逐段預測。取得後，先篩選 `model=random_forest`，逐列檢查 `sample_id` 唯一性及真實標籤，再核對折號與預測。逐篇對照另依同作品聚合預測機率的既定規則核對。正式分析引用固定快照，Windows 重跑數字另列作可重現性證據。
