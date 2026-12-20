# A 同學 R 統計複核驗證與署名紀錄

> 本文件供 B 同學整合書面報告，並供 C 同學簡報與影片引用同一版本數據。

## 1. 署名與執行環境

| 欄位 | 內容 |
| :--- | :--- |
| **複核者** | 潘奕豪（A 同學） |
| **複核日期** | 2026-12-20 |
| **GitHub 分支** | `teacher-feedback-rq1` |
| **完整提交雜湊（Commit SHA）** | `5afe9ee6addc3b17fb3a1303b9c11008766daaf1` |
| **作業系統** | Windows（`10.0.26300.10251`） |
| **R 版本** | `R version 4.6.1 (2026-06-24)` |
| **繪圖與核心套件** | `ggplot2 4.0.3`、`ragg 1.6.0`（對照原 README 紀錄：`ragg 1.5.2`） |
| **繁中字型參數** | `"Microsoft JhengHei"`（對照原 README 範例：`"Arial Unicode MS"`） |

### 實際執行指令（專案根目錄）

```bat
"C:\Program Files\R\R-4.6.1\bin\Rscript.exe" --vanilla src/R/revised_stats_and_plots.R results/a_review_r "Microsoft JhengHei"
```

---

## 2. 親自執行與複核項目

1. **獨立重跑 R 腳本**：輸出至獨立目錄 `results/a_review_r/`，確認產生 **21 份檔案（8 張 PNG、13 份 CSV）**，執行過程無 Error 或中止。
2. **8 張 PNG 目測核對**（尺寸統一為 `1350 × 750 px`）：
   - 繁中作者名、圖例與標籤皆以微軟正黑體正常顯示，無亂碼、方框或切邊。
   - 逐格核對 5 張混淆矩陣與 1 張轉移圖的加總分母，確認與 `README_final.md` 完全一致。
   - 確認 PCA 圖軸向解釋變異為 **PC1 = 19.6%**、**PC2 = 12.1%**。
3. **13 份 CSV 一致性比對**：以 `fc /b` 與 R `all.equal` 交叉比對 `results/a_review_r/` 與 `results/revised_r/`。
4. **檢定單位與 Holm 校正驗算**：確認 `stat_tests.csv` 共 25 列、4 個子題家族各自獨立進行 Holm step-down 校正。

---

## 3. 13 份 CSV 比對結果、差異與處理方式

| 比對類別 | 份數 | 檔案名稱 | 差異說明與結論 |
| :--- | :---: | :--- | :--- |
| **逐位元一致 (`[MATCH]`)** | 7 | `classification_check.csv`、`confusion_rq2.csv`、`confusion_rq3_external.csv`、`confusion_rq3_hc3.csv`、`confusion_rq3_internal.csv`、`pca_variance.csv`、`rq4_exact_mcnemar.csv` | 完全一致。 |
| **浮點尾數誤差** | 3 | `pca_loadings.csv`、`pca_scores.csv`、`rhythm_group_means.csv` | 相對差介於 $1.11 \times 10^{-15}$ 至 $6.24 \times 10^{-14}$，無正負號翻轉，屬跨系統機器精度誤差，實質一致。 |
| **中文排序順序差異** | 2 | `confusion_rq1.csv`、`source_rhythm_medians.csv` | Windows 與原環境中文 locale 排序不同；統一排序後 `confusion_rq1.csv` 為 `TRUE`，`source_rhythm_medians.csv` 僅 `section_ratio_4` 相對差 $1.74 \times 10^{-15}$，數值一致。 |
| **檢定表微小尾數差** | 1 | `stat_tests.csv` | 僅 3 列有極微差（見下表），完全不影響四捨五入與 0.05 顯著性結論。 |

### `stat_tests.csv` 出現尾數差異之 3 列明細

| 列號 | 子題 / 特徵 / 方法 | 本機 `p_value` | 原版 `p_value` | `p_diff` | 本機 `p_holm` | 原版 `p_holm` | `holm_diff` |
| ---: | :--- | :--- | :--- | ---: | :--- | :--- | ---: |
| 1 | `rq1` / `mean_section_length` / Kruskal–Wallis | `1.049100e-06` | `1.049100e-06` | $2.99 \times 10^{-20}$ | `5.24550e-06` | `0.0000052455` | $1.40 \times 10^{-19}$ |
| 16 | `rq1` / `burstiness` / Kruskal–Wallis | `7.542901e-05` | `7.542901e-05` | $-1.90 \times 10^{-18}$ | `1.50858e-04` | `0.0001508580` | $-3.98 \times 10^{-18}$ |
| 23 | `rq3_internal` / `punctuation_per_100` / Wilcoxon rank-sum | `1.295674e-04` | `1.295639e-04` | $3.50 \times 10^{-9}$ | `9.06972e-04` | `0.0009069475` | $2.45 \times 10^{-8}$ |

### 環境操作備註

- 初次查詢套件版本時因未加 `--vanilla` 且兩行指令黏貼，觸發專案 `renv 1.3.1` 下載並中止。
- 後續於 R 4.6.1 補裝原缺的 `ragg 1.6.0`，全程加上 `--vanilla` 執行成功。
- Git 提交前應確認左側 `Changes` 未誤勾選非預期的 `renv` 異動。

---

## 4. 8 張 PNG 圖表核對清單

| 圖號 | 檔名 | 內容與分析單位 | 關鍵驗算數字 | 目測狀態 |
| :---: | :--- | :--- | :--- | :---: |
| 圖 1 | `clause_length_distribution.png` | 六作家與三 AI 平均小節長分布（單位：篇） | 人類 90 篇、AI 90 篇 | 正常，無切邊 |
| 圖 2 | `pca.png` | 子題三開發中央段標準化 PCA（單位：中央段） | 180 段；PC1 = 19.6%、PC2 = 12.1% | 正常，無切邊 |
| 圖 3 | `confusion_rq1.png` | 子題一六作家隨機森林混淆矩陣（單位：段落） | 對角線 188 / 253（74.3%） | 正常，無切邊 |
| 圖 4 | `confusion_rq2.png` | 子題二三 AI 三段版逐篇混淆矩陣（單位：篇） | 89 / 90（ChatGPT 29/30、Claude 30/30、Gemini 30/30） | 正常，無切邊 |
| 圖 5 | `confusion_rq3_internal.png` | 子題三內測混淆矩陣（單位：中央段） | 172 / 180（AI 88/90、人類 84/90） | 正常，無切邊 |
| 圖 6 | `confusion_rq3_external.png` | 子題三 30 對同文體外測混淆矩陣（單位：中央段） | 51 / 60（人類 29/30、AI 22/30） | 正常，無切邊 |
| 圖 7 | `rq4_paired_transitions.png` | 番外一一般版 vs. 模仿版轉移圖（單位：題對） | AI→人 7、人→AI 4、皆 AI 15、皆人 4（共 30 對） | 正常，無切邊 |
| 圖 8 | `confusion_rq3_hc3.png` | 番外二 HC3 心理問答混淆矩陣（單位：節錄） | 166 / 334（人類 153/167、AI 13/167） | 正常，無切邊 |

---

## 5. 可直接引用結果清單（交給 B 同學）

| 項目 | 可引用文字（含分子／分母） | 分析單位 | 來源檔名 | 一句適用範圍 |
| :--- | :--- | :--- | :--- | :--- |
| **子題一** | 隨機森林逐段 188/253（74.3%）、逐篇 78/90（86.7%）；五項節奏特徵 Kruskal–Wallis 經 Holm 校正皆達 0.05 | 253 段／90 篇原作；檢定 90 篇 | `results/rq1_six_authors/per_author.csv`、`results/revised_r/stat_tests.csv` | 限六位既定作家與各 15 篇開發作（底本尚未按文集重切，屬整體檢定） |
| **子題二** | 一段版 87/90；三段版逐段 259/270（95.9%）、逐篇 89/90（平均句長基準 90.4%）；五項特徵 Friedman 經 Holm 校正皆達 0.05 | 270 段／90 篇；檢定 30 題配對 | `results/rq2_passages/up_to_three/metrics.csv`、`results/revised_r/stat_tests.csv` | 限原批 30 道共用題與既有批次，生成流程與版本可能影響成績 |
| **子題三內測與 PCA** | 中央段內測 172/180（95.6%）；人類 vs. AI 平均小節長中位數 8.86 vs. 10.29 字（Wilcoxon Holm $p = 3.62 \times 10^{-6}$）；PCA PC1 19.6%、PC2 12.1% | 180 個中央段；檢定：人 90 vs. AI 30 題組 | `results/rq3_internal/central/metrics.csv`、`results/revised_r/pca.png`、`results/revised_r/stat_tests.csv` | 人類原作與 AI 有題目參照關係，非配對檢定與 PCA 僅作探索性描述 |
| **子題三外測** | 30 對同文體外測 51/60（85.0%）（人 29/30、AI 22/30；bootstrap 95% CI 76.7%～93.3%）；五項配對 Wilcoxon 經 Holm 校正均未達 0.05（平均小節長配對差 +0.43 字，Holm $p = 0.137$） | 60 段（30 題對）；檢定 30 對 | `results/rq3_external/metrics.csv`、`results/revised_r/stat_tests.csv` | 驗證對象為既定作家留出原作與新一般版 AI，24/30 篇留出作共用底本 |
| **番外一：模仿指令** | 判成人類由 8/30（26.7%）升至 11/30（36.7%）（7 對轉人、4 對轉 AI，雙尾精確 McNemar $p = 0.549$）；近 300 字句界版兩組皆 8/30 | 30 對同題 AI 文本 | `results/rq4_imitation/metrics.csv`、`results/revised_r/rq4_exact_mcnemar.csv` | 區間包含下降或持平且隨截段方式改變，未量測與目標作家相似度 |
| **番外二：跨文體與當代** | HC3 心理問答 166/334（49.7%），AI 僅 13/167（ROC-AUC 0.654）；當代人類文本 73/90（81.1%）、誤報 17/90 | HC3：334 段（167 對）；當代：90 段（31 篇） | `results/rq3_external_hc3/confusion_matrix.csv`、`results/rq3_external_contemporary/metrics.csv` | HC3 同時改變文體、字形與來源；當代樣本僅有人類標籤 |

---

## 6. 結論

`results/a_review_r/` 全部 8 張 PNG 與 13 份 CSV 均複核通過，實質結果與 `results/revised_r/` 一致，可供書面報告、成果網站 `index.htm` 及簡報影片共用。
