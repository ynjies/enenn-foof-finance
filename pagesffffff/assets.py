import streamlit as st
import pandas as pd
from utils.db import get_conn, log_action
from datetime import date

BRAND2 = "#1B3A6B"

def show():
    ph = st.session_state.page_header
    ph("📦", "Asset Register")
    conn = get_conn()
    programs = conn.execute("SELECT id, name FROM programs").fetchall()
    pr_opts = {"(none)": None, **{p['name']: p['id'] for p in programs}}
    tab1, tab2 = st.tabs(["📋  Assets", "➕  Add Asset"])

    with tab1:
        assets = conn.execute("""
            SELECT a.name, a.category, pr.name as program,
                   a.purchase_value, a.current_value,
                   a.purchase_date, a.location, a.status
            FROM assets a LEFT JOIN programs pr ON pr.id=a.program_id
            ORDER BY a.category, a.name
        """).fetchall()
        if not assets:
            st.info("No assets recorded yet.")
        else:
            df = pd.DataFrame([dict(a) for a in assets])
            df['purchase_value'] = df['purchase_value'].apply(lambda x: f"D {x:,.0f}" if x else "—")
            df['current_value']  = df['current_value'].apply(lambda x: f"D {x:,.0f}" if x else "—")
            df.columns = ['Name','Category','Program','Purchase Value','Current Value','Date','Location','Status']
            st.dataframe(df, use_container_width=True, hide_index=True)

    with tab2:
        st.markdown(f"<div style='font-size:15px;font-weight:700;color:{BRAND2};margin-bottom:12px'>Add Asset</div>",
                    unsafe_allow_html=True)
        with st.form("new_asset", clear_on_submit=True):
            c1, c2 = st.columns(2)
            name      = c1.text_input("Asset name *")
            category  = c2.selectbox("Category", ['building','equipment','vehicle','furniture','solar','borehole','other'])
            prog_key  = c1.selectbox("Linked program", list(pr_opts.keys()))
            location  = c2.text_input("Location")
            purch_val = c1.number_input("Purchase value (GMD)", min_value=0.0, step=1000.0)
            curr_val  = c2.number_input("Current value (GMD)", min_value=0.0, step=1000.0)
            purch_date = c1.date_input("Purchase date", value=date.today())
            if st.form_submit_button("💾 Save Asset", type="primary", use_container_width=True):
                if not name:
                    st.error("Asset name required")
                else:
                    aid = conn.execute("""
                        INSERT INTO assets (name,category,program_id,purchase_value,current_value,purchase_date,location)
                        VALUES (?,?,?,?,?,?,?)
                    """, (name, category, pr_opts[prog_key], purch_val, curr_val, str(purch_date), location)).lastrowid
                    conn.commit()
                    log_action(st.session_state.user['id'], 'create', 'assets', aid)
                    st.success(f"✅ '{name}' added!")
                    st.rerun()
    conn.close()
