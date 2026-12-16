# 子問題三的同文體外測試跑

人類端保留正式訓練的三位作家，各另選一篇散文。依作家和篇名比對本機的正式與早期人類語料、既有未見作品清單，三篇都沒有找到既有收錄。採維基文庫繁體頁面，記錄修訂編號，去除題頭、頁面附註與署日。這批作品使用電子正文，尚未逐頁與具名掃描底本校對。

AI 端按人類文章題材新寫三題，2026-12-16 由 B 同學提出補樣需求，OpenAI Codex 依 M01～M03 提示生成及補寫。資料表沿用 ChatGPT 作來源標籤，精確模型 ID 與推理設定未保存。三篇初稿低於 1,200 有效字，於結尾補寫一段至達標，最終全文分別有 1,263、1,299、1,248 有效字。提示未提供原作正文，也未要求模仿作者。題材配對大致對應照片與兒童、冬日家居、接手刊物與行動。原作與生成文仍有年代、語境及篇章長度差異。

每篇依原規則切成 300～500 有效字候選段，再固定取中央一段，偶數取中央偏後。六段只用於測試。隨機森林以正式 180 段及 33 項特徵按原設定擬合。以下分數為模型對預測類別的輸出。

| 配對 | 人類作品 | 人類段落 | AI 段落 |
| --- | --- | --- | --- |
| M01 | 魯迅〈從孩子的照相說起〉 | 358 字，判人類，97.7% | 366 字，判 AI，91.3% |
| M02 | 朱自清〈冬天〉 | 370 字，判人類，59.3% | 350 字，判 AI，98.7% |
| M03 | 徐志摩〈迎上前去〉 | 418 字，判人類，87.7% | 376 字，判 AI，89.0% |

合計 6／6 判對，兩類各 3／3。這是每位作家一篇、AI 只有單一來源的探索性結果。同文體試跑和 HC3 的取樣、來源及題材都不同，兩者的分數差無法單獨歸因於文體。

可從來源 HTML 與保留的 AI 正文還原測試集。依人類來源表的 `source_url` 和 `source_revision` 開啟同一繁體頁面的指定修訂（網址加 `?oldid=修訂編號`），把網頁 HTML 存成 `M01.html`、`M02.html`、`M03.html`。還原程式會核對修訂編號及完整正文雜湊。2026-12-16 已用採集時的 HTML 存檔重建，三張結果表與原試跑逐列一致。

```sh
python src/python/prepare_matched_essays.py /path/to/saved-html --out /tmp/matched-works.jsonl
python src/python/evaluate_matched_essays.py /tmp/matched-works.jsonl --out /tmp/matched-results
```

[人類來源與正文雜湊](../data/matched_external_human.jsonl) · [AI 正文與提示](../data/matched_external_ai.jsonl)

[樣本與來源](../results/mvp_matched_essays/sample_manifest.csv) · [AI 提示與生成紀錄](../results/mvp_matched_essays/prompts.json) · [逐段結果](../results/mvp_matched_essays/predictions.csv) · [指標](../results/mvp_matched_essays/metrics.csv)
