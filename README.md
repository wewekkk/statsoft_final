# 字裡行間的指紋｜期末書面報告

[精簡版 PDF（16 頁）](output/pdf/%E5%AD%97%E8%A3%A1%E8%A1%8C%E9%96%93%E7%9A%84%E6%8C%87%E7%B4%8B_%E6%9C%9F%E6%9C%AB%E6%9B%B8%E9%9D%A2%E5%A0%B1%E5%91%8A_%E7%B2%BE%E7%B0%A1%E7%89%88.pdf) · [精簡版 Word](output/pdf/%E5%AD%97%E8%A3%A1%E8%A1%8C%E9%96%93%E7%9A%84%E6%8C%87%E7%B4%8B_%E6%9C%9F%E6%9C%AB%E6%9B%B8%E9%9D%A2%E5%A0%B1%E5%91%8A_%E7%B2%BE%E7%B0%A1%E7%89%88.docx) · [完整版 PDF（43 頁）](output/pdf/%E5%AD%97%E8%A3%A1%E8%A1%8C%E9%96%93%E7%9A%84%E6%8C%87%E7%B4%8B_%E6%96%B0%E7%89%88%E6%9C%9F%E6%9C%AB%E6%9B%B8%E9%9D%A2%E5%A0%B1%E5%91%8A.pdf) · [完整版 Word](output/pdf/%E5%AD%97%E8%A3%A1%E8%A1%8C%E9%96%93%E7%9A%84%E6%8C%87%E7%B4%8B_%E6%96%B0%E7%89%88%E6%9C%9F%E6%9C%AB%E6%9B%B8%E9%9D%A2%E5%A0%B1%E5%91%8A.docx) · [A 的交接 PDF](output/pdf/A同學_R複核與網站交接.pdf) · [C 的交接 PDF](output/pdf/C同學_獨立驗收與簡報影片交接.pdf)

先閱讀上方的精簡版。完整版附完整圖表、敏感度分析與驗證細節。

## 歷史分析與原型

**這份文件保留老師回饋前的期末資料、報告、AI 分析、模型結果與 MVP，僅供參考。**

[前往最新版 README](README_final.md) · [直接看新版 R 圖表](README_final.md#r-圖表)

原三作家、AI 來源及人類／AI 的既有分析也可在 [python 分支](https://github.com/wewekkk/statsoft_final/tree/python) 查閱。[week13-python 分支](https://github.com/wewekkk/statsoft_final/tree/week13-python) 保存第 13 週的開發紀錄。

[期末組員交接與 R 執行方式](docs/FINAL_TEAM_HANDOFF.md) · [期末 R 分析程式](src/R/final_stats_and_plots.R)


期末可用 `python src/python/verify_final_python.py` 重建並核對正式特徵與三個分類任務的五折結果。 [資料版本與 B 的查核](docs/B_FINAL_VERIFICATION.md) · [組員分工與交接](docs/FINAL_TEAM_HANDOFF.md)

補充人機分類的替代分折與取段對照。原作與參照題一起留出時判對 170／180 段。每篇保留一段後，總準確率 92.7%，平衡準確率 87.3%。 [設計敏感度與重跑方式](docs/DESIGN_SENSITIVITY.md)

- **期末書面報告。** [PDF](docs/FINAL_REPORT.pdf) · [Word](docs/FINAL_REPORT.docx)
- **第二批同文體外測。** 人類與 AI 各 9／9 判對，通過各至少 7／9 的預設門檻。結果限於所選九對。 [來源、結果與重跑方式](docs/MATCHED_EXTERNAL_ROUND2_RESULTS.md)

## 舊版進度紀錄

- **人類語料。** 第 12 週先從維基文庫收錄 24 篇作品，切出 143 段，建立正文擷取與切段流程。之後一度試收張曼娟、廖玉蕙與駱以軍的散文，讓人類語料更接近當代中文。期末成果會公開，考量當代原文的重新散布授權未確認，最後沿用維基文庫的魯迅、朱自清、徐志摩。每位涵蓋 11 篇原作、取 30 段，共 33 篇原作、90 段。 [人類語料與取樣規則](#期末人類語料90-段)
- **AI 語料。** 最初以 3 篇 ChatGPT 短文測試收樣，後續補齊三個模型的短文試跑。為了讓人機比較的文本形式接近，期末改為按人類選文題材設計 30 題，讓 ChatGPT、Claude 和 Gemini 各生成 30 篇散文，再用和人類端相同的規則切段。每篇 AI 原文取一段，共保留 90 篇完整原文及 90 筆分析樣本。 [AI 語料取得與驗收](#ai-長文語料的取得與驗收) · [30 條提示詞（純文字）](data/prompts_human_ai_essays.txt) · [題號與原作參照（JSON）](data/prompts_human_ai_essays.json)
- **特徵與模型。** 第 13 週完成五大類計量風格特徵與手算核對。期末以 180 段產生 33 個數值特徵，並把原本的平均句長基準改成僅截距的邏輯斯迴歸。期末比較保留正則化邏輯斯迴歸及隨機森林，移除多項式樸素貝氏。作家辨識、AI 模型辨識及人類與 AI 二分類皆已完成五折分組交叉驗證。 [特徵工程結果](#特徵工程結果) · [三個研究問題的結果](#三個研究問題的分類結果總覽)
- **外部資料。** 原提案規劃使用 Kaggle 公開基準做跨語種驗證，提案未記載特定資料集名稱或連結。已另使用 HC3-Chinese 的 psychology 子集做中文外部測試。期末散文模型已對 167 道配對題目、334 段問答做外部測試，準確率為 54.2%。 [外部測試](#第三份資料集hc3-chinese-外部測試)

## 單段中文預測（期末 MVP）

從專案根目錄執行，將要分類的一段中文存成 UTF-8 純文字檔。也可以把正文透過標準輸入傳給程式。

```sh
python src/python/predict_text.py passage.txt
```

[預測程式](src/python/predict_text.py)用期末特徵表重新訓練。第一層用隨機森林預測人類或 AI，第二層依第一層結果在人類作家或 AI 模型之間分類，分別採用邏輯斯迴歸及隨機森林。輸出的 JSON 包含兩層預測與機率、按標點切出的小節字數，以及 33 項輸入特徵和兩類訓練語料的中位數。

第二層機率以第一層選出的來源為條件。 人類作家結果附有 `scope_note`，提示讀者先確認原文是否出自魯迅、朱自清或徐志摩。作者未知或是其他人時，最高分只代表模型在三位候選中的選擇。輸入建議為 300～500 有效字，長度旗標會標示輸入是否落在訓練範圍。這個入口使用全部期末語料擬合，交叉驗證與外部測試須各自使用相應的留出資料。

人類／AI 預測也附有 `human_or_ai.scope_note`。本研究的人類語料來自年代較早的三位作家。考量當代作品的授權與公開再利用，本次選用可追溯出版底本的較早期散文。使用當代文章或其他文體時，結果僅供參考。正式版隨機森林在散文的五折分組驗證中為 95.6%，在 HC3 中文心理問答外測中為 54.2%。年代是可能的影響因素，外測同時改變了文體、資料來源和 AI 生成條件，現有結果無法估計各因素的個別影響。 [外部測試](#第三份資料集hc3-chinese-外部測試)

**人類語料校對以具名出版掃描本為準。** 每篇固定參照一個出版版本，保留掃描連結與頁碼。維基文庫擷取稿用於定位原有節錄及追蹤差異。90 段均已完成處理，其中 85 段依掃描校對，5 段直接從掃描轉錄。校對版已另存，保留原樣本編號。作家辨識與人類／AI 分類已用出版校對版重新擷取特徵及評估。

[人類語料的出版底本查核](docs/HUMAN_CORPUS_EDITION_INVENTORY.md) · [入模節錄校對進度](docs/HUMAN_SCAN_COLLATION_PROGRESS.md)

## 初版試跑的重跑方式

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

## 初版特徵定義與輸出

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

## 期末人類語料（90 段）

期末人類樣本使用魯迅、朱自清與徐志摩各 11 篇散文，每位取 30 段，共 90 筆。較早的 240 段分類結果屬於舊版試跑。

### 從網頁正文到樣本

1. 沿用自維基文庫整理的 33 篇散文正文。保留正文標點與換行，並用固定的原作編號連結作者、篇名、來源網址及樣本。[90 段語料](data/human_classic_90.jsonl)保存作品正文與各篇配額，[取樣清單](data/human_classic_90_manifest.csv)記錄可切段數及實際納入段數。
2. 逐篇用 `src/python/run.py` 的 `chunks()` 切段。有效字數只計 Unicode 字母與數字。滿 350 有效字後優先在下一個句末標點或換行切開。達到 500 字仍未切開時，回到第 300 字起最近的可用切點，找不到切點就於第 500 字切開。篇末不足 300 字的餘段排除，每篇作品從自己的開頭重新計算。
3. 全篇切完後，依作品輪流分配名額，每篇最多 3 段，每位作家最多 30 段。超過該篇配額時，按段落在原文的順序等距選取。例如 8 段取 3 段時，取第 2、5、7 段。這是有固定規則的抽樣，未選取的段落不計入模型。

### 特徵工程（Feature Engineering）

期末特徵表以 90 段人類散文和 90 段 AI 散文節錄為輸入。人類端依原作配額選段，AI 端讀取每篇已選好的節錄。每段經 `src/python/features.py` 的 `extract()` 轉成一列，共 180 列、33 個數值特徵。字數只計 Unicode 字母與數字。樣本內再按標點切句與小節，空小節不計。

| 特徵類別 | 欄數 | 計算方式 |
| --- | ---: | --- |
| 小節與句長 | 7 | 以逗號、句號、問號、驚嘆號、分號、冒號、頓號、破折號及刪節號切小節。用小節總數作分母，算 1、2、3、4、5 字以上小節各占多少，再算平均小節長度。平均句長另用句號、問號、驚嘆號及刪節號切分。 |
| 節奏變異 | 4 | 計算小節字數的母體標準差、四分位距、偏態，以及相鄰小節字數差的絕對值平均。字數標準差為零時偏態記為 0，只有一節時相鄰差記為 0。 |
| 標點使用 | 9 | 將上述九種標點各自的次數除以有效字數再乘以 100。連續破折號或刪節號各按一次標點計。 |
| 功能詞 | 11 | 用固定字串比對「的、了、著、而、但、與、或、然而、因此、此外、總而言之」。同一位置按長詞優先比對，命中後繼續往下掃描。各詞次數除以有效字數再乘以 100。 |
| 詞彙豐富度 | 2 | 用 jieba 斷詞，關閉 HMM，保留含字母或數字的詞元並將英文字母轉小寫。TTR 為相異詞元數除以總詞元數，Hapax 比例為只出現一次的詞元數除以總詞元數。 |

`sample_id`、`doc_id`、`group_id`、`source_type` 與 `label` 是識別、分組或標籤欄。人類按原作分組，AI 按提示題號分組，同題三個模型的回覆共用一個分組編號。CSV 保留原始量綱，模型如需標準化，在各訓練折內估計參數。

以下用自寫短句核對特徵提取。小節字數為 `[3, 5]`，平均小節字數為 `4.0`，平均句長為 `8.0`，每百字逗號及句號頻率各為 `12.5`。

```sh
python src/python/features.py '我回家，媽媽在煮飯。'
```

相關程式：[切段、取樣與輸出入口](src/python/run.py)、[特徵計算](src/python/features.py)、[特徵測試](tests/test_features.py)。

從專案根目錄執行以下指令可重跑特徵工程。

```sh
python src/python/run.py \
  data/human_classic_90.jsonl \
  data/ai_chatgpt_essays_samples.jsonl \
  data/ai_claude_essays_samples.jsonl \
  data/ai_gemini_essays_samples.jsonl \
  --human-collation data/human_scan_collation_verified.jsonl \
  --features-only --out results/collated_stylometry
```

- [特徵矩陣](results/collated_stylometry/features_matrix.csv) 每個樣本一列，供模型使用。
- [R 用特徵矩陣](results/collated_stylometry/features_matrix_r.csv) 提供 R 腳本使用的類別標籤與對應欄位。
- [小節字數長表](results/collated_stylometry/section_lengths.csv) 每個小節一列，共 7,479 列，供分佈圖使用。

#### 特徵工程結果

特徵矩陣共有 **180 筆樣本與 33 個數值特徵**，另有 5 個樣本識別、分組與標籤欄位。小節字數長表共 **7,479 列**。本次納入的段落實際介於 **313～493 有效字**。

| 來源 | 作家或模型 | 樣本數 | 段落有效字數範圍 | 小節數 |
| --- | --- | ---: | ---: | ---: |
| 人類 | 魯迅 | 30 | 323～483 | 1,434 |
| 人類 | 朱自清 | 30 | 350～397 | 1,387 |
| 人類 | 徐志摩 | 30 | 313～493 | 1,294 |
| AI | ChatGPT | 30 | 350～397 | 1,156 |
| AI | Claude | 30 | 350～387 | 1,334 |
| AI | Gemini | 30 | 351～443 | 874 |

已核對樣本編號全部唯一，數值特徵均可解析為有限數值，沒有缺值。分組欄涵蓋人類端的 33 篇原作及 AI 端的 30 個提示題目。使用 `--features-only` 時，程式執行到特徵表為止。

### 分類模型與預測公式

每段散文以 33 個數值特徵表示為 $x=(x_1,\dots,x_{33})$。二分類的類別為人類與 AI，多類別任務分別使用三位作家或三個 LLM 作為類別。三種模型各自從當折訓練資料估計參數，預測時選機率最高的類別。

1. **僅截距的邏輯斯迴歸基準。** 對類別 $k$，若訓練折共有 $n$ 筆，其中 $n_k$ 筆屬於該類，則每段文字的預測機率相同：

   $$
   \widehat P(Y=k)=\frac{n_k}{n}.
   $$

   人機二分類的截距是 $\log(n_{\mathrm{AI}}/n_{\mathrm{Human}})$。程式直接用訓練折的類別比例取得僅截距模型的估計值，機率並列時依固定類別順序選取。

2. **正則化邏輯斯迴歸。** 先用訓練折的平均數與標準差將各特徵轉為 $z_j$。人機二分類將 AI 設為正類，機率由下式計算：

   $$
   \widehat P(Y=\mathrm{AI}\mid x)=\frac{1}{1+\exp\!\left[-\left(\beta_0+\sum_{j=1}^{33}\beta_j z_j\right)\right]}.
   $$

   作家辨識與 LLM 辨識用多項邏輯斯迴歸。每類有一個得分 $s_k=\beta_{k0}+\sum_{j=1}^{33}\beta_{kj}z_j$，再用 softmax 換成機率：

   $$
   \widehat P(Y=k\mid x)=\frac{\exp(s_k)}{\sum_{c=1}^{K}\exp(s_c)}.
   $$

   本研究採用 L2 正則化（`C=1.0`），對過大的特徵權重施加懲罰。

3. **隨機森林。** 每棵樹以不同的訓練抽樣及候選特徵建立切分規則，依各段落的特徵值走到一個葉節點。若第 $t$ 棵樹給出的類別 $k$ 機率為 $\widehat p_t(k\mid x)$，森林的預測機率為 300 棵樹的平均：

   $$
   \widehat P(Y=k\mid x)=\frac{1}{300}\sum_{t=1}^{300}\widehat p_t(k\mid x).
   $$

上述公式說明模型如何預測。交叉驗證每折會重新估計參數，因此權重與樹的切分規則可能隨訓練折而變。 [評估程式](src/python/evaluate_authorship.py)

### 三個研究問題的分類結果總覽

三個任務皆採用五折分組交叉驗證。總覽列出各任務 F1 最高的模型及其五項指標。作家與 AI 模型辨識的 F1、Recall 和 Precision 採宏平均，ROC-AUC 採 one-vs-rest 宏平均。人類與 AI 二分類以 AI 為正類。各節另列基準與其他模型的完整結果、混淆矩陣及重跑方式。

| 研究問題 | F1 最高的模型 | Accuracy | F1 | Recall | Precision | ROC-AUC |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| [作家辨識](#作家辨識結果) | 隨機森林 | 85.6% | 0.852 | 0.856 | 0.860 | 0.974 |
| [AI 模型辨識](#ai-模型辨識結果) | 隨機森林 | 96.7% | 0.966 | 0.967 | 0.967 | 0.996 |
| [人類與 AI 辨識](#人類與-ai-二分類試跑) | 隨機森林 | 95.6% | 0.956 | 0.967 | 0.946 | 0.994 |

作家辨識中，隨機森林答對 77／90 段。AI 模型辨識中，隨機森林答對 87／90 段，測試題目未出現在同折的訓練集。人類與 AI 二分類中，隨機森林答對 172／180 段，5 段人類與 3 段 AI 被誤判。人機結果適用於這批散文節錄，年代與題材仍可能影響分類。

使用相同的樣本編號、分折和評估設定重跑後，作家辨識最高準確率由 84.4% 變為 85.6%，人類／AI 隨機森林由 96.7% 變為 95.6%，同批 HC3 外部測試由 51.5% 變為 54.2%。AI 特徵逐列比對一致，沿用原評估。

### 作家辨識結果

用 90 段人類散文做五折交叉驗證。33 篇原作各只出現在一個測試折，每折都涵蓋三位作家。三種模型沿用相同分折。截距基準以訓練折的類別比例作為多項邏輯斯迴歸的截距模型估計，遇到並列採固定類別順序。正則化邏輯斯迴歸使用訓練折估計標準化參數，隨機森林使用相同的 33 個數值特徵。

| 模型 | Accuracy | Macro-F1 | Macro-Recall | Macro-Precision | Macro ROC-AUC |
| --- | ---: | ---: | ---: | ---: | ---: |
| 僅截距基準 | 17.8% | 0.172 | 0.178 | 0.176 | 0.500 |
| 正則化邏輯斯迴歸 | 80.0% | 0.800 | 0.800 | 0.801 | 0.970 |
| 隨機森林 | 85.6% | 0.852 | 0.856 | 0.860 | 0.974 |

Accuracy、F1、Recall 和 Precision 使用 90 筆留出預測彙總，後三項取三位作家的宏平均。ROC-AUC 在每折以 one-vs-rest 宏平均計算，再平均五折。截距基準同一折的預測類別固定，類別比例隨分折而變。

[評估程式](src/python/evaluate_authorship.py)、[整體指標](results/collated_authorship/metrics.csv)、[逐折指標](results/collated_authorship/fold_metrics.csv)、[留出預測](results/collated_authorship/model_predictions.csv)、[混淆矩陣](results/collated_authorship/confusion_matrix.csv)。

```sh
python src/python/evaluate_authorship.py results/collated_stylometry/features_matrix.csv --out results/collated_authorship
```

本機執行邏輯斯迴歸時有矩陣運算警告。各折預測機率皆為有限數值，重跑的四個輸出檔一致。

### AI 模型辨識結果

使用 ChatGPT、Claude、Gemini 各 30 段長文節錄，按提示題號做五折交叉驗證。同一題的三個模型回覆一起留出，三種分類器使用相同分折與作家辨識相同的指標算法。截距基準只使用訓練折類別比例，另兩個模型使用 33 個風格特徵。

| 模型 | Accuracy | Macro-F1 | Macro-Recall | Macro-Precision | Macro ROC-AUC |
| --- | ---: | ---: | ---: | ---: | ---: |
| 僅截距基準 | 33.3% | 0.167 | 0.333 | 0.111 | 0.500 |
| 正則化邏輯斯迴歸 | 95.6% | 0.956 | 0.956 | 0.957 | 1.000 |
| 隨機森林 | 96.7% | 0.966 | 0.967 | 0.967 | 0.996 |

[評估程式](src/python/evaluate_authorship.py)、[整體指標](results/final_llm_attribution/metrics.csv)、[逐折指標](results/final_llm_attribution/fold_metrics.csv)、[留出預測](results/final_llm_attribution/model_predictions.csv)、[混淆矩陣](results/final_llm_attribution/confusion_matrix.csv)。

```sh
python src/python/evaluate_authorship.py results/collated_stylometry/features_matrix.csv --task llm --out results/final_llm_attribution
```

本機執行邏輯斯迴歸時有矩陣運算警告。各折預測機率皆為有限數值，重跑的四個輸出檔一致。

### 人類與 AI 二分類試跑

使用 90 段人類散文與 90 段 AI 散文節錄。五折交叉驗證依 33 篇人類原作及 30 個 AI 提示題號分組，三種模型使用相同分折。F1、Recall 和 Precision 以 AI 為正類，與 Accuracy 一起從 180 筆留出預測計算。ROC-AUC 使用每折的 AI 預測機率計算，再平均五折。

| 模型 | Accuracy | F1 | Recall | Precision | ROC-AUC |
| --- | ---: | ---: | ---: | ---: | ---: |
| 僅截距基準 | 43.9% | 0.373 | 0.333 | 0.423 | 0.500 |
| 正則化邏輯斯迴歸 | 95.0% | 0.951 | 0.978 | 0.926 | 0.996 |
| 隨機森林 | 95.6% | 0.956 | 0.967 | 0.946 | 0.994 |

隨機森林把 5 段人類文本判為 AI，把 3 段 AI 文本判為人類。邏輯斯迴歸對應的錯誤數為 7 段與 2 段。這個結果描述本研究語料的可分程度，作品年代及文本內容仍可能影響分類。本次評估使用內部交叉驗證。

[評估程式](src/python/evaluate_authorship.py)、[整體指標](results/collated_human_ai/metrics.csv)、[逐折指標](results/collated_human_ai/fold_metrics.csv)、[留出預測](results/collated_human_ai/model_predictions.csv)、[混淆矩陣](results/collated_human_ai/confusion_matrix.csv)。

```sh
python src/python/evaluate_authorship.py results/collated_stylometry/features_matrix.csv --task human-ai --out results/collated_human_ai
```

本機執行邏輯斯迴歸時有矩陣運算警告。各折預測機率均為有限數值，本機重跑的四個輸出檔一致。

### 兩個基準與無截距對照

本研究保留兩個基準，沿用各任務原有五折。僅截距基準使用訓練折的類別比例。僅平均句長基準使用平均句長一項特徵，採保留截距的正則化邏輯斯迴歸，標準化參數由各訓練折估計。下表也列出全特徵固定截距為零的補充實驗。組員可視報告想回答的問題選用基準，或並列兩者。

| 任務 | 基準或補充模型 | Accuracy | F1 | Recall | Precision | ROC-AUC |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| 作家辨識 | 僅截距 | 17.8% | 0.172 | 0.178 | 0.176 | 0.500 |
| 作家辨識 | 僅平均句長 | 45.6% | 0.451 | 0.456 | 0.453 | 0.743 |
| 作家辨識 | 全特徵無截距 | 80.0% | 0.800 | 0.800 | 0.799 | 0.967 |
| AI 模型辨識 | 僅截距 | 33.3% | 0.167 | 0.333 | 0.111 | 0.500 |
| AI 模型辨識 | 僅平均句長 | 87.8% | 0.879 | 0.878 | 0.882 | 0.975 |
| AI 模型辨識 | 全特徵無截距 | 86.7% | 0.868 | 0.867 | 0.878 | 0.985 |
| 人類／AI | 僅截距 | 43.9% | 0.373 | 0.333 | 0.423 | 0.500 |
| 人類／AI | 僅平均句長 | 44.4% | 0.432 | 0.422 | 0.442 | 0.423 |
| 人類／AI | 全特徵無截距 | 94.4% | 0.947 | 0.989 | 0.908 | 0.994 |

僅截距基準反映訓練折的類別比例。只用平均句長能衡量一項易解釋的風格特徵帶來多少辨識能力。全特徵無截距的結果用來檢查移除截距的影響。各任務的指標定義沿用前述設定。

[作家辨識](results/baseline_comparison/authors/metrics.csv) · [AI 模型辨識](results/baseline_comparison/llm/metrics.csv) · [人類／AI](results/baseline_comparison/human-ai/metrics.csv)

重跑時在評估指令加上 `--compare-baselines`，並指定獨立輸出目錄。

### 可重用防資料洩漏技能

使用正式留出預測與特徵表核對群組分折，並用一筆故意跨折的節錄驗證異常情形。 [技能文件](.agents/skills/corpus-leakage-guard/SKILL.md) · [實測紀錄與兩份輸出](docs/CORPUS_LEAKAGE_GUARD_CASES.md)

### 統計效果量與評量證據

[五項節奏指標的差異與秩二系列相關](results/statistical_quality/rhythm_effect_sizes.csv) · [書面補強與七項交件證據](docs/FINAL_REPORT_SCORING_EVIDENCE.md)

### 補充模型診斷

使用同一批留出資料，檢查標點特徵的影響，以及 MVP 兩層依序判斷的結果。兩層均判對 154／180 段（85.6%）。 [方法、逐段預測與重跑方式](docs/FINAL_MODEL_DIAGNOSTICS.md)

### 作家與 AI 模型辨識的逐段錯誤分析

[查閱兩項三分類的錯判清單、混淆矩陣與特徵比較](docs/SOURCE_ATTRIBUTION_ERROR_ANALYSIS.md)。

### 人類／AI 逐段錯誤分析

本專案在原提案的混淆矩陣之外，額外逐段閱讀正式版隨機森林的 8 筆誤判，並對照五類風格特徵。已核對四個正式比較項目各有 180 筆留出預測，每筆都保存折次、真實標籤和預測標籤。

隨機森林將 5 段人類文本判為 AI，將 3 段 AI 文本判為人類，留出準確率為 95.6%。三筆新增錯誤的 AI 機率介於 52.3%～54.0%。討論涵蓋校對前後的錯誤變動，以及年代與文體差異對解讀的限制。 [正式版錯誤分析](docs/COLLATED_HUMAN_AI_ERROR_ANALYSIS.md) · [校對前錯誤分析](docs/HUMAN_AI_ERROR_ANALYSIS.md)

### 舊版試跑的人類節錄與 AI 短文

舊版試跑的 AI 語料是 30 個提示題目，每題由三個模型各交一篇完整短文，共 90 篇。兩端雖同為 90 筆，且每筆都在 300～500 有效字內，人類樣本是來自 33 篇作品的節錄，AI 樣本是有完整開頭與收尾的短文。人機二分類的分數反映這批資料的可分程度，可能同時受到作品年代、題材、文本長度及篇章結構影響。驗證按人類原作及 AI 提示題目分組。

長文版以 30 道參照人類選文題材設計的提示詞收集 AI 散文。三個模型各回答同一套題目，提示詞要求正文為 1,200～1,600 有效字，另記錄實測字數。兩端用同一個切段器，AI 每篇原文取一段 300～500 有效字，同一題的三篇 AI 回覆放在同一折。

以下指令可用既有模型流程重跑 90 段人類與 90 篇 AI 短文的試跑比較。

```sh
python src/python/run.py data/human_classic_90.jsonl results/rq2_matched/input.jsonl --out results/classic_90_vs_ai
```

### AI 長文語料的取得與驗收

1. ChatGPT、Gemini 和 Claude 使用同一份 P01～P30 題庫，各收錄一篇對應原文。ChatGPT 和 Gemini 的回覆由組員貼回整理，Claude 的 P01～P27 從組員提供的個別文字檔匯入，P28～P30 由組員貼回。以題號及對應題材核對篇界，去除題號、分隔線、字數宣告和正文外的說明，保留正文原有文字、標點和分段。
2. 逐篇用程式重算有效字數。原文不足 1,200 字時以達標的新版本替換，舊版另存備查。完整原文檔每篇保留模型名稱、題號、文件編號及實測字數。
3. 用與人類散文相同的切段器產生 300～500 有效字的候選段落，AI 每篇取中間一段。候選段數為偶數時取中間偏後的一段。分析樣本檔保留採用的節錄、候選段數和選段位置。每個模型共 30 篇原文、30 筆分析樣本。
4. 用「模型與題號」識別文件，同一個題號在三個模型間共用，供後續按提示題目分組驗證。已核對三個模型的 30 個題號皆齊全，原文都至少 1,200 有效字，全部 90 筆分析段落皆為 300～500 有效字。

| 模型紀錄 | 完整原文 | 分析樣本 |
| --- | --- | --- |
| ChatGPT（OpenAI GPT-6，依回覆自述記錄系列名稱，精確版本未核對） | [原文](data/ai_chatgpt_essays_raw.jsonl) | [節錄](data/ai_chatgpt_essays_samples.jsonl) |
| Gemini 4 Hydrogen（依組員提供的名稱記錄） | [原文](data/ai_gemini_essays_raw.jsonl) | [節錄](data/ai_gemini_essays_samples.jsonl) |
| Claude Sonnet 5.5 Medium（依組員提供的名稱記錄） | [原文](data/ai_claude_essays_raw.jsonl) | [節錄](data/ai_claude_essays_samples.jsonl) |

### 生成字數與分析樣本的長度

提示詞設定 1,200～1,600 有效字，是為了讓 AI 先產出可切段的散文。正式整理時，AI 原文至少須有 1,200 有效字，超過 1,600 字的原文仍可納入。人類與 AI 的原文都可能較長，兩邊都先用同一套規則切成 300～500 有效字的段落。AI 每篇依固定位置取一段，完整原文與實測字數另存供查核。篇長不同仍可能影響可選段落的數量。

### 30 題的設計依據與比較限制

題庫參照魯迅、朱自清、徐志摩實際收錄的散文，將原作題材改寫成可獨立完成的寫作任務。例如 P01 的家人送別參照朱自清〈背影〉，P16 的廟會戲臺參照魯迅〈無常〉，P26 的短住見聞參照徐志摩〈我所知道的康橋〉。各題與原作的對應記在[提示詞 JSON](data/prompts_human_ai_essays.json)。題數依選文題材安排。提示詞不提供作者名、篇名或原文，也不要求模仿任何作家。

三個模型共用同一套提示詞。人類和 AI 都從散文正文按相同規則切出節錄。題材相近仍有年代差異。AI 文本中的手機、便利商店或視訊等生活細節，可能透過用詞等特徵影響分類。人機分類結果應解讀為本研究中三位作家的散文節錄與三種 LLM 的同類題材散文節錄之間的可分程度。

### 第三份資料集：HC3-Chinese 外部測試

使用 [HC3-Chinese 的 psychology 子集](https://huggingface.co/datasets/Hello-SimpleAI/HC3-Chinese/blob/09a687b/psychology.jsonl)。本機原始檔含 1,099 筆題目紀錄，SHA-256 為 `c8cd18b06c419f04ea1a7116896f2066c2fc9d9bf4ef6f9fe73f490498200963`。

依原始檔順序選樣。每題各取人類和 ChatGPT 端第一份能切出合格節錄的回答，再沿用期末散文的切段規則，取 300～500 有效字的中間一段。候選段數為偶數時取中間偏後的一段。兩端都合格才保留該題，重複題目只保留第一筆合格紀錄。題目文字用於配對，分類輸入為答案節錄。最終共 167 題、334 段，兩類各 167 段。

隨機森林沿用期末設定，以 180 段期末散文及既有 33 項特徵訓練。HC3 全數作為外部測試，未用於訓練或調整模型。

| 模型 | Accuracy | F1 | Recall | Precision | ROC-AUC |
| --- | ---: | ---: | ---: | ---: | ---: |
| 隨機森林 | 54.2% | 0.435 | 0.353 | 0.567 | 0.623 |

F1、Recall、Precision 和 ROC-AUC 皆以 AI 為正類。122 段人類答案與 59 段 AI 答案判對，45 段人類答案判為 AI，108 段 AI 答案判為人類。外部準確率略高於這批平衡樣本的 50% 多數類基準，低於散文內部交叉驗證的 95.6%。這次測試同時更換了文體、資料來源及 AI 回答的生成條件，分數只反映所選的心理問答節錄。長度條件排除了較短的問答，結果也不代表 HC3 全資料集。

下載上方連結的原始 JSONL 後，可在 repo 根目錄執行下列指令。輸出的逐段預測含原始行號、答案索引與段落索引，供回查。

```sh
python src/python/evaluate_hc3.py /path/to/psychology.jsonl
```

[評估程式](src/python/evaluate_hc3.py) · [五項指標](results/collated_external_hc3/metrics.csv) · [混淆矩陣](results/collated_external_hc3/confusion_matrix.csv) · [逐段預測](results/collated_external_hc3/model_predictions.csv)

### MVP 補充測試

**子問題三的同文體外測試跑。** 三位正式訓練作家各取一篇未用過的散文，另按相近題材取得三篇本對話生成的 AI 散文。每篇固定取一個中央合格段。人機模型在 6 段均判對（人類 3／3、AI 3／3）。這批只有三組題材配對及單一 AI 來源，結果按小樣本試跑解讀。 [來源、取段及逐段結果](docs/MATCHED_ESSAY_EXTERNAL_PILOT.md)

**同作者未見作品。** 從早期人類語料選取未納入正式訓練的 8 篇作品，按原切段規則取 35 段，逐段套用與 MVP 相同的隨機森林。魯迅的 5 篇（〈風箏〉、〈孔乙己〉、〈一件小事〉、〈藥〉、〈故鄉〉）共 32 段，朱自清的 3 篇（〈匆匆〉、〈春〉、〈歌聲〉）共 3 段。35 段都判為人類。這批測試只有人類端，涵蓋散文與小說，並曾收於早期試跑語料。結果說明這批未入正式訓練的節錄都被辨識為人類，無法估計雙類準確率或對新作家的表現。 [節錄資料集](results/mvp_unseen_works/samples.jsonl) · [逐段預測](results/mvp_unseen_works/predictions.csv) · [評估程式](src/python/evaluate_unseen_works.py)

```sh
python src/python/evaluate_unseen_works.py data/human.jsonl
```

**中文未見作家外部測試。** 自行整理六位未參與訓練的作家各一篇散文，沿用專案的中文切段規則，納入六篇作品切出的全部 23 段合格樣本。來源涵蓋維基文庫、香港教育局 PDF 和文學網站。樣本清單記錄正文來源、文字處理方式及樣本雜湊。原文與實際輸入段落存於本機的 `data/local_unseen_authors/`。以現有的人類／AI 隨機森林測試，18 段判為人類（78.3%），5 段誤判為 AI（21.7%）。這是逐段的人類召回率與誤報率。同一作品可貢獻多段，段數較多的作品對整體比例影響較大。測試集只有人類樣本，無法估計整體二分類準確率或 AI 召回率。 [樣本與來源清單](results/mvp_unseen_authors/sample_manifest.csv) · [逐段預測](results/mvp_unseen_authors/predictions.csv) · [評估程式](src/python/evaluate_unseen_works.py)

### 補充：其他資料與跨語種探索

這些嘗試用來觀察中文散文模型遇到其他文體或語言時的表現，作為開發過程的補充。MozTW 繁中單句用於 MVP 試輸入，CELL Corpus 曾列入候選資料評估，HC3 英文問答另做過試跑。期末主要外測採用前述的 HC3 中文心理問答。

**Kaggle 英文小說句子外測。** 使用 Spooky Author Identification 的官方競賽壓縮檔，SHA-256 為 `95a2f8a0c9b37a9cbe37a2847b0b353f5d722322958cf5d0a588951d463be88e`。讀取其中已標註的 `train.csv`，按作者分組、先以句子 ID 排序，再以固定種子 42 對 Poe、Lovecraft、Shelley 各取 100 句。保留原句，按空白分詞，去除詞元首尾標點並轉小寫。句長、小節長度、每百單詞頻率及詞彙豐富度均以英文詞元計算。抽出的句子為 4～113 個單詞，中位數 24。沿用正式中文模型訓練好的隨機森林及特徵欄位，中文虛詞欄位在英文句子中仍計算中文詞的出現次數。300 句全為人類文本，63 句判為人類、237 句判為 AI，人類辨識率 21.0%，誤判率 79.0%。中文訓練特徵的長度單位為有效字元，英文輸入以單詞為單位，且英文樣本是小說單句，因此 21.0% 只表示這批英文小說句子被判為人類的比例。語言、文體、樣本長度與特徵單位同時改變，這次試跑無法判定各因素分別造成多少影響。 [Kaggle 資料說明](https://www.kaggle.com/competitions/spooky-author-identification/data) · [逐句預測](results/mvp_external_spooky/predictions.csv) · [統計結果](results/mvp_external_spooky/metrics.csv) · [評估程式](src/python/evaluate_spooky.py)

```sh
python src/python/evaluate_spooky.py /path/to/spooky-author-identification.zip
```

### 人機比較用的 30 條 AI 長文提示詞

提示詞依人類選文的題材設計。生成後用程式記錄正文實測字數，標點和空白不計。可查看[完整提示詞（純文字）](data/prompts_human_ai_essays.txt)或[題號與原作參照（JSON）](data/prompts_human_ai_essays.json)。
