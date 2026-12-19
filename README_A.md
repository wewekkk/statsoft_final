# 中文文學作品與大型語言模型（LLM）之文體計量學（Stylometry）差異分析

**歷史紀錄。** 此文件保存先前的分工與操作流程。現行分工與操作方式見 [新版交接](https://github.com/wewekkk/statsoft_final/blob/85745d166449a50b03e9efc224bad4d0becb005a/docs/REVISED_A_C_HANDOFF.md)。

本專案旨在透過統計計量與視覺化方法，探討華語經典作家（公共領域文學作品）與大型語言模型（LLM）在句法節奏、小節長度分佈、四字短句比例及標點符號使用上的文體特徵差異。

---

## 一、 專案目錄結構

```text
statsoft_final/
├── data/                                 # 原始語料與前處理中繼資料（待匯入真實語料）
├── docs/                                 # 專題提案與書面報告文件
│   └── AppendixA_Proposal.docx           # 第 12 週《附錄 A：專題提案與範圍確認表》
├── output/                               # 特徵矩陣、統計檢定報表與視覺化圖表輸出
│   ├── features_matrix.csv               # 特徵矩陣（目前為測試介面格式，將由 Python 正式輸出覆蓋）
│   ├── week13_summary_stats.csv          # Human vs. LLM 分組描述性統計摘要表
│   ├── week13_stat_tests.csv             # 無母數假設檢定（Wilcoxon & KS Test）結果表
│   ├── fig1_clause_length_by_author.png  # 各來源平均小節字數分佈箱型圖（300 dpi）
│   └── fig2_burstiness_density.png       # Human vs. LLM 句長節奏變異度密度分佈圖（300 dpi）
├── renv/                                 # R 套件虛擬環境設定檔
├── src/
│   └── R/
│       └── week13_stats_and_plots.R      # 第 13 週統計檢定與 ggplot2 繪圖自動化腳本
├── .Rprofile                             # renv 環境自動啟動設定
├── renv.lock                             # R 4.5.0 與分析套件版本鎖定快照
├── stylometry-llm-detector.Rproj         # RStudio 專案綁定檔（確保跨平台相對路徑一致）
└── README.md                             # 專案說明與進度文件
```

---

## 二、 第 12–13 週完成進度摘要（R 端統計與視覺化管線）

### 第 12 週：可重現研究環境與專案架構建置
* **提案定稿**：完成《附錄 A：專題提案與範圍確認表》（`docs/AppendixA_Proposal.docx`），確立研究問題、三組資料來源規劃（公共領域作家、三大 LLM 模型、Kaggle 基準集）、無母數統計方法與三人分工。
* **標準化目錄與版本控制**：建立模組化專案資料夾，並連結至團隊 GitHub 儲存庫（`wewekkk/statsoft_final`）。
* **環境隔離與版本鎖定**：設定 `.Rproj` 相對路徑專案並初始化 `renv` 套件管理環境（R 4.5.0），鎖定 `ggplot2`、`dplyr`、`tidyr` 等核心套件版本於 `renv.lock`，確保非作者在全新環境中可一鍵重現執行結果。

### 第 13 週：自動化統計檢定與視覺化管線雛形
* **確立前後端資料介面**：制定 `output/features_matrix.csv` 標準欄位規格（包含 `source_type`、`author_or_model`、`mean_clause_len`、`burstiness`、`prop_len_4`、`punct_per_100`），並修正 Windows Excel 開啟 UTF-8 CSV 的編碼相容性問題（寫入 UTF-8 BOM 檔頭）。
* **完成統計檢定與繪圖主程式**：撰寫 `src/R/week13_stats_and_plots.R`，整合描述性統計彙整、無母數檢定（Wilcoxon rank-sum test 與 Kolmogorov–Smirnov test）及高解析度 `ggplot2` 圖表匯出功能。

---

## 三、 R 分析環境還原與執行步驟

組員或評分老師下載本儲存庫後，請依照以下步驟重現 R 端分析結果：

1. **開啟專案**：進入本機 `statsoft_final` 資料夾，雙擊 **`stylometry-llm-detector.Rproj`** 啟動 RStudio（請勿直接開啟單一 `.R` 檔，以免相對路徑失效）。
2. **還原套件環境**：首次開啟時，`renv` 會自動啟動；請在 RStudio 左下角 Console 執行以下指令還原鎖定套件：
   ```r
   renv::restore()
   ```
3. **執行分析腳本**：開啟 `src/R/week13_stats_and_plots.R`，點擊編輯器右上角的 **`Source`** 按鈕（或按 `Ctrl + Shift + S`）。
4. **檢視輸出結果**：程式執行完畢後，所有統計報表（`.csv`）與圖表（`.png`）將自動更新並儲存於 `output/` 資料夾中。

---

## 四、 後續整合與分工待辦

* **前後端資料串接（第 13–14 週）**：待 Python 端完成真實語料特徵萃取並產出正式 `output/features_matrix.csv` 後，覆蓋本機同名檔案並重新執行 `week13_stats_and_plots.R` 即可全面更新正式圖表。
* **進階多變量分析（第 14 週）**：於 `src/R/` 新增主成分分析（PCA）降維視覺化與多特徵總覽網格圖腳本，並彙整除錯紀錄至《附錄 B》。
* **提案表名單補齊**：請組員於 `docs/AppendixA_Proposal.docx` 補齊完整姓名與學號資訊。