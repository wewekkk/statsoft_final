# 李同學｜獨立驗收、成果網站與交件操作手冊

**歷史紀錄。** 此文件保存先前的分工與操作流程。現行分工與操作方式見 [新版交接](https://github.com/wewekkk/statsoft_final/blob/85745d166449a50b03e9efc224bad4d0becb005a/docs/REVISED_A_C_HANDOFF.md)。

你的交付物是獨立驗收紀錄、資料字典與除錯附錄、`index.htm` 成果網站、簡報與解說影片。先驗收 Python 與 R 的來源結果，再把核對過的表和圖放入網站。

## 1. 在新資料夾驗收 Python

以下指令適用於 macOS／Linux，從第一行依序執行。Windows PowerShell 用 `py -m venv .venv` 建立環境，並用 `.venv\Scripts\python.exe` 取代 `.venv/bin/python`。

```sh
git clone --branch python https://github.com/wewekkk/statsoft_final.git stylometry-review
cd stylometry-review
git rev-parse --short HEAD
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt

.venv/bin/python src/python/run.py \
  data/human_classic_90.jsonl \
  data/ai_chatgpt_essays_samples.jsonl \
  data/ai_claude_essays_samples.jsonl \
  data/ai_gemini_essays_samples.jsonl \
  --human-collation data/human_scan_collation_verified.jsonl \
  --features-only --out output/verification/features

.venv/bin/python src/python/evaluate_authorship.py output/verification/features/features_matrix.csv --out output/verification/authorship
.venv/bin/python src/python/evaluate_authorship.py output/verification/features/features_matrix.csv --task llm --out output/verification/llm
.venv/bin/python src/python/evaluate_authorship.py output/verification/features/features_matrix.csv --task human-ai --out output/verification/human-ai
```

專案提交的正式結果在下表。開啟各重跑資料夾的 `metrics.csv` 和 `model_predictions.csv`，確認樣本數、實際及預測標籤、五項指標與錯判數。若有差異，連同環境版本和指令記入驗收紀錄。

| 任務 | 正式結果 | 隨機森林準確率 |
|---|---|---:|
| 人類作家 | [指標](https://github.com/wewekkk/statsoft_final/blob/python/results/collated_authorship/metrics.csv) | 85.6% |
| AI 模型 | [指標](https://github.com/wewekkk/statsoft_final/blob/python/results/final_llm_attribution/metrics.csv) | 96.7% |
| 人類／AI | [指標](https://github.com/wewekkk/statsoft_final/blob/python/results/collated_human_ai/metrics.csv) | 95.6% |

再依 [潘同學的 R 手冊](GUIDE_A_R_REPORT.md) 重跑 R，輸出目錄可指定 `output/verification/r`。R 程式預設讀取 repo 已提交的期末特徵與預測，先完成上面的 Python 結果比對，再拿 R 混淆矩陣與重跑結果核對。

## 2. 完成驗收附錄

- **資料字典與會議紀錄。** 檢查 [資料字典](https://github.com/wewekkk/statsoft_final/blob/python/docs/DATA_DICTIONARY.md) 是否說明 `sample_id`、`doc_id`、`group_id`、`source_type`、`label` 和五類特徵。把本輪版本、組員決策和實際差異補進 [會議紀錄](https://github.com/wewekkk/statsoft_final/blob/python/docs/MEETING_LOG.md)。
- **手算驗證。** 用一段約 50 字的自寫短文，記錄原文、每小節字數、平均小節長度、每百字標點頻率和程式輸出。若兩者有差異，說明哪個切分或分母解釋需要修正。
- **附錄 B 除錯表。** 每筆記錄實際執行日期、輸入、預期輸出、實際輸出、差異原因、修正方式和重測結果。
- **防洩漏雙案例。** 完成 `corpus-leakage-guard` 的 `SKILL.md` 和執行紀錄。正常案例的訓練、測試分組集合交集須為空。故意洩漏案例將一個訓練用的原作 ID 或 AI 題號加入測試側，應能指出重複的分組並標記失敗。人類按原作、AI 按題號驗證，另外查看各折留出的分組。把兩個案例的輸入、指令和實際輸出交給柯同學審查。

## 3. 做成果網站

在專案根目錄建立 `index.htm`。圖表可放進 `assets/`，用相對路徑引用。主頁建議依這個次序編排：

1. **研究問題與資料。** 寫 90 段人類散文、90 段 AI 散文、五類共 33 個特徵。連到 README 和 [完整提示詞](https://github.com/wewekkk/statsoft_final/blob/python/data/prompts_human_ai_essays.txt)。
2. **方法與主要結果。** 說明五折按人類原作與 AI 提示題號分組。用表格呈現三個分類任務、模型和五項指標。內部交叉驗證的結果集中在這一節。
3. **統計圖與錯誤案例。** 使用潘同學核對過的平均小節長度圖、PCA 和混淆矩陣。圖說附分析單位、軸和來源。可從 [錯誤分析](https://github.com/wewekkk/statsoft_final/blob/python/docs/COLLATED_HUMAN_AI_ERROR_ANALYSIS.md) 擇一個人類誤判成 AI 和一個 AI 誤判成人類的案例，用摘要介紹。
4. **外部測試與限制。** HC3 中文心理問答為 334 段、準確率 54.2%。六位未見作家的外測為 23 段、18 段判為人類。英文 Kaggle 結果放補充，標明訓練語言為中文、測試語料為英文小說單句。
5. **MVP、程式與重現。** 連到 [Python 預測程式](https://github.com/wewekkk/statsoft_final/blob/python/src/python/predict_text.py) 與 README 的操作說明。若採靜態 HTML，頁面可放執行指令和實際輸出的範例。若要接可執行服務，先和柯同學確認部署方式和作家候選提示。

### 可直接貼給 Google Antigravity 的提示詞

```text
請在這個專題 repo 的根目錄建立繁體中文成果網站 index.htm。
讀取 README.md、docs/GUIDE_C_VALIDATION_WEBSITE.md 及其中連到的正式 CSV。
用靜態 HTML 和 CSS，支援手機、鍵盤導覽及圖表替代文字。
依手冊的五個網站區塊編排；依據 CSV 填入數字，確認圖檔存在再引用。
把中文未見作家的 18/23 標成「逐段判為人類」，把英文探索放在補充。
MVP 區塊使用 Python 指令與已核對的範例輸出。請勿模擬即時分類。
使用相對路徑，保留既有 README、模型、資料、結果和其他組員檔案。
交付前列出新增的檔案、已核對的連結和還缺的圖檔。
```

本機預覽時，從 repo 根目錄執行：

```sh
python3 -m http.server 8000 --bind 127.0.0.1
```

在瀏覽器開 `http://127.0.0.1:8000/index.htm`。點過所有專案連結，確認桌機和手機的文字與表格可讀。若要公開部署，另用最終公開網址重測一次，並確認只帶上已核對可公開的素材。

## 4. 簡報、影片和交件

- **簡報與 5–7 分鐘影片。** 依序說明研究問題、資料與特徵、驗證方法、主要結果、外部測試限制，最後示範 MVP。各載體共用同一份核對過的數字。
- **成果包。** 整理網站、圖表、簡報、影片、附錄及 GitHub 提交版本。與組員核對附錄 D 簽署及公開素材。依原提案，12/17 完成獨立重跑和草稿，12/18 23:59 標記 `final-v1.0` 並繳交。
- **請兩位組員審查。** 統計圖表與檢定假設交叉核對潘同學的報告。把雙案例紀錄和網站預覽交給柯同學，請他檢查技能和連結。
