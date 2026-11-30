# 資料字典（Data Dictionary）
- **專案主題**：字裡行間的指紋：人類作家與大型語言模型之計量風格辨識與統計分析
- **負責成員**：李C
- **最後更新**：2026-11-30（對齊 R 程式與第 12–13 週進度更新版）

## 1. 通用規範
- **編碼格式**：所有 `.csv` 與 `.txt` 檔案統一使用 `UTF-8`。
- **缺失值規範**：文字或編號欄位無對應值時填 `NA`；數值欄位若因分母為 0 或樣本不足無法計算，統一填 `NA`，禁止直接拋出 `ZeroDivisionError` 或殘留 `NaN`/`Inf` 進入訓練或統計檢定。
- **小數精度**：摘要報表與特徵欄位可依需要保留適當小數位數（目前 R 摘要表保留 3 位、統計檢定保留 4 位），模型訓練與檢定階段保留原始浮點數。
- **防洩漏原則**：`doc_id` 為切分單位，`train` 與 `test` 的 `doc_id` 集合交集必須為空。

---

## 2. 原始語料元資料表（`data/raw_corpus_metadata.csv`）
管理收集到的原始段落樣本，作為分組切分與特徵提取的來源表。

| 欄位名稱 | 資料型態 | 必填 | 定義與填寫規範 | 範例 |
| :--- | :--- | :--- | :--- | :--- |
| `sample_id` | String | 是 | 唯一樣本編號（如 `S001` 或 `CN_Luxun_001`） | `S001` |
| `doc_id` | String | 是 | 原始文章／作品編號；同一篇文章切出的段落須共用相同 `doc_id` | `D01` |
| `source_type` | String | 是 | 大類別標籤，目前使用 `Human` 或 `LLM` | `Human` |
| `author_or_model` | String | 是 | 細分類別標籤（作家名或模型名，如 `朱自清`、`魯迅`、`古龍`、`ChatGPT`、`Claude`、`Gemini`） | `朱自清` |
| `source_dataset` | String | 否 | 資料集來源（`Dataset1_CN`、`Dataset2_LLM`、`Dataset3_Kaggle`） | `Dataset1_CN` |
| `prompt_id` | String | 否 | `Dataset2_LLM` 填對應 Prompt 編號（如 `P01`～`P30`）；其餘填 `NA` | `NA` |
| `char_count` | Integer | 否 | 該段落總字數（目標區間約 300～500 字） | `412` |
| `raw_text` | String | 否 | 去除多餘空行與前後空白後的純文本 | `"我翻開歷史一查..."` |

---

## 3. 特徵矩陣表（`output/features_matrix.csv`）
由 Python 產出，供機器學習訓練與 R（`src/R/week13_stats_and_plots.R`）統計檢定、分佈比較與繪圖使用。

### 3.1 目前 R 腳本已對接之核心欄位
| 欄位名稱 | 資料型態 | 說明與計算定義 |
| :--- | :--- | :--- |
| `sample_id` | String | 樣本唯一編號 |
| `doc_id` | String | 原始文章編號（防資料洩漏 Group Split 依據） |
| `source_type` | String | 大類別標籤（`Human` / `LLM`） |
| `author_or_model` | String | 細分類別（作家名稱或 LLM 模型名稱） |
| `mean_clause_len` | Float | 依標點切分後，各小節有效字數之平均數 |
| `sd_clause_len` | Float | 各小節有效字數之標準差 |
| `burstiness` | Float | 相鄰兩小節有效字數差絕對值之平均 |
| `prop_len_4` | Float | 有效字數等於 4 字的小節佔總小節數的比例 |
| `punct_per_100` | Float | 每百字中標點符號出現次數 |

### 3.2 後續擴充預留欄位（五大類計量風格特徵完整版）
若後續 Python 特徵工程加入更細緻指標，建議依下列命名擴充：
- **小節字數分佈**：`prop_len_1`、`prop_len_2`、`prop_len_3`、`prop_len_4`、`prop_len_5plus`、`mean_clause_len`
- **句長節奏變異度**：`sd_clause_len`、`iqr_clause_len`、`skew_clause_len`、`burstiness`
- **標點符號指紋**：`punct_per_100`（整體），以及各類標點每百字頻率（如 `punc_comma`、`punc_period`、`punc_exclam`、`punc_quest`、`punc_dash`、`punc_ellipsis`、`punc_colon`）
- **高頻功能詞**：常見虛詞與轉折詞每百字頻率（如「的、了、著、然而、因此、此外、總而言之」）
- **詞彙豐富度**：`ttr`（相異詞數 ÷ 總詞數）、`hapax_ratio`（僅出現一次的詞彙數 ÷ 總詞數）

---

## 4. 統計輸出與模型預測表（`output/`）
- **R 統計摘要與檢定輸出**：
  - `output/week13_summary_stats.csv`：依 `source_type`（`Human` vs. `LLM`）彙整樣本數、平均小節字數、小節字數中位數、節奏變異度均值、四字短句比例均值、每百字標點數均值。
  - `output/week13_stat_tests.csv`：記錄檢定項目、統計方法（如 Wilcoxon rank-sum test、Two-sample KS test）、統計量與 `p_value`。
- **Python 模型預測輸出（`output/model_predictions.csv`，後續建模階段產出）**：
  - 建議包含 `sample_id`、`doc_id`、`model_name`、`true_group`、`pred_group`、`prob_ai`、`true_detail`、`pred_detail`。

---

## 5. MVP 手算驗收範例（供 50 字計算正確性測試）
- 挑一段約 50 字（含逗號、句號、破折號等標點）的文本，由人工逐小節計算字數、`mean_clause_len`、`burstiness`、`prop_len_4` 與 `punct_per_100`，再與 Python 程式輸出比對，確認計算邏輯一致且無異常報錯。