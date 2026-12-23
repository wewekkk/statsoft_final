# 字裡行間的指紋

本專題以 33 項文字特徵分析中文散文的作者與 AI 來源，並檢查模型換一批資料後的表現。人類語料涵蓋六位作家各 20 篇原作。AI 開發語料來自 ChatGPT、Claude、Gemini 對 30 道共用提示的 90 篇回覆。

[書面報告 PDF（18 頁，正文 12 頁）](output/pdf/%E5%AD%97%E8%A3%A1%E8%A1%8C%E9%96%93%E7%9A%84%E6%8C%87%E7%B4%8B_%E6%9C%9F%E6%9C%AB%E6%9B%B8%E9%9D%A2%E5%A0%B1%E5%91%8A_%E6%96%B9%E6%B3%95%E8%88%87%E7%B5%90%E6%9E%9C.pdf)、[可編輯 Word](output/pdf/%E5%AD%97%E8%A3%A1%E8%A1%8C%E9%96%93%E7%9A%84%E6%8C%87%E7%B4%8B_%E6%9C%9F%E6%9C%AB%E6%9B%B8%E9%9D%A2%E5%A0%B1%E5%91%8A_%E6%96%B9%E6%B3%95%E8%88%87%E7%B5%90%E6%9E%9C.docx)

## 主要結果

| 研究問題 | 驗證與結果 |
|---|---|
| 六位作家的未見作品能否辨識？ | 90 篇開發原作，按原作分組五折。隨機森林逐段 188／253（74.3%），逐篇 78／90（86.7%）。 |
| 相同題目下能否辨識三個 AI 來源？ | 依 30 道共用提示分組五折。三段版隨機森林逐段 259／270（95.9%），逐篇 89／90（98.9%）。 |
| 在同文體散文中能否區分人類與 AI？ | 中央段內測 172／180（95.6%）。30 對同文體外測 51／60（85.0%），人類 29／30，AI 22／30。 |
| 番外：模仿與跨文體 | 模仿指令的結果對取段方式敏感。HC3 問答外測為 166／334（49.7%），其中 AI 13／167。 |

[分析與結果細節](README_final.md) · [R 圖表](README_final.md#r-圖表) · [同文體逐段預測](results/rq3_external/model_predictions.csv) · [配對差與區間](results/revised_r_external_effects.csv)

## 查核入口

| 要查的內容 | 從哪裡開始 |
|---|---|
| 資料來源與納入規則 | [現行資料字典](docs/DATA_DICTIONARY.md)、[作品分流](data/human_rq1_rq3_split.csv)、[外測及模仿提示](docs/RQ3_RQ4_PAIRED_PROMPTS.md) |
| Python 與 R | [重跑與輸入清單](README_final.md#python-驗收交接)、[R 腳本與說明](README_final.md#新版-r-統計與圖表) |
| AI 協作與防洩漏 | [附錄 B](docs/APPENDIX_B_AI_COLLABORATION.md)、[可重用技能](.agents/skills/corpus-leakage-guard/SKILL.md)、[正常與失敗案例](docs/CORPUS_LEAKAGE_GUARD_CASES.md) |
| 組員交付 | [現行分工與交接](docs/REVISED_A_C_HANDOFF.md)、[決議與查核紀錄](docs/MEETING_LOG.md) |

本機驗收使用 Python 3.9 與 requirements.txt。R 的驗收環境為 R 4.6.1、ggplot2 4.0.3、ragg 1.5.2，renv.lock 已鎖定 24 個套件，隔離環境還原後通過 R 重跑。公開特徵和預測可用於重跑 R 或核對結果。從正文重建另需具備取得權限的本機材料。[還原與重跑紀錄](docs/FINAL_REVISION_AND_R_RESTORE.md)

## 分工與版本

- A 複核 R 統計與表圖，負責網站。
- B 負責 Python 分析、資料與書面報告。
- C 負責 Python／R 獨立驗收、簡報與影片。

2026 年 12 月 20 日，A 在 Windows 重跑新版 R 腳本，複核 8 張圖及 13 份 CSV。C 先驗算公開結果表，12 月 23 日另交從留存正文重跑的 Windows 指標。人機內測 172／180、同文體外測 51／60 與固定快照一致，兩組多分類逐段的判對數各差 2 筆。[A 的 R 複核](docs/verification/a_r.md) · [C 的 CSV 驗收](docs/verification/verify_log_c.md) · [C 的正文重跑及六份指標](docs/verification/c_python_replay.md)

[成果網站檔案（G35）](G35/) · [Gemini 成果展示](https://gemini.google.com/share/b0607d8bb761b6724e1ed7de243ae514?skid=7466335d-a232-4276-b9b6-ca18114ef71e) · [詳細版簡報](output/pdf/字裡行間的指紋_期末簡報_C.pdf) · [簡略版簡報](https://docs.google.com/presentation/d/126gcbS3qSVyBiglPPHSNwhW3Nkzwa3_U/present)

分析及本機驗收的固定提交為 [029ca35](https://github.com/wewekkk/statsoft_final/tree/029ca3551b32c736d6520aceaddf766fe4d72866) 與 [7e1752e](https://github.com/wewekkk/statsoft_final/tree/7e1752e4ed81103f328772f2deece4d95c1e5d3c)。

[歷史分析及原型](https://github.com/wewekkk/statsoft_final/tree/archive/legacy-analysis) · [整理前的主分支](https://github.com/wewekkk/statsoft_final/tree/archive/legacy-main) · [第 13 週試跑](https://github.com/wewekkk/statsoft_final/tree/week13-python)

交件快照 [final-v1.1](https://github.com/wewekkk/statsoft_final/tree/final-v1.1)（`b15cb64e5e803af1450ec67b8cfcd0bf01da3aca`）。[同版 ZIP](G35/repro/115-1_StatSoft_G35_Final_v1.1.zip) · [SHA 校驗檔](G35/repro/115-1_StatSoft_G35_Final_v1.1_SHA.txt) · [交件清單](G35/G35_manifest.csv)
