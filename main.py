import html
import streamlit as st
import pandas as pd

from database import (
    init_db,
    get_equipment,
    get_reservations
)

from ai_assistant import get_ai_response


# ============================================================
# PAGE CONFIGURATION
# ============================================================

st.set_page_config(
    page_title="EquipAI | Smart Equipment Booking",
    page_icon="📦",
    layout="wide",
    initial_sidebar_state="expanded"
)


# ============================================================
# SESSION STATE
# ============================================================

if "messages" not in st.session_state:
    st.session_state.messages = []

if "refresh_count" not in st.session_state:
    st.session_state.refresh_count = 0

if "theme" not in st.session_state:
    st.session_state.theme = "Dark"

if "page" not in st.session_state:
    st.session_state.page = "AI Assistant"


# ============================================================
# THEME COLORS
# ============================================================

DARK = {
    "background": "#050714",
    "bg_glow_1": "rgba(99, 70, 255, 0.28)",
    "bg_glow_2": "rgba(37, 99, 235, 0.20)",
    "sidebar": "rgba(14, 18, 44, 0.78)",
    "surface": "rgba(22, 27, 66, 0.55)",
    "surface2": "rgba(40, 46, 104, 0.45)",
    "border": "rgba(139, 125, 255, 0.22)",
    "border_strong": "rgba(139, 125, 255, 0.55)",
    "text": "#F1F4FF",
    "muted": "#9CA6D0",
    "primary": "#8B5CF6",
    "secondary": "#4F7CFF",
    "success": "#34D399",
    "danger": "#FB7185",
    "user_bubble": "linear-gradient(135deg, #7C4DFF, #5B5BFF)",
    "user_text": "#FFFFFF",
    "shadow": "rgba(92, 70, 255, 0.22)",
    "blur": "18px"
}

LIGHT = {
    "background": "#EEF0FB",
    "bg_glow_1": "rgba(139, 92, 246, 0.20)",
    "bg_glow_2": "rgba(59, 130, 246, 0.16)",
    "sidebar": "rgba(255, 255, 255, 0.80)",
    "surface": "rgba(255, 255, 255, 0.72)",
    "surface2": "rgba(237, 232, 255, 0.85)",
    "border": "rgba(117, 85, 220, 0.18)",
    "border_strong": "rgba(117, 85, 220, 0.50)",
    "text": "#17172E",
    "muted": "#6B6F8F",
    "primary": "#7547E8",
    "secondary": "#4F6BF0",
    "success": "#059669",
    "danger": "#E54867",
    "user_bubble": "linear-gradient(135deg, #7C4DFF, #5B6BFF)",
    "user_text": "#FFFFFF",
    "shadow": "rgba(104, 75, 200, 0.14)",
    "blur": "14px"
}

C = DARK if st.session_state.theme == "Dark" else LIGHT


# ============================================================
# CUSTOM CSS
# ============================================================

st.markdown(
    f"""
<style>

@import url(
'https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap'
);

:root {{
    --bg: {C["background"]};
    --glow1: {C["bg_glow_1"]};
    --glow2: {C["bg_glow_2"]};
    --sidebar: {C["sidebar"]};
    --surface: {C["surface"]};
    --surface2: {C["surface2"]};
    --border: {C["border"]};
    --border-strong: {C["border_strong"]};
    --text: {C["text"]};
    --muted: {C["muted"]};
    --primary: {C["primary"]};
    --secondary: {C["secondary"]};
    --success: {C["success"]};
    --danger: {C["danger"]};
    --user-bubble: {C["user_bubble"]};
    --user-text: {C["user_text"]};
    --shadow: {C["shadow"]};
    --blur: {C["blur"]};
    --grad: linear-gradient(135deg, #7C4DFF 0%, #4F7CFF 100%);
}}

html, body, [class*="css"] {{
    font-family: 'Inter', sans-serif;
}}

.stApp {{
    background:
        radial-gradient(900px 500px at 15% 0%, var(--glow1), transparent 60%),
        radial-gradient(800px 500px at 95% 90%, var(--glow2), transparent 60%),
        var(--bg);
    color: var(--text);
}}

[data-testid="stHeader"] {{
    background: transparent;
}}

/* ---------- SIDEBAR ---------- */

[data-testid="stSidebar"] {{
    background: var(--sidebar);
    backdrop-filter: blur(var(--blur));
    -webkit-backdrop-filter: blur(var(--blur));
    border-right: 1px solid var(--border);
}}

[data-testid="stSidebar"] > div:first-child {{
    background: transparent;
}}

.block-container {{
    padding-top: 2rem;
    padding-bottom: 6rem;
    max-width: 1450px;
}}

h1, h2, h3, h4, p, label, span {{
    color: var(--text);
}}

p {{
    line-height: 1.65;
}}

small, .stCaption, [data-testid="stCaptionContainer"] {{
    color: var(--muted) !important;
}}

/* BRAND (profile-style card like the reference) */

.brand {{
    display: flex;
    flex-direction: column;
    align-items: center;
    text-align: center;
    gap: 6px;
    padding: 8px 4px 22px 4px;
}}

.brand-icon {{
    width: 78px;
    height: 78px;
    border-radius: 24px;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 38px;
    background: var(--grad);
    box-shadow: 0 0 34px rgba(117, 81, 245, .55),
                inset 0 0 0 1px rgba(255,255,255,.25);
    margin-bottom: 6px;
}}

.brand-name {{
    font-size: 21px;
    font-weight: 800;
    color: var(--text);
    display: flex;
    align-items: center;
    gap: 8px;
}}

.brand-pill {{
    font-size: 10px;
    font-weight: 700;
    padding: 2px 8px;
    border-radius: 7px;
    color: #fff;
    background: var(--grad);
}}

.brand-caption {{
    font-size: 12px;
    color: var(--muted);
}}

/* SIDEBAR NAVIGATION */

[data-testid="stSidebar"] [role="radiogroup"] {{
    gap: 6px;
}}

[data-testid="stSidebar"] [role="radiogroup"] label {{
    width: 100%;
    padding: 11px 14px;
    border-radius: 13px;
    border: 1px solid transparent;
    cursor: pointer;
    transition: all .2s;
}}

[data-testid="stSidebar"] [role="radiogroup"] label > div:first-child {{
    display: none;
}}

[data-testid="stSidebar"] [role="radiogroup"] label p {{
    font-size: 14px;
    font-weight: 600;
    color: var(--muted);
}}

[data-testid="stSidebar"] [role="radiogroup"] label:hover {{
    background: var(--surface2);
}}

[data-testid="stSidebar"] [role="radiogroup"] label:has(input:checked) {{
    background: var(--grad);
    box-shadow: 0 6px 22px rgba(110, 80, 255, .45),
                inset 0 0 0 1px rgba(255,255,255,.25);
}}

[data-testid="stSidebar"] [role="radiogroup"] label:has(input:checked) p {{
    color: #FFFFFF;
}}

/* PAGE HEADERS */

.page-heading {{
    font-size: 30px;
    font-weight: 800;
    letter-spacing: -1px;
    color: var(--text);
    margin-bottom: 5px;
}}

.page-description {{
    font-size: 14px;
    color: var(--muted);
    margin-bottom: 25px;
}}

.eyebrow {{
    color: var(--primary);
    font-size: 11px;
    letter-spacing: 2px;
    font-weight: 800;
    text-transform: uppercase;
    margin-bottom: 8px;
}}

/* GLASS CARDS (shared) */

.metric-card,
.panel,
.equipment-card,
.stat-card,
.sidebar-footer,
.chat-header,
.greeting-bubble {{
    background: var(--surface);
    border: 1px solid var(--border);
    backdrop-filter: blur(var(--blur));
    -webkit-backdrop-filter: blur(var(--blur));
    box-shadow: 0 10px 34px var(--shadow),
                inset 0 1px 0 rgba(255,255,255,.06);
}}

/* METRIC CARDS */

.metric-card {{
    border-radius: 20px;
    padding: 21px;
    min-height: 145px;
    transition: transform .2s, border-color .2s;
}}

.metric-card:hover {{
    transform: translateY(-3px);
    border-color: var(--border-strong);
}}

.metric-icon {{
    font-size: 23px;
    margin-bottom: 14px;
}}

.metric-label {{
    color: var(--muted);
    font-size: 12px;
    font-weight: 600;
}}

.metric-value {{
    font-size: 29px;
    font-weight: 800;
    margin-top: 5px;
    color: var(--text);
}}

/* GENERAL PANELS */

.panel {{
    border-radius: 20px;
    padding: 22px;
    margin-bottom: 18px;
}}

.panel-title {{
    font-size: 17px;
    font-weight: 700;
    margin-bottom: 5px;
    color: var(--text);
}}

.panel-subtitle {{
    font-size: 12px;
    color: var(--muted);
    margin-bottom: 4px;
}}

/* EQUIPMENT CARDS */

.equipment-card {{
    border-radius: 20px;
    padding: 20px;
    min-height: 205px;
    margin-bottom: 14px;
    transition: all .2s;
}}

.equipment-card:hover {{
    border-color: var(--border-strong);
    transform: translateY(-3px);
}}

.equipment-icon {{
    font-size: 29px;
    margin-bottom: 13px;
}}

.equipment-name {{
    font-size: 16px;
    font-weight: 700;
    color: var(--text);
    margin-bottom: 7px;
    overflow-wrap: anywhere;
}}

.equipment-category {{
    font-size: 12px;
    color: var(--muted);
}}

.status {{
    display: inline-block;
    border-radius: 30px;
    padding: 5px 11px;
    font-size: 10px;
    font-weight: 700;
    margin-top: 13px;
}}

.status-active {{
    background: rgba(16, 185, 129, .15);
    color: var(--success);
}}

.status-cancelled {{
    background: rgba(244, 63, 94, .15);
    color: var(--danger);
}}

/* CHAT HEADER */

.chat-header {{
    border-radius: 20px;
    padding: 18px 22px;
    margin-bottom: 18px;
}}

.chat-title {{
    font-size: 26px;
    font-weight: 800;
    letter-spacing: -.5px;
    color: var(--text);
}}

.chat-subtitle {{
    font-size: 13px;
    color: var(--muted);
    margin-top: 3px;
}}

.chat-subtitle b {{
    color: var(--primary);
}}

.greeting-bubble {{
    display: inline-block;
    border-radius: 18px 18px 18px 6px;
    padding: 14px 20px;
    margin-bottom: 18px;
    max-width: 460px;
}}

.greeting-title {{
    font-size: 18px;
    font-weight: 700;
    color: var(--text);
}}

.greeting-text {{
    font-size: 13px;
    color: var(--muted);
    margin-top: 3px;
}}

.online-indicator {{
    display: inline-flex;
    align-items: center;
    gap: 7px;
    color: var(--success);
    font-size: 12px;
    font-weight: 700;
    padding: 7px 14px;
    background: rgba(16, 185, 129, .12);
    border: 1px solid rgba(16, 185, 129, .35);
    border-radius: 20px;
}}

.online-indicator::before {{
    content: "";
    width: 8px;
    height: 8px;
    border-radius: 50%;
    background: var(--success);
    box-shadow: 0 0 8px var(--success);
}}

/* STAT CARDS (right column) */

.stat-card {{
    border-radius: 20px;
    padding: 18px 20px;
    margin-bottom: 16px;
    min-height: 128px;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
}}

.stat-label {{
    font-size: 13px;
    font-weight: 600;
    color: var(--muted);
}}

.stat-row {{
    display: flex;
    align-items: center;
    gap: 14px;
}}

.stat-value {{
    font-size: 28px;
    font-weight: 800;
    color: var(--text);
    line-height: 1.1;
}}

.stat-note {{
    font-size: 11px;
    color: var(--muted);
    margin-top: 3px;
}}

.ring {{
    width: 62px;
    height: 62px;
    border-radius: 50%;
    flex-shrink: 0;
    position: relative;
    background: conic-gradient(var(--primary) var(--pct), var(--border) 0);
}}

.ring::after {{
    content: "";
    position: absolute;
    inset: 7px;
    border-radius: 50%;
    background: var(--bg);
}}

.gauge {{
    width: 150px;
    height: 75px;
    overflow: hidden;
    position: relative;
    margin: 6px auto 0 auto;
}}

.gauge::before {{
    content: "";
    position: absolute;
    left: 0;
    top: 0;
    width: 150px;
    height: 150px;
    border-radius: 50%;
    background: conic-gradient(
        from 270deg,
        var(--secondary) 0,
        var(--primary) var(--half),
        var(--border) var(--half),
        var(--border) 50%,
        transparent 50%
    );
}}

.gauge::after {{
    content: "";
    position: absolute;
    left: 14px;
    top: 14px;
    width: 122px;
    height: 122px;
    border-radius: 50%;
    background: var(--bg);
}}

.gauge-value {{
    position: absolute;
    bottom: 0;
    left: 0;
    right: 0;
    text-align: center;
    font-size: 24px;
    font-weight: 800;
    color: var(--text);
    z-index: 2;
    line-height: 1;
}}

/* CHAT MESSAGES */

[data-testid="stChatMessage"] {{
    background: var(--surface);
    border: 1px solid var(--border);
    backdrop-filter: blur(var(--blur));
    -webkit-backdrop-filter: blur(var(--blur));
    border-radius: 18px 18px 18px 6px;
    padding: 14px 18px;
    margin-bottom: 14px;
    max-width: 82%;
    box-shadow: 0 8px 26px var(--shadow);
}}

/* user messages: right aligned, purple gradient bubble */
[data-testid="stChatMessage"]:has([data-testid="stChatMessageAvatarUser"]),
[data-testid="stChatMessage"]:has([data-testid="chatAvatarIcon-user"]) {{
    flex-direction: row-reverse;
    margin-left: auto;
    background: var(--user-bubble);
    border: 1px solid rgba(255,255,255,.2);
    border-radius: 18px 18px 6px 18px;
    box-shadow: 0 8px 26px rgba(110, 80, 255, .4);
}}

[data-testid="stChatMessage"]:has([data-testid="stChatMessageAvatarUser"]) *,
[data-testid="stChatMessage"]:has([data-testid="chatAvatarIcon-user"]) * {{
    color: var(--user-text);
}}

/* CHAT INPUT */

[data-testid="stBottom"],
[data-testid="stBottom"] > div {{
    background: transparent !important;
}}

[data-testid="stChatInput"] {{
    border: 1px solid var(--border-strong);
    border-radius: 18px;
    background: var(--surface);
    backdrop-filter: blur(var(--blur));
    -webkit-backdrop-filter: blur(var(--blur));
    box-shadow: 0 0 24px var(--shadow);
}}

[data-testid="stChatInput"] > div {{
    background: transparent;
}}

[data-testid="stChatInput"] textarea {{
    color: var(--text);
    background: transparent;
}}

[data-testid="stChatInput"] textarea::placeholder {{
    color: var(--muted);
}}

[data-testid="stChatInput"] button {{
    background: var(--grad);
    border-radius: 12px;
    color: #fff;
}}

[data-testid="stChatInput"] button svg {{
    fill: #fff;
}}

/* BUTTONS */

.stButton > button {{
    border-radius: 13px;
    border: 1px solid var(--border);
    background: var(--surface);
    backdrop-filter: blur(var(--blur));
    color: var(--text);
    font-weight: 600;
    min-height: 42px;
    transition: all .2s;
}}

.stButton > button:hover {{
    border-color: var(--border-strong);
    color: #fff;
    background: var(--grad);
    box-shadow: 0 6px 20px var(--shadow);
}}

.stButton > button:hover p {{
    color: #fff;
}}

/* INPUTS */

.stTextInput input,
.stSelectbox div[data-baseweb="select"],
.stDateInput input {{
    border-radius: 12px;
}}

.stTextInput input,
.stSelectbox div[data-baseweb="select"] > div {{
    background: var(--surface);
    color: var(--text);
}}

div[data-testid="stDataFrame"] {{
    border: 1px solid var(--border);
    border-radius: 14px;
    overflow: hidden;
}}

[data-testid="stMetric"] {{
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: 16px;
    padding: 14px 18px;
}}

[data-testid="stExpander"] {{
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: 14px;
}}

/* DIVIDERS */

hr {{
    border-color: var(--border);
}}

/* SIDEBAR FOOTER (upgrade-card style) */

.sidebar-footer {{
    border-radius: 16px;
    padding: 16px;
    margin-top: 22px;
    background: linear-gradient(
        135deg,
        rgba(124, 77, 255, .30),
        rgba(79, 124, 255, .18)
    );
}}

.footer-title {{
    font-size: 13px;
    font-weight: 700;
    color: var(--text);
}}

.footer-text {{
    font-size: 11px;
    color: var(--muted);
    margin-top: 5px;
}}

/* REMOVE DEFAULT STREAMLIT FOOTER */

footer {{
    visibility: hidden;
}}

</style>
""",
    unsafe_allow_html=True
)


# ============================================================
# HELPER FUNCTIONS
# ============================================================

def safe_text(value):
    """Safely convert database values into display text."""
    if value is None:
        return "Not specified"

    return html.escape(str(value))


def render_metric(icon, label, value):
    st.markdown(
        f"""
        <div class="metric-card">
            <div class="metric-icon">{icon}</div>
            <div class="metric-label">{safe_text(label)}</div>
            <div class="metric-value">{safe_text(value)}</div>
        </div>
        """,
        unsafe_allow_html=True
    )


def render_header(eyebrow, title, description):
    st.markdown(
        f"""
        <div class="eyebrow">{safe_text(eyebrow)}</div>
        <div class="page-heading">{safe_text(title)}</div>
        <div class="page-description">{safe_text(description)}</div>
        """,
        unsafe_allow_html=True
    )


def render_ring_stat(label, value, note, percent):
    st.markdown(
        f"""
        <div class="stat-card">
            <div class="stat-label">{safe_text(label)}</div>
            <div class="stat-row">
                <div class="ring" style="--pct:{percent}%;"></div>
                <div>
                    <div class="stat-value">{safe_text(value)}</div>
                    <div class="stat-note">{safe_text(note)}</div>
                </div>
            </div>
        </div>
        """,
        unsafe_allow_html=True
    )


def render_plain_stat(label, value, note):
    st.markdown(
        f"""
        <div class="stat-card">
            <div class="stat-label">{safe_text(label)}</div>
            <div>
                <div class="stat-value">{safe_text(value)}</div>
                <div class="stat-note">{safe_text(note)}</div>
            </div>
        </div>
        """,
        unsafe_allow_html=True
    )


def render_gauge_stat(label, percent, note):
    half = percent / 2
    st.markdown(
        f"""
        <div class="stat-card">
            <div class="stat-label">{safe_text(label)}</div>
            <div class="gauge" style="--half:{half}%;">
                <div class="gauge-value">{percent}%</div>
            </div>
            <div class="stat-note" style="text-align:center;">
                {safe_text(note)}
            </div>
        </div>
        """,
        unsafe_allow_html=True
    )


def get_equipment_name(item):
    return (
        item.get("name")
        or item.get("equipment_name")
        or item.get("model")
        or "Unnamed Equipment"
    )


def get_equipment_category(item):
    return (
        item.get("category")
        or item.get("equipment_category")
        or "General"
    )


def get_equipment_icon(category):
    category = str(category).lower()

    if "laptop" in category or "computer" in category:
        return "💻"

    if "camera" in category:
        return "📷"

    if "projector" in category:
        return "📽️"

    if "audio" in category or "sound" in category:
        return "🎧"

    if "monitor" in category or "display" in category:
        return "🖥️"

    if "printer" in category:
        return "🖨️"

    return "📦"


# ============================================================
# DATABASE INITIALIZATION
# ============================================================

@st.cache_resource
def initialize_database():
    return init_db()


try:
    initialize_database()

except Exception as error:
    st.error(f"Database connection failed: {error}")
    st.stop()


# ============================================================
# SIDEBAR
# ============================================================

with st.sidebar:

    st.markdown(
        """
        <div class="brand">
            <div class="brand-icon">🤖</div>
            <div class="brand-name">
                EquipAI <span class="brand-pill">AI</span>
            </div>
            <div class="brand-caption">
                Smart. Fast. Always here.
            </div>
        </div>
        """,
        unsafe_allow_html=True
    )

    pages = {
        "AI Assistant": "💬",
        "Dashboard": "📊",
        "Equipment Inventory": "🖥️",
        "Reservations": "📋"
    }

    selected_page = st.radio(
        "Navigation",
        list(pages.keys()),
        format_func=lambda x: f"{pages[x]}  {x}",
        label_visibility="collapsed",
        key="navigation"
    )

    st.session_state.page = selected_page

    st.divider()

    st.markdown(
        '<div class="eyebrow">PREFERENCES</div>',
        unsafe_allow_html=True
    )

    selected_theme = st.selectbox(
        "Appearance",
        ["Dark", "Light"],
        index=0 if st.session_state.theme == "Dark" else 1,
        key="theme_selector"
    )

    if selected_theme != st.session_state.theme:
        st.session_state.theme = selected_theme
        st.rerun()

    st.divider()

    st.markdown(
        '<div class="eyebrow">QUICK ACTIONS</div>',
        unsafe_allow_html=True
    )

    if st.button(
        "＋  New Conversation",
        use_container_width=True
    ):
        st.session_state.messages = []
        st.session_state.pop("pending_booking", None)
        st.rerun()

    if st.button(
        "↻  Refresh Data",
        use_container_width=True
    ):
        st.session_state.refresh_count += 1
        st.rerun()

    st.markdown(
        """
        <div class="sidebar-footer">
            <div class="footer-title">
                ✨ EquipAI Assistant
            </div>
            <div class="footer-text">
                Intelligent booking powered by Groq AI
                and PostgreSQL.
            </div>
            <div class="footer-text">
                ● System interface
            </div>
        </div>
        """,
        unsafe_allow_html=True
    )


# ============================================================
# LOAD DATABASE RECORDS
# ============================================================

try:
    equipment = get_equipment()
    reservations = get_reservations()

except Exception as error:
    st.error(f"Unable to load database records: {error}")
    st.stop()


active_reservations = [
    item for item in reservations
    if item.get("status") == "confirmed"
]

cancelled_reservations = [
    item for item in reservations
    if item.get("status") == "cancelled"
]


# ============================================================
# PAGE 1: AI ASSISTANT
# ============================================================

if st.session_state.page == "AI Assistant":

    chat_left, chat_right = st.columns([3.2, 1])

    # Chat input lives at page level (pinned to the bottom)
    user_input = st.chat_input(
        "Type your message... Ask about equipment or reservations"
    )

    # Handle suggested prompt
    if st.session_state.get("pending_prompt"):
        user_input = st.session_state.pop("pending_prompt")

    # ---------------- RIGHT: STAT CARDS ----------------

    with chat_right:

        total_res = len(reservations)
        confirmed_pct = (
            round(len(active_reservations) / total_res * 100)
            if total_res else 0
        )

        render_ring_stat(
            "Equipment Items",
            len(equipment),
            "Registered in inventory",
            100 if equipment else 0
        )

        render_plain_stat(
            "Total Reservations",
            total_res,
            f"{len(active_reservations)} confirmed · "
            f"{len(cancelled_reservations)} cancelled"
        )

        render_gauge_stat(
            "Confirmed Rate",
            confirmed_pct,
            "Of all reservations"
        )

    # ---------------- LEFT: CHAT ----------------

    with chat_left:

        st.markdown(
            """
            <div class="chat-header">
                <div style="display:flex;justify-content:space-between;
                            align-items:center;">
                    <div>
                        <div class="chat-title">Chatbot</div>
                        <div class="chat-subtitle">
                            AI-Powered Assistant <b>✦</b>
                        </div>
                    </div>
                    <span class="online-indicator">Online</span>
                </div>
            </div>
            """,
            unsafe_allow_html=True
        )

        # Greeting + suggested prompts

        if not st.session_state.messages:

            st.markdown(
                """
                <div class="greeting-bubble">
                    <div class="greeting-title">
                        👋 Hello! Welcome to EquipAI
                    </div>
                    <div class="greeting-text">
                        How can I help you with equipment
                        reservations today?
                    </div>
                </div>
                """,
                unsafe_allow_html=True
            )

            prompt_columns = st.columns(3)

            suggestions = [
                "Show me all available equipment",
                "Check laptop availability",
                "Show my reservations"
            ]

            for index, prompt in enumerate(suggestions):

                with prompt_columns[index]:

                    if st.button(
                        prompt,
                        use_container_width=True,
                        key=f"suggestion_{index}"
                    ):
                        st.session_state.pending_prompt = prompt
                        st.rerun()

        # Display conversation history

        for message in st.session_state.messages:

            with st.chat_message(message["role"]):

                st.markdown(message["content"])

        # Display pending booking indicator

        if st.session_state.get("pending_booking"):

            st.warning(
                "A booking is awaiting your confirmation. "
                "Type CONFIRM to create it or CANCEL to discard it."
            )

        # Handle new user input

        if user_input:

            with st.chat_message("user"):
                st.markdown(user_input)

            previous_history = st.session_state.messages.copy()

            st.session_state.messages.append({
                "role": "user",
                "content": user_input
            })

            with st.chat_message("assistant"):

                with st.spinner("EquipAI is thinking..."):

                    try:

                        response = get_ai_response(
                            user_message=user_input,
                            conversation_history=previous_history
                        )

                        st.markdown(response)

                    except Exception as error:

                        response = (
                            "Sorry, something went wrong while "
                            f"processing your request: {error}"
                        )

                        st.error(response)

            st.session_state.messages.append({
                "role": "assistant",
                "content": response
            })

            st.rerun()


# ============================================================
# PAGE 2: DASHBOARD
# ============================================================

elif st.session_state.page == "Dashboard":

    render_header(
        "OVERVIEW",
        "Dashboard",
        "Monitor equipment inventory and reservation activity."
    )

    # Metric cards

    metric_columns = st.columns(4)

    metrics = [
        ("📦", "Total Equipment", len(equipment)),
        ("📋", "Total Reservations", len(reservations)),
        ("🟢", "Active Bookings", len(active_reservations)),
        ("🔴", "Cancelled Bookings", len(cancelled_reservations))
    ]

    for column, metric in zip(metric_columns, metrics):

        with column:
            render_metric(*metric)

    st.write("")

    # Dashboard sections

    left_column, right_column = st.columns([1.5, 1])

    with left_column:

        st.markdown(
            """
            <div class="panel">
                <div class="panel-title">
                    📋 Recent Reservations
                </div>
                <div class="panel-subtitle">
                    Latest booking activity from PostgreSQL
                </div>
            </div>
            """,
            unsafe_allow_html=True
        )

        if reservations:

            recent_df = pd.DataFrame(reservations[:8])

            st.dataframe(
                recent_df,
                use_container_width=True,
                hide_index=True
            )

        else:
            st.info("No reservations have been created yet.")

    with right_column:

        st.markdown(
            """
            <div class="panel">
                <div class="panel-title">
                    📊 Equipment Categories
                </div>
                <div class="panel-subtitle">
                    Inventory distribution
                </div>
            </div>
            """,
            unsafe_allow_html=True
        )

        if equipment:

            category_counts = (
                pd.DataFrame(equipment)["category"]
                .value_counts()
            ) if "category" in pd.DataFrame(equipment).columns else pd.Series(dtype=int)

            if not category_counts.empty:

                st.bar_chart(
                    category_counts,
                    color=C["primary"]
                )

            else:
                st.info("Category information is unavailable.")

        else:
            st.info("No equipment data available.")

    st.write("")

    # Activity summary

    st.markdown(
        """
        <div class="panel">
            <div class="panel-title">
                ✨ System Summary
            </div>
            <div class="panel-subtitle">
                Current equipment management status
            </div>
        </div>
        """,
        unsafe_allow_html=True
    )

    summary_left, summary_right = st.columns(2)

    with summary_left:
        st.metric(
            "Confirmed Reservations",
            len(active_reservations)
        )

    with summary_right:
        st.metric(
            "Available Inventory Records",
            len(equipment)
        )


# ============================================================
# PAGE 3: EQUIPMENT INVENTORY
# ============================================================

elif st.session_state.page == "Equipment Inventory":

    render_header(
        "ASSET MANAGEMENT",
        "Equipment Inventory",
        "Explore equipment registered in your booking database."
    )

    if equipment:

        equipment_df = pd.DataFrame(equipment)

        search = st.text_input(
            "🔍 Search equipment",
            placeholder="Search by equipment name or category..."
        )

        filtered_equipment = equipment

        if search:

            search_lower = search.lower()

            filtered_equipment = [
                item for item in equipment
                if search_lower in str(item).lower()
            ]

        st.caption(
            f"Showing {len(filtered_equipment)} of {len(equipment)} equipment items."
        )

        # Render equipment cards

        for start in range(0, len(filtered_equipment), 3):

            columns = st.columns(3)

            for column, item in zip(
                columns,
                filtered_equipment[start:start + 3]
            ):

                name = get_equipment_name(item)
                category = get_equipment_category(item)
                icon = get_equipment_icon(category)

                status = item.get("status", "Active")

                with column:

                    st.markdown(
                        f"""
                        <div class="equipment-card">
                            <div class="equipment-icon">
                                {icon}
                            </div>
                            <div class="equipment-name">
                                {safe_text(name)}
                            </div>
                            <div class="equipment-category">
                                {safe_text(category)}
                            </div>
                            <div class="status status-active">
                                ● {safe_text(status)}
                            </div>
                        </div>
                        """,
                        unsafe_allow_html=True
                    )

        with st.expander("View complete inventory data"):

            st.dataframe(
                equipment_df,
                use_container_width=True,
                hide_index=True
            )

    else:

        st.info("No equipment has been registered yet.")


# ============================================================
# PAGE 4: RESERVATION MANAGEMENT
# ============================================================

elif st.session_state.page == "Reservations":

    render_header(
        "BOOKING MANAGEMENT",
        "Reservations",
        "Track, review and manage equipment booking records."
    )

    # Reservation metrics

    col1, col2, col3 = st.columns(3)

    with col1:
        render_metric(
            "📋",
            "Total Reservations",
            len(reservations)
        )

    with col2:
        render_metric(
            "🟢",
            "Confirmed",
            len(active_reservations)
        )

    with col3:
        render_metric(
            "🔴",
            "Cancelled",
            len(cancelled_reservations)
        )

    st.write("")

    st.markdown(
        """
        <div class="panel">
            <div class="panel-title">
                Reservation Records
            </div>
            <div class="panel-subtitle">
                Actual booking information retrieved from PostgreSQL
            </div>
        </div>
        """,
        unsafe_allow_html=True
    )

    filter_status = st.selectbox(
        "Filter by booking status",
        ["All", "confirmed", "cancelled"]
    )

    filtered_reservations = reservations

    if filter_status != "All":

        filtered_reservations = [
            item for item in reservations
            if item.get("status") == filter_status
        ]

    if filtered_reservations:

        reservation_df = pd.DataFrame(
            filtered_reservations
        )

        st.dataframe(
            reservation_df,
            use_container_width=True,
            hide_index=True
        )

        st.caption(
            f"Showing {len(filtered_reservations)} reservation records."
        )

    else:

        st.info("No matching reservations found.")

    st.write("")

    st.markdown(
        """
        <div class="panel">
            <div class="panel-title">
                ⚙️ Reservation Actions
            </div>
            <div class="panel-subtitle">
                Manage your bookings using the AI assistant.
            </div>
        </div>
        """,
        unsafe_allow_html=True
    )

    st.info(
        "Open AI Assistant to modify or cancel a reservation. "
        "Example: Cancel reservation ID 3."
    )

    if st.button(
        "💬 Open AI Assistant",
        use_container_width=False
    ):
        st.session_state.page = "AI Assistant"
        st.rerun()


# ============================================================
# FOOTER
# ============================================================

if st.session_state.page != "AI Assistant":

    st.divider()

    footer_left, footer_right = st.columns(2)

    with footer_left:

        st.caption(
            "© 2026 EquipAI | Intelligent Equipment Management"
        )

    with footer_right:

        st.markdown(
            """
            <div style="text-align:right;">
                <span style="color:var(--muted);font-size:11px;">
                    Powered by Groq AI · PostgreSQL · Streamlit
                </span>
            </div>
            """,
            unsafe_allow_html=True
        )