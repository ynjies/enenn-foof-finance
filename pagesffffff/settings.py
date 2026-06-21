import streamlit as st
import pandas as pd
from utils.db import get_conn, log_action

BRAND = "#0F6E56"; BRAND2 = "#1B3A6B"

def show():
    ph = st.session_state.page_header
    ph("⚙️", "Settings")
    user = st.session_state.user
    conn = get_conn()
    tab1, tab2 = st.tabs(["👥  Users", "🏢  Organisation"])

    with tab1:
        users = conn.execute("SELECT id, name, email, role FROM users ORDER BY name").fetchall()
        df = pd.DataFrame([dict(u) for u in users])[['name','email','role']]
        df.columns = ['Name','Email','Role']
        st.dataframe(df, use_container_width=True, hide_index=True)

        if user['role'] == 'admin':
            st.markdown(f"<div style='font-size:15px;font-weight:700;color:{BRAND2};margin:16px 0 8px'>Add New User</div>",
                        unsafe_allow_html=True)
            with st.form("new_user", clear_on_submit=True):
                c1, c2 = st.columns(2)
                name     = c1.text_input("Full name *")
                email    = c2.text_input("Email *")
                password = c1.text_input("Password *", type="password")
                role     = c2.selectbox("Role", ['admin','finance_manager','finance_officer','approver','viewer'])
                if st.form_submit_button("➕ Create User", type="primary", use_container_width=True):
                    if not all([name, email, password]):
                        st.error("All fields required")
                    else:
                        try:
                            uid = conn.execute("INSERT INTO users (name,email,password,role) VALUES (?,?,?,?)",
                                               (name, email, password, role)).lastrowid
                            conn.commit()
                            log_action(user['id'], 'create', 'users', uid)
                            st.success(f"✅ User {name} created!")
                            st.rerun()
                        except Exception as e:
                            st.error(f"Email may already exist: {e}")

    with tab2:
        st.markdown(f"""
        <div style="background:#f0f9f5;border:1px solid #c3e6d8;border-radius:12px;padding:24px 28px">
          <div style="font-size:22px;font-weight:800;color:{BRAND2}">ENENN FOOF Excellence</div>
          <div style="margin-top:16px;display:grid;grid-template-columns:1fr 1fr;gap:12px;font-size:14px">
            <div><span style="color:#888">Country</span><br><b>The Gambia</b></div>
            <div><span style="color:#888">Currency</span><br><b>GMD (Gambian Dalasi)</b></div>
            <div><span style="color:#888">Fiscal Year</span><br><b>January — December 2026</b></div>
            <div><span style="color:#888">System version</span><br><b>v1.0</b></div>
            <div><span style="color:#888">Built by</span><br><b>Baobab Consultancy</b></div>
            <div><span style="color:#888">Database</span><br><b>SQLite (local)</b></div>
          </div>
        </div>
        """, unsafe_allow_html=True)
    conn.close()
