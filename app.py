import os
from io import BytesIO
from typing import Dict, List, Tuple

import numpy as np
import plotly.express as px
import streamlit as st
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.util import Inches, Pt
from transformers import pipeline

st.set_page_config(
    page_title="HW5 Workbench · AI Detector / n8n / PPT",
    page_icon="🧠",
    layout="wide",
    initial_sidebar_state="collapsed",
)

st.title("🧠 HW5 Workbench：AI Detector · n8n Workflow · PPT ReStyle")
st.markdown(
    """
這個頁面對應 HW5 的三個題目，提供可直接執行的 Streamlit Demo：
- **Q1：AI vs Human Detector** — 文字輸入後輸出 AI / Human 率，附 Burstiness 視覺化。
- **Q2：n8n Workflow Demo** — 以 FLAN-T5 模擬「摘要 / 翻譯」自動化流程，並附 workflow.json。
- **Q3：PPT ReStyle** — 依照輸入的重點，產生兩種風格的 PPT 檔案。

下方使用三個分頁呈現，方便單獨展示或錄影。
"""
)


# ---------------------------------------------------------------------------
# 共用：AI 偵測模型與統計特徵
# ---------------------------------------------------------------------------
@st.cache_resource
def load_detector_model():
    """載入 Hugging Face AI 偵測器，失敗時回傳 None。"""
    try:
        return pipeline("text-classification", model="roberta-base-openai-detector", device=-1)
    except Exception as exc:  # pragma: no cover - 只在部署環境用於提醒
        st.error(f"AI 偵測模型載入失敗：{exc}")
        return None


@st.cache_data
def calculate_burstiness(text: str) -> Tuple[float, float, List[int]]:
    """
    計算 Burstiness (句長變異數)，定義同講義：B = sigma / mu。
    回傳 (burstiness, mean_length, sentence_lengths)。
    """
    sentences = [s.strip() for s in text.replace("\n", " ").split(".") if s.strip()]
    if not sentences:
        return 0.0, 0.0, []

    lengths = np.array([len(s.split()) for s in sentences])
    mean_length = np.mean(lengths)
    std_length = np.std(lengths)
    burstiness = std_length / mean_length if mean_length > 0 else 0.0
    return float(burstiness), float(mean_length), lengths.tolist()


def render_burstiness_chart(lengths: List[int]):
    fig = px.bar(
        x=list(range(1, len(lengths) + 1)),
        y=lengths,
        labels={"x": "句子順序", "y": "單字數量"},
        title="Sentence Rhythm（句長分布）",
        color=lengths,
        color_continuous_scale="Blues",
    )
    fig.update_layout(height=320, showlegend=False)
    st.plotly_chart(fig, use_container_width=True)


# ---------------------------------------------------------------------------
# Q2：n8n 模擬流程（使用 FLAN-T5 近似摘要 / 翻譯）
# ---------------------------------------------------------------------------
@st.cache_resource
def load_flan_model():
    """
    使用 flan-t5-small 做輕量示範：
    - Summarize：摘要
    - Translate：中英互譯
    """
    try:
        return pipeline("text2text-generation", model="google/flan-t5-small", device=-1)
    except Exception as exc:  # pragma: no cover
        st.error(f"FLAN-T5 載入失敗：{exc}")
        return None


def run_workflow(text: str, action: str) -> str:
    model = load_flan_model()
    if model is None:
        return "模型尚未載入，請檢查環境。"

    prompts = {
        "summary": f"Summarize this text in 3 bullet points:\n{text}",
        "zh": f"Translate to Traditional Chinese:\n{text}",
        "en": f"Translate to English:\n{text}",
    }
    prompt = prompts.get(action, text)
    generated = model(prompt, max_new_tokens=180, temperature=0.3, num_beams=4)
    return generated[0]["generated_text"].strip()


# ---------------------------------------------------------------------------
# Q3：PPT 產生器
# ---------------------------------------------------------------------------
PALETTES: Dict[str, Dict[str, RGBColor]] = {
    "style-tech": {
        "bg": RGBColor(15, 23, 42),  # slate-900
        "accent": RGBColor(14, 165, 233),  # sky-400
        "title": RGBColor(248, 250, 252),  # near-white
    },
    "style-vibrant": {
        "bg": RGBColor(255, 244, 230),  # warm cream
        "accent": RGBColor(236, 72, 153),  # pink-500
        "title": RGBColor(30, 41, 59),  # slate-800
    },
}


def add_title_slide(prs: Presentation, title: str, subtitle: str, palette: Dict[str, RGBColor]):
    slide = prs.slides.add_slide(prs.slide_layouts[6])  # blank layout
    fill = slide.background.fill
    fill.solid()
    fill.fore_color.rgb = palette["bg"]

    title_box = slide.shapes.add_textbox(Inches(0.8), Inches(0.7), Inches(8.4), Inches(1.2))
    title_frame = title_box.text_frame
    title_run = title_frame.paragraphs[0].add_run()
    title_run.text = title
    title_run.font.size = Pt(36)
    title_run.font.bold = True
    title_run.font.color.rgb = palette["title"]

    subtitle_box = slide.shapes.add_textbox(Inches(0.8), Inches(1.7), Inches(8.0), Inches(0.8))
    subtitle_frame = subtitle_box.text_frame
    sub_run = subtitle_frame.paragraphs[0].add_run()
    sub_run.text = subtitle
    sub_run.font.size = Pt(18)
    sub_run.font.color.rgb = palette["accent"]


def add_bullet_slide(
    prs: Presentation, heading: str, bullets: List[str], palette: Dict[str, RGBColor]
):
    slide = prs.slides.add_slide(prs.slide_layouts[6])  # blank layout
    fill = slide.background.fill
    fill.solid()
    fill.fore_color.rgb = palette["bg"]

    heading_box = slide.shapes.add_textbox(Inches(0.8), Inches(0.6), Inches(8.0), Inches(0.8))
    heading_frame = heading_box.text_frame
    heading_run = heading_frame.paragraphs[0].add_run()
    heading_run.text = heading
    heading_run.font.size = Pt(30)
    heading_run.font.bold = True
    heading_run.font.color.rgb = palette["title"]

    bullet_box = slide.shapes.add_textbox(Inches(0.8), Inches(1.5), Inches(8.2), Inches(4.5))
    bullet_frame = bullet_box.text_frame
    if bullets:
        bullet_frame.text = bullets[0]
        bullet_frame.paragraphs[0].font.size = Pt(20)
        bullet_frame.paragraphs[0].font.color.rgb = palette["title"]
        bullet_frame.paragraphs[0].font.bold = True
        for bullet in bullets[1:]:
            p = bullet_frame.add_paragraph()
            p.text = bullet
            p.level = 0
            p.font.size = Pt(18)
            p.font.color.rgb = palette["accent"]
    else:
        bullet_frame.text = "（在左側輸入重點來生成清單）"
        bullet_frame.paragraphs[0].font.color.rgb = palette["accent"]


def generate_ppt_files(lines: List[str]) -> Dict[str, str]:
    """依照輸入文字產出兩種風格 PPT，並回傳檔案路徑。"""
    os.makedirs("ppt_outputs", exist_ok=True)
    lines = [ln.strip() for ln in lines if ln.strip()]
    if not lines:
        lines = [
            "AI Detector (Q1): 文字輸入後判斷 AI/Human，並顯示 Burstiness。",
            "n8n Workflow (Q2): Webhook 觸發 → OpenAI 摘要/翻譯 → 回傳 JSON。",
            "PPT ReStyle (Q3): 兩種風格輸出，含指令與結果截圖。",
        ]

    paths: Dict[str, str] = {}
    for style_key, palette in PALETTES.items():
        prs = Presentation()
        add_title_slide(prs, "HW5 AI / Automation / PPT", style_key, palette)
        add_bullet_slide(prs, "重點摘要", lines[:6], palette)
        add_bullet_slide(
            prs,
            "後續步驟",
            [
                "上傳 GitHub，附三個 Streamlit 連結。",
                "workflow.json 匯入 n8n，設定 API Key。",
                "提交對話紀錄 PDF / Markdown。",
            ],
            palette,
        )
        path = os.path.join("ppt_outputs", f"{style_key}.pptx")
        prs.save(path)
        paths[style_key] = path
    return paths


# ---------------------------------------------------------------------------
# UI：分頁
# ---------------------------------------------------------------------------
tab_q1, tab_q2, tab_q3 = st.tabs(["Q1 · AI Detector", "Q2 · n8n Workflow Demo", "Q3 · PPT ReStyle"])

# --- Q1 ---
with tab_q1:
    st.subheader("Q1 · AI / Human 文章偵測器")
    st.caption("輸入文本 → 顯示 AI% / Human% 並附上 Burstiness 視覺化（參照 test.html 理論篇）")

    text_input = st.text_area(
        "請輸入要偵測的英文段落（建議 50+ 字）",
        height=200,
        placeholder="Paste your text here to check if it's AI-generated...",
    )
    col_btn, col_meta = st.columns([1, 3])
    with col_btn:
        analyze_btn = st.button("🔍 開始分析", use_container_width=True)
    with col_meta:
        if text_input:
            st.caption(f"📝 字數：{len(text_input.split())} | 建議 50+ 字")

    if analyze_btn:
        if not text_input or len(text_input.strip()) < 20:
            st.warning("請輸入至少 20 個字的英文文本！")
        else:
            col1, col2 = st.columns(2)

            # 左側：統計特徵
            with col1:
                st.markdown("#### 📊 統計特徵")
                b_score, mean_len, lengths = calculate_burstiness(text_input)
                m1, m2 = st.columns(2)
                m1.metric("Burstiness", f"{b_score:.2f}", help="越高代表句長變化越劇烈，越像人類")
                m2.metric("平均句長", f"{mean_len:.1f} 字")
                if lengths:
                    render_burstiness_chart(lengths)
                    st.info("講義重點：人類長短句交錯，AI 句長更平穩。")

            # 右側：模型推論
            with col2:
                st.markdown("#### 🤖 深度學習模型判讀")
                with st.spinner("模型運算中...（首次載入較久）"):
                    detector = load_detector_model()
                if detector is None:
                    st.error("偵測模型尚未可用，請檢查環境或稍後重試。")
                else:
                    try:
                        result = detector(text_input[:512])
                        label = result[0]["label"]
                        score = result[0]["score"]
                        if label.lower().startswith("fake"):  # 模型將 Fake 視為 AI
                            display_label = "AI 生成"
                            color = "#ef4444"
                            ai_prob = score
                        else:
                            display_label = "人類撰寫"
                            color = "#22c55e"
                            ai_prob = 1 - score

                        st.markdown(
                            f"<h3 style='color:{color}; text-align:center'>{display_label}</h3>",
                            unsafe_allow_html=True,
                        )
                        st.progress(min(score, 1.0))
                        st.metric("Confidence", f"{score*100:.1f}%")
                        st.caption("模型：roberta-base-openai-detector（HF）")
                    except Exception as exc:  # pragma: no cover
                        st.error(f"推論失敗：{exc}")

# --- Q2 ---
with tab_q2:
    st.subheader("Q2 · n8n 自動化流程（模擬版）")
    st.caption("以 FLAN-T5 模型模擬 n8n 的摘要 / 翻譯 workflow，並提供 workflow.json 匯入檔。")

    st.markdown(
        """
**流程概念**：Webhook → (可選) Set 節點調整參數 → OpenAI Chat → Set Response → HTTP Response  
在本頁我們用 FLAN-T5 代替雲端呼叫，方便離線 Demo。
"""
    )

    w_text = st.text_area(
        "輸入要處理的文字（摘要 / 翻譯）",
        height=180,
        placeholder="Paste text here for summarization or translation...",
    )
    action = st.selectbox(
        "選擇動作",
        options=[
            ("summary", "摘要 (3 bullet points)"),
            ("zh", "翻譯成繁體中文"),
            ("en", "翻譯成英文"),
        ],
        format_func=lambda x: x[1],
    )[0]
    run_btn = st.button("🚀 執行模擬 workflow", use_container_width=True)

    if run_btn:
        if not w_text.strip():
            st.warning("請先輸入文字內容！")
        else:
            with st.spinner("處理中..."):
                output = run_workflow(w_text.strip(), action)
            st.success("Workflow 完成")
            st.code(output, language="markdown")

            st.markdown("**節點執行紀錄（示意）**")
            st.table(
                [
                    {"Step": "Webhook In", "Status": "OK", "Note": "收到 payload"},
                    {"Step": "Set Action", "Status": "OK", "Note": f"action={action}"},
                    {"Step": "AI Chat (FLAN-T5)", "Status": "OK", "Note": "生成完成"},
                    {"Step": "HTTP Response", "Status": "OK", "Note": "回傳 JSON"},
                ]
            )

    st.markdown("---")
    st.markdown("**workflow.json**（已放在專案根目錄，可直接匯入 n8n）")
    if os.path.exists("workflow.json"):
        with open("workflow.json", "r", encoding="utf-8") as f:
            st.code(f.read(), language="json")
    else:
        st.warning("workflow.json 尚未找到，請確認已放在專案根目錄。")


# --- Q3 ---
with tab_q3:
    st.subheader("Q3 · PPT 換版型（兩種風格）")
    st.caption("輸入重點清單，按下生成後會在 ppt_outputs/ 底下產生 style-tech.pptx 與 style-vibrant.pptx。")

    default_points = """AI Detector：輸入文本後顯示 AI% / Human% 與 Burstiness。
n8n Workflow：Webhook → Set → OpenAI Chat → HTTP Response。
PPT ReStyle：兩種風格輸出並附對話截圖。
GitHub / Streamlit：三個 Demo 連結集中於 README。
對話紀錄：PDF 或 Markdown。"""

    slide_lines = st.text_area(
        "輸入要放入 PPT 的重點（每行一條）",
        height=180,
        value=default_points,
    ).splitlines()

    gen_btn = st.button("📑 產生兩種風格 PPT", use_container_width=True)
    if gen_btn:
        paths = generate_ppt_files(slide_lines)
        st.success("PPT 已生成，檔案位於 ppt_outputs/。")
        for label, path in paths.items():
            st.write(f"- {label}: `{path}`")
            with open(path, "rb") as f:
                st.download_button(
                    label=f"下載 {label}.pptx",
                    data=f.read(),
                    file_name=os.path.basename(path),
                    mime="application/vnd.openxmlformats-officedocument.presentationml.presentation",
                )

    st.markdown(
        """
**使用提示**
- 可將生成的 PPT 直接提交；或作為底稿再以 PowerPoint Designer / DALL·E 微調。
- 若要變更色系，修改 `PALETTES` 中的 RGBColor 即可。
"""
    )
