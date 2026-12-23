# 正式分析資料字典與來源索引

本文件對應《字裡行間的指紋》三個正式子題與兩項番外。原作、節錄、提示與題對各有不同識別碼。從預測回查時，先確認分析資料集及分析單位，再依下列鍵連回收樣清單。CSV 和 JSONL 使用 UTF-8。空白或缺失標記表示該欄未留存可確認資料。

## 依識別碼查回來源

| 分析資料 | 對照方式 | 來源及交叉核對 |
| --- | --- | --- |
| 早期人類散文，120 篇原作 | 用 `doc_id` 串接原作來源與開發或外測分流。用 `sample_id` 回查實際節錄，並核對出版掃描網址、印刷頁碼及 PDF 頁碼。 | [120 篇來源與版次](../data/rq1_human_120_manifest.csv)、[90 篇開發與 30 篇外測分流](../data/human_rq1_rq3_split.csv)、[開發節錄與校對頁碼](../data/rq1_passage_manifest.csv) |
| AI 開發散文，90 篇、270 段 | 用 `sample_id` 回查節錄位置及有效字數，再以 `doc_id` 對到收件索引的模型服務、`prompt_id` 與時間依據。依 `prompt_id` 找到提示原文。這批是共用提示的開發回覆。 | [節錄索引](../results/rq2_passages/passage_manifest.csv)、[逐篇收件索引](../data/ai_formal_intake_dates.csv)、[共用提示](../data/prompts_human_ai_essays.json) |
| 同文體外測與模仿番外，30 題對、60 篇 AI 回覆 | 用 `pair_id` 回到題對及提示，`human_doc_id` 對回人類留出原作。依 `source` 和 `condition` 找對應原文紀錄，`accepted` 表示納入，`body_sha256` 可核對留存正文。一般版用於人機外測，一般與模仿兩版用於模仿對照。 | [配對提示](../data/rq3_rq4_paired_prompts.json)、[同文體逐對預測](../results/rq3_external/pair_predictions.csv)、[模仿逐對預測](../results/rq4_imitation/pair_predictions.csv) |
| HC3 心理問答與當代人類試測 | HC3 以固定快照及同題成對規則取得 167 題。當代人類試測以來源稽核表回查署名與作品，用於觀察誤報。 | [HC3 快照](https://huggingface.co/datasets/Hello-SimpleAI/HC3-Chinese/blob/09a687b/psychology.jsonl)、[HC3 逐段預測](../results/rq3_external_hc3/model_predictions.csv)、[當代來源稽核](../results/human_contemporary_pilot/source_audit.json) |

同文體外測的逐篇收樣紀錄如下。三個來源在每種條件各有 10 篇納入回覆。

| 來源 | 一般版 | 模仿版 |
| --- | --- | --- |
| ChatGPT | [收樣表](../data/rq3_rq4_chatgpt_general_intake.csv) | [收樣表](../data/rq3_rq4_chatgpt_imitation_intake.csv) |
| Claude | [收樣表](../data/rq3_rq4_claude_general_intake.csv) | [收樣表](../data/rq3_rq4_claude_imitation_intake.csv) |
| Gemini | [收樣表](../data/rq3_rq4_gemini_general_intake.csv) | [收樣表](../data/rq3_rq4_gemini_imitation_intake.csv) |

**收件時間的證據範圍。** 90 篇開發回覆來自 30 道共用提示，三個服務各 30 篇。63 篇在生成後立即貼回，以 `received_at` 近似生成時間。27 篇以 `local_file_modified_at` 追溯來源檔。判讀依據見 `generation_time_basis`。精確模型版本與部分生成方式未核實。分析與重跑使用組內保留的當次回覆。受限原文按各來源與課程的公開範圍提供。

**HC3 授權記載。** [發布資料卡](https://huggingface.co/datasets/Hello-SimpleAI/HC3-Chinese)標示 CC BY-SA 4.0，並載明若上游限制較嚴，沿用上游條件。[作者的上游授權清單](https://github.com/Hello-SimpleAI/chatgpt-comparison-detection#dataset-copyright)將中文 psychology 的來源列為 CC0。專案提供固定來源連結與外測分析結果。

## 特徵與預測欄位

實際的特徵矩陣每列對應一個 `sample_id`，`doc_id` 用於原作彙整。`group_id` 是分折群組，依題目使用原作、同題提示或原作和參照提示的連結群組。模型輸出另記 `model`、`fold`、真實標籤 `actual`、預測標籤 `predicted` 及類別機率。內測資料見[中央段特徵矩陣](../results/rq3_internal/central/features_matrix.csv)和[逐段預測](../results/rq3_internal/central/model_predictions.csv)。

| 特徵欄位 | 欄數 | 定義與單位 |
| --- | ---: | --- |
| `section_ratio_1` 至 `section_ratio_5` | 5 | 長度 1、2、3、4、5 字以上的小節占比。 |
| `mean_section_length`、`mean_sentence_length`、`section_sd`、`section_iqr`、`section_skew`、`burstiness` | 6 | 平均小節長、平均整句長、小節長的標準差、四分位距、偏度及相鄰小節長度絕對差平均。偏度無單位，其餘以有效字計。少於兩小節時相鄰差記 0。 |
| `punct_*_per100` | 9 | 逗號、句號、驚嘆號、問號、分號、冒號、頓號、破折號與省略號的每百有效字次數。 |
| `func_*_per100` | 11 | 的、了、著、而、但、與、或、然而、因此、此外、總而言之的每百有效字次數。較長詞優先比對。 |
| `ttr`、`hapax_ratio` | 2 | 不同詞數、只出現一次的詞數，各除以 jieba 斷詞後的總詞數。 |

有效字為 Unicode 字母與數字，不含標點和空白。沒有有效字時回傳空特徵。手算、空文字及無標點案例見[測試程式](../tests/test_features.py)，完整計算見[特徵實作](../src/python/features.py)。
