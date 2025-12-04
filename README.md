# HW5 — AI Detector / n8n Workflow / PPT ReStyle

本專案提供三個題目的可執行 Demo（Streamlit）與相關素材：

-   **Q1：AI vs Human Detector** — 使用 Hugging Face `roberta-base-openai-detector`，並顯示 Burstiness（句長變異）。
-   **Q2：n8n Workflow** — 提供可匯入的 `workflow.json`，並在 Streamlit 以 `flan-t5-small` 模擬摘要 / 翻譯流程。
-   **Q3：PPT ReStyle** — 以 `python-pptx` 一鍵輸出兩種風格的 PPT。
-   靜態說明範本：`test.html`（課綱/需求總覽）。

> **請填入自己的公開連結**：
>
> -   Demo: [https://aidetector7113040017.streamlit.app/](https://aidetector7113040017.streamlit.app/)
> -   n8n Webhook : `AI_Detector_7113040017.html`
> -   ChatGPT/Agent 對話紀錄：`對話紀錄.pdf` 或 `agent.md`

---

## 環境需求

-   Python 3.9+（建議 3.10）
-   `pip install -r requirements.txt`
-   需可存取 Hugging Face 下載 `roberta-base-openai-detector` 與 `flan-t5-small`（首次啟動會自動下載）。
-   n8n（匯入 `workflow.json`，並設定 OpenAI API Key）。

## 安裝與本地執行

1. 建立虛擬環境並安裝套件

```bash
python3 -m venv .venv
source .venv/bin/activate   # Windows: .venv\\Scripts\\activate
pip install --upgrade pip
pip install -r requirements.txt
```

2. 啟動 Streamlit

```bash
streamlit run app.py
```

3. 進入後可看到三個分頁：

-   **Q1 · AI Detector**
    -   貼上英文文本（建議 50+ 字）。
    -   顯示：Burstiness、平均句長、句長柱狀圖；模型推論結果（AI/Human）。
    -   模型：`roberta-base-openai-detector`（取前 512 字元）。首次載入需等待權重下載。
-   **Q2 · n8n Workflow Demo**
    -   輸入文字並選擇「摘要 / 翻譯(中/英)」。
    -   使用 `flan-t5-small` 模擬 n8n 的 OpenAI Chat 節點；下方呈現節點執行表。
    -   區塊底部會顯示 `workflow.json` 內容，方便對照。
-   **Q3 · PPT ReStyle**
    -   貼上重點，每行一條。
    -   產生兩種風格 PPT（預設 `style-tech.pptx`、`style-vibrant.pptx`），輸出至 `ppt_outputs/` 並可直接下載。
    -   如要換色系，修改 `app.py` 中 `PALETTES` 常數。

## n8n 匯入與測試

1. 進入 n8n → Import → 選 `workflow.json`。
2. 在 Credentials 建立 OpenAI API Key，替換節點「OpenAI Chat」的 Credential。
3. Publish 後取得 Webhook：`https://<your-n8n>/webhook/hw5-ai-flow`。
4. 測試 payload 範例：

```bash
curl -X POST https://<your-n8n>/webhook/hw5-ai-flow \
  -H "Content-Type: application/json" \
  -d '{"action":"zh","text":"Large Language Models are changing software engineering."}'
```

5. 預期回傳 JSON：`action` 與 `result`（OpenAI 回覆）。
6. 若想在 Streamlit 端展示真實 n8n 回應，可將 `Q2` 分頁改為呼叫你的 Webhook。

## 檔案結構

-   `app.py` — Streamlit 主程式：Q1 偵測器、Q2 工作流模擬、Q3 PPT 產生器。
-   `requirements.txt` — 依賴套件（含 `python-pptx`, `sentencepiece`, `transformers`）。
-   `workflow.json` — n8n 可匯入工作流：Webhook → Set → OpenAI Chat → Set Response → HTTP Response。
-   `test.html` — HW5 簡化版範本（可填連結）。
-   `AI_Detector_7113040017.html` — 課堂版本的說明頁。
-   `ppt_outputs/` — Q3 生成的 PPT 會存放於此。

## 交付與檢查清單

-   [ ] Streamlit Demo 連結可公開存取。
-   [ ] `workflow.json` 可匯入並能呼叫 OpenAI（或替換為自家模型）。
-   [ ] `ppt_outputs/style-tech.pptx`、`style-vibrant.pptx` 生成並可下載。
-   [ ] README 已填入實際連結與環境變數說明。
-   [ ] ChatGPT/Agent 對話紀錄（PDF/Markdown）已放入 repo 並在 README 附連結。
-   [ ] 測試過基本指令：`python3 -m py_compile app.py`、`streamlit run app.py`、Webhook `curl` 範例。

## 常見問題

-   **模型載入太慢**：首次下載權重需網路；可預先 `pip cache` 或改用本地模型路徑。
-   **n8n 429 / timeout**：降低溫度、調整 `executionTimeout`（已設 900 秒），或在 OpenAI 節點開啟重試。
-   **中文字/斷行**：Q1 目前示範英文；若要支援中文，可更換偵測器或在前處理切句時加入中文分句邏輯。
