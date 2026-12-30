import os
import requests
import streamlit as st

API_URL = os.getenv("API_URL", "http://localhost:8000")

DEMO_MESSAGES = {
    "Bank Scam": (
        "URGENT! Your bank account has been suspended due to suspicious activity. "
        "Verify your details immediately at http://bit.ly/verify-acct to avoid permanent lock."
    ),
    "Prize Scam": (
        "Congratulations! You have won a $1000 Walmart Gift Card! "
        "Claim your FREE prize now by replying YES: http://free-prize.win"
    ),
    "Normal (Ham)": "Hey, are we still meeting for lunch at 1 pm today? Let me know.",
}

st.set_page_config(
    page_title="SMS Spam Detector",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="collapsed",
)

st.markdown(
    """
    <style>
        @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

        html, body, [class*="css"] {
            font-family: 'Inter', sans-serif;
        }

        .stApp {
            background:
                radial-gradient(circle at 12% 10%, rgba(56, 189, 248, 0.14), transparent 36%),
                radial-gradient(circle at 88% 18%, rgba(168, 85, 247, 0.14), transparent 38%),
                #090d16;
            color: #e5e7eb;
        }

        .block-container {
            max-width: 1160px;
            padding-top: 2.2rem;
            padding-bottom: 3rem;
        }

        @keyframes fadeSlideUp {
            from { opacity: 0; transform: translateY(10px); }
            to { opacity: 1; transform: translateY(0); }
        }

        .hero-card {
            background: rgba(17, 24, 39, 0.72);
            border: 1px solid rgba(148, 163, 184, 0.18);
            border-radius: 20px;
            padding: 1.8rem 2.1rem;
            backdrop-filter: blur(14px);
            box-shadow: 0 20px 50px rgba(0, 0, 0, 0.35);
            animation: fadeSlideUp 0.45s ease-out both;
            margin-bottom: 1.4rem;
        }

        .hero-badge {
            display: inline-flex;
            align-items: center;
            gap: 0.45rem;
            font-size: 0.85rem;
            font-weight: 600;
            color: #7dd3fc;
            background: rgba(56, 189, 248, 0.12);
            border: 1px solid rgba(56, 189, 248, 0.28);
            padding: 0.3rem 0.75rem;
            border-radius: 999px;
            margin-bottom: 0.75rem;
        }

        .hero-title {
            font-size: 2.35rem;
            font-weight: 800;
            letter-spacing: -0.03em;
            color: #f9fafb;
            margin: 0 0 0.35rem 0;
            line-height: 1.15;
        }

        .hero-sub {
            font-size: 1.05rem;
            color: #9ca3af;
            margin: 0;
        }

        .panel-label {
            font-size: 1rem;
            font-weight: 600;
            color: #f3f4f6;
            margin-bottom: 0.5rem;
        }

        .stTextArea textarea {
            font-size: 1.08rem !important;
            line-height: 1.6 !important;
            border-radius: 16px !important;
            background: rgba(15, 23, 42, 0.85) !important;
            border: 1px solid rgba(148, 163, 184, 0.25) !important;
            color: #f9fafb !important;
            padding: 1rem 1.15rem !important;
            transition: border-color 0.2s ease, box-shadow 0.2s ease;
        }

        .stTextArea textarea:focus {
            border-color: #38bdf8 !important;
            box-shadow: 0 0 0 3px rgba(56, 189, 248, 0.2) !important;
        }

        .stButton > button {
            border-radius: 12px !important;
            font-size: 0.98rem !important;
            font-weight: 600 !important;
            padding: 0.65rem 1.15rem !important;
            border: 1px solid rgba(148, 163, 184, 0.22) !important;
            transition: transform 0.16s ease, box-shadow 0.2s ease, border-color 0.2s ease !important;
        }

        .stButton > button:hover {
            transform: translateY(-2px);
            border-color: rgba(125, 211, 252, 0.55) !important;
            box-shadow: 0 10px 24px rgba(0, 0, 0, 0.28);
        }

        .stButton > button[kind="primary"] {
            background: linear-gradient(135deg, #0ea5e9 0%, #6366f1 100%) !important;
            border: none !important;
            color: #ffffff !important;
            font-size: 1.05rem !important;
            padding: 0.78rem 1.4rem !important;
        }

        .verdict-card {
            border-radius: 20px;
            padding: 1.6rem 1.8rem;
            backdrop-filter: blur(14px);
            animation: fadeSlideUp 0.35s ease-out both;
            border: 1px solid rgba(148, 163, 184, 0.2);
            background: rgba(17, 24, 39, 0.78);
        }

        .verdict-spam {
            border-color: rgba(248, 113, 113, 0.45);
            box-shadow: 0 18px 45px rgba(239, 68, 68, 0.16);
        }

        .verdict-ham {
            border-color: rgba(52, 211, 153, 0.45);
            box-shadow: 0 18px 45px rgba(16, 185, 129, 0.16);
        }

        .verdict-tag {
            font-size: 0.82rem;
            text-transform: uppercase;
            letter-spacing: 0.08em;
            color: #9ca3af;
            font-weight: 700;
        }

        .verdict-title-spam {
            font-size: 2.4rem;
            font-weight: 800;
            color: #f87171;
            margin: 0.2rem 0 0.4rem 0;
        }

        .verdict-title-ham {
            font-size: 2.4rem;
            font-weight: 800;
            color: #34d399;
            margin: 0.2rem 0 0.4rem 0;
        }

        .prob-value {
            font-size: 1.35rem;
            font-weight: 700;
            color: #f9fafb;
        }

        .meter-track {
            width: 100%;
            height: 12px;
            background: rgba(148, 163, 184, 0.18);
            border-radius: 999px;
            overflow: hidden;
            margin-top: 0.65rem;
        }

        .meter-fill {
            height: 100%;
            border-radius: 999px;
            transition: width 0.55s ease;
        }
    </style>
    """,
    unsafe_allow_html=True,
)

st.session_state.setdefault("message_text", "")
st.session_state.setdefault("last_result", None)

st.markdown(
    """
    <div class="hero-card">
        <div class="hero-badge">⚡ FastAPI + TF-IDF Classifier</div>
        <h1 class="hero-title">SMS Spam Detector</h1>
        <p class="hero-sub">Paste any text message or try a preset to estimate whether it is legitimate (<b>HAM</b>) or unsolicited/fraud (<b>SPAM</b>).</p>
    </div>
    """,
    unsafe_allow_html=True,
)

left_col, right_col = st.columns([1.35, 1], gap="large")

with left_col:
    st.markdown('<div class="panel-label">Message Text</div>', unsafe_allow_html=True)

    preset_cols = st.columns(4)
    if preset_cols[0].button("Dataset Sample", use_container_width=True):
        try:
            resp = requests.get(f"{API_URL}/sample", timeout=10)
            resp.raise_for_status()
            data = resp.json()
            st.session_state["message_text"] = data.get("text", "")
            st.rerun()
        except Exception as exc:
            st.error(f"Could not load sample: {exc}")

    if preset_cols[1].button("Bank Scam", use_container_width=True):
        st.session_state["message_text"] = DEMO_MESSAGES["Bank Scam"]
        st.rerun()

    if preset_cols[2].button("Prize Scam", use_container_width=True):
        st.session_state["message_text"] = DEMO_MESSAGES["Prize Scam"]
        st.rerun()

    if preset_cols[3].button("Normal Ham", use_container_width=True):
        st.session_state["message_text"] = DEMO_MESSAGES["Normal (Ham)"]
        st.rerun()

    message_text = st.text_area(
        "Message Text",
        key="message_text",
        height=220,
        placeholder="Type or paste an SMS, alert, or promo message...",
        label_visibility="collapsed",
    )

    action_cols = st.columns([2, 1])
    predict_clicked = action_cols[0].button("Analyze Message", type="primary", use_container_width=True)
    if action_cols[1].button("Clear", use_container_width=True):
        st.session_state["message_text"] = ""
        st.session_state["last_result"] = None
        st.rerun()

    if predict_clicked:
        if not message_text.strip():
            st.warning("Please enter a message first.")
        else:
            with st.spinner("Scoring message..."):
                try:
                    resp = requests.post(
                        f"{API_URL}/predict",
                        json={"text": message_text},
                        timeout=10,
                    )
                    if not resp.ok:
                        st.error(f"API error {resp.status_code}: {resp.text}")
                    else:
                        st.session_state["last_result"] = resp.json()
                except Exception as exc:
                    st.error(f"Request failed: {exc}")

with right_col:
    st.markdown('<div class="panel-label">Prediction Result</div>', unsafe_allow_html=True)
    result = st.session_state.get("last_result")

    if not result:
        st.markdown(
            """
            <div class="verdict-card">
                <div class="verdict-tag">Awaiting Input</div>
                <div style="font-size: 1.25rem; font-weight: 600; color: #f3f4f6; margin-top: 0.4rem;">
                    Run an analysis to see the verdict
                </div>
                <p style="color: #9ca3af; margin-top: 0.5rem; margin-bottom: 0;">
                    Use one of the preset buttons on the left or paste your own message, then click <b>Analyze Message</b>.
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )
    else:
        is_spam = result.get("label") == "spam"
        prob = float(result.get("spam_probability", 0.0))
        pct = max(0.0, min(100.0, prob * 100.0))
        card_cls = "verdict-spam" if is_spam else "verdict-ham"
        title_cls = "verdict-title-spam" if is_spam else "verdict-title-ham"
        bar_bg = "linear-gradient(90deg, #f97316, #ef4444)" if is_spam else "linear-gradient(90deg, #10b981, #38bdf8)"

        st.markdown(
            f"""
            <div class="verdict-card {card_cls}">
                <div class="verdict-tag">Verdict</div>
                <div class="{title_cls}">{"SPAM" if is_spam else "HAM"}</div>
                <div class="prob-value">Spam probability: {pct:.2f}%</div>
                <div class="meter-track">
                    <div class="meter-fill" style="width: {pct:.1f}%; background: {bar_bg};"></div>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        with st.expander("Raw JSON Response", expanded=False):
            st.json(result)