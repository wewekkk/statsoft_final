# 子問題三第二批同文體外測

在預測前固定九對正文與取段規則。以正式 180 段的 33 項特徵擬合既有隨機森林，各篇取一個中央合格段。正式訓練作品與外測作品 ID 互斥。九篇 AI 中央段的雜湊逐篇核對已保存的收樣檢查表，均一致。

| 真實來源 | 判為人類 | 判為 AI |
| --- | ---: | ---: |
| 人類 | 9 | 0 |
| AI | 0 | 9 |

整體及平衡準確率均為 100%（18／18）。兩類各 9／9，通過原訂的兩類各至少 7／9。配對按題材檢查，9 對兩段皆對，0 對只對一段，0 對兩段皆錯。無誤判可供回看。人類端最低的正確類別分數為 H04、H05、H07 的 79.7%，AI 端最低為 H01 的 74.0%。這些是模型分數，沒有在外部資料校準成可靠率。

正式內測的 95.6% 與這次的 100% 差 4.4 個百分點。兩者的選樣及評估條件不同，這批外測沒有證明模型泛化後更準。每類多錯一段就少 11.1 個百分點，同題材兩篇可能相關。結果限於所選作品與模型生成條件，也不能用每個 AI 的三篇來排名。

## 正文來源與重跑

七篇使用有修訂版號的維基文庫繁體電子正文。〈吊劉叔和〉、〈契訶夫的墓園〉採學達書庫電子轉錄，並分別對照 1931 年新月書店《自剖文集》的 PDF 第 107–113、179–188 頁確認篇界。正式測試使用的中央節錄已逐字對照出版掃描，篇內其餘正文保留電子轉錄。〈吊劉叔和〉取自 PDF 第 109–110 頁（原書 114–115 頁），校勘後仍為 353 字；〈契訶夫的墓園〉取自 PDF 第 184–185 頁（原書 189–190 頁），中央段從 388 增為 410 字。兩篇的中央段序號及合格段數均維持。〈契訶夫的墓園〉恢復了電子轉錄省略的句子。校勘前後皆為兩類各 9／9。 [校勘紀錄與節錄雜湊](../results/matched_external_round2/scan_collation.json)掃描版本、電子轉錄雜湊和下載時的正文保存在人類語料檔。正文原標點保留，網頁版權聲明、題頭和獨立署日排除。

```sh
python - <<'PY'
import json
from pathlib import Path
human = [json.loads(line) for line in Path("data/matched_external_round2_human.jsonl").read_text().splitlines()]
ai = [json.loads(line) for line in Path("data/matched_external_round2_ai_submissions.jsonl").read_text().splitlines()]
for row in ai:
    row["title"] = f"{row['label']} 配對散文 {row['pair_id']}"
rows = sorted(human + ai, key=lambda row: (row["pair_id"], row["source_type"] != "human"))
Path("/tmp/matched_round2_works.jsonl").write_text("".join(json.dumps(row, ensure_ascii=False) + "\n" for row in rows))
PY
python src/python/evaluate_matched_essays.py /tmp/matched_round2_works.jsonl --out /tmp/matched_round2_results
```

[第二批規則](MATCHED_EXTERNAL_ROUND2_PROTOCOL.md) · [逐篇取段與來源](../results/matched_external_round2/sample_manifest.csv) · [逐段預測](../results/matched_external_round2/predictions.csv) · [指標](../results/matched_external_round2/metrics.csv)
