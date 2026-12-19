# corpus-leakage-guard 實測紀錄

[技能文件](../.agents/skills/corpus-leakage-guard/SKILL.md)說明何時啟用、輸入、檢查方式、輸出與適用範圍。技能搭配 Python 檢查器，以正式特徵表提供樣本與群組的對照，檢查留出預測裡是否每個樣本只出現一次、群組是否跨折，以及是否涵蓋正式五折。

| 案例 | 輸入 | 預期 | 實際 |
| --- | --- | --- | --- |
| 正常分折 | 正式人類／AI 隨機森林留出預測 | 180 段、63 組，群組各只出現在一個測試折 | 結束碼 0，180 段、63 組，未發現跨折群組。[輸出](../results/corpus_leakage_guard/normal.json) |
| 故意洩漏 | 正式預測檔的暫存副本，單獨把「徐志摩／巴黎的麟爪 #1」的隨機森林分折由 1 改成 2 | 同原作的其他段落留在第 1 折，檢查器應指出該原作跨折 | 結束碼 1，指出 `work/徐志摩/巴黎的麟爪` 出現在第 1、2 折。[輸出](../results/corpus_leakage_guard/split_group.json) |

異常案例只改動暫存副本。當其中一折作為測試時，同一原作的另一段就會落在該折訓練集合，這是分組驗證要避免的情況。檢查器依已儲存的分折重建這個關係。實際擬合時使用哪些資料，另由原評估程式的當折群組互斥檢查佐證。

## 重跑方式

從 repo 根目錄執行技能文件裡的正式資料指令。重做異常案例時，先將預測 CSV 複製到暫存位置，用文字或表格工具在副本中找到 `model=random_forest`、`sample_id=徐志摩/巴黎的麟爪#1` 的那一列，把 `fold` 從 1 改成 2。對副本執行同一指令，其他參數維持相同。

## AI 協作紀錄

組員提出要把分組防洩漏查核整理為課堂要求的可重用技能。Codex 使用 skill-creator 指引撰寫專案內的技能和檢查器，以正式預測驗證正常情形，再以人為注入的跨折測試驗證失敗情形。正式模型、語料與原始預測維持原樣。組員可把本人實際審查、採納或修正的理由補進附錄 B。

## 新版子題三中央段

用新版特徵表與留出預測重跑，正常案例涵蓋 180 段、88 組及五個測試折，結束碼為 0。將預測檔複製到暫存位置，只把隨機森林的 `rq1-120/魯迅/為了忘卻的記念#central` 從第 1 折改到第 2 折。檢查器回報 `prompt/P10` 跨第 1、2 折，結束碼為 1。 [正常輸出](../results/corpus_leakage_guard/revised_rq3_normal.json) · [跨折輸出](../results/corpus_leakage_guard/revised_rq3_split_group.json)

```sh
python .agents/skills/corpus-leakage-guard/scripts/check_folds.py \
  results/rq3_internal/central/model_predictions.csv \
  --manifest results/rq3_internal/central/features_matrix.csv --task human-ai
```
