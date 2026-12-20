# 字裡行間的指紋

本專題以 33 項文字特徵分析中文散文的作者與 AI 來源，並檢查模型換一批資料後的表現。人類語料涵蓋六位作家各 20 篇原作。AI 開發語料來自 ChatGPT、Claude、Gemini 對 30 道共用提示的 90 篇回覆。

[精簡版 PDF](output/pdf/%E5%AD%97%E8%A3%A1%E8%A1%8C%E9%96%93%E7%9A%84%E6%8C%87%E7%B4%8B_%E6%9C%9F%E6%9C%AB%E6%9B%B8%E9%9D%A2%E5%A0%B1%E5%91%8A_%E7%B2%BE%E7%B0%A1%E7%89%88.pdf) · [精簡版 Word](output/pdf/%E5%AD%97%E8%A3%A1%E8%A1%8C%E9%96%93%E7%9A%84%E6%8C%87%E7%B4%8B_%E6%9C%9F%E6%9C%AB%E6%9B%B8%E9%9D%A2%E5%A0%B1%E5%91%8A_%E7%B2%BE%E7%B0%A1%E7%89%88.docx) · [完整版 PDF](output/pdf/%E5%AD%97%E8%A3%A1%E8%A1%8C%E9%96%93%E7%9A%84%E6%8C%87%E7%B4%8B_%E6%96%B0%E7%89%88%E6%9C%9F%E6%9C%AB%E6%9B%B8%E9%9D%A2%E5%A0%B1%E5%91%8A.pdf) · [完整版 Word](output/pdf/%E5%AD%97%E8%A3%A1%E8%A1%8C%E9%96%93%E7%9A%84%E6%8C%87%E7%B4%8B_%E6%96%B0%E7%89%88%E6%9C%9F%E6%9C%AB%E6%9B%B8%E9%9D%A2%E5%A0%B1%E5%91%8A.docx)

## 主要結果

| 研究問題 | 驗證與結果 |
|---|---|
| 六位作家的未見作品能否辨識？ | 90 篇開發原作，按原作分組五折。隨機森林逐段 188／253（74.3%），逐篇 78／90（86.7%）。 |
| 相同題目下能否辨識三個 AI 來源？ | 依 30 道共用提示分組五折。三段版隨機森林逐段 259／270（95.9%），逐篇 89／90（98.9%）。 |
| 在同文體散文中能否區分人類與 AI？ | 中央段內測 172／180（95.6%）。30 對同文體外測 51／60（85.0%），人類 29／30，AI 22／30。 |
| 番外：模仿與跨文體 | 模仿指令的結果對取段方式敏感。HC3 問答外測為 166／334（49.7%），其中 AI 13／167。 |

[分析與結果細節](README_final.md) · [R 圖表](README_final.md#r-圖表) · [同文體逐段預測](results/rq3_external/model_predictions.csv)

## 查核入口

| 要查的內容 | 從哪裡開始 |
|---|---|
| 資料來源與納入規則 | [現行資料字典](docs/DATA_DICTIONARY.md)、[作品分流](data/human_rq1_rq3_split.csv)、[外測及模仿提示](docs/RQ3_RQ4_PAIRED_PROMPTS.md) |
| Python 與 R | [重跑與輸入清單](README_final.md#python-驗收交接)、[R 腳本與說明](README_final.md#新版-r-統計與圖表) |
| AI 協作與防洩漏 | [附錄 B](docs/APPENDIX_B_AI_COLLABORATION.md)、[可重用技能](.agents/skills/corpus-leakage-guard/SKILL.md)、[正常與失敗案例](docs/CORPUS_LEAKAGE_GUARD_CASES.md) |
| 組員交付 | [現行分工與交接](docs/REVISED_A_C_HANDOFF.md)、[決議與查核紀錄](docs/MEETING_LOG.md) |

本機驗收使用 Python 3.9 與 requirements.txt。R 的驗收環境為 R 4.6.1、ggplot2 4.0.3、ragg 1.5.2，renv.lock 尚未完整鎖定新版 R 依賴。公開特徵和預測可用於重跑 R 或核對結果。從正文重建另需具備取得權限的本機材料。

## 分工與版本

- A 複核 R 統計與表圖，負責網站。
- B 負責 Python 分析、資料與書面報告。
- C 負責 Python／R 獨立驗收、簡報與影片。

2026 年 12 月 20 日，A 已在 Windows 重跑新版 R 腳本，複核 8 張圖和 13 份 CSV。C 已完成公開 CSV 層級的獨立驗算並提供簡報查核版。C 的紀錄以公開結果表為起點，未包含從正文重訓或本機 Python 單元測試。網站權限、簡報定稿和影片待確認。 [A 的 R 複核](docs/verification/a_r.md) · [C 的獨立驗收](docs/verification/verify_log_c.md) · [C 的簡報查核版](output/pdf/%E5%AD%97%E8%A3%A1%E8%A1%8C%E9%96%93%E7%9A%84%E6%8C%87%E7%B4%8B_%E6%9C%9F%E6%9C%AB%E7%B0%A1%E5%A0%B1_C.pdf)

分析及本機驗收的固定提交為 [029ca35](https://github.com/wewekkk/statsoft_final/tree/029ca3551b32c736d6520aceaddf766fe4d72866) 與 [7e1752e](https://github.com/wewekkk/statsoft_final/tree/7e1752e4ed81103f328772f2deece4d95c1e5d3c)。

[歷史分析及原型](https://github.com/wewekkk/statsoft_final/tree/archive/legacy-analysis) · [整理前的主分支](https://github.com/wewekkk/statsoft_final/tree/archive/legacy-main) · [第 13 週試跑](https://github.com/wewekkk/statsoft_final/tree/week13-python)
