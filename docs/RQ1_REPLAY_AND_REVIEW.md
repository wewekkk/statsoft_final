# 新版子題一重跑與查核紀錄

## 本機重跑

| 項目 | 紀錄 |
|---|---|
| 日期及執行者 | 2026-12-19（臺灣時間），組員 B 的工作目錄，由 Codex 操作 |
| 方式 | 將當前的 data、results 和 src 複製到新的暫存工作目錄。從中央段準備開始重建，再跑三種長度條件。沿用本機虛擬環境 |
| 環境 | Python 3.9.6，NumPy 2.0.2，SciPy 1.13.1，scikit-learn 1.6.1，Jieba 0.42.1 |
| 驗收 | 重建 120 篇候選、90 篇開發作品與 253 段。分流 ID、段落 ID、特徵、預測、係數與結果表一致。分流清單初次比對有兩個舊頁碼，已同步為這次重建值 |
| 正文 SHA-256 | `cc968cfc2c3468ee764f9b6165a9e8bb68473a07706fc1a6acffcd20f2c006ae`（`data/local_corpus_expansion/rq1_passages.jsonl`） |
| 已觀察警告 | scikit-learn 的矩陣乘法出現三種 `RuntimeWarning`，詳見下方。所有預測機率為有限值，六類機率合計為 1，重跑輸出一致 |

保留的主分析與截取版執行紀錄出現 `divide by zero encountered in matmul`、`overflow encountered in matmul` 與 `invalid value encountered in matmul`，類型均為 `RuntimeWarning`。紀錄中沒有 `ConvergenceWarning`。目前未定位觸發警告的底層線性代數函式庫。

以上是同一臺機器的隔離目錄重跑。其他組員的署名獨立重跑仍待交接。

## 從正文重建

先取得有權使用的本機補充語料與校對紀錄。重建用到 `data/local_corpus_expansion/` 下的 `rq1_candidate_texts.jsonl`、`rq1_human_120_collation.jsonl`、`rq3_holdout_human.jsonl`、`rq1_passage_scan_reviews.jsonl`。Git 版提供來源、校對頁碼、數值矩陣及預測，補充正文須在組內另行取得。

在專案根目錄執行：

```sh
python src/python/prepare_human_120.py
python src/python/split_human_works.py
python src/python/prepare_rq1_passages.py
python src/python/evaluate_rq1_six_authors.py
python src/python/evaluate_rq1_six_authors.py --fixed-length
python src/python/evaluate_rq1_six_authors.py --sentence-boundary
```

持有 Git 版數值矩陣的組員也可先重跑主分析的模型與分折：

```sh
python src/python/evaluate_authorship.py results/rq1_six_authors/features_matrix.csv --out results/rq1_reviewer_check --author-count 6 --sentence-length-baseline --save-coefficients
```

重跑時可核對每個模型皆有 253 筆逐段留出預測、五個測試折、90 篇不同測試作品。三種條件的隨機森林逐段判對數為 188、171、176。主分析的模型結果及混淆矩陣可供逐項比對。 [主分析輸出](../results/rq1_six_authors/metrics.csv) · [五折留出預測](../results/rq1_six_authors/model_predictions.csv)

## AI 協作與個人貢獻

組員 B 決定擴為六位作家、每位取 15 篇供子題一並預留 5 篇、將文字校對與模型評估留下可查核紀錄。B 要求以出版掃描核對，並在讀過段長分析後要求固定字數及接近 300 字的句界兩種對照。Codex 依這些決策整理來源、重跑分析與更新文件。決策與指令可回查對話，輸出可對照本分支的清單、程式與結果。

**可追蹤的修正案例（2026-12-19，B 決定使用出版掃描，Codex 執行頁碼查核）**。〈南京〉中央段的 PDF 頁碼原記 125～126，〈揚州的夏日〉原記 58～59。以《你我》掃描比對段首、段尾後，定位為 116～117 及 49～50。採納理由是新的頁碼覆蓋對應的完整節錄。重建工作也發現分流清單還留著舊頁碼，因此用重建版本同步該清單，再逐檔比較特徵與預測。 [出版掃描](https://commons.wikimedia.org/wiki/File:NLC416-05jh001216-772_你我.pdf) · [校對紀錄](../data/human_scan_collation_verified.jsonl) · [分流清單](../data/human_rq1_rq3_split.csv)

組員本人署名複核時，請留下姓名、日期、commit、執行的指令、比對結果及差異原因。
