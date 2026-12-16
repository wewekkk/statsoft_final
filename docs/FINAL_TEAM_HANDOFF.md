# 期末專題組員交接

Python 的期末語料、33 項特徵、三個分類任務與人類／AI 逐段錯誤分析已整理完成。以下依原提案分工列出兩位組員要接手的工作。 [原始提案](AppendixA_Proposal.docx) · [專案 README](../README.md)

詳細操作可分別參考 [潘同學的 R 與報告手冊](GUIDE_A_R_REPORT.md) 和 [李同學的驗收與網站手冊](GUIDE_C_VALIDATION_WEBSITE.md)。


| 負責人 | 期末剩餘工作 |
| --- | --- |
| A | R 獨立分析、統計圖表及報告定稿，交 Word 與同版 PDF。交叉檢查 B 的 Python 分組與結果。 |
| B | Python、語料與外測的技術證據已補。網站可供查看後，核對連結與展示數字。[B 查核紀錄](B_FINAL_VERIFICATION.md) |
| C | 從另一份 clone 重跑 Python 與 R，留下獨立驗收紀錄。整合附錄 B、網站、簡報、字幕影片及交件 ZIP，協調 GitHub 版本標記。交叉檢查 A 的統計假設與圖表。 |
| A、B、C 各自 | 依實際操作補 AI 採納理由，完成公開確認與同意、個人反思及保密互評。正式繳交由組內確認的代表操作。 |


## 潘奕豪｜R 統計、圖表與書面報告

1. 在 repo 根目錄執行下方指令，用期末 180 段的特徵表重跑 R 分析。先確認三張混淆矩陣與 Python 結果一致，人類／AI 隨機森林應為人類判對 85 段、判錯 5 段，AI 判對 87 段、判錯 3 段。
2. 用 `stat_tests.csv` 回答人類和 AI 的斷句節奏有哪些差異。報告請列出比較單位、兩組中位數及 Holm 校正後的 p 值。可先核對平均小節字數，人類作品平均值的中位數約 8.03 字，AI 題目平均值的中位數約 10.29 字，Wilcoxon 校正後 p 約為 3.07 × 10⁻⁷。
3. 選用平均小節長度分佈圖、PCA 圖和三張混淆矩陣。引用 PCA 圖時標明前兩軸的解釋變異比例，PC1 為 22.0%，PC2 為 13.6%。將分類總覽與八筆錯誤案例整合到書面報告，交代年代、題材與本次語料的限制。 [逐段錯誤分析](COLLATED_HUMAN_AI_ERROR_ANALYSIS.md)
4. 依提案審查 Python 程式與資料切分，核對原作及提示題號是否按組留出，並把發現交給李同學記錄。

### 執行 R

本機需有 R 與 `ggplot2`。以下指令使用已安裝的套件，並跳過本機尚未完成的 `renv` 啟動。

```sh
Rscript --vanilla -e 'library(ggplot2)'
Rscript --vanilla src/R/final_stats_and_plots.R
```

程式讀取[期末 R 特徵表](../results/collated_stylometry/features_matrix_r.csv)及三個任務的 `model_predictions.csv`。預設輸出至 `results/final_r/`，也可在指令最後指定另一個輸出目錄。

| 輸出 | 內容 |
| --- | --- |
| `rhythm_group_means.csv`、`stat_tests.csv` | 分組後的五個節奏指標、檢定結果與 Holm 校正後 p 值 |
| `clause_length_distribution.png` | 六個作家或模型的平均小節字數分佈，每點是一段節錄 |
| `pca.png`、`pca_*.csv` | 標準化特徵的 PCA 圖、座標、負荷量及解釋變異比例 |
| `confusion_*.png`、`confusion_*.csv` | 三個分類任務各自的混淆矩陣，以 README 總覽使用的模型為準 |

人類／AI 比較先將人類端同一原作的節錄取平均，再將 AI 端同一題的三個模型取平均，以 33 篇原作與 30 個題號為分析單位，做 Wilcoxon 與 KS 檢定。人類作家間用作品層級的 Kruskal–Wallis 檢定。AI 模型間用以題號配對的 Friedman 檢定。同一比較中的多個檢定一起做 Holm 校正。人類與 AI 的題材設計有參照關係，組間檢定以探索性結果解讀。PCA 是全語料的描述性圖，分類分數仍以留出預測為準。

## 李同學｜獨立驗收、附錄與成果包

1. 在全新資料夾依 README 重跑期末 Python 流程，再用上方指令重跑 R。記錄環境、指令、結果與差異。確認三個任務的指標可重現，並核對 R 輸出的混淆矩陣。
2. 檢查資料字典與每週會議紀錄是否涵蓋期末語料和欄位。整理約 50 字短文的手算驗證紀錄、附錄 B 除錯表，以及 `corpus-leakage-guard` 的正常切分與故意洩漏雙案例。依提案審查潘同學的統計假設與圖表。
3. 依原提案把核對過的期末圖表放進 `index.htm`、PPT 和解說影片。網站可連到 README、提示詞及逐段錯誤分析。與兩位組員確認公開素材及附錄 D 簽署情況，再統整成果 ZIP 與 GitHub 交件版本。

提案時程為 12/17 完成獨立重跑驗收和成果草稿，12/18 23:59 標記 `final-v1.0` 並繳交。 [原始提案](AppendixA_Proposal.docx)

### 報告的基準比較

可選用僅截距與僅平均句長兩個基準，也可並列。僅截距衡量只知道訓練折類別比例時的表現。僅平均句長衡量一項簡單風格特徵的辨識能力。完整指標與可重跑的指令見 [README 的基準比較](../README.md#兩個基準與無截距對照)。
