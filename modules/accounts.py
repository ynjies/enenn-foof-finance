import streamlit as st
import pandas as pd
from utils.db import get_conn

BRAND2 = "#1B3A6B"
TYPE_COLOR = {'asset':'#DBEAFE','liability':'#FEE2E2','equity':'#EDE9FE',
              'revenue':'#D1FAE5','expense':'#FEF3C7'}

def show():
    ph = st.session_state.page_header
    ph("📋", "Chart of Accounts")
    conn = get_conn()
    col_f, _ = st.columns([1,3])
    tf = col_f.selectbox("Type", ["All","asset","liability","equity","revenue","expense"], label_visibility="collapsed")

    accounts = conn.execute("SELECT * FROM accounts ORDER BY code").fetchall()
    rows = [dict(a) for a in accounts if tf == "All" or a['type'] == tf]
    df = pd.DataFrame(rows)[['code','name','type','category']]
    df.columns = ['Code','Account Name','Type','Category']
    st.dataframe(df, use_container_width=True, hide_index=True, height=380)

    with st.expander("➕  Add Account"):
        with st.form("new_account", clear_on_submit=True):
            c1, c2 = st.columns(2)
            code    = c1.text_input("Code *")
            name    = c2.text_input("Name *")
            atype   = c1.selectbox("Type", ['asset','liability','equity','revenue','expense'])
            cat     = c2.text_input("Category")
            if st.form_submit_button("💾 Save", type="primary"):
                try:
                    conn.execute("INSERT INTO accounts (code,name,type,category) VALUES (?,?,?,?)",
                                 (code, name, atype, cat))
                    conn.commit()
                    st.success(f"✅ {code} — {name} added!")
                    st.rerun()
                except Exception as e:
                    st.error(f"Error: {e}")
    conn.close()
