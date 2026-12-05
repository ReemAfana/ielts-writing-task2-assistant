import os
import requests
import streamlit as st

st.set_page_config(
    page_title="IELTS Writing Task 2 Assistant",
    page_icon="✍️",
    layout="wide",
)

st.markdown(
    """
    <style>
    .block-container {
        padding-top: 2rem;
        padding-bottom: 2.5rem;
    }

    .rtl-label {
        direction: rtl;
        text-align: right;
        unicode-bidi: isolate;
        font-size: 1.02rem;
        font-weight: 700;
        color: #0f172a;
        margin-top: 0.5rem;
        margin-bottom: 0.35rem;
        width: 100%;
    }

    .rtl-section-title {
        direction: rtl;
        text-align: right;
        unicode-bidi: isolate;
        font-size: 1.15rem;
        font-weight: 700;
        color: #1e293b;
        margin-top: 0.6rem;
        margin-bottom: 0.65rem;
        width: 100%;
    }

    .rtl-card {
        direction: rtl;
        text-align: right;
        unicode-bidi: isolate;
        font-size: 0.95rem;
        line-height: 1.65;
        background-color: #f8fafc;
        padding: 12px 16px;
        border-radius: 8px;
        border-right: 4px solid #334155;
        margin-bottom: 10px;
        color: #1e293b;
    }

    .rtl-strength {
        direction: rtl;
        text-align: right;
        unicode-bidi: isolate;
        font-size: 0.94rem;
        line-height: 1.55;
        background-color: #f0fdf4;
        padding: 10px 14px;
        border-radius: 8px;
        border-right: 4px solid #15803d;
        margin-bottom: 8px;
        color: #14532d;
    }

    .rtl-issue {
        direction: rtl;
        text-align: right;
        unicode-bidi: isolate;
        font-size: 0.94rem;
        line-height: 1.55;
        background-color: #fef2f2;
        padding: 10px 14px;
        border-radius: 8px;
        border-right: 4px solid #b91c1c;
        margin-bottom: 8px;
        color: #7f1d1d;
    }

    .rtl-tip {
        direction: rtl;
        text-align: right;
        unicode-bidi: isolate;
        font-size: 0.95rem;
        line-height: 1.6;
        background-color: #eff6ff;
        padding: 12px 16px;
        border-radius: 8px;
        border-right: 4px solid #1d4ed8;
        margin-bottom: 12px;
        color: #1e3a8a;
    }

    .err-card {
        direction: rtl;
        text-align: right;
        unicode-bidi: isolate;
        font-size: 0.95rem;
        line-height: 1.65;
        background-color: #f8fafc;
        padding: 12px 16px;
        border-radius: 8px;
        border-right: 4px solid #475569;
        margin-bottom: 10px;
        color: #1e293b;
    }

    .err-diff-line {
        direction: ltr;
        text-align: left;
        unicode-bidi: isolate;
        font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace;
        font-size: 0.95rem;
        margin: 6px 0;
        padding: 6px 10px;
        background-color: #ffffff;
        border: 1px solid #e2e8f0;
        border-radius: 6px;
        display: inline-block;
    }

    .wrong-word {
        color: #dc2626;
        font-weight: 700;
    }

    .arrow-plain {
        color: #475569;
        font-weight: 700;
        margin: 0 6px;
    }

    .right-word {
        color: #16a34a;
        font-weight: 700;
    }

    .metric-box {
        direction: rtl;
        text-align: right;
        background-color: #ffffff;
        border: 1px solid #e2e8f0;
        border-radius: 8px;
        padding: 12px 14px;
        margin-bottom: 8px;
    }

    .metric-label {
        font-size: 0.85rem;
        color: #64748b;
        margin-bottom: 4px;
    }

    .metric-val {
        font-size: 1.35rem;
        font-weight: 700;
        color: #0f172a;
        line-height: 1.35;
    }

    .metric-sub {
        font-size: 0.82rem;
        margin-top: 4px;
        font-weight: 600;
    }

    div.stButton > button {
        font-size: 1.05rem !important;
        font-weight: 700 !important;
        padding-top: 0.6rem !important;
        padding-bottom: 0.6rem !important;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

QUESTION_TYPE_LABELS = {
    "opinion": "رأي (Opinion)",
    "discussion": "مناقشة وجهتي نظر (Discussion)",
    "advantages_disadvantages": "مزايا وعيوب (Advantages & Disadvantages)",
    "problem_solution": "مشكلة وحلول (Problem & Solution)",
    "two_part": "سؤال ثنائي (Two-Part Question)",
}

SUGGESTION_MODE_LABELS = {
    "auto": "اقتراح تلقائي من الموديل",
    "opinion": "رأي (Opinion)",
    "discussion": "مناقشة وجهتي نظر (Discussion)",
    "advantages_disadvantages": "مزايا وعيوب (Advantages & Disadvantages)",
    "problem_solution": "مشكلة وحلول (Problem & Solution)",
    "two_part": "سؤال ثنائي (Two-Part Question)",
}

ERROR_TYPE_LABELS = {
    "spelling": "إملاء (Spelling)",
    "grammar": "قواعد (Grammar)",
    "article": "أدوات التعريف والتنكير (Article)",
    "word_choice": "اختيار المفردات (Word Choice)",
    "punctuation": "علامات الترقيم (Punctuation)",
    "sentence_structure": "بناء الجملة (Sentence Structure)",
}

PARA_STATUS_LABELS = {
    "optimal": "مثالي (4-5 فقرات)",
    "too_few": "أقل من المطلوب (< 4)",
    "too_many": "أكثر من المطلوب (> 5)",
}

with st.sidebar:
    st.header("إعدادات الاتصال")
    api_base_url = st.text_input(
        "رابط الخادم (FastAPI URL)",
        value=os.getenv("API_BASE_URL", "http://127.0.0.1:8000"),
    ).rstrip("/")
    api_key = st.text_input(
        "مفتاح الـ API (X-API-Key)",
        value=os.getenv("API_KEY", ""),
        type="password",
        help="أدخلي نفس قيمة API_KEY الموجودة في ملف .env",
    )

    if st.button("فحص الاتصال بالخادم"):
        try:
            res = requests.get(f"{api_base_url}/health", timeout=5)
            if res.status_code == 200:
                st.success("الخادم متصل ويعمل بنجاح")
            else:
                st.error(f"استجابة غير متوقعة: {res.status_code}")
        except requests.RequestException as exc:
            st.error(f"تعذر الاتصال بالخادم: {exc}")

    st.divider()

st.markdown('<div class="rtl-section-title" style="font-size:1.6rem;">✍️ مساعد الكتابة الأكاديمية - IELTS Writing Task 2 Assistant</div>', unsafe_allow_html=True)
st.markdown('<div class="rtl-card" style="background:transparent;border:none;padding:0 0 8px 0;color:#475569;">أدخل سؤال الاختبار ومقالتك للحصول على تصحيح لغوي وتحليل للبنية والاستجابة للسؤال، أو ولّد سؤالاً تدريبياً جديداً.</div>', unsafe_allow_html=True)


def get_headers() -> dict[str, str]:
    return {"X-API-Key": api_key.strip(), "Content-Type": "application/json"}


# --- قسم اقتراح سؤال تدريبي ---
st.markdown('<div class="rtl-section-title">💡 اقتراح سؤال تدريبي</div>', unsafe_allow_html=True)
s_col1, s_col2, s_col3 = st.columns([2, 2, 1])

with s_col1:
    st.markdown('<div class="rtl-label">نوع السؤال المطلوب</div>', unsafe_allow_html=True)
    selected_mode = st.selectbox(
        "نوع السؤال المطلوب",
        options=list(SUGGESTION_MODE_LABELS.keys()),
        format_func=lambda k: SUGGESTION_MODE_LABELS[k],
        label_visibility="collapsed",
    )

with s_col2:
    st.markdown('<div class="rtl-label">محور أو موضوع مقترح (اختياري)</div>', unsafe_allow_html=True)
    topic_hint_input = st.text_input(
        "محور أو موضوع مقترح",
        placeholder="مثال: الذكاء الاصطناعي، البيئة، التعليم...",
        label_visibility="collapsed",
    )

with s_col3:
    st.markdown('<div class="rtl-label">&nbsp;</div>', unsafe_allow_html=True)
    run_suggest = st.button("توليد سؤال", use_container_width=True)

if "suggested_question" not in st.session_state:
    st.session_state.suggested_question = ""
if "suggested_q_type" not in st.session_state:
    st.session_state.suggested_q_type = ""

if run_suggest:
    if not api_key.strip():
        st.warning("يرجى إدخال X-API-Key في الشريط الجانبي أولاً.")
    else:
        with st.spinner("جاري توليد سؤال تدريبي..."):
            try:
                resp = requests.post(
                    f"{api_base_url}/suggest-question",
                    headers=get_headers(),
                    json={
                        "question_type": selected_mode,
                        "topic_hint": topic_hint_input.strip() or None,
                    },
                    timeout=60,
                )
                if resp.status_code == 200:
                    q_data = resp.json()
                    st.session_state.suggested_question = q_data["question"]
                    st.session_state.suggested_q_type = QUESTION_TYPE_LABELS.get(
                        q_data["question_type"], q_data["question_type"]
                    )
                else:
                    detail = resp.json().get("detail", resp.text)
                    st.error(f"خطأ ({resp.status_code}): {detail}")
            except requests.RequestException as exc:
                st.error(f"فشل الاتصال بالخادم: {exc}")

if st.session_state.suggested_question:
    st.markdown(
        f'<div class="rtl-card"><strong>النوع:</strong> {st.session_state.suggested_q_type}<br>'
        f'<span dir="ltr" style="display:block;text-align:left;margin-top:6px;">{st.session_state.suggested_question}</span></div>',
        unsafe_allow_html=True,
    )
    if st.button("استخدام هذا السؤال في حقل الاختبار"):
        st.session_state["question_box"] = st.session_state.suggested_question
        st.rerun()

st.divider()

# --- حقول الإدخال الرئيسية ---
st.markdown('<div class="rtl-label">📝 نص السؤال</div>', unsafe_allow_html=True)
question_input = st.text_area(
    "نص السؤال",
    height=90,
    key="question_box",
    label_visibility="collapsed",
    placeholder="Example: In many cities around the world, traffic congestion has become a major problem...",
)

st.markdown('<div class="rtl-label">📄 إجابة السؤال</div>', unsafe_allow_html=True)
essay_input = st.text_area(
    "إجابة السؤال",
    height=260,
    label_visibility="collapsed",
    placeholder="اكتب أو الصق مقالتك هنا مع ترك سطر فارغ بين كل فقرة وأخرى...",
)

col_btn1, col_btn2 = st.columns(2)
run_correct = col_btn1.button("🔍 تصحيح القواعد والإملاء", use_container_width=True)
run_analyze = col_btn2.button("📊 تحليل البنية والاستجابة", use_container_width=True)


if run_correct:
    if not api_key.strip():
        st.warning("يرجى إدخال X-API-Key في الشريط الجانبي أولاً.")
    elif not essay_input.strip():
        st.warning("يرجى إدخال نص المقال أولاً.")
    else:
        with st.spinner("جاري فحص القواعد والإملاء..."):
            try:
                resp = requests.post(
                    f"{api_base_url}/correct",
                    headers=get_headers(),
                    json={"essay": essay_input},
                    timeout=120,
                )
                if resp.status_code == 200:
                    data = resp.json()
                    st.markdown('<div class="rtl-section-title">✅ النص المصحح</div>', unsafe_allow_html=True)
                    st.markdown('<div class="rtl-label">يمكنك نسخ النص المعدل من هنا:</div>', unsafe_allow_html=True)
                    st.text_area(
                        "النص المعدل",
                        value=data["corrected_text"],
                        height=220,
                        label_visibility="collapsed",
                    )

                    errors = data.get("errors", [])
                    st.markdown(f'<div class="rtl-section-title">📌 الأخطاء المكتشفة ({len(errors)})</div>', unsafe_allow_html=True)
                    if not errors:
                        st.success("لم يتم العثور على أخطاء لغوية أو إملائية.")
                    else:
                        for idx, err in enumerate(errors, start=1):
                            err_label = ERROR_TYPE_LABELS.get(err["type"], err["type"])
                            st.markdown(
                                f"""
                                <div class="err-card">
                                    <div><strong>#{idx} - {err_label}</strong></div>
                                    <div class="err-diff-line">
                                        <span class="wrong-word">{err['original']}</span>
                                        <span class="arrow-plain">-&gt;</span>
                                        <span class="right-word">{err['correction']}</span>
                                    </div>
                                    <div>{err['explanation']}</div>
                                </div>
                                """,
                                unsafe_allow_html=True,
                            )
                else:
                    detail = resp.json().get("detail", resp.text)
                    st.error(f"خطأ ({resp.status_code}): {detail}")
            except requests.RequestException as exc:
                st.error(f"فشل الاتصال بالخادم: {exc}")


if run_analyze:
    if not api_key.strip():
        st.warning("يرجى إدخال X-API-Key في الشريط الجانبي أولاً.")
    elif not question_input.strip() or not essay_input.strip():
        st.warning("يرجى إدخال كل من سؤال الاختبار ونص المقال لتحليل البنية والاستجابة.")
    else:
        with st.spinner("جاري تحليل البنية والاستجابة للسؤال..."):
            try:
                resp = requests.post(
                    f"{api_base_url}/analyze",
                    headers=get_headers(),
                    json={"question": question_input, "essay": essay_input},
                    timeout=120,
                )
                if resp.status_code == 200:
                    data = resp.json()
                    metrics = data["metrics"]

                    st.markdown('<div class="rtl-section-title">📏 المقاييس الرقمية للمقال</div>', unsafe_allow_html=True)
                    m1, m2, m3, m4 = st.columns(4)

                    word_status_color = "#15803d" if metrics["meets_250_words"] else "#b91c1c"
                    word_status_text = "مستوفٍ (250+)" if metrics["meets_250_words"] else "أقل من 250"
                    para_status_text = PARA_STATUS_LABELS.get(
                        metrics["paragraph_count_status"],
                        metrics["paragraph_count_status"],
                    )
                    q_type_text = QUESTION_TYPE_LABELS.get(data["question_type"], data["question_type"])

                    with m1:
                        st.markdown(
                            f"""
                            <div class="metric-box">
                                <div class="metric-label">عدد الكلمات</div>
                                <div class="metric-val">{metrics["word_count"]}</div>
                                <div class="metric-sub" style="color:{word_status_color};">{word_status_text}</div>
                            </div>
                            """,
                            unsafe_allow_html=True,
                        )
                    with m2:
                        st.markdown(
                            f"""
                            <div class="metric-box">
                                <div class="metric-label">عدد الفقرات</div>
                                <div class="metric-val">{metrics["paragraph_count"]}</div>
                                <div class="metric-sub" style="color:#475569;">{para_status_text}</div>
                            </div>
                            """,
                            unsafe_allow_html=True,
                        )
                    with m3:
                        st.markdown(
                            f"""
                            <div class="metric-box">
                                <div class="metric-label">أدوات الربط</div>
                                <div class="metric-val">{metrics["linking_words_count"]}</div>
                                <div class="metric-sub" style="color:#475569;">عبارات ربط</div>
                            </div>
                            """,
                            unsafe_allow_html=True,
                        )
                    with m4:
                        st.markdown(
                            f"""
                            <div class="metric-box">
                                <div class="metric-label">نوع السؤال</div>
                                <div class="metric-val" style="font-size:1.05rem;">{q_type_text}</div>
                                <div class="metric-sub" style="color:#475569;">تصنيف السؤال</div>
                            </div>
                            """,
                            unsafe_allow_html=True,
                        )

                    if metrics.get("word_count_warning"):
                        st.markdown(
                            f'<div class="rtl-issue">{metrics["word_count_warning"]}</div>',
                            unsafe_allow_html=True,
                        )

                    st.divider()
                    c1, c2 = st.columns(2)
                    with c2:
                        st.markdown('<div class="rtl-section-title">🎯 الاستجابة للسؤال (Task Response)</div>', unsafe_allow_html=True)
                        st.markdown(
                            f'<div class="rtl-card">{data["task_response"]}</div>',
                            unsafe_allow_html=True,
                        )
                    with c1:
                        st.markdown('<div class="rtl-section-title">🔗 الترابط والتماسك (Coherence & Cohesion)</div>', unsafe_allow_html=True)
                        st.markdown(
                            f'<div class="rtl-card">{data["coherence_and_cohesion"]}</div>',
                            unsafe_allow_html=True,
                        )

                    s_col, i_col = st.columns(2)
                    with s_col:
                        st.markdown('<div class="rtl-section-title">💪 نقاط القوة</div>', unsafe_allow_html=True)
                        strengths = data.get("strengths", [])
                        if not strengths:
                            st.markdown('<div class="rtl-card">لم تُسجل نقاط قوة بارزة في هذه المحاولة.</div>', unsafe_allow_html=True)
                        else:
                            for s in strengths:
                                st.markdown(
                                    f'<div class="rtl-strength">{s}</div>',
                                    unsafe_allow_html=True,
                                )

                    with i_col:
                        st.markdown('<div class="rtl-section-title">⚠️ نقاط تحتاج تحسين</div>', unsafe_allow_html=True)
                        issues = data.get("issues", [])
                        if not issues:
                            st.markdown('<div class="rtl-strength">لا توجد ملاحظات جوهرية.</div>', unsafe_allow_html=True)
                        else:
                            for iss in issues:
                                st.markdown(
                                    f'<div class="rtl-issue">{iss}</div>',
                                    unsafe_allow_html=True,
                                )

                    st.markdown('<div class="rtl-section-title">💡 أهم نصيحة للتحسين</div>', unsafe_allow_html=True)
                    st.markdown(
                        f'<div class="rtl-tip">{data["top_improvement_tip"]}</div>',
                        unsafe_allow_html=True,
                    )

                else:
                    detail = resp.json().get("detail", resp.text)
                    st.error(f"خطأ ({resp.status_code}): {detail}")
            except requests.RequestException as exc:
                st.error(f"فشل الاتصال بالخادم: {exc}")