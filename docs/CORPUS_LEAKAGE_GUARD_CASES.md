# corpus-leakage-guard 實測紀錄

用新版特徵表與留出預測重跑，正常案例涵蓋 180 段、88 組及五個測試折，結束碼為 0。將預測檔複製到暫存位置，只把隨機森林的 `rq1-120/魯迅/為了忘卻的記念#central` 從第 1 折改到第 2 折。檢查器回報 `prompt/P10` 跨第 1、2 折，結束碼為 1。 [正常輸出](../results/corpus_leakage_guard/revised_rq3_normal.json) · [跨折輸出](../results/corpus_leakage_guard/revised_rq3_split_group.json)

```sh
python .agents/skills/corpus-leakage-guard/scripts/check_folds.py \
  results/rq3_internal/central/model_predictions.csv \
  --manifest results/rq3_internal/central/features_matrix.csv --task human-ai
```

[先前的原作跨折案例](https://github.com/wewekkk/statsoft_final/blob/archive/legacy-analysis/docs/CORPUS_LEAKAGE_GUARD_CASES.md)保留在歷史分支。
