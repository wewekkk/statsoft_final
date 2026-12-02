# 字裡行間的指紋｜B 第 12–13 週成果

## 目前進度

- 第 12 週完成本機 Git repo、標點小節切分器和首批語料。人類語料收錄維基文庫 24 篇作品，切出 143 個樣本（魯迅 88、朱自清 26、徐志摩 29）。作品網址記在 `data/human.jsonl` 的 `source_url`。
- AI 語料收錄本次對話生成的 3 段 ChatGPT 樣本。完整提示詞在 `data/prompts.json`，另存提示詞編號、日期及模型資訊。Claude 與 Gemini 的實際輸出待補。
- 第 13 週完成五類計量風格特徵、單一平均句長 Baseline、全特徵邏輯斯迴歸、多項式樸素貝氏和隨機森林。已用一篇 50 字短文核對小節長度和每百字標點頻率，並通過空字串、無標點及英數混排測試。

## 重跑方式

從專案根目錄執行。已驗證 Python 3.9。

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python src/python/features.py '我走進市場，買了一袋橘子——今天下雨。'
PYTHONPATH=src/python python -m unittest discover -s tests -v
python src/python/run.py data/human.jsonl data/chatgpt_pilot.jsonl
```

首批原始語料已附在專案內。若要重新擷取維基文庫正文，可執行 `python src/python/collect.py`，來源頁面的編修可能改變重抓的內容。新增 LLM 批次時，沿用 `chatgpt_pilot.jsonl` 格式，每次生成分配唯一 `doc_id`；同題跨模型及跨次生成共用 `prompt_id`。把對應的 JSONL 加到 `run.py` 的輸入清單。

## 特徵定義與輸出

- 計數以 Unicode 字母與數字為準，標點與空白不計入字數。人類作品切成不重疊的 300～500 字樣本，盡量在句尾結束，未達 300 字的尾段不納入。連續破折號或刪節號各計一次。Baseline 的平均句長依句號、問號、驚嘆號及刪節號切分。平均小節字數另計。
- 小節標準差及偏態取母體動差，IQR 採線性插值。Burstiness 取相鄰兩小節字數差的絕對值平均。功能詞以固定字串字表由長到短比對，再換算每百字頻率。TTR 和 Hapax 由 jieba 詞元計算，分母都是總詞元數。
- `results/features_matrix.csv` 每列為一個樣本。保留原始量綱供 R 檢定使用，模型需要的縮放在各折訓練資料內擬合。
- `results/section_lengths.csv` 每列為一個小節，提供 `sample_id`、`doc_id`、作者／來源和字數，可交給 A 繪製分佈圖。
- `results/model_predictions.csv` 包含各樣本在其測試折的預測類別及各類機率。`metrics.csv` 是彙總分數，`confusion_matrix.csv` 是觀測到的真實／預測配對次數，`feature_importance.csv` 收錄各折隨機森林特徵重要性。

## 第 13 週作家辨識結果

同一作品的段落留在同一折。先從初始種子 42 搜尋各折皆涵蓋所有作家的最高可行折數，這批作家語料使用 4 折。所有模型使用相同切分。

| 模型 | Accuracy | Macro-F1 |
| --- | ---: | ---: |
| Baseline（平均句長） | 67.8% | 0.422 |
| 全特徵邏輯斯迴歸 | 77.6% | 0.711 |
| 多項式樸素貝氏 | 67.8% | 0.430 |
| 隨機森林 | 73.4% | 0.632 |

人類／AI 的 CSV 分數來自 143 個人類與 3 個 AI 樣本，僅用來確認分類流程。三模型比較須等其他模型語料到位。此階段採用依作品分組的交叉驗證，正式 80/20 保留集、階層預測與 R 端分析留在後續專案階段。

成果分支為 `week13-python`。

`results/features_matrix_r.csv` 提供現有 R 腳本需要的欄位，含 `Human` / `LLM` 標籤及 `punct_per_100`。以 `Rscript src/R/week13_stats_and_plots.R results/features_matrix_r.csv results/r_pilot` 可把這批資料的 R 輸出寫到獨立目錄。

本機 NumPy／scikit-learn 在矩陣運算時發出執行期警告。程式已檢查輸入特徵和輸出機率的有限性及機率總和，同一環境重跑的 CSV 內容一致。跨機器驗收仍待後續執行。

## 2026-12-03 三模型試跑

用相同的三個提示詞，在 Claude 和 Gemini 的網頁各開新對話取得樣本。記錄介面顯示的 Claude「Sonnet 5.5 Medium」與 Gemini「Hydrogen」模式。每個模型、每題取第一篇 300～500 有效字的已核對回覆。採用的正文存於 `data/claude_gemini_pilot.jsonl`，另外保留已擷取但超出字數範圍的回覆於 `data/claude_gemini_excluded.jsonl`，包含兩次只收到開頭的 Gemini 回覆。

```sh
python src/python/run.py data/human.jsonl data/chatgpt_pilot.jsonl data/claude_gemini_pilot.jsonl --out results/llm_pilot
```

三模型辨識共有 9 篇、3 個提示詞組。三折各留一題作測試，每折含三個模型的回答。結果僅供第 13 週流程驗證。
