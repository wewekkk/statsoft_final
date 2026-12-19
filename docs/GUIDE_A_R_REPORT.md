# 潘同學｜R 分析與書面報告操作手冊

**歷史紀錄。** 此文件保存先前的分工與操作流程。現行分工與操作方式見 [新版交接](https://github.com/wewekkk/statsoft_final/blob/85745d166449a50b03e9efc224bad4d0becb005a/docs/REVISED_A_C_HANDOFF.md)。

你的交付物是 R 產出的統計表與圖、書面報告的結果與討論，以及對 Python 分組方式的審查紀錄。

## 1. 取得期末檔案

在終端機執行以下指令。Windows 可以使用 Git Bash。若已有自己的工作副本，可另建一份新資料夾供驗收。

```sh
git clone --branch python https://github.com/wewekkk/statsoft_final.git stylometry-final
cd stylometry-final
git rev-parse --short HEAD
```

記下最後一行顯示的提交版本。下面是你要用的檔案：

| 檔案 | 用途 |
|---|---|
| [期末 R 特徵表](https://github.com/wewekkk/statsoft_final/blob/python/results/collated_stylometry/features_matrix_r.csv) | 180 段散文的資料，每段一列 |
| [R 程式](https://github.com/wewekkk/statsoft_final/blob/python/src/R/final_stats_and_plots.R) | 讀取特徵表、做檢定和 PCA、產出三張混淆矩陣 |
| [正式指標總覽](https://github.com/wewekkk/statsoft_final/blob/python/README.md#三個研究問題的分類結果總覽) | 寫作家、AI 模型及人類／AI 辨識的模型結果 |
| [人類／AI 錯誤分析](https://github.com/wewekkk/statsoft_final/blob/python/docs/COLLATED_HUMAN_AI_ERROR_ANALYSIS.md) | 討論錯判篇目及結果限制 |

## 2. 執行 R

先安裝 R。若 `ggplot2` 尚未安裝，在 R 應用程式的 Console 執行：

```r
install.packages("ggplot2", repos = "https://cloud.r-project.org")
```

回到專案根目錄的終端機執行：

```sh
Rscript --vanilla -e 'library(ggplot2)'
Rscript --vanilla src/R/final_stats_and_plots.R results/final_r
```

使用 RStudio 時，可以用這段單獨啟動同一支腳本。先把 Working Directory 設到含有 README 的專案根目錄。

```r
stopifnot(file.exists("src/R/final_stats_and_plots.R"))
system2(
  file.path(R.home("bin"), "Rscript"),
  c("--vanilla", "src/R/final_stats_and_plots.R", "results/final_r")
)
```

找不到 CSV 時，用 `getwd()` 檢查所在目錄。出現找不到 `ggplot2` 時，確認安裝套件和執行腳本用的是同一套 R。如果分數和 README 不一致，先記下提交版本、實際讀取的 CSV 和錯誤訊息，再重跑比較。

## 3. 看輸出並寫進報告

| 輸出 | 怎麼讀與怎麼寫 |
|---|---|
| `rhythm_group_means.csv` | 人類先依原作取平均，得到 33 個單位。AI 先依共用題號取平均，得到 30 個單位。人類／AI 節奏比較使用這兩組單位。 |
| `stat_tests.csv` | 找出人類／AI 的五個節奏指標，逐項抄錄檢定、兩組中位數與 Holm 校正後 p 值。方向依中位數判讀。 |
| `clause_length_distribution.png` | 每點代表一段，按六位作家或模型顯示平均小節字數的分布。圖說標明「每點一段」。 |
| `pca.png`、`pca_variance.csv`、`pca_loadings.csv` | 目前 PC1 約 22.0%、PC2 約 13.6%。先核對重跑檔，再把兩個比例寫進圖說。若要解讀軸，先看負荷量較大的特徵。 |
| `confusion_*.png`、`confusion_*.csv` | 核對實際與預測標籤。人機隨機森林應為人類判對 85、誤判 5，AI 判對 87、誤判 3。 |

檢定方法分別是人類／AI 的 Wilcoxon 與 KS、作家間的 Kruskal–Wallis，以及三個 AI 模型按題目配對的 Friedman。報告可以先用這句當骨架，再按你的實際輸出修正：

> 以原作與提示題號為單位計算平均小節長度後，人類組的中位數約為 8.03 字，AI 組約為 10.29 字。Wilcoxon 檢定經 Holm 校正後的 p 值約為 3.07 × 10⁻⁷。

討論可分成三段：先寫斷句節奏差異，再寫三個分類任務的留出結果，最後寫錯誤與限制。人機內部五折為 95.6%，HC3 中文心理問答為 54.2%。中文未見作家的補充測試是 18／23 段判為人類，屬於單類逐段結果。年代、題材與文體同時變動，請把它們寫成可能影響判定的因素。

## 4. 審查與交付

- 查看 [Python 評估程式](https://github.com/wewekkk/statsoft_final/blob/python/src/python/evaluate_authorship.py) 和逐段預測，抽查同一原作或同一提示題號是否只落在一個測試折。把檢查的任務、判斷方法和結果寫給李同學。
- 交付 `results/final_r/` 的圖和表，以及報告中可直接引用的結果文字。圖說保留分析單位、樣本量和值的出處。
- 把 R 版本、執行指令、Git 提交版本及與 README 的任何差異一併交給李同學。
