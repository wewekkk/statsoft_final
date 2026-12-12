# 字裡行間的指紋｜B 第 12–13 週成果

## 組員操作手冊

- [潘同學｜R 分析與書面報告](docs/GUIDE_A_R_REPORT.md)
- [李同學｜獨立驗收、成果網站與交件](docs/GUIDE_C_VALIDATION_WEBSITE.md)

期末語料、程式與正式結果可在 [python 分支](https://github.com/wewekkk/statsoft_final/tree/python) 查看。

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

## 三位作家的平衡散文語料

提案設定每段約 300～500 字、每位作家約 80～100 段，並要求按整篇作品分組。以下是本專案採用的實作規則。

- 從原文開頭累計有效字數，滿 350 字起遇到第一個句號、問號、驚嘆號或換行就切。如果累計到 500 字仍沒切開，回到本段第 300 字以後最後一個上述切點。若沒有切點，就在第 500 字切開。樣本互不重疊，未滿 300 字的篇末餘段不納入。
- 每個樣本選定後，再依逗號、句號、問號、驚嘆號、分號、冒號、頓號、破折號和刪節號等切分小節，以計算風格特徵。
- `results/human_balanced/samples_preview.csv` 可預覽模型實際使用的 240 段正文及來源。

`data/human_balanced.jsonl` 收錄魯迅、朱自清、徐志摩各 11 篇散文正文。`data/human_balanced_manifest.csv` 列出篇名、維基文庫網址、可用段數與採樣段數。每位作家依作品編號順序輪流從尚有可用段落的作品分配一段，直到達到 80 段，每篇至多 18 段。需要抽取時，將可用段落依原文字序分區，從各區中央取一段。每位作家納入 80 個 300～500 字樣本，共 240 段。

```sh
python src/python/run.py data/human_balanced.jsonl --out results/human_balanced
```

此版用來比較三位作家的散文，仍包含不同散文子類，例如遊記、回憶與寫景。分析依作品編號分組，以整篇作品為切分單位。

## 30 題三模型比較與人類／AI 分類試跑

本次使用 ChatGPT、Claude、Gemini 各 30 篇，同一組敘事、抒情、議論提示各 10 題，每模型每題一篇。每篇 AI 回覆完整保留為一筆樣本，模型只在提取特徵時按標點切分句子和小節。人類端使用魯迅、朱自清、徐志摩各 80 段的平衡語料。兩端皆為 300～500 有效字。五折交叉驗證將同題 AI 回答或同篇人類作品的節錄放在同一折。

| 任務 | 分類器 | 準確率 | Macro-F1 |
| --- | --- | ---: | ---: |
| 三模型辨識（90 篇） | 隨機森林 | 94.4% | 0.944 |
| 人類／AI（330 筆） | 邏輯斯迴歸 | 97.9% | 0.974 |
| 人類／AI（330 筆） | 隨機森林 | 97.9% | 0.973 |

三模型只看平均句長時準確率為 64.4%，只看全文有效字數時為 58.9%。[分類結果](results/rq2_matched/metrics.csv)、[混淆矩陣](results/rq2_matched/confusion_matrix.csv)、[字數基準](results/rq2_matched/length_only_baseline.csv)與[同題特徵摘要](results/rq2_matched/matched_feature_summary.csv)均已留存。

```sh
python src/python/run.py data/human_balanced.jsonl results/rq2_matched/input.jsonl --out results/rq2_matched
```

### 待釐清的問題

- **字數與截取方式。** ChatGPT、Claude、Gemini 的平均有效字數分別是 419、352、379。只用字數已高於三類均衡的 33.3% 隨機基準。下一步可固定每篇前 300 有效字並沿用相同分折，衡量等長取樣後的變化。截去篇尾也會改變特徵，若要回答更長的文本是否更難辨識，需要另外收集長文。
- **人機樣本的來源與結構。** AI 是完整短文，人類是三位作家的長文節錄。開頭、收尾、文體與來源差異都可能影響分類。後續可用相同取樣方式和可比文體重跑。
- **正式收樣與生成紀錄。** 提案要求每模型 80～100 篇，目前各 30 篇。若每題各收三篇獨立生成的合格回覆，每模型可達 90 篇。現有樣本包含批量、單題與模式未記錄的回覆，部分模型版本與日期也缺漏。正式收樣應統一生成流程，記錄實際模型版本、生成日期、完整提示詞與批次，並按題目分組驗證。分析輸入保留文本和題號，已移除對話網址。
