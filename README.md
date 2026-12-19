# 字裡行間的指紋｜期末專題

本研究用 33 項句長、標點與用詞特徵，評估中文散文來源辨識。作家語料已完成六位各 20 篇的收樣與校對，120 篇分為 90 篇開發和 30 篇留出。完整結果、程式與重跑說明位於 `teacher-feedback-rq1`。

[精簡版 PDF（16 頁）](https://github.com/wewekkk/statsoft_final/blob/1889afa1aee2915439103de8ebcef24616349a29/output/pdf/%E5%AD%97%E8%A3%A1%E8%A1%8C%E9%96%93%E7%9A%84%E6%8C%87%E7%B4%8B_%E6%9C%9F%E6%9C%AB%E6%9B%B8%E9%9D%A2%E5%A0%B1%E5%91%8A_%E7%B2%BE%E7%B0%A1%E7%89%88.pdf) · [精簡版 Word](https://github.com/wewekkk/statsoft_final/blob/1889afa1aee2915439103de8ebcef24616349a29/output/pdf/%E5%AD%97%E8%A3%A1%E8%A1%8C%E9%96%93%E7%9A%84%E6%8C%87%E7%B4%8B_%E6%9C%9F%E6%9C%AB%E6%9B%B8%E9%9D%A2%E5%A0%B1%E5%91%8A_%E7%B2%BE%E7%B0%A1%E7%89%88.docx) · [完整版 PDF（43 頁）](https://github.com/wewekkk/statsoft_final/blob/1889afa1aee2915439103de8ebcef24616349a29/output/pdf/%E5%AD%97%E8%A3%A1%E8%A1%8C%E9%96%93%E7%9A%84%E6%8C%87%E7%B4%8B_%E6%96%B0%E7%89%88%E6%9C%9F%E6%9C%AB%E6%9B%B8%E9%9D%A2%E5%A0%B1%E5%91%8A.pdf) · [完整版 Word](https://github.com/wewekkk/statsoft_final/blob/1889afa1aee2915439103de8ebcef24616349a29/output/pdf/%E5%AD%97%E8%A3%A1%E8%A1%8C%E9%96%93%E7%9A%84%E6%8C%87%E7%B4%8B_%E6%96%B0%E7%89%88%E6%9C%9F%E6%9C%AB%E6%9B%B8%E9%9D%A2%E5%A0%B1%E5%91%8A.docx) · [完整結果與重跑說明](https://github.com/wewekkk/statsoft_final/blob/1889afa1aee2915439103de8ebcef24616349a29/README_final.md) · [組員交接與簡報大綱](https://github.com/wewekkk/statsoft_final/blob/1889afa1aee2915439103de8ebcef24616349a29/docs/REVISED_A_C_HANDOFF.md)

| 分析 | 主要結果 |
| --- | --- |
| 子題一　六位作家辨識 | 90 篇開發原作、253 段。隨機森林在原作分組五折下判對 188／253 段及 78／90 篇。 |
| 子題二　三個 AI 來源辨識 | 同一批 30 題各由三個來源回答，共 90 篇。三段版隨機森林判對 259／270 段及 89／90 篇。 |
| 子題三　人類與 AI 散文辨識 | 開發中央段內測 172／180（95.6%）。同文體外測 30 對，判對 51／60（85.0%），其中人類 29／30、AI 22／30。 |
| 番外篇　模仿與跨文體 | 同題模仿對照的效果對取段方式敏感。HC3 心理問答外測判對 166／334（49.7%）。 |

Python 負責語料處理、特徵、模型與外測。R 負責統計檢定、PCA、圖表及交叉核對。結果適用於本研究記載的作家、題材與生成條件。[R 圖表](https://github.com/wewekkk/statsoft_final/blob/1889afa1aee2915439103de8ebcef24616349a29/README_final.md#r-圖表) · [同文體外測逐段預測](https://github.com/wewekkk/statsoft_final/blob/1889afa1aee2915439103de8ebcef24616349a29/results/rq3_external/model_predictions.csv)

## 最新分工與驗收狀態

- A 複核 R 統計和圖表，負責成果網站。
- B 負責 Python 分析、資料與書面報告。
- C 負責 Python／R 獨立驗收、簡報和影片。

B 的本機重跑和防洩漏雙案例已有公開證據。A 的複核、網站與 C 的獨立驗收、簡報及影片待組員確認。[防洩漏實測](https://github.com/wewekkk/statsoft_final/blob/1889afa1aee2915439103de8ebcef24616349a29/docs/CORPUS_LEAKAGE_GUARD_CASES.md)

## 版本與歷史紀錄

- [本頁所連的書面與分析快照](https://github.com/wewekkk/statsoft_final/tree/1889afa1aee2915439103de8ebcef24616349a29) `1889afa1aee2915439103de8ebcef24616349a29`。
- 報告首頁所列的 [分析基準](https://github.com/wewekkk/statsoft_final/tree/029ca3551b32c736d6520aceaddf766fe4d72866) `029ca35` 和 [本機驗收基準](https://github.com/wewekkk/statsoft_final/tree/7e1752e4ed81103f328772f2deece4d95c1e5d3c) `7e1752e` 用於追溯分析程式、資料及測試。正式交件標籤與同版成果包於完成交件驗收後確定。
- [先前的期末程式與報告](https://github.com/wewekkk/statsoft_final/tree/python)及[第 13 週開發紀錄](https://github.com/wewekkk/statsoft_final/tree/week13-python)保留供查閱。
