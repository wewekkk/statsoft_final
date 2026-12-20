# VERIFY_LOG_C — 獨立驗收紀錄（Member C）

## 1. 基本資訊與驗收環境

* **驗收人（Member C）**：李育丞
* **驗收日期**：2026-12-20
* **專案倉庫**：`wewekkk/statsoft_final`
* **版本與提交紀錄**：
  * `README_final.md` 標註之固定分析提交：`029ca35`、`7e1752e`
  * 本機舊工作副本快照：`aee8747a5c828b51bbf6579b6bd2d3d51c4aff0`（盤點時發現 GitHub `python` 分支落後 `main` 16 個 commit，且舊快照缺少 `src/R/revised_stats_and_plots.R` 與 `results/revised_r/`）
* **獨立驗收工作目錄**：`verify_c_20261220\`
* **圖表輸出目錄**：`verify_c_20261220\charts\`
* **驗收起點**：以公開之 `README.md`、`README_final.md`、`results/` 混淆矩陣、逐對／逐段預測表與統計檢定表進行 **CSV 層級獨立核對與重繪**（非從原文正文重建）。
* **本機執行環境**：
  * 作業系統：Windows
  * R 環境：R 4.6.1（`renv` 1.3.1 尚未完整鎖定新版依賴；本機缺 `dplyr`，故改採 **Base R 0 套件依賴**撰寫獨立核對與繪圖腳本，並透過 `windowsFonts()` 註冊 `Microsoft JhengHei` 解決中文字型警告）
  * Python 環境：本機無可用 Python／`pytest` CLI（僅 Windows Store 0.0.0.0 別名），無法於本機執行 `unittest` / `pytest`。

---

## 2. 驗收項目總表（CSV 層級獨立核對與出圖）

以下皆於 R 4.6.1 讀取 UTF-8-BOM CSV 檔案，獨立重新計算總數、對角線、準確率與轉移數，並輸出對照圖表至 `charts\`。

| 日期 | 驗收者 | 核對項目 | 輸入檔案 | 預期結果（`README_final.md` 基準） | 實際核對結果 | 輸出圖表 | 差異與處理 |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| 2026-12-20 | 李育丞 | **子題一：六位作家辨識（RF 逐段）** | `confusion_matrix rq1_six_authors.csv` | 188 / 253（74.3%） | 總數 253、對角線 188、準確率 0.7431 | `cm_rq1_rf.png` | 一致 |
| 2026-12-20 | 李育丞 | **子題二：AI 來源辨識（RF 三段版）** | `confusion_matrix rq2_passages.csv`、`classification_check_2.csv` | 逐段 259 / 270（95.9%）；逐篇 89 / 90 | 總數 270、對角線 259、準確率 0.9593；`classification_check_2.csv` 核對逐篇 89 / 90 | `cm_rq2_rf.png` | 一致 |
| 2026-12-20 | 李育丞 | **子題三內測：`central`（RF）** | `confusion_matrix central.csv` | 172 / 180（95.6%） | 總數 180、對角線 172、準確率 0.9556 | `cm_rq3_int_central_rf.png` | 一致 |
| 2026-12-20 | 李育丞 | **子題三內測：`multi`（RF）** | `confusion_matrix multi.csv` | 503 / 523（96.2%） | 總數 523、對角線 503、準確率 0.9618 | `cm_rq3_int_multi_rf.png` | 一致 |
| 2026-12-20 | 李育丞 | **子題三內測：`fixed_300`（RF）** | `confusion_matrix fixed_300.csv` | 499 / 523（95.4%） | 總數 523、對角線 499、準確率 0.9541 | `cm_rq3_int_fixed300_rf.png` | 一致 |
| 2026-12-20 | 李育丞 | **子題三內測：`sentence_boundary`（RF）** | `confusion_matrix sentence_boundary.csv` | 500 / 523（95.6%） | 總數 523、對角線 500、準確率 0.9560 | `cm_rq3_int_sent_rf.png` | 一致 |
| 2026-12-20 | 李育丞 | **子題三外測：30 對同文體散文（RF）** | `confusion_matrix rq3_external.csv` | 51 / 60（85.0%）；人類 29 / 30、AI 22 / 30 | 總數 60、對角線 51、準確率 0.8500 | `cm_rq3_ext_rf.png` | 一致 |
| 2026-12-20 | 李育丞 | **番外一：模仿指令配對轉移** | `pair_predictions_2.csv` | 一般 8 / 30 $\rightarrow$ 模仿 11 / 30；AI $\rightarrow$ 人類 7 對、人類 $\rightarrow$ AI 4 對（$p = 0.549$） | 30 題對：AI $\rightarrow$ 人類 7、人類 $\rightarrow$ AI 4、維持 AI 15、維持人類 4 | `rq4_transitions.png` | 一致 |
| 2026-12-20 | 李育丞 | **番外二：HC3 跨文體心理問答（RF）** | `confusion_matrix rq3_external_hc3.csv` | 166 / 334（49.7%）；AI 13 / 167 | 總數 334、對角線 166、準確率 0.4970 | `cm_rq3_hc3_rf.png` | 一致 |
| 2026-12-20 | 李育丞 | **番外二：當代人類文本試測** | `metrics_2.csv`、`model_predictions_2.csv` | 31 篇 90 段；判對 73 / 90（81.1%）、誤報 17 / 90、逐篇加權 81.7%（張曼娟 26/30、廖玉蕙 24/30、駱以軍 23/30） | 逐段判對 73 / 90（0.8111）、誤報 17、逐篇加權 0.8172；三位作家數值完全一致 | `rq3_contemporary_recall.png` | 一致（零警告輸出） |
| 2026-12-20 | 李育丞 | **統計檢定總表查核** | `stat_tests_2.csv` | 含無母數檢定與 Holm 校正（如子題三內測 Wilcoxon Holm $p \approx 3.62 \times 10^{-6}$） | 成功讀入 25 列、11 欄，欄位與數值格式完整 | — | 已查核 |

---

## 3. 程式碼靜態抽查與輔助驗證紀錄

| 日期 | 驗收者 | 項目 | 執行方式／指令 | 預期結果 | 實際結果 | 差異與處理 |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| 2026-12-20 | 李育丞 | **本機舊版 R 腳本靜態抽查** | 於 R 使用 `readLines()` 與 `grep()` 檢視 `final_stats_and_plots.R`、`week13_stats_and_plots.R` | 確認統計檢定與圖表輸出邏輯 | 確認含 `wilcox.test`、`kruskal.test`、`friedman.test`、`ggsave` 與固定種子 `seed = 42`，但非新版 `revised_stats_and_plots.R` | 記明版本差異，本機未執行新版 R 整批重跑 |
| 2026-12-20 | 李育丞 | **本機 Python 單元測試** | 檢查 `python` / `pytest` CLI | 依 `requirements.txt` 執行 `unittest` | 找不到可用 Python CLI（僅 Windows Store 捷徑） | 列為本機環境限制 |
| 2026-12-20 | 李育丞 | **Sandbox 輔助一致性測試** | 於隔離環境執行 4 項規則與 CSV 一致性測試 | 4 / 4 PASS | 4 / 4 PASS（含「天亮了，我推開窗。」小節 `[3, 4]`、整句 `7` 字切分規則，以及上述 8 份混淆矩陣、模仿轉移與當代人類試測） | 僅作替代性複核證據，非本機原文重算 |

---

## 4. 驗收限制與待組員確認項目

1. **未從原文正文重建**：因 `.gitignore` 排除本機語料，本機缺少 `data/local_corpus_expansion/` 與 `data/local_matched_external/`，無法獨立重跑特徵擷取、模型訓練與防洩漏跨折失敗案例。
2. **本機無 Python／`pytest` 環境**：未於本機執行 `PYTHONPATH=src/python python -m unittest discover -s tests`，僅以 Sandbox 輔助查核核心規則與 CSV 輸出一致性。
3. **非新版 R 腳本逐位元重現**：本次是以 Base R 讀取組員匯出之 CSV 進行獨立驗算與繪圖比對，非執行 `src/R/revised_stats_and_plots.R` 產出完整 8 圖 13 CSV。
4. **後續簡報與影片對齊**：待確認組員 A 之已驗證網站連結，以及組員 B 之最終 Word／PDF 書面報告數字與本紀錄完全一致後，即可直接用於簡報與解說影片製作。

---

## 5. 驗收結論與簽署

* **結論**：截至 2026-12-20，本機已完成所有已取得之子題一、子題二、子題三（內測四版、同文體外測、HC3 跨文體外測、當代人類試測）與番外一模仿指令轉移之 **CSV 層級獨立核對與 10 張對照圖表輸出**，核心總數、對角線與準確率皆與 `README_final.md` 一致；環境與語料限制已誠實列明於第 4 節。
* **驗收人簽署**：李育丞（Member C）
* **日期**：2026-12-20
