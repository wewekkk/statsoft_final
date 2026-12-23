# 附錄 B　AI 協作與驗證紀錄

本表記錄組員 B（柯同學）在資料、Python 與外測部分的工作。工具包括 OpenAI Codex，以及用於產生語料的 ChatGPT、Claude、Gemini。模型標籤與精確版本的證據範圍見 [語料紀錄](B_FINAL_VERIFICATION.md)。以下日期以實際紀錄或 Git 提交為準。其他組員的操作、審查與採納理由由本人補記。

## 正式交件的 AI 使用揭露

| 操作者與日期 | 工具、版本證據及用途 | 費用與外部 API |
| --- | --- | --- |
| 柯之涵，2026 年 12 月 12～19 日的提交與查核紀錄 | OpenAI Codex 協助校對、實作分折檢查器及重測。可查程式提交與輸出，當時 Codex 的精確模型識別未留存。 | 付費狀態與外部 API 使用情形未核實。 |
| 組內收樣，2026 年 12 月 11～12 日收件 | ChatGPT、Claude、Gemini 產生開發散文。可追溯服務及提示。ChatGPT 的精確版本未核實，Claude 的介面名稱為組員提供，Gemini 標籤來自來源檔。個別證據見[語料紀錄](B_FINAL_VERIFICATION.md)與[收件表](../data/ai_formal_intake_dates.csv)。 | 個別使用者的付費狀態及外部 API 使用情形未核實。 |
| 組內收樣，2026 年 12 月 19 日貼送 | ChatGPT、Claude、Gemini 產生同題一般版與模仿版。服務、條件及原文由[資料字典的收樣表](DATA_DICTIONARY.md)對照。 | 個別使用者的付費狀態及外部 API 使用情形未核實。 |

## 可核對的原型迭代

- **需求與實作。** 柯之涵要求將分組防洩漏做成可重用檢查。現存歷史紀錄可確認需求與實作，以下依證據摘要。Codex 產出的初版由 [33a3f71](https://github.com/wewekkk/statsoft_final/commit/33a3f71) 保存，包含[技能文件](../.agents/skills/corpus-leakage-guard/SKILL.md)及檢查器。
- **人工採納與修改理由。** 同一原作和參照該原作的 AI 提示會共享題材，僅查同篇文章是否跨折，仍可能把相連的樣本分配到不同折。團隊採用檢查器，並把相關原作與提示連結成驗證群組。正式修訂與輸出見 [7e1752e](https://github.com/wewekkk/statsoft_final/commit/7e1752e)。
- **測試與實際例外。** 初版 180 段、63 組正常通過。新版 180 段、88 組正常通過，移動 `prompt/P10` 的暫存副本一筆後，程式回報跨第 1、2 折並傳回失敗。故意改折的資料只用於反例測試。[初版及新版輸入、預期與輸出](CORPUS_LEAKAGE_GUARD_CASES.md)
- **逐項核對。** 〈南京〉的掃描頁碼從 125～126 修正為 116～117，採納依據是掃描頁能覆蓋完整節錄。修改後比對分流、特徵及預測。該次完整提示原文未留存。[校對與重跑紀錄](RQ1_REPLAY_AND_REVIEW.md)

## 防洩漏案例的原始輸出索引

| 查核步驟 | 改了什麼與判準 | 可比對的原始證據 |
| --- | --- | --- |
| 查初版 | 在既定分折中，同一原作的所有節錄須留在同一折。把〈巴黎的麟爪〉的一段移折，檢查器應指出該作品。 | [初版檢查器](https://github.com/wewekkk/statsoft_final/blob/33a3f71/.agents/skills/corpus-leakage-guard/scripts/check_folds.py)、[正常輸出](https://github.com/wewekkk/statsoft_final/blob/33a3f71/results/corpus_leakage_guard/normal.json)、[跨折輸出](https://github.com/wewekkk/statsoft_final/blob/33a3f71/results/corpus_leakage_guard/split_group.json) |
| 審查並改版 | 題材可由原作傳到參照提示及其回覆。組員採用連結群組，使原作與提示的關聯能在同一檢查條件下驗證。 | [提示與原作的連結表](https://github.com/wewekkk/statsoft_final/blob/7e1752e/results/rq3_internal/prompt_work_links.csv)、[新版驗收紀錄](https://github.com/wewekkk/statsoft_final/blob/7e1752e/docs/CORPUS_LEAKAGE_GUARD_CASES.md) |
| 比對同一新版輸入的正常與反例 | 正式資料為 180 段、88 組、五折。反例只在副本把〈為了忘卻的記念〉中央段的隨機森林折號由 1 改為 2。預期正常檔通過，副本應回報 `prompt/P10` 跨第 1、2 折。 | [正常輸出](https://github.com/wewekkk/statsoft_final/blob/7e1752e/results/corpus_leakage_guard/revised_rq3_normal.json)的 `passed=true`；[反例輸出](https://github.com/wewekkk/statsoft_final/blob/7e1752e/results/corpus_leakage_guard/revised_rq3_split_group.json)的 `passed=false` 並列出跨折群組。 |

現存證據保存的是需求摘要、程式提交與實際輸出。原始對話提示未有逐字紀錄。

## 歷次分析紀錄

### 工作流程

1. 組員指出問題、決定研究範圍並提出可查驗要求，例如以掃描本為校對依據、保存逐段留出標籤，以及限制外測結論的適用範圍。
2. Codex 整理資料、實作查核或修訂文字。核對分別使用出版底本、正式輸出、逐折分組與故意失敗案例。
3. 依查核結果保留方法、修改分析或縮小結論。提交與輸出供組員複核。另一位組員的獨立驗收另行留存。

| 案例及可查日期 | 組員需求與採納理由 | AI 協助、前後差異及驗證 |
| --- | --- | --- |
| 資料來源改版，2026-12-12 提交 311bd1a | B 要求以出版掃描本作為校對依據。標點與斷句直接影響分類特徵，因此需要能回到版次與頁碼。 | Codex 整理逐段版本證據。85 段經掃描核對，5 段直接轉錄。正式人機準確率從 96.7% 變為 95.6%。[掃描校對](HUMAN_SCAN_COLLATION_PROGRESS.md) · [改版後正式指標](../results/collated_human_ai/metrics.csv) |
| 逐段預測與分折補驗，2026-12-12 至 12-16，b90ce94、ef23fe4 | B 要求確認留出的真實與預測標籤，並檢查分組設計。原作與參照主題的 AI 回覆可能共享題材。 | 正式預測表保留折次、標籤及機率。28 組可連結題目中，原分折有 20 組跨在不同折。把連結群組一起留出後判對 170／180。兩組結果均保留供比較。[逐段預測](../results/collated_human_ai/model_predictions.csv) · [補充分折](DESIGN_SENSITIVITY.md) |
| 外測解讀改寫，2026-12-16 至 12-17 | B 要求把 6／6 放回小型試跑的範圍，交代生成工具、操作者、提示與樣本限制。第二批要先寫清楚判準，再看預測。 | 摘要以小型試跑描述；方法保留各類命中數、配對設計及限制。第二批以兩類各至少 7／9 作為實務門檻。第二批已完成，兩類各 9／9，通過既定門檻。掃描校勘後以原模型重跑，判定一致。[第二批結果](MATCHED_EXTERNAL_ROUND2_RESULTS.md)[第一批試跑](MATCHED_ESSAY_EXTERNAL_PILOT.md) · [第二批指標](MATCHED_EXTERNAL_ROUND2_PROTOCOL.md) |
| 防洩漏 skill 除錯，2026-12-16，33a3f71 | B 要求保存可重複的分折檢查。預期完整分折通過，挪動同篇一段後應回報作品及折次。 | 完整資料 180 段、63 組，結束碼為 0。把〈巴黎的麟爪〉的一段從第 1 折移到第 2 折後，實際結束碼為 1，並指出該作品出現在兩折。故意錯誤只寫入暫存副本。[操作與測試](CORPUS_LEAKAGE_GUARD_CASES.md) · [失敗輸出](../results/corpus_leakage_guard/split_group.json) |

## 尚待組員複核的證據

目前 MVP 候選提示已有修改後的驗收紀錄。若要呈現修改前後的同一輸入輸出對照，應使用原始提交與同一測試段重新執行。李育丞的固定版本重跑及核對結果另見[獨立 Python 驗收](verification/c_python_replay.md)。附錄中的日期、署名與採納理由由各位實際參與者確認。
