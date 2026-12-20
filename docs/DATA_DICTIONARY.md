# 現行資料字典

所有結果都對應報告使用的分析版本。資料目錄保留來源資訊、固定輸入和收樣清單，結果目錄存放可核對的特徵、留出預測、統計表及圖。CSV 使用 UTF-8。

| 檔案 | 一列的單位 | 重要欄位與用途 |
|---|---|---|
| [人類原作清單](../data/rq1_human_120_manifest.csv) | 一篇原作 | doc_id 對應作品，label 為作家，source_url 和 source_revision 記電子版本，scan_url、scan_pdf_pages、scan_printed_pages 記出版校對位置。 |
| [人類作品分流](../data/human_rq1_rq3_split.csv) | 一篇原作 | assignment 區分 90 篇開發作品與 30 篇同文體外測作品，doc_id 用於檢查兩邊互斥。 |
| [子題一節錄](../data/rq1_passage_manifest.csv) | 一段節錄 | sample_id 識別節錄，doc_id 對應原作。字數欄以 Unicode 字母及數字計有效字。 |
| [AI 來源與時間](../data/ai_formal_intake_dates.csv) | 一篇 AI 回覆 | prompt_id 為共用題號，received_at 是收件時間，local_file_modified_at 是來源檔修改時間。approximate_generated_at 的推估依據見 generation_time_basis。空欄表示未查證或無該欄紀錄。 |
| [外測及模仿題對](../data/rq3_rq4_paired_prompts.json) | 一個題對 | pair_id 對應人類原作、指定 AI、一般與模仿指令。[收樣 CSV 示例](../data/rq3_rq4_claude_general_intake.csv)記 condition、accepted、中央段有效字數及貼送時間。 |
| [子題三中央段特徵](../results/rq3_internal/central/features_matrix.csv) | 一段節錄 | source_type 為 human 或 ai，label 為作家或 AI 來源。group_id 可把參照原作與提示一起分折。33 項特徵的計量見 [分析細節](../README_final.md)。 |
| [子題三留出預測](../results/rq3_internal/central/model_predictions.csv) | 模型對一段的留出預測 | fold 為測試折，actual 與 predicted 為真實與預測標籤，prob_ai、prob_human 為 0 至 1 的模型分數。 |
| [同文體逐對預測](../results/rq3_external/pair_predictions.csv) | 每個模型的一個題對 | human_predicted、ai_predicted 為兩端判定，correct 為題對中判對的篇數（0 至 2）。 |
| [R 檢定](../results/revised_r/stat_tests.csv) | 一項特徵的一種檢定 | question 定義校正家族，n、other_n 記分析樣本數，p_value 和 p_holm 為原始及 Holm 校正後的 p 值。配對差以 AI 減人類表示。 |

部分源文需由組內依權利提供。各分析的入口及額外輸入見 [重跑清單](../README_final.md#python-驗收交接)。[早期版本資料字典](https://github.com/wewekkk/statsoft_final/blob/archive/legacy-analysis/docs/DATA_DICTIONARY.md)保留於歷史分支。
