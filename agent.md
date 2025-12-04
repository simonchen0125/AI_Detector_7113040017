# HW5 Agent 對話紀錄（摘錄）

> 說明：以下為本次開發與 Agent 的對話摘要，便於繳交作業（可依需要再補充完整記錄）。  
> 如需 PDF，請將此檔轉為 PDF 後提交。

## 時間軸
- 取得環境：檢視檔案 `app.py`、`requirements.txt`、`test.html`。
- 需求：提供三題 HW5 範本，需有 ChatGPT/Agent 紀錄、GitHub、Streamlit demo。
- 編輯 `test.html`：改為 HW5 簡化範本與導航。
- 重構 `app.py`：新增三個分頁：
  - Q1：AI Detector（roberta-base-openai-detector + Burstiness 圖表）。
  - Q2：n8n workflow 模擬（flan-t5-small 摘要/翻譯）。
  - Q3：PPT 產生器（python-pptx，兩種風格）。
- 新增 `workflow.json`：Webhook -> Set -> OpenAI Chat -> Set Response -> HTTP Response。
- 更新依賴：`python-pptx`、`sentencepiece`。
- 撰寫 README：說明安裝、執行、n8n 匯入、交付檢查清單。

## 主要對話片段（精簡）
- 使用者：要求衍生 `test.html` 為範本並完成三題需求。
- Agent：閱讀原始 `test.html`（理論講義）、重寫為 HW5 範本。
- Agent：重構 `app.py`，提供三分頁功能與模型載入。
- Agent：加入 `workflow.json` 示範，提醒替換 OpenAI Credential。
- 使用者：要求「都做」「繼續」「詳細寫入 README」「請給對話紀錄」。
- Agent：補充 README、提供此對話紀錄檔，提醒填入 Streamlit/n8n 連結與對話 PDF。

## 檔案與路徑
- `app.py` — Streamlit 三分頁 Demo。
- `requirements.txt` — 依賴。
- `workflow.json` — n8n 匯入檔。
- `test.html`、`AI_Detector_7113040017.html` — 範本/課堂頁。
- `ppt_outputs/` — Q3 產生 PPT 的輸出目錄。
- `logs/agent.md` — 本對話紀錄（可轉 PDF 提交）。

## 轉 PDF 提示
- VSCode/瀏覽器開啟本檔 → 直接列印為 PDF；或使用 `pandoc`：  
  `pandoc logs/agent.md -o reports/HW5_log.pdf`
