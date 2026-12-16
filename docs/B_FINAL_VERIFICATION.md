# 組員 B 的期末查核與交接

## 資料版本與來源

| 資料 | 正式用法 | 可追溯證據與缺口 |
| --- | --- | --- |
| 人類散文 | 魯迅、朱自清、徐志摩，33 篇原作，切成 90 段，每位作家 30 段。用於作家辨識及人類／AI 分類。 | 正式資料以原電子正文切段後覆蓋校對結果。85 段有掃描核對及差異紀錄，5 段直接由掃描本轉錄。逐段可追到原作、掃描網址與 PDF 頁碼。[人類輸入](../data/human_classic_90.jsonl) · [逐段掃描校對](../data/human_scan_collation_verified.jsonl) · [出版底本](HUMAN_CORPUS_EDITION_INVENTORY.md) |
| AI 散文 | ChatGPT、Claude、Gemini 共用 30 道題。每來源保留 30 篇，每篇取一段，合計 90 段。用於 AI 來源辨識及人類／AI 分類。 | ChatGPT 的 GPT-6 名稱來自貼入的模型自述，精確版本未查證。Claude Sonnet 5.5 Medium 是組員提供的介面名稱。Gemini 4 Hydrogen 是檔案所記名稱，原始列缺少驗證來源。三批原始列均缺逐篇生成日期。提案每模型 80～100 篇，本次每模型實收 30 篇。[共用提示](../data/prompts_human_ai_essays.json) · [ChatGPT](../data/ai_chatgpt_essays_raw.jsonl) · [Claude](../data/ai_claude_essays_raw.jsonl) · [Gemini](../data/ai_gemini_essays_raw.jsonl) |
| HC3-Chinese | 心理問答原始 1,099 筆，依長度保留 167 題配對、334 段，作為跨文體外測。 | 這批由外部發布者收集。原始檔版本與雜湊、抽樣規則及結果均有記錄。[原始資料版本](https://huggingface.co/datasets/Hello-SimpleAI/HC3-Chinese/blob/09a687b/psychology.jsonl) · [期末外測方法](../README.md#第三份資料集hc3-chinese-外部測試) |
| 同文體外測 | 三位既有作家各一篇未入訓練的散文，搭配同題材新生成的三篇 ChatGPT 散文。 | 這批是補充試跑，六段均留作外測。人類電子正文以修訂版與雜湊鎖定，並保留 AI 正文及提示。[重現步驟與限制](MATCHED_ESSAY_EXTERNAL_PILOT.md) |

人類出版材料、專案自行生成的 AI 散文、外部團隊發布的 HC3 是三種有不同內容的資料。正式二分類把前兩組整合到同一份 33 欄特徵表，HC3 用於外部交叉檢查。

## Python 重跑證據

從 repo 根目錄執行下列指令。程式在暫存資料夾重建輸出，逐列比對正式文件。

```sh
python src/python/verify_final_python.py
```

2026-12-16 在本機 Python 3.9.6 完成。三張特徵與小節表以及三個分類任務各四張結果表均通過，共 15 張 CSV。逐段表包含樣本 ID、折次、真實標籤、預測標籤及類別機率。當次矩陣運算有 RuntimeWarning，但程式成功結束，機率有限值檢查及正式 CSV 核對通過。C 可在另一份 clone 依同一入口記錄環境、執行時間、警告與比對結果，形成組員獨立重現證據。[驗證程式](../src/python/verify_final_python.py) · [依賴版本](../requirements.txt)

## 防止同作品或同題跨折

依技能規則重查三個任務的隨機森林留出檔。作家辨識 90 段、33 組，AI 辨識 90 段、30 組，人類／AI 180 段、63 組。三項皆有完整五折，未發現群組跨折。歷史的故意拆組案例會回報錯誤。這個檢查的證據範圍是已匯出的樣本與分折，近重複文本及實際擬合前處理需要另行查核。[作家](../results/corpus_leakage_guard/review_authors.json) · [AI](../results/corpus_leakage_guard/review_llm.json) · [人類／AI](../results/corpus_leakage_guard/review_human-ai.json) · [故意拆組](CORPUS_LEAKAGE_GUARD_CASES.md)

## 可供附錄 B 引用的紀錄

| 組員提出的要求 | AI 協助與可查證結果 |
| --- | --- |
| 以出版掃描本作為人類語料校對依據。 | 整理逐段對照和掃描頁碼。來源表保留原電子版及掃描底本角色。 |
| 保留僅截距和平均句長兩個基準。 | 保留兩種比較結果，供報告比較資料本身的類別比例與單一風格指標。[基準結果](../results/baseline_comparison) |
| 要有逐段真實與預測標籤，並補錯誤分析。 | 匯出各折逐段預測，核對三個任務的結果，提供分組防洩漏證據和錯誤討論。[作家與 AI 來源錯誤分析](SOURCE_ATTRIBUTION_ERROR_ANALYSIS.md) · [人類／AI 錯誤分析](COLLATED_HUMAN_AI_ERROR_ANALYSIS.md) |
| 同文體外測先用原本三位作家的其他作品，再補同題材 AI 散文。 | 保存三組配對及來源，從存檔 HTML 重建並重跑，逐段、清單和指標與原試跑表格相符。6／6 僅代表這一小批。 |

附錄 B 的本人採納或修正理由、公開確認、個人反思及保密互評，由各組員依自己的操作與判斷填寫。網站連結交叉審查待 C 提供實際頁面。
