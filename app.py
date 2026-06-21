import streamlit as st
import sys, os
sys.path.insert(0, os.path.dirname(__file__))

from utils.db import init_db, get_conn

st.set_page_config(
    page_title="ENENN FOOF Excellence",
    page_icon="🌳",
    layout="wide",
    initial_sidebar_state="expanded"
)

init_db()

if 'logged_in' not in st.session_state:
    st.session_state.logged_in = False
if 'user' not in st.session_state:
    st.session_state.user = None
if 'page' not in st.session_state:
    st.session_state.page = 'dashboard'

BRAND  = "#0F6E56"
BRAND2 = "#1B3A6B"
LIGHT  = "#E8F5F0"
ACCENT = "#1D9E75"

st.markdown(f"""
<style>
/* Hide Streamlit chrome */
#MainMenu {{ visibility: hidden; }}
footer {{ visibility: hidden; }}
header {{ visibility: hidden; }}
[data-testid="collapsedControl"] {{ display: none !important; }}

/* Hide the auto-generated Streamlit page navigation at the top of sidebar */
[data-testid="stSidebarNav"] {{ display: none !important; }}

/* ── Sidebar container ── */
[data-testid="stSidebar"] {{
    background: {BRAND2} !important;
    min-width: 220px !important;
    max-width: 220px !important;
}}

/* ── ALL text inside sidebar: white ── */
[data-testid="stSidebar"],
[data-testid="stSidebar"] *,
[data-testid="stSidebar"] p,
[data-testid="stSidebar"] span,
[data-testid="stSidebar"] div,
[data-testid="stSidebar"] label {{
    color: #ffffff !important;
}}

/* ── Sidebar buttons — inactive ── */
[data-testid="stSidebar"] .stButton > button {{
    display: flex !important;
    align-items: center !important;
    justify-content: flex-start !important;
    background: transparent !important;
    border: none !important;
    color: rgba(255,255,255,0.85) !important;
    font-size: 13px !important;
    font-weight: 500 !important;
    padding: 9px 14px !important;
    border-radius: 7px !important;
    width: 100% !important;
    margin-bottom: 2px !important;
    text-align: left !important;
    white-space: nowrap !important;
    overflow: hidden !important;
}}
[data-testid="stSidebar"] .stButton > button:hover {{
    background: rgba(255,255,255,0.12) !important;
    color: #ffffff !important;
}}

/* ── Sidebar buttons — active ── */
[data-testid="stSidebar"] .stButton > button[kind="primary"] {{
    background: rgba(255,255,255,0.18) !important;
    color: #ffffff !important;
    font-weight: 700 !important;
    border-left: 3px solid {ACCENT} !important;
    border-radius: 0 7px 7px 0 !important;
    padding-left: 11px !important;
}}
[data-testid="stSidebar"] .stButton > button[kind="primary"]:hover {{
    background: rgba(255,255,255,0.22) !important;
}}

/* ── Sign out button ── */
[data-testid="stSidebar"] .stButton > button[kind="secondary"] {{
    background: rgba(255,255,255,0.08) !important;
    border: 1px solid rgba(255,255,255,0.25) !important;
    color: rgba(255,255,255,0.85) !important;
    font-size: 12px !important;
    border-radius: 7px !important;
}}
[data-testid="stSidebar"] .stButton > button[kind="secondary"]:hover {{
    background: rgba(255,255,255,0.15) !important;
    color: #fff !important;
}}

/* ── Main content ── */
.main .block-container {{
    padding: 1.2rem 2rem 2rem !important;
    max-width: 100% !important;
}}

/* ── Page title bar ── */
.page-title {{
    background: {BRAND2};
    color: white !important;
    padding: 13px 20px;
    border-radius: 10px;
    margin-bottom: 18px;
    font-size: 18px;
    font-weight: 700;
    letter-spacing: 0.2px;
}}

/* ── Primary buttons (main content) ── */
.main .stButton > button[kind="primary"] {{
    background: {BRAND} !important;
    color: #ffffff !important;
    border: none !important;
    border-radius: 8px !important;
    font-weight: 600 !important;
}}
.main .stButton > button[kind="primary"]:hover {{
    background: {ACCENT} !important;
    color: #ffffff !important;
}}

/* ── Secondary buttons (main content) ── */
.main .stButton > button[kind="secondary"] {{
    background: #ffffff !important;
    color: {BRAND2} !important;
    border: 2px solid {BRAND2} !important;
    border-radius: 8px !important;
    font-weight: 600 !important;
}}
.main .stButton > button[kind="secondary"]:hover {{
    background: {LIGHT} !important;
}}

/* ── Metrics ── */
[data-testid="metric-container"] {{
    background: {LIGHT} !important;
    border: 1px solid #b8ddd2 !important;
    border-radius: 10px !important;
    padding: 14px 16px !important;
}}
[data-testid="stMetricValue"] {{ color: {BRAND2} !important; font-weight: 700 !important; }}
[data-testid="stMetricLabel"] {{ color: #555 !important; font-size: 13px !important; }}

/* ── Tabs ── */
.stTabs [data-baseweb="tab"] {{
    color: #555 !important;
    font-weight: 500 !important;
    padding: 8px 20px !important;
}}
.stTabs [aria-selected="true"] {{
    color: {BRAND} !important;
    font-weight: 700 !important;
    border-bottom: 3px solid {BRAND} !important;
}}

/* ── Expanders ── */
[data-testid="stExpander"] {{
    border: 1px solid #cce8e0 !important;
    border-radius: 8px !important;
    margin-bottom: 6px !important;
}}

/* ── Inputs ── */
.stTextInput input,
.stNumberInput input,
.stTextArea textarea {{
    border: 1.5px solid #b8ddd2 !important;
    border-radius: 7px !important;
}}

/* ── Login card ── */
.login-card {{
    background: white;
    border: 1px solid #c3e6d8;
    border-radius: 16px;
    padding: 40px 36px;
    box-shadow: 0 4px 20px rgba(15,110,86,0.08);
}}
</style>
""", unsafe_allow_html=True)


def page_header(icon, title):
    st.markdown(
        f'<div class="page-title">{icon}&nbsp;&nbsp;{title}</div>',
        unsafe_allow_html=True
    )

st.session_state['page_header'] = page_header


# ── LOGIN ──────────────────────────────────────────────────────
def login():
    st.markdown("""
    <style>
    [data-testid="stSidebar"] { display: none !important; }
    </style>
    """, unsafe_allow_html=True)

    st.markdown("<div style='height:60px'></div>", unsafe_allow_html=True)
    _, mid, _ = st.columns([1, 1.1, 1])
    with mid:
        st.markdown(f"""
        <div class="login-card">
          <div style="text-align:center;margin-bottom:24px">
            <div style="font-size:52px">🌳</div>
            <div style="font-size:22px;font-weight:800;color:{BRAND2};margin-top:6px">
              ENENN FOOF Excellence
            </div>
            <div style="font-size:13px;color:#999;margin-top:4px">
              Financial Management System
            </div>
            <div style="border-top:1px solid #e0ede9;margin:18px 0 0"></div>
          </div>
        </div>
        """, unsafe_allow_html=True)

        email    = st.text_input("Email address", placeholder="admin@enenndoof.gm")
        password = st.text_input("Password", type="password", placeholder="••••••••")
        st.markdown("<div style='height:4px'></div>", unsafe_allow_html=True)

        if st.button("Sign in  →", use_container_width=True, type="primary"):
            conn = get_conn()
            user = conn.execute(
                "SELECT * FROM users WHERE email=? AND password=?", (email, password)
            ).fetchone()
            conn.close()
            if user:
                st.session_state.logged_in = True
                st.session_state.user = dict(user)
                st.rerun()
            else:
                st.error("Incorrect email or password")

        st.markdown(
            f"<div style='text-align:center;margin-top:16px;font-size:12px;color:#bbb'>"
            f"Built by <b>Baobab Consultancy</b> · The Gambia</div>",
            unsafe_allow_html=True
        )


# ── SIDEBAR ────────────────────────────────────────────────────
def sidebar():
    with st.sidebar:
        u = st.session_state.user
        initials = "".join([w[0].upper() for w in u['name'].split()[:2]])
        role_label = u['role'].replace('_', ' ').title()

        # Logo
        st.markdown(f"""
        <div style="padding:18px 16px 12px">
          <div style="font-size:15px;font-weight:800;color:#fff;letter-spacing:0.2px">
            🌳 ENENN FOOF
          </div>
          <div style="font-size:11px;color:rgba(255,255,255,0.45);margin-top:2px">
            Excellence · Finance System
          </div>
        </div>
        <div style="border-top:1px solid rgba(255,255,255,0.12);margin:0 12px 10px"></div>
        """, unsafe_allow_html=True)

        # User info
        st.markdown(f"""
        <div style="padding:0 14px 10px;display:flex;align-items:center;gap:10px">
          <div style="width:32px;height:32px;border-radius:50%;background:{ACCENT};flex-shrink:0;
                      display:flex;align-items:center;justify-content:center;
                      font-size:12px;font-weight:700;color:#fff">{initials}</div>
          <div>
            <div style="font-size:12px;font-weight:700;color:#fff;line-height:1.3">{u['name']}</div>
            <div style="font-size:10px;color:rgba(255,255,255,0.5)">{role_label}</div>
          </div>
        </div>
        <div style="border-top:1px solid rgba(255,255,255,0.12);margin:0 12px 8px"></div>
        """, unsafe_allow_html=True)

        # Navigation
        nav = [
            ("📊", "Dashboard",         "dashboard"),
            ("📒", "Journal Entries",   "journal"),
            ("💳", "Payments",          "payments"),
            ("🎯", "Programs",          "programs"),
            ("💰", "Fund Sources",      "fund_sources"),
            ("📋", "Chart of Accounts", "accounts"),
            ("📦", "Asset Register",    "assets"),
            ("📈", "Reports",           "reports"),
            ("⚙️", "Settings",          "settings"),
        ]

        cur = st.session_state.page
        for icon, label, key in nav:
            active = cur == key
            if st.button(f"{icon}  {label}", key=f"nav_{key}",
                         use_container_width=True,
                         type="primary" if active else "secondary"):
                st.session_state.page = key
                st.rerun()

        st.markdown(
            "<div style='border-top:1px solid rgba(255,255,255,0.12);margin:10px 12px 8px'></div>",
            unsafe_allow_html=True
        )
        if st.button("🚪  Sign out", use_container_width=True, type="secondary"):
            st.session_state.logged_in = False
            st.session_state.user = None
            st.session_state.page = 'dashboard'
            st.rerun()


# ── ROUTER ─────────────────────────────────────────────────────
def main():
    if not st.session_state.logged_in:
        login()
        return

    sidebar()
    page = st.session_state.page

    if page == 'dashboard':
        from modules.dashboard import show; show()
    elif page == 'journal':
        from modules.journal import show; show()
    elif page == 'payments':
        from modules.payments import show; show()
    elif page == 'programs':
        from modules.programs import show; show()
    elif page == 'fund_sources':
        from modules.fund_sources import show; show()
    elif page == 'accounts':
        from modules.accounts import show; show()
    elif page == 'assets':
        from modules.assets import show; show()
    elif page == 'reports':
        from modules.reports import show; show()
    elif page == 'settings':
        from modules.settings import show; show()


if __name__ == "__main__":
    main()
