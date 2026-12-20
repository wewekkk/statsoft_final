# 附錄 B　AI 協作與驗證紀錄

本表記錄組員 B（柯同學）在資料、Python 與外測部分的工作。工具包括 OpenAI Codex，以及用於產生語料的 ChatGPT、Claude、Gemini。模型標籤與精確版本的證據範圍見 [語料紀錄](https://github.com/wewekkk/statsoft_final/blob/archive/legacy-analysis/docs/B_FINAL_VERIFICATION.md)。以下日期以實際紀錄或 Git 提交為準。其他組員的操作、審查與採納理由由本人補記。

## 現行驗收證據

現行分折用 180 個中央段、88 組。B 要求以正式特徵表核對原作及提示組，並在暫存副本移動一筆折次以驗證失敗會被抓到。正常案例通過，故意錯誤案例正確指出 prompt/P10 跨第 1、2 折。模仿分析也依 B 的要求加上近 300 字句界對照，兩種條件各有 8 篇判為人類。這些改動的依據與驗證結果可對照[現行防洩漏測試](CORPUS_LEAKAGE_GUARD_CASES.md)、[模仿長度對照](../results/rq4_imitation/length_sensitivity.csv)以及[精簡報告下載入口](../README.md)。

## 開發過程的工作流程

1. 組員指出問題、決定研究範圍並提出可查驗要求，例如以掃描本為校對依據、保存逐段留出標籤，以及限制外測結論的適用範圍。
2. Codex 整理資料、實作查核或修訂文字。核對分別使用出版底本、正式輸出、逐折分組與故意失敗案例。
3. 依查核結果保留方法、修改分析或縮小結論。提交與輸出供組員複核。另一位組員的獨立驗收另行留存。

| 案例及可查日期 | 組員需求與採納理由 | AI 協助、前後差異及驗證 |
| --- | --- | --- |
| 資料來源改版，2026-12-12 提交 311bd1a | B 要求以出版掃描本作為校對依據。標點與斷句直接影響分類特徵，因此需要能回到版次與頁碼。 | Codex 整理逐段版本證據。85 段經掃描核對，5 段直接轉錄。正式人機準確率從 96.7% 變為 95.6%。[掃描校對](https://github.com/wewekkk/statsoft_final/blob/archive/legacy-analysis/docs/HUMAN_SCAN_COLLATION_PROGRESS.md) · [改版後正式指標](https://github.com/wewekkk/statsoft_final/blob/archive/legacy-analysis/results/collated_human_ai/metrics.csv) |
| 逐段預測與分折補驗，2026-12-12 至 12-16，b90ce94、ef23fe4 | B 要求確認留出的真實與預測標籤，並檢查分組設計。原作與參照主題的 AI 回覆可能共享題材。 | 正式預測表保留折次、標籤及機率。28 組可連結題目中，原分折有 20 組跨在不同折。把連結群組一起留出後判對 170／180。兩組結果均保留供比較。[逐段預測](https://github.com/wewekkk/statsoft_final/blob/archive/legacy-analysis/results/collated_human_ai/model_predictions.csv) · [補充分折](https://github.com/wewekkk/statsoft_final/blob/archive/legacy-analysis/docs/DESIGN_SENSITIVITY.md) |
| 外測解讀改寫，2026-12-16 至 12-17 | B 要求把 6／6 放回小型試跑的範圍，交代生成工具、操作者、提示與樣本限制。第二批要先寫清楚判準，再看預測。 | 摘要以小型試跑描述；方法保留各類命中數、配對設計及限制。第二批以兩類各至少 7／9 作為實務門檻。第二批已完成，兩類各 9／9，通過既定門檻。掃描校勘後以原模型重跑，判定一致。[第二批結果](https://github.com/wewekkk/statsoft_final/blob/archive/legacy-analysis/docs/MATCHED_EXTERNAL_ROUND2_RESULTS.md)[第一批試跑](https://github.com/wewekkk/statsoft_final/blob/archive/legacy-analysis/docs/MATCHED_ESSAY_EXTERNAL_PILOT.md) · [第二批指標](https://github.com/wewekkk/statsoft_final/blob/archive/legacy-analysis/docs/MATCHED_EXTERNAL_ROUND2_PROTOCOL.md) |
| 防洩漏 skill 除錯，2026-12-16，33a3f71 | B 要求保存可重複的分折檢查。預期完整分折通過，挪動同篇一段後應回報作品及折次。 | 完整資料 180 段、63 組，結束碼為 0。把〈巴黎的麟爪〉的一段從第 1 折移到第 2 折後，實際結束碼為 1，並指出該作品出現在兩折。故意錯誤只寫入暫存副本。[操作與測試](CORPUS_LEAKAGE_GUARD_CASES.md) · [失敗輸出](https://github.com/wewekkk/statsoft_final/blob/archive/legacy-analysis/results/corpus_leakage_guard/split_group.json) |

## 尚待組員複核的證據

目前 MVP 候選提示已有修改後的驗收紀錄。若要呈現修改前後的同一輸入輸出對照，應使用原始提交與同一測試段重新執行。另一位組員需要留下乾淨環境重跑結果。附錄中的日期、署名與採納理由由各位實際參與者確認。
